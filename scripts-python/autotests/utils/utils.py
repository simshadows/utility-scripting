"""
  file: utils.py
author: simshadows <contact@simshadows.com>
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path

from pytest import main as pytest_main

def pytest_common(name, script_filepath):
    """A convenience function that does useful stuff that every standalone autotest script should do.

    It returns the test script's directory, which is convenient for reading resource files.
    """
    
    # This allows the autotest file to be run directly.
    if name == "__main__":
        args = ["-vv", script_filepath]
        sys.exit(pytest_main(args))
        raise RuntimeError("sys.exit() should never return.")
    
    # This returns the test script's directory.
    return Path(script_filepath).resolve().parent

def days_ago(n):
    return (datetime.now() - timedelta(days=n)).date().isoformat()