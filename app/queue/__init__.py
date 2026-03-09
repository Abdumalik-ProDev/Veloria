"""Compatibility wrapper.

This package name is required by the Veloria repository layout, but many libraries import
stdlib `queue`. We mirror stdlib queue symbols to avoid breaking those imports.
"""

from __future__ import annotations

import importlib.util
import os
import sysconfig

_stdlib_path = os.path.join(sysconfig.get_paths()["stdlib"], "queue.py")
_spec = importlib.util.spec_from_file_location("_stdlib_queue", _stdlib_path)
_stdlib_queue = importlib.util.module_from_spec(_spec)
assert _spec and _spec.loader
_spec.loader.exec_module(_stdlib_queue)

for _name in dir(_stdlib_queue):
    if _name.startswith("__"):
        continue
    globals()[_name] = getattr(_stdlib_queue, _name)
