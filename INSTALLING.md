# Installing pywarpdir

This guide will help you install and configure `pywarpdir` for quick directory navigation in your shell.

## Prerequisites

- Python 3.9 or later
- A supported shell: bash, zsh, or fish

## Installation Steps

### 1. Install the Python Script

Choose one of these methods:

#### Option A: Install to ~/bin (Recommended)

```bash
# Create ~/bin directory if it doesn't exist
mkdir -p ~/bin

# Copy pywarpdir.py to ~/bin
cp pywarpdir.py ~/bin/

# Make it executable
chmod +x ~/bin/pywarpdir.py

# Ensure ~/bin is in your PATH (add to ~/.bashrc or ~/.zshrc if needed)
echo 'export PATH="$HOME/bin:$PATH"' >> ~/.bashrc  # For bash
# or
echo 'export PATH="$HOME/bin:$PATH"' >> ~/.zshrc   # For zsh
```

#### Option B: Install to a Custom Location

Copy `pywarpdir.py` to any location on your system, and update the `PYWARPDIR_SCRIPT` variable in the shell integration snippet (Step 2) to point to that location.

### 2. Install Shell Integration

The shell integration is what makes the `wd` command work in your shell. Choose the section for your shell:

---

#### For Bash

Add the following to your `~/.bashrc` file:

```bash
# pywarpdir (wd command) integration
wd() {
    # Path to pywarpdir.py - adjust this if you installed elsewhere
    local PYWARPDIR_SCRIPT="${HOME}/bin/pywarpdir.py"
    
    # If script doesn't exist, show error
    if [[ ! -f "$PYWARPDIR_SCRIPT" ]]; then
        echo "Error: pywarpdir.py not found at $PYWARPDIR_SCRIPT" >&2
        echo "Please update PYWARPDIR_SCRIPT in your shell configuration" >&2
        return 1
    fi
    
    # Run the Python script and capture output
    local output
    output=$(python3 "$PYWARPDIR_SCRIPT" "$@" 2>&1)
    local exit_code=$?
    
    # Check if this was a warp command (single argument that's not a subcommand)
    if [[ $# -eq 1 && ! "$1" =~ ^(add|list|ls|del|rm)$ ]]; then
        if [[ $exit_code -eq 0 ]]; then
            # Success - output is the directory to cd to
            cd "$output" || return 1
        else
            # Error - show the error message
            echo "$output" >&2
            return $exit_code
        fi
    else
        # For other commands, just show the output
        echo "$output"
        return $exit_code
    fi
}

# Tab completion for wd command
_wd_completion() {
    local cur="${COMP_WORDS[COMP_CWORD]}"
    local prev="${COMP_WORDS[COMP_CWORD-1]}"
    
    # Path to pywarpdir.py
    local PYWARPDIR_SCRIPT="${HOME}/bin/pywarpdir.py"
    
    if [[ ! -f "$PYWARPDIR_SCRIPT" ]]; then
        return 0
    fi
    
    # Get completions from the Python script
    local completions
    completions=$(COMP_LINE="${COMP_LINE}" COMP_POINT="${COMP_POINT}" python3 "$PYWARPDIR_SCRIPT")
    
    # Generate completion replies
    COMPREPLY=( $(compgen -W "$completions" -- "$cur") )
}

complete -F _wd_completion wd
```

Then reload your configuration:
```bash
source ~/.bashrc
```

---

#### For Zsh

Add the following to your `~/.zshrc` file:

```bash
# pywarpdir (wd command) integration
wd() {
    # Path to pywarpdir.py - adjust this if you installed elsewhere
    local PYWARPDIR_SCRIPT="${HOME}/bin/pywarpdir.py"
    
    # If script doesn't exist, show error
    if [[ ! -f "$PYWARPDIR_SCRIPT" ]]; then
        echo "Error: pywarpdir.py not found at $PYWARPDIR_SCRIPT" >&2
        echo "Please update PYWARPDIR_SCRIPT in your shell configuration" >&2
        return 1
    fi
    
    # Run the Python script and capture output
    local output
    output=$(python3 "$PYWARPDIR_SCRIPT" "$@" 2>&1)
    local exit_code=$?
    
    # Check if this was a warp command (single argument that's not a subcommand)
    if [[ $# -eq 1 && ! "$1" =~ ^(add|list|ls|del|rm)$ ]]; then
        if [[ $exit_code -eq 0 ]]; then
            # Success - output is the directory to cd to
            cd "$output" || return 1
        else
            # Error - show the error message
            echo "$output" >&2
            return $exit_code
        fi
    else
        # For other commands, just show the output
        echo "$output"
        return $exit_code
    fi
}

# Tab completion for wd command
_wd_completion() {
    local cur="${COMP_WORDS[COMP_CWORD]}"
    local prev="${COMP_WORDS[COMP_CWORD-1]}"
    
    # Path to pywarpdir.py
    local PYWARPDIR_SCRIPT="${HOME}/bin/pywarpdir.py"
    
    if [[ ! -f "$PYWARPDIR_SCRIPT" ]]; then
        return 0
    fi
    
    # Get completions from the Python script
    local completions
    completions=$(COMP_LINE="${COMP_LINE}" COMP_POINT="${COMP_POINT}" python3 "$PYWARPDIR_SCRIPT")
    
    # Generate completion replies
    COMPREPLY=( $(compgen -W "$completions" -- "$cur") )
}

# Enable bash completion compatibility in zsh
autoload -U +X compinit && compinit
autoload -U +X bashcompinit && bashcompinit
complete -F _wd_completion wd
```

Then reload your configuration:
```bash
source ~/.zshrc
```

---

#### For Fish

**Step 1:** Create the `wd` function file:

```bash
mkdir -p ~/.config/fish/functions
```

Create `~/.config/fish/functions/wd.fish` with the following content:

```fish
function wd --description 'Warp directory - quick navigation'
    # Path to pywarpdir.py - adjust this if you installed elsewhere
    set -l PYWARPDIR_SCRIPT "$HOME/bin/pywarpdir.py"
    
    # Check if script exists
    if not test -f "$PYWARPDIR_SCRIPT"
        echo "Error: pywarpdir.py not found at $PYWARPDIR_SCRIPT" >&2
        echo "Please update PYWARPDIR_SCRIPT in your fish function" >&2
        return 1
    end
    
    # Run the Python script and capture output
    set -l output (python3 "$PYWARPDIR_SCRIPT" $argv 2>&1)
    set -l exit_code $status
    
    # Check if this was a warp command
    if test (count $argv) -eq 1; and not string match -qr '^(add|list|ls|del|rm)$' $argv[1]
        if test $exit_code -eq 0
            # Success - output is the directory to cd to
            cd $output
        else
            # Error - show the error message
            echo $output >&2
            return $exit_code
        end
    else
        # For other commands, just show the output
        echo $output
        return $exit_code
    end
end
```

**Step 2:** Create the completion file:

```bash
mkdir -p ~/.config/fish/completions
```

Create `~/.config/fish/completions/wd.fish` with the following content:

```fish
# Complete wd subcommands
complete -c wd -f
complete -c wd -n "__fish_use_subcommand" -a "add" -d "Add a warp point"
complete -c wd -n "__fish_use_subcommand" -a "list" -d "List warp points"
complete -c wd -n "__fish_use_subcommand" -a "ls" -d "List warp points"
complete -c wd -n "__fish_use_subcommand" -a "del" -d "Delete a warp point"
complete -c wd -n "__fish_use_subcommand" -a "rm" -d "Delete a warp point"

# Complete warp point names for wd command
complete -c wd -n "__fish_use_subcommand" -a "(python3 ~/bin/pywarpdir.py list 2>/dev/null | string replace -r '(\S+)\s+->.*' '\$1')"

# Complete warp point names after del/rm
complete -c wd -n "__fish_seen_subcommand_from del rm" -a "(python3 ~/bin/pywarpdir.py list 2>/dev/null | string replace -r '(\S+)\s+->.*' '\$1')"

# Flags
complete -c wd -s f -l force -d "Force overwrite existing warp point"
complete -c wd -l sort-by-count -d "Sort list by most used"
complete -c wd -l sort-by-recent -d "Sort list by most recently used"
```

The changes will take effect in new fish shells.

---

## Verify Installation

After installing, open a new terminal (or reload your shell configuration) and verify:

```bash
# This should show the help message
wd

# Try adding a warp point
cd /tmp
wd add tmp

# List your warp points
wd list

# Try warping
cd ~
wd tmp
pwd  # Should show /tmp
```

## Troubleshooting

### "wd: command not found"
- Make sure you reloaded your shell configuration (`source ~/.bashrc` or open a new terminal)
- Verify the shell integration snippet was added correctly to your shell's rc file

### "Error: pywarpdir.py not found"
- Check that `pywarpdir.py` is in the location specified by `PYWARPDIR_SCRIPT`
- Update the `PYWARPDIR_SCRIPT` variable in your shell configuration to the correct path

### Tab completion not working
- Make sure you included the completion function in your shell configuration
- For bash, verify that bash-completion is installed
- For zsh, ensure the completion functions are loaded

### Python version issues
- Verify you have Python 3.9 or later: `python3 --version`
- The script uses only standard library features, so no additional packages are needed

## Uninstallation

To remove pywarpdir:

1. Remove the shell integration from your `~/.bashrc`, `~/.zshrc`, or fish configuration files
2. Delete the Python script: `rm ~/bin/pywarpdir.py`
3. (Optional) Remove the warp points file: `rm ~/.pywarpdir.json`

## Next Steps

See the [README.md](README.md) for usage examples and features.
