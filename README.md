# pywarpdir

A Python implementation of the popular `wd` (warp directory) command for quick navigation to your favorite directories.

## Features

✨ **Quick Navigation**: Jump to frequently-used directories with short, memorable names  
📊 **Usage Tracking**: Automatically tracks how often and when you visit each location  
🔤 **Tab Completion**: Complete warp point names and commands  
🐚 **Multi-Shell Support**: Works with bash, zsh, and fish  
🐍 **Pure Python**: Uses only Python standard library (3.9+)  
💾 **Persistent Storage**: Your warp points are saved in `~/.pywarpdir.json`

## Quick Start

```bash
# Add a warp point to your current directory
cd ~/projects/my-awesome-project
wd add awesome

# Later, jump back instantly from anywhere
cd /tmp
wd awesome
pwd  # ~/projects/my-awesome-project

# List all your warp points
wd list

# Remove a warp point you no longer need
wd rm awesome
```

## Installation

See [INSTALLING.md](INSTALLING.md) for detailed installation instructions for your shell.

**Quick install for bash:**

1. Copy `pywarpdir.py` to `~/bin/` and make it executable
2. Add the shell integration snippet from `INSTALLING.md` to your `~/.bashrc`
3. Reload your shell: `source ~/.bashrc`

## Usage

### Add a Warp Point

```bash
# Add current directory with a shortcut name
wd add <name>

# Add a specific directory
wd add <name> /path/to/directory

# Overwrite an existing warp point
wd add -f <name>
wd add --force <name>
```

**Examples:**
```bash
cd ~/projects/website
wd add web

cd ~/Documents/work
wd add work

# Force update
wd add -f work ~/Documents/work/current-project
```

### Warp to a Directory

```bash
# Jump to a saved location
wd <name>
```

**Examples:**
```bash
wd web      # Changes to ~/projects/website
wd work     # Changes to ~/Documents/work/current-project
```

### List Warp Points

```bash
# List all warp points (sorted by name)
wd list
wd ls

# Sort by most frequently used
wd list --sort-by-count

# Sort by most recently used
wd list --sort-by-recent
```

**Example output:**
```
awesome              -> /home/user/projects/my-awesome-project    (used   5x, last: 2025-11-07 14:23)
docs                 -> /home/user/Documents                      (used   2x, last: 2025-11-06 09:15)
work                 -> /home/user/work/current-project          (used  12x, last: 2025-11-07 16:45)
```

### Remove a Warp Point

```bash
# Remove a saved warp point
wd del <name>
wd rm <name>
```

**Examples:**
```bash
wd del awesome
wd rm old-project
```

## Tab Completion

Tab completion works for:
- Subcommands: `wd <TAB>` shows `add`, `list`, `ls`, `del`, `rm`, and all warp point names
- Warp point names: `wd d<TAB>` completes to warp points starting with 'd'
- After `del`/`rm`: `wd del <TAB>` shows only your warp point names

## How It Works

1. **Shell Integration**: The `wd` command is a shell function that wraps the Python script
2. **Python Logic**: The Python script manages warp points, handles arguments, and outputs paths
3. **Directory Change**: For warp commands, the shell function reads the output and executes `cd`
4. **Persistence**: Warp points are stored as JSON in `~/.pywarpdir.json` with usage statistics

This architecture allows maximum functionality in Python while keeping the `cd` command in the parent shell where it belongs.

## Storage Format

Warp points are stored in `~/.pywarpdir.json`:

```json
{
  "awesome": {
    "path": "/home/user/projects/my-awesome-project",
    "count": 5,
    "last_used": "2025-11-07T14:23:45.123456"
  },
  "work": {
    "path": "/home/user/work/current-project",
    "count": 12,
    "last_used": "2025-11-07T16:45:30.987654"
  }
}
```

You can manually edit this file if needed, though it's not recommended.

## Development

### Running Tests

The project includes comprehensive unit tests using pytest:

```bash
# Install pytest if you don't have it
pip install pytest

# Run all tests
pytest test_pywarpdir.py

# Run with verbose output
pytest -v test_pywarpdir.py

# Run a specific test class
pytest test_pywarpdir.py::TestWarp
```

### Project Structure

```
pywarpdir/
├── pywarpdir.py       # Main Python script
├── test_pywarpdir.py  # Unit tests
├── shell_snippets.sh  # Shell integration code
├── INSTALLING.md      # Installation guide
├── README.md          # This file
└── PLAN.md           # Original design plan
```

## Compatibility

- **Python**: 3.9 or later (uses only standard library)
- **Shells**: bash, zsh, fish
- **OS**: Linux, macOS, WSL, any Unix-like system with Python

## Comparison with Original `wd`

This is a Python reimplementation inspired by the oh-my-zsh `wd` plugin. Key differences:

- ✅ Written in Python for easier customization and portability
- ✅ Works with multiple shells, not just zsh
- ✅ Uses JSON storage instead of plain text
- ✅ Includes usage tracking (count and timestamps)
- ✅ Provides sorting by usage statistics
- ❌ Not compatible with original `wd` config files (uses `.pywarpdir.json` instead of `.warprc`)

## Contributing

This is a personal project, but suggestions and improvements are welcome! The code is well-tested and follows Python best practices.

## License

This project is provided as-is for personal and educational use.

## Acknowledgments

Inspired by the [wd (warp directory)](https://github.com/mfaerevaag/wd) plugin for oh-my-zsh.

---

**Happy warping! 🚀**
