"""Compatibility entry point for python tools/build.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build import main

if __name__ == "__main__":
    main()
