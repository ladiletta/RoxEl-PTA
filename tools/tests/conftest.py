"""
Put tools/ on the import path so tests can `from lib.tables import …` and
`import pdf_extract` exactly the way the tools themselves do when run as
`python tools/<tool>.py`.
"""

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = TOOLS_DIR.parent

sys.path.insert(0, str(TOOLS_DIR))
