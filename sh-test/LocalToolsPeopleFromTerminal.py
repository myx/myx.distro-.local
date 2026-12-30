#!/usr/bin/env python3
## LocalToolsPeopleFromTerminal.py <typed> <word>... -- runs the words after the first at a terminal of its own and types the first there. Gives what the terminal shows, and the exit status of the program.

import os
import pty
import sys

childPid, screenHandle = pty.fork()
if childPid == 0:
    os.execvp(sys.argv[2], sys.argv[2:])
os.write(screenHandle, sys.argv[1].encode() + b"\n")
try:
    while True:
        screenBytes = os.read(screenHandle, 4096)
        if not screenBytes:
            break
        os.write(1, screenBytes)
except OSError:
    pass  # Linux reports the end of a terminal so
sys.exit(os.WEXITSTATUS(os.waitpid(childPid, 0)[1]))
