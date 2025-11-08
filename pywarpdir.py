#!/usr/bin/env python3
"""
pywarpdir - A Python implementation of the warp directory (wd) command.

This script manages directory shortcuts and provides quick navigation.
It must be used with a shell wrapper function to actually change directories.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple


class WarpDir:
    """Manages warp directory shortcuts."""
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize WarpDir with a config file path."""
        if config_path is None:
            # Check for environment variable override (useful for testing)
            config_env = os.environ.get('PYWARPDIR_CONFIG')
            if config_env:
                self.config_path = Path(config_env)
            else:
                self.config_path = Path.home() / ".pywarpdir.json"
        else:
            self.config_path = config_path
        self.warppoints = self._load_warppoints()
    
    def _load_warppoints(self) -> Dict:
        """Load warp points from the config file."""
        if not self.config_path.exists():
            return {}
        
        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print(f"Error: Config file {self.config_path} is corrupted", file=sys.stderr)
            return {}
    
    def _save_warppoints(self) -> None:
        """Save warp points to the config file."""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w') as f:
            json.dump(self.warppoints, f, indent=2)
    
    def add(self, name: str, path: Optional[str] = None, force: bool = False) -> Tuple[bool, str]:
        """
        Add a new warp point.
        
        Args:
            name: The shortcut name
            path: The directory path (defaults to current directory)
            force: Whether to overwrite existing shortcuts
        
        Returns:
            Tuple of (success, message)
        """
        if path is None:
            path = os.getcwd()
        
        path = os.path.abspath(path)
        
        if not os.path.isdir(path):
            return False, f"Error: {path} is not a valid directory"
        
        if name in self.warppoints and not force:
            return False, f"Error: Warp point '{name}' already exists. Use -f/--force to overwrite."
        
        self.warppoints[name] = {
            "path": path,
            "count": 0,
            "last_used": None
        }
        self._save_warppoints()
        
        action = "Updated" if force and name in self.warppoints else "Added"
        return True, f"{action} warp point '{name}' -> {path}"
    
    def remove(self, name: str) -> Tuple[bool, str]:
        """
        Remove a warp point.
        
        Args:
            name: The shortcut name to remove
        
        Returns:
            Tuple of (success, message)
        """
        if name not in self.warppoints:
            return False, f"Error: Warp point '{name}' does not exist"
        
        path = self.warppoints[name]["path"]
        del self.warppoints[name]
        self._save_warppoints()
        
        return True, f"Removed warp point '{name}' ({path})"
    
    def warp(self, name: str) -> Tuple[bool, str]:
        """
        Get the path for a warp point and update usage stats.
        
        Args:
            name: The shortcut name
        
        Returns:
            Tuple of (success, path or error message)
        """
        if name not in self.warppoints:
            return False, f"Error: Warp point '{name}' does not exist"
        
        warppoint = self.warppoints[name]
        path = warppoint["path"]
        
        if not os.path.isdir(path):
            return False, f"Error: Directory {path} no longer exists"
        
        # Update usage statistics
        warppoint["count"] = warppoint.get("count", 0) + 1
        warppoint["last_used"] = datetime.now().isoformat()
        self._save_warppoints()
        
        # Return just the path for the shell to cd into
        return True, path
    
    def list_warppoints(self, sort_by: Optional[str] = None) -> List[Tuple[str, Dict]]:
        """
        List all warp points.
        
        Args:
            sort_by: How to sort - 'count' for most-used, 'recent' for most-recently-used, None for name
        
        Returns:
            List of (name, warppoint_dict) tuples
        """
        items = list(self.warppoints.items())
        
        if sort_by == 'count':
            items.sort(key=lambda x: x[1].get('count', 0), reverse=True)
        elif sort_by == 'recent':
            items.sort(key=lambda x: x[1].get('last_used') or '', reverse=True)
        else:
            items.sort(key=lambda x: x[0])
        
        return items
    
    def get_all_names(self) -> List[str]:
        """Get all warp point names for completion."""
        return sorted(self.warppoints.keys())


def handle_completion(warpdir: WarpDir, comp_line: str, comp_point: int) -> None:
    """
    Handle tab completion.
    
    Args:
        warpdir: WarpDir instance
        comp_line: The current command line
        comp_point: The cursor position
    """
    # Parse the command line up to the cursor
    words = comp_line[:comp_point].split()
    
    # If we're on the first argument after 'wd'
    if len(words) <= 1:
        # Complete subcommands
        subcommands = ['add', 'list', 'ls', 'del', 'rm']
        for cmd in subcommands:
            print(cmd)
        # Also show all warp points
        for name in warpdir.get_all_names():
            print(name)
    elif len(words) == 2:
        # If the subcommand is 'del' or 'rm', complete with warp point names
        if words[1] in ['del', 'rm']:
            for name in warpdir.get_all_names():
                print(name)
        # For other commands, don't complete
    elif len(words) >= 3:
        # For 'del' or 'rm' with multiple args, still show warp points
        if words[1] in ['del', 'rm']:
            for name in warpdir.get_all_names():
                print(name)


def main():
    """Main entry point for pywarpdir."""
    parser = argparse.ArgumentParser(
        description='Warp directory - Quick navigation to favorite directories',
        prog='wd'
    )
    
    # Check for completion mode first
    if 'COMP_LINE' in os.environ and 'COMP_POINT' in os.environ:
        warpdir = WarpDir()
        comp_line = os.environ['COMP_LINE']
        comp_point = int(os.environ['COMP_POINT'])
        handle_completion(warpdir, comp_line, comp_point)
        return 0
    
    parser.add_argument('command', nargs='?', help='Warp point name or subcommand (add, list, ls, del, rm)')
    parser.add_argument('args', nargs='*', help='Additional arguments')
    parser.add_argument('-f', '--force', action='store_true', help='Force overwrite existing warp point')
    parser.add_argument('--sort-by-count', action='store_true', help='Sort list by most used')
    parser.add_argument('--sort-by-recent', action='store_true', help='Sort list by most recently used')
    
    args = parser.parse_args()
    
    warpdir = WarpDir()
    
    # Handle no command
    if args.command is None:
        parser.print_help()
        return 1
    
    # Handle subcommands
    if args.command in ['list', 'ls']:
        sort_by = None
        if args.sort_by_count:
            sort_by = 'count'
        elif args.sort_by_recent:
            sort_by = 'recent'
        
        items = warpdir.list_warppoints(sort_by)
        
        if not items:
            print("No warp points defined", file=sys.stderr)
            return 0
        
        for name, info in items:
            count = info.get('count', 0)
            last_used = info.get('last_used', 'never')
            if last_used and last_used != 'never':
                # Format the datetime nicely
                try:
                    dt = datetime.fromisoformat(last_used)
                    last_used = dt.strftime('%Y-%m-%d %H:%M')
                except:
                    pass
            
            print(f"{name:20} -> {info['path']:50} (used {count:3}x, last: {last_used})")
        return 0
    
    elif args.command == 'add':
        if not args.args:
            print("Error: 'add' requires a warp point name", file=sys.stderr)
            return 1
        
        name = args.args[0]
        path = args.args[1] if len(args.args) > 1 else None
        
        success, message = warpdir.add(name, path, args.force)
        print(message, file=sys.stderr if not success else sys.stdout)
        return 0 if success else 1
    
    elif args.command in ['del', 'rm']:
        if not args.args:
            print("Error: 'del' requires a warp point name", file=sys.stderr)
            return 1
        
        name = args.args[0]
        success, message = warpdir.remove(name)
        print(message, file=sys.stderr if not success else sys.stdout)
        return 0 if success else 1
    
    else:
        # Treat as warp point name
        success, result = warpdir.warp(args.command)
        
        if success:
            # Output just the path for the shell to cd into
            print(result)
            return 0
        else:
            print(result, file=sys.stderr)
            return 1


if __name__ == '__main__':
    sys.exit(main())
