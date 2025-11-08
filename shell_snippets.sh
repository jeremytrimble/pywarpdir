# pywarpdir shell integration snippets
# These snippets make the `wd` command available in your shell

# ============================================================================
# BASH / ZSH Integration
# ============================================================================
# Add this to your ~/.bashrc or ~/.zshrc file:

wd() {
    # Path to pywarpdir.py - adjust this to where you installed it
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

# Register completion for bash
if [[ -n "$BASH_VERSION" ]]; then
    complete -F _wd_completion wd
fi

# Register completion for zsh
if [[ -n "$ZSH_VERSION" ]]; then
    # Enable bash completion compatibility in zsh
    autoload -U +X compinit && compinit
    autoload -U +X bashcompinit && bashcompinit
    complete -F _wd_completion wd
fi


# ============================================================================
# FISH Integration
# ============================================================================
# Save this as ~/.config/fish/functions/wd.fish:

# function wd --description 'Warp directory - quick navigation'
#     # Path to pywarpdir.py - adjust this to where you installed it
#     set -l PYWARPDIR_SCRIPT "$HOME/bin/pywarpdir.py"
#     
#     # Check if script exists
#     if not test -f "$PYWARPDIR_SCRIPT"
#         echo "Error: pywarpdir.py not found at $PYWARPDIR_SCRIPT" >&2
#         echo "Please update PYWARPDIR_SCRIPT in your fish function" >&2
#         return 1
#     end
#     
#     # Run the Python script and capture output
#     set -l output (python3 "$PYWARPDIR_SCRIPT" $argv 2>&1)
#     set -l exit_code $status
#     
#     # Check if this was a warp command
#     if test (count $argv) -eq 1; and not string match -qr '^(add|list|ls|del|rm)$' $argv[1]
#         if test $exit_code -eq 0
#             # Success - output is the directory to cd to
#             cd $output
#         else
#             # Error - show the error message
#             echo $output >&2
#             return $exit_code
#         end
#     else
#         # For other commands, just show the output
#         echo $output
#         return $exit_code
#     end
# end

# Fish tab completion
# Save this as ~/.config/fish/completions/wd.fish:

# # Complete wd subcommands
# complete -c wd -f
# complete -c wd -n "__fish_use_subcommand" -a "add" -d "Add a warp point"
# complete -c wd -n "__fish_use_subcommand" -a "list" -d "List warp points"
# complete -c wd -n "__fish_use_subcommand" -a "ls" -d "List warp points"
# complete -c wd -n "__fish_use_subcommand" -a "del" -d "Delete a warp point"
# complete -c wd -n "__fish_use_subcommand" -a "rm" -d "Delete a warp point"
# 
# # Complete warp point names for wd command
# complete -c wd -n "__fish_use_subcommand" -a "(python3 ~/bin/pywarpdir.py list 2>/dev/null | string replace -r '(\S+)\s+->.*' '\$1')"
# 
# # Complete warp point names after del/rm
# complete -c wd -n "__fish_seen_subcommand_from del rm" -a "(python3 ~/bin/pywarpdir.py list 2>/dev/null | string replace -r '(\S+)\s+->.*' '\$1')"
# 
# # Flags
# complete -c wd -s f -l force -d "Force overwrite existing warp point"
# complete -c wd -l sort-by-count -d "Sort list by most used"
# complete -c wd -l sort-by-recent -d "Sort list by most recently used"
