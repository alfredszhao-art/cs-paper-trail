"""Run just this case with the shared PDF extraction code."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
from checks.iclr_figures import main

if __name__ == "__main__":
    main(27)
