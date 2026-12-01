import importlib.abc
import importlib.util
import os
import sys
from pathlib import Path

os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT", "1")


class _PurePythonSQLAlchemyFinder(importlib.abc.MetaPathFinder):
    """Fallback to pure-Python .py modules when Windows App Control blocks .pyd C-extensions."""

    def find_spec(self, fullname, path, target=None):
        if not fullname.startswith("sqlalchemy.") or not path:
            return None
        leaf = fullname.rsplit(".", 1)[-1]
        if not (leaf.endswith("_cy") or leaf.startswith("cy")):
            return None
        for base in path:
            py_file = Path(base) / f"{leaf}.py"
            if py_file.exists():
                return importlib.util.spec_from_file_location(fullname, str(py_file))
        return None


if not any(isinstance(f, _PurePythonSQLAlchemyFinder) for f in sys.meta_path):
    sys.meta_path.insert(0, _PurePythonSQLAlchemyFinder())
