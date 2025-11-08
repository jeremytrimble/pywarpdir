"""
Integration tests for pywarpdir shell integration.

These tests actually run bash with the wd function installed and verify
that commands work correctly in a real shell environment.
"""

import os
import subprocess
import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def test_env():
    """Create a test environment with temporary directories and config."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create subdirectories for testing
        home_dir = tmpdir / "home"
        home_dir.mkdir()
        
        test_dir1 = tmpdir / "projects"
        test_dir1.mkdir()
        
        test_dir2 = tmpdir / "documents"
        test_dir2.mkdir()
        
        # Path to the actual pywarpdir.py script
        script_path = Path(__file__).parent / "pywarpdir.py"
        
        # Create a test config file
        config_file = home_dir / ".pywarpdir.json"
        
        # Create a test .bashrc with wd function
        bashrc = home_dir / ".bashrc"
        bashrc.write_text(f"""
# Test bashrc for pywarpdir integration tests

# pywarpdir (wd command) integration
wd() {{
    local PYWARPDIR_SCRIPT="{script_path}"
    
    if [[ ! -f "$PYWARPDIR_SCRIPT" ]]; then
        echo "Error: pywarpdir.py not found at $PYWARPDIR_SCRIPT" >&2
        return 1
    fi
    
    # Override config file location for testing
    export PYWARPDIR_CONFIG="{config_file}"
    
    local output
    output=$(python3 "$PYWARPDIR_SCRIPT" "$@" 2>&1)
    local exit_code=$?
    
    if [[ $# -eq 1 && ! "$1" =~ ^(add|list|ls|del|rm)$ ]]; then
        if [[ $exit_code -eq 0 ]]; then
            cd "$output" || return 1
        else
            echo "$output" >&2
            return $exit_code
        fi
    else
        echo "$output"
        return $exit_code
    fi
}}
""")
        
        yield {
            'tmpdir': tmpdir,
            'home_dir': home_dir,
            'bashrc': bashrc,
            'config_file': config_file,
            'test_dir1': test_dir1,
            'test_dir2': test_dir2,
        }


def run_bash_command(bashrc_path, command, cwd=None):
    """
    Run a bash command with the test .bashrc file.
    
    Returns (stdout, stderr, returncode)
    """
    # Use bash with --rcfile to load our test bashrc
    # -i makes it interactive (needed for functions to work)
    # -c executes the command
    bash_cmd = [
        'bash',
        '--rcfile', str(bashrc_path),
        '-i',  # interactive mode
        '-c', command
    ]
    
    env = os.environ.copy()
    if cwd:
        env['PWD'] = str(cwd)
    
    result = subprocess.run(
        bash_cmd,
        capture_output=True,
        text=True,
        cwd=cwd,
        env=env
    )
    
    return result.stdout, result.stderr, result.returncode


class TestShellIntegration:
    """Test the actual shell integration."""
    
    def test_wd_add_current_directory(self, test_env):
        """Test adding a warp point from current directory."""
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            'wd add projects',
            cwd=test_env['test_dir1']
        )
        
        assert code == 0
        assert "Added warp point 'projects'" in stdout
        assert test_env['config_file'].exists()
    
    def test_wd_add_specific_directory(self, test_env):
        """Test adding a warp point with specific path."""
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            f'wd add docs {test_env["test_dir2"]}',
            cwd=test_env['home_dir']
        )
        
        assert code == 0
        assert "Added warp point 'docs'" in stdout
    
    def test_wd_list(self, test_env):
        """Test listing warp points."""
        # First add some warp points
        run_bash_command(
            test_env['bashrc'],
            f'wd add projects {test_env["test_dir1"]}',
            cwd=test_env['home_dir']
        )
        run_bash_command(
            test_env['bashrc'],
            f'wd add docs {test_env["test_dir2"]}',
            cwd=test_env['home_dir']
        )
        
        # Now list them
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            'wd list',
            cwd=test_env['home_dir']
        )
        
        assert code == 0
        assert 'projects' in stdout
        assert 'docs' in stdout
        assert str(test_env['test_dir1']) in stdout
        assert str(test_env['test_dir2']) in stdout
    
    def test_wd_warp_changes_directory(self, test_env):
        """Test that warping actually changes the directory."""
        # Add a warp point
        run_bash_command(
            test_env['bashrc'],
            f'wd add projects {test_env["test_dir1"]}',
            cwd=test_env['home_dir']
        )
        
        # Warp to it and verify we're in the right place
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            'wd projects && pwd',
            cwd=test_env['home_dir']
        )
        
        assert code == 0
        assert str(test_env['test_dir1']) in stdout
    
    def test_wd_warp_nonexistent(self, test_env):
        """Test warping to a non-existent warp point."""
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            'wd nonexistent',
            cwd=test_env['home_dir']
        )
        
        assert code != 0
        assert "does not exist" in stderr
    
    def test_wd_remove(self, test_env):
        """Test removing a warp point."""
        # Add a warp point
        run_bash_command(
            test_env['bashrc'],
            f'wd add temp {test_env["test_dir1"]}',
            cwd=test_env['home_dir']
        )
        
        # Remove it
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            'wd rm temp',
            cwd=test_env['home_dir']
        )
        
        assert code == 0
        assert "Removed warp point 'temp'" in stdout
        
        # Verify it's gone
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            'wd temp',
            cwd=test_env['home_dir']
        )
        
        assert code != 0
        assert "does not exist" in stderr
    
    def test_wd_force_add(self, test_env):
        """Test force adding to overwrite existing warp point."""
        # Add a warp point
        run_bash_command(
            test_env['bashrc'],
            f'wd add mypoint {test_env["test_dir1"]}',
            cwd=test_env['home_dir']
        )
        
        # Try to add again without force (should fail)
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            f'wd add mypoint {test_env["test_dir2"]}',
            cwd=test_env['home_dir']
        )
        
        assert code != 0
        assert "already exists" in stderr
        
        # Add with force (should succeed)
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            f'wd add -f mypoint {test_env["test_dir2"]}',
            cwd=test_env['home_dir']
        )
        
        assert code == 0
        assert "mypoint" in stdout
        
        # Verify it points to the new location
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            'wd mypoint && pwd',
            cwd=test_env['home_dir']
        )
        
        assert code == 0
        assert str(test_env['test_dir2']) in stdout
    
    def test_wd_usage_tracking(self, test_env):
        """Test that usage statistics are tracked."""
        # Add a warp point
        run_bash_command(
            test_env['bashrc'],
            f'wd add tracked {test_env["test_dir1"]}',
            cwd=test_env['home_dir']
        )
        
        # Use it multiple times
        for _ in range(3):
            run_bash_command(
                test_env['bashrc'],
                'wd tracked',
                cwd=test_env['home_dir']
            )
        
        # Check the usage count
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            'wd list',
            cwd=test_env['home_dir']
        )
        
        assert code == 0
        assert 'tracked' in stdout
        assert 'used   3x' in stdout or 'used  3x' in stdout
    
    def test_wd_workflow(self, test_env):
        """Test a complete workflow."""
        # Start in home directory
        # Add multiple warp points
        commands = f"""
        cd {test_env['home_dir']}
        wd add home {test_env['home_dir']}
        wd add projects {test_env['test_dir1']}
        wd add docs {test_env['test_dir2']}
        
        # Warp around
        wd projects
        test "$(pwd)" = "{test_env['test_dir1']}" && echo "PASS1"
        
        wd docs
        test "$(pwd)" = "{test_env['test_dir2']}" && echo "PASS2"
        
        wd home
        test "$(pwd)" = "{test_env['home_dir']}" && echo "PASS3"
        
        # List and verify all are there
        wd list | grep -q "projects" && echo "PASS4"
        wd list | grep -q "docs" && echo "PASS5"
        wd list | grep -q "home" && echo "PASS6"
        """
        
        stdout, stderr, code = run_bash_command(
            test_env['bashrc'],
            commands,
            cwd=test_env['home_dir']
        )
        
        # Check that all our PASS markers are present
        assert 'PASS1' in stdout
        assert 'PASS2' in stdout
        assert 'PASS3' in stdout
        assert 'PASS4' in stdout
        assert 'PASS5' in stdout
        assert 'PASS6' in stdout


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
