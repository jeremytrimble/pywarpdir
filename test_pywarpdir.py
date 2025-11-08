"""
Unit tests for pywarpdir.

Run with: pytest test_pywarpdir.py
"""

import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest

from pywarpdir import WarpDir


@pytest.fixture
def temp_config():
    """Create a temporary config file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        config_path = Path(f.name)
    
    yield config_path
    
    # Cleanup
    if config_path.exists():
        config_path.unlink()


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def warpdir(temp_config):
    """Create a WarpDir instance with a temporary config."""
    return WarpDir(config_path=temp_config)


class TestWarpDirInit:
    """Test WarpDir initialization."""
    
    def test_init_with_no_config(self, temp_config):
        """Test initialization when config file doesn't exist."""
        wd = WarpDir(config_path=temp_config)
        assert wd.warppoints == {}
    
    def test_init_with_existing_config(self, temp_config):
        """Test initialization with existing config file."""
        data = {
            "home": {"path": "/home/user", "count": 5, "last_used": "2025-01-01T12:00:00"}
        }
        with open(temp_config, 'w') as f:
            json.dump(data, f)
        
        wd = WarpDir(config_path=temp_config)
        assert "home" in wd.warppoints
        assert wd.warppoints["home"]["path"] == "/home/user"
        assert wd.warppoints["home"]["count"] == 5
    
    def test_init_with_corrupted_config(self, temp_config, capsys):
        """Test initialization with corrupted JSON file."""
        with open(temp_config, 'w') as f:
            f.write("not valid json {")
        
        wd = WarpDir(config_path=temp_config)
        assert wd.warppoints == {}
        
        captured = capsys.readouterr()
        assert "corrupted" in captured.err.lower()


class TestAdd:
    """Test adding warp points."""
    
    def test_add_current_directory(self, warpdir, temp_dir):
        """Test adding current directory."""
        with patch('os.getcwd', return_value=str(temp_dir)):
            success, message = warpdir.add("test")
            assert success
            assert "Added warp point 'test'" in message
            assert warpdir.warppoints["test"]["path"] == str(temp_dir)
            assert warpdir.warppoints["test"]["count"] == 0
            assert warpdir.warppoints["test"]["last_used"] is None
    
    def test_add_specific_directory(self, warpdir, temp_dir):
        """Test adding a specific directory."""
        success, message = warpdir.add("test", str(temp_dir))
        assert success
        assert warpdir.warppoints["test"]["path"] == str(temp_dir)
    
    def test_add_nonexistent_directory(self, warpdir):
        """Test adding a non-existent directory."""
        success, message = warpdir.add("test", "/nonexistent/path/xyz")
        assert not success
        assert "not a valid directory" in message
    
    def test_add_duplicate_without_force(self, warpdir, temp_dir):
        """Test adding duplicate warp point without force flag."""
        warpdir.add("test", str(temp_dir))
        success, message = warpdir.add("test", str(temp_dir))
        assert not success
        assert "already exists" in message
        assert "--force" in message or "-f" in message
    
    def test_add_duplicate_with_force(self, warpdir, temp_dir):
        """Test adding duplicate warp point with force flag."""
        other_dir = temp_dir / "subdir"
        other_dir.mkdir()
        
        warpdir.add("test", str(temp_dir))
        success, message = warpdir.add("test", str(other_dir), force=True)
        assert success
        assert "Updated warp point 'test'" in message or "Added warp point 'test'" in message
        assert warpdir.warppoints["test"]["path"] == str(other_dir)
    
    def test_add_persists_to_file(self, warpdir, temp_dir):
        """Test that adding a warp point saves to file."""
        warpdir.add("test", str(temp_dir))
        
        # Create new instance with same config
        new_wd = WarpDir(config_path=warpdir.config_path)
        assert "test" in new_wd.warppoints
        assert new_wd.warppoints["test"]["path"] == str(temp_dir)


class TestRemove:
    """Test removing warp points."""
    
    def test_remove_existing(self, warpdir, temp_dir):
        """Test removing an existing warp point."""
        warpdir.add("test", str(temp_dir))
        success, message = warpdir.remove("test")
        assert success
        assert "Removed warp point 'test'" in message
        assert "test" not in warpdir.warppoints
    
    def test_remove_nonexistent(self, warpdir):
        """Test removing a non-existent warp point."""
        success, message = warpdir.remove("nonexistent")
        assert not success
        assert "does not exist" in message
    
    def test_remove_persists_to_file(self, warpdir, temp_dir):
        """Test that removing persists to file."""
        warpdir.add("test", str(temp_dir))
        warpdir.remove("test")
        
        # Create new instance with same config
        new_wd = WarpDir(config_path=warpdir.config_path)
        assert "test" not in new_wd.warppoints


class TestWarp:
    """Test warping to directories."""
    
    def test_warp_to_existing(self, warpdir, temp_dir):
        """Test warping to an existing warp point."""
        warpdir.add("test", str(temp_dir))
        success, path = warpdir.warp("test")
        assert success
        assert path == str(temp_dir)
        
        # Check that usage stats were updated
        assert warpdir.warppoints["test"]["count"] == 1
        assert warpdir.warppoints["test"]["last_used"] is not None
    
    def test_warp_to_nonexistent(self, warpdir):
        """Test warping to a non-existent warp point."""
        success, message = warpdir.warp("nonexistent")
        assert not success
        assert "does not exist" in message
    
    def test_warp_to_deleted_directory(self, warpdir, temp_dir):
        """Test warping to a directory that no longer exists."""
        subdir = temp_dir / "subdir"
        subdir.mkdir()
        
        warpdir.add("test", str(subdir))
        subdir.rmdir()
        
        success, message = warpdir.warp("test")
        assert not success
        assert "no longer exists" in message
    
    def test_warp_increments_count(self, warpdir, temp_dir):
        """Test that warping increments usage count."""
        warpdir.add("test", str(temp_dir))
        
        warpdir.warp("test")
        assert warpdir.warppoints["test"]["count"] == 1
        
        warpdir.warp("test")
        assert warpdir.warppoints["test"]["count"] == 2
        
        warpdir.warp("test")
        assert warpdir.warppoints["test"]["count"] == 3
    
    def test_warp_updates_last_used(self, warpdir, temp_dir):
        """Test that warping updates last_used timestamp."""
        warpdir.add("test", str(temp_dir))
        
        before = datetime.now()
        warpdir.warp("test")
        after = datetime.now()
        
        last_used_str = warpdir.warppoints["test"]["last_used"]
        last_used = datetime.fromisoformat(last_used_str)
        
        assert before <= last_used <= after
    
    def test_warp_persists_stats(self, warpdir, temp_dir):
        """Test that warp statistics persist to file."""
        warpdir.add("test", str(temp_dir))
        warpdir.warp("test")
        
        # Create new instance with same config
        new_wd = WarpDir(config_path=warpdir.config_path)
        assert new_wd.warppoints["test"]["count"] == 1
        assert new_wd.warppoints["test"]["last_used"] is not None


class TestList:
    """Test listing warp points."""
    
    def test_list_empty(self, warpdir):
        """Test listing when there are no warp points."""
        items = warpdir.list_warppoints()
        assert items == []
    
    def test_list_single(self, warpdir, temp_dir):
        """Test listing a single warp point."""
        warpdir.add("test", str(temp_dir))
        items = warpdir.list_warppoints()
        assert len(items) == 1
        assert items[0][0] == "test"
        assert items[0][1]["path"] == str(temp_dir)
    
    def test_list_multiple_sorted_by_name(self, warpdir, temp_dir):
        """Test listing multiple warp points sorted by name."""
        subdir1 = temp_dir / "dir1"
        subdir2 = temp_dir / "dir2"
        subdir3 = temp_dir / "dir3"
        subdir1.mkdir()
        subdir2.mkdir()
        subdir3.mkdir()
        
        warpdir.add("zebra", str(subdir1))
        warpdir.add("apple", str(subdir2))
        warpdir.add("middle", str(subdir3))
        
        items = warpdir.list_warppoints()
        names = [item[0] for item in items]
        assert names == ["apple", "middle", "zebra"]
    
    def test_list_sorted_by_count(self, warpdir, temp_dir):
        """Test listing warp points sorted by usage count."""
        subdir1 = temp_dir / "dir1"
        subdir2 = temp_dir / "dir2"
        subdir3 = temp_dir / "dir3"
        subdir1.mkdir()
        subdir2.mkdir()
        subdir3.mkdir()
        
        warpdir.add("low", str(subdir1))
        warpdir.add("high", str(subdir2))
        warpdir.add("medium", str(subdir3))
        
        # Warp different amounts
        warpdir.warp("high")
        warpdir.warp("high")
        warpdir.warp("high")
        warpdir.warp("medium")
        
        items = warpdir.list_warppoints(sort_by='count')
        names = [item[0] for item in items]
        counts = [item[1]["count"] for item in items]
        
        assert names == ["high", "medium", "low"]
        assert counts == [3, 1, 0]
    
    def test_list_sorted_by_recent(self, warpdir, temp_dir):
        """Test listing warp points sorted by most recently used."""
        subdir1 = temp_dir / "dir1"
        subdir2 = temp_dir / "dir2"
        subdir3 = temp_dir / "dir3"
        subdir1.mkdir()
        subdir2.mkdir()
        subdir3.mkdir()
        
        warpdir.add("first", str(subdir1))
        warpdir.add("second", str(subdir2))
        warpdir.add("third", str(subdir3))
        
        # Warp in specific order
        warpdir.warp("first")
        warpdir.warp("second")
        warpdir.warp("third")
        
        items = warpdir.list_warppoints(sort_by='recent')
        names = [item[0] for item in items]
        
        # Most recent should be first
        assert names[0] == "third"
        assert names[1] == "second"
        assert names[2] == "first"


class TestGetAllNames:
    """Test getting all warp point names."""
    
    def test_get_all_names_empty(self, warpdir):
        """Test getting names when there are none."""
        names = warpdir.get_all_names()
        assert names == []
    
    def test_get_all_names_sorted(self, warpdir, temp_dir):
        """Test that names are returned sorted."""
        subdir1 = temp_dir / "dir1"
        subdir2 = temp_dir / "dir2"
        subdir3 = temp_dir / "dir3"
        subdir1.mkdir()
        subdir2.mkdir()
        subdir3.mkdir()
        
        warpdir.add("zebra", str(subdir1))
        warpdir.add("apple", str(subdir2))
        warpdir.add("middle", str(subdir3))
        
        names = warpdir.get_all_names()
        assert names == ["apple", "middle", "zebra"]


class TestCompletion:
    """Test tab completion functionality."""
    
    def test_completion_first_arg_shows_all(self, warpdir, temp_dir, capsys):
        """Test completion on first argument shows subcommands and warp points."""
        from pywarpdir import handle_completion
        
        subdir = temp_dir / "dir1"
        subdir.mkdir()
        warpdir.add("mypoint", str(subdir))
        
        handle_completion(warpdir, "wd ", 3)
        
        captured = capsys.readouterr()
        output_lines = captured.out.strip().split('\n')
        
        assert "add" in output_lines
        assert "list" in output_lines
        assert "ls" in output_lines
        assert "del" in output_lines
        assert "rm" in output_lines
        assert "mypoint" in output_lines
    
    def test_completion_after_del_shows_warppoints(self, warpdir, temp_dir, capsys):
        """Test completion after 'del' shows warp point names."""
        from pywarpdir import handle_completion
        
        subdir = temp_dir / "dir1"
        subdir.mkdir()
        warpdir.add("mypoint", str(subdir))
        
        handle_completion(warpdir, "wd del ", 7)
        
        captured = capsys.readouterr()
        output_lines = captured.out.strip().split('\n')
        
        assert "mypoint" in output_lines
        # Should not show subcommands
        assert "add" not in output_lines


class TestEndToEnd:
    """End-to-end integration tests."""
    
    def test_full_workflow(self, temp_config, temp_dir):
        """Test a complete workflow."""
        wd = WarpDir(config_path=temp_config)
        
        # Add some warp points
        subdir1 = temp_dir / "projects"
        subdir2 = temp_dir / "documents"
        subdir1.mkdir()
        subdir2.mkdir()
        
        wd.add("proj", str(subdir1))
        wd.add("docs", str(subdir2))
        
        # List them
        items = wd.list_warppoints()
        assert len(items) == 2
        
        # Use them
        success, path = wd.warp("proj")
        assert success
        assert path == str(subdir1)
        
        # Update stats
        wd.warp("proj")
        wd.warp("docs")
        
        # Check sorted by count
        items = wd.list_warppoints(sort_by='count')
        assert items[0][0] == "proj"  # Used twice
        assert items[0][1]["count"] == 2
        
        # Remove one
        wd.remove("docs")
        items = wd.list_warppoints()
        assert len(items) == 1
        assert items[0][0] == "proj"
