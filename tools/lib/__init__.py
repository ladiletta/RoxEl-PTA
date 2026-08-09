"""
tools/lib — the shared layer every PTA CLI tool builds on.

Import from here rather than re-solving the same problems per tool:

    from lib.config  import load_env, require_env
    from lib.console import console, header, ok, warn, die
    from lib.tables  import read_table, find_col
    from lib.google  import get_credentials

Tools add the repo root to sys.path so `lib.*` resolves regardless of which
directory the tool was invoked from — see the header of any tool in tools/.
"""
