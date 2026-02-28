#!/usr/bin/env python3

#   file: experimental-file-patch.py
# author: simshadows <contact@simshadows.com>
#
# See `USAGE_STR` for more information about this script.

import fileinput
import sys
import re
from pathlib import Path

USAGE_STR = """
Command failed.

+---------------------------+
| What does this script do? |
+---------------------------+

TODO

+---------------+
| Usage Example |
+---------------+

experimental-file-patch.py
"""

ENCODING = "utf-8"

# TODO: This should be moved to a common file.
def line_replace(file_path, regex_pattern, new_text, *, expected_replacements):
    buf = []
    replacements_made = 0
    with open(file_path, "r", encoding=ENCODING) as f:
        print(f"Opened file: {file_path}\n")
        for line in f:
            if re.search(regex_pattern, line):
                # TODO: if `line` has no newline at the end, this will print weird. Fix it.
                print(f"Replacing line:\n{line}With:\n{new_text}\n")
                buf.append(new_text + "\n")
                replacements_made += 1
            else:
                buf.append(line)

    if replacements_made != expected_replacements:
        raise ValueError(f"Expected {expected_replacements} replacements. Instead made {replacements_made} replacements.")

    print(f"Writing to file...\n")
    with open(file_path, "w", encoding=ENCODING) as f:
        f.write("".join(buf))

def run():
    if len(sys.argv) != 2:
        print(USAGE_STR)
        sys.exit(1)

    # TODO: base_path should be made reconfigurable without editing the script.
    base_path = Path(f"C:\\foobar")
    line_replace(
        base_path / "barbaz.js",
        r'^foobar$',
        "barbaz",
        expected_replacements=1,
    )

    print("Done!")

if __name__ == "__main__":
    run()
