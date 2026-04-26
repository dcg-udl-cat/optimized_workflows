from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path


def load_python_module(module_name: str, module_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.path.insert(0, str(module_path.parent))
    spec.loader.exec_module(module)
    return module


def restore_env(env_values: dict[str, str]) -> None:
    for key, value in env_values.items():
        os.environ[key] = value
