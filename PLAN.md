# Overview
This is `pywarpdir`, a Python-language implementation of the popular `wd` ("warp directory") command that is available in oh-my-zsh (and perhaps other shells).

Once installed (by placing the python script on your path and dropping a short shell script snippet into your `.bashrc` or similar), you are able to use the `wd` command to set shortcuts to commonly-used directories and "warp" to those directories easily.

# Usage

- `wd <shortcut>`: changes directory to the directory pointed to by `<shortcut>`

- `wd add <shortcut>` add a new shortcut (with the specified name) to the current directory
    - If the warp point already exists, return an error.
    - Allow the user to "force add" (overwrite) with `wd add -f` or `wd add --force`.

- `wd list` or `wd ls`: list the current warp points and their shortcut names
    - Add a switch that allows the list to be sorted by most-used and most-recently-used.

- `wd del <shortcut>` or `wd rm <shortcut>`: remove the named shortcut


# Design
To avoid reliance on shell mechanisms and syntax, as much of the functionality as possible should be implemented in Python.

The main thing that must be done in a shell is the `cd` change directory command -- this cannot happen in a subshell or a subprocses (such as the execution of the `wd` command) as then it would not affect the parent shell.

`pywarpdir` should use only elements of the Python standard library and should be compatible with Python versions as early as 3.9.

`pywarpdir` stores the list of shortcuts and their destination directories in a file named `.pywarpdir.json` in the user's home directory.  Each warp point is stored as a JSON structure and includes a counter of the number of times warped to and the date of the most-recent usage.

Although the project is named `pywarpdir`, you don't ever actually run a command called `pywarpdir`, the command you run at the command line is `wd` (see usage above).

The shellcode snippet used to install `pywarpdir` into the shell (making the `wd` command available) can be a shell function or an alias, whatever is needed to make it work.

Critically: When using `wd` to warp to a directory, the python script can run and execute logic to find the directory to be warped-to, but it must somehow return that information to the parent shell, and the `cd` command must be executed in the parent shell.  This probably needs to go through the standard output of the python subprocess.

Name the python file `pywarpdir.py`

# Other
- Also allow tab-completion of shortcuts by installing a `complete -C` handler as part of the snippet.

- An `INSTALLING.md` file should have clear instructions for installation (ideally just copying a single python script into your dotfiles and maybe adding a stanza of code to your `.bashrc` or similar)

- If possible, also support other shells as well.

- `pywarpdir` should have unit tests that test its functionality using `pytest`
