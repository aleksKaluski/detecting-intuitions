"""
A set of helper functions videly used in this repository.
"""

from pathlib import Path
import os 
import sys

def check_file_existence(file_path: str | Path) -> None:
    """
    Checks if the provided path is a file path.
    :param file_path: path to file
    """
    file_path = Path(file_path)
    assert file_path.is_file(), f"\033[91m[!]\033[0m Error: '{file_path}' is not a file!"

