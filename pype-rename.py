#!/usr/bin/env python
import os
import logging
import sys
import tempfile

from subprocess import check_call


EDITOR = os.environ.get("EDITOR", "vim")

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

stdin_ = sys.stdin.read()
# Encode it as UTF-8, probably unnecessary.
source_ = stdin_.encode()
# Assume every line is a different filename.
old_names = source_.splitlines()

with tempfile.NamedTemporaryFile(suffix=".tmp") as tf:
    # Write out the input to the temporary file we'll open with our EDITOR.
    tf.write(source_)
    tf.flush()

    # Open a /dev/tty in read-only mode.
    stdin_fd = os.open("/dev/tty", os.O_RDONLY)
    # We'll want it at file descriptor 0 (STDIN), it might've not been opened
    # there, so copy it.
    os.dup2(stdin_fd, 0)
    # Close the old file descriptor.
    os.close(stdin_fd)

    # Ensure the editor is closed.
    check_call([EDITOR, tf.name])

    # Extract the edits, one line per filename to be mapped to the old
    # filenames.
    new_names = open(tf.name).readlines()

rename_count = 0
for i in range(len(new_names)):
    logger.debug("mv %s %s", (old_names[i].decode(), new_names[i].rstrip()))
    # Direct line index mapping of input to output.
    src = old_names[i].decode()
    dest = new_names[i].strip()
    # Only rename if the name changed.
    if src != dest:
        os.rename(src, dest)
        rename_count += 1

if rename_count:
    logger.info("Successfully renamed %s files.", rename_count)
else:
    logger.info("No changes.")
