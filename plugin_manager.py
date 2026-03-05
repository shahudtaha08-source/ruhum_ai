"""
plugin_manager.py  —  Ruhum AI
Dynamically loads Python plugins from the /plugins folder.
Each plugin must expose:  PLUGIN_NAME (str)  and  run(query, brain, memory) -> str
"""

import os, sys, importlib.util

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
PLUGINS_DIR = os.path.join(BASE_DIR, "plugins")


class PluginManager:
    def __init__(self, brain, memory):
        self.brain   = brain
        self.memory  = memory
        self._cache  = {}
        self._scan()

    def _scan(self):
        self._cache.clear()
        if not os.path.isdir(PLUGINS_DIR):
            os.makedirs(PLUGINS_DIR, exist_ok=True)
            return
        for fname in os.listdir(PLUGINS_DIR):
            if fname.endswith(".py") and not fname.startswith("_"):
                path  = os.path.join(PLUGINS_DIR, fname)
                try:
                    spec   = importlib.util.spec_from_file_location(fname[:-3], path)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    name   = getattr(module, "PLUGIN_NAME", fname[:-3])
                    self._cache[name] = module
                except Exception as e:
                    print(f"[Plugin] Failed to load {fname}: {e}")

    def list_plugins(self) -> list:
        self._scan()
        return list(self._cache.keys())

    def run(self, name: str, query: str) -> str:
        self._scan()
        plugin = self._cache.get(name)
        if not plugin:
            return f"Plugin '{name}' not found."
        try:
            return plugin.run(query, self.brain, self.memory)
        except Exception as e:
            return f"Plugin error: {e}"
