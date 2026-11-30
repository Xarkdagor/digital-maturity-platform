import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
# Use a throw-away database so tests never touch the real one.
os.environ["MATURITY_DB"] = str(Path(tempfile.mkdtemp()) / "test.db")
