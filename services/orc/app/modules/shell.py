#!/usr/bin/python3
# FUNCTION: Run local commands
import shlex
import subprocess
import logging

def execute_shell(argv, show_console=False, cwd=None):
    """Run a local command, given as an argv list, and return the output as a list of lines.

    SECURITY (F1): this runs WITHOUT a shell (no `shell=True`), so user-influenced
    values can never be interpreted as shell syntax (metacharacters, `&&`, `$(...)`,
    backticks, redirects, etc.). Callers must pass a list of arguments, e.g.
    execute_shell(["docker", "stop", container_name]). `cwd` optionally sets the
    working directory for the process.
    """
    if isinstance(argv, str):
        # Defend against legacy string callers: split safely, never hand the string
        # to a shell. (New callers must pass a list.)
        argv = shlex.split(argv)
    logging.debug(f"execute_shell. {argv}")
    # Run the command and return the result in human readable form
    response = subprocess.check_output(argv, cwd=cwd).decode("utf-8")
    # Convert the result into a list (based on the newline character)
    output = response.split("\n")
    # If the final line was a blank, then remove it from the list.
    if output[-1] == '':
        del output[-1]
    if show_console:
        print("--------[SHELL]--------\n")
        print("> " + " ".join(argv))
        print (response)
        print("-----------------------")
    logging.debug(f"execute_shell.response. {output}")
    return output
