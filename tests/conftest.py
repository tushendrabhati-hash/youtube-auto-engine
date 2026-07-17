import os
import sys

# Make the repository root importable so that `import metadata`, `import
# download`, etc. resolve to the project modules when pytest is run from any
# working directory.
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)
