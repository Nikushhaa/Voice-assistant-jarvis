"""
plugins.py — Plugin Architecture  (JARVIS V5)
==============================================
Drop a Python file into the `plugins/` folder and JARVIS will
auto-discover and load it at startup.

Plugin contract
---------------
Each plugin module must expose a top-level function:

    def register(dispatcher) -> None:
        \"\"\"Called by JARVIS at startup. Use dispatcher.register_intent().\"\"\"

Example plugin (plugins/greet_plugin.py)
-----------------------------------------
    from jarvis.commands import Intent, register_intent
    import jarvis.actions as actions

    def register(dispatcher) -> None:
        register_intent(Intent(
            name="greet",
            triggers=["hello", "hi", "hey"],
            handler=lambda t: "Hello, sir. How may I assist you?",
        ))
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

from jarvis.config import PLUGINS_DIR
from jarvis.logger import get_logger

log = get_logger(__name__)


def load_all_plugins(dispatcher: Any) -> int:
    """
    Discover and load every .py file in PLUGINS_DIR.

    Parameters
    ----------
    dispatcher : object exposing register_intent()

    Returns
    -------
    int : number of successfully loaded plugins
    """
    if not PLUGINS_DIR.exists():
        PLUGINS_DIR.mkdir(parents=True, exist_ok=True)
        return 0

    loaded = 0
    for plugin_path in sorted(PLUGINS_DIR.glob("*.py")):
        if plugin_path.name.startswith("_"):
            continue
        try:
            module = _load_module(plugin_path)
            if hasattr(module, "register") and callable(module.register):
                module.register(dispatcher)
                log.info("Plugin loaded: %s", plugin_path.name)
                loaded += 1
            else:
                log.warning("Plugin %s has no register() function — skipped.", plugin_path.name)
        except Exception as exc:                           # noqa: BLE001
            log.error("Failed to load plugin %s: %s", plugin_path.name, exc)

    return loaded


def _load_module(path: Path) -> ModuleType:
    """Dynamically import a Python file as a module."""
    spec = importlib.util.spec_from_file_location(f"jarvis_plugin_{path.stem}", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot create module spec for {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)   # type: ignore[union-attr]
    return module