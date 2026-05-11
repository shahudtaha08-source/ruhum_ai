"""plugin_manager.py – Core plugin loader with safety and status reporting.

Provides:
* safe dynamic import of plugins from the ``plugins`` folder
* validation of required metadata (PLUGIN_NAME, PLUGIN_DESCRIPTION, run())
* logging of load failures and execution errors
* timeout‑protected execution (default 5 s)
* easy status queries (list of loaded, failed, skipped plugins)

No external frameworks or multiprocessing are used – only the stdlib.
"""

import os
import importlib.util
import traceback
from concurrent.futures import ThreadPoolExecutor, TimeoutError

# Local logger (created in logger.py)
from logger import logger

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PLUGINS_DIR = os.path.join(BASE_DIR, "plugins")


class PluginManager:
    """Manage user‑contributed plugins safely."""

    def __init__(self, brain, memory, exec_timeout: int = 5):
        """Initialize the manager.

        Parameters
        ----------
        brain : Brain
            The core Brain instance for LLM interaction.
        memory : MemoryManager
            Memory manager used by plugins if needed.
        exec_timeout : int, optional
            Seconds after which a plugin call is aborted (default 5).
        """
        self.brain = brain
        self.memory = memory
        self.exec_timeout = exec_timeout  # seconds for run() calls
        self._plugins: dict[str, object] = {}   # name -> module
        self._failed: dict[str, str] = {}      # filename -> error message
        self._scan()

    # ------------------------------------------------------------------
    def _scan(self) -> None:
        """Discover and validate plugins.

        Populates ``self._plugins`` with successfully loaded modules and
        ``self._failed`` with a human‑readable error for each file that could not
        be imported or did not meet the required interface.
        """
        self._plugins.clear()
        self._failed.clear()

        if not os.path.isdir(PLUGINS_DIR):
            os.makedirs(PLUGINS_DIR, exist_ok=True)
            logger.info("Plugin directory created at %s", PLUGINS_DIR)
            return

        for fname in os.listdir(PLUGINS_DIR):
            if not (fname.endswith('.py') and not fname.startswith('_')):
                continue
            path = os.path.join(PLUGINS_DIR, fname)
            try:
                spec = importlib.util.spec_from_file_location(fname[:-3], path)
                if spec is None or spec.loader is None:
                    raise ImportError(f"Cannot create spec for {fname}")
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                # ---- validation ----
                name = getattr(module, "PLUGIN_NAME", None)
                description = getattr(module, "PLUGIN_DESCRIPTION", None)
                run_callable = getattr(module, "run", None)
                if not isinstance(name, str) or not name:
                    raise AttributeError("PLUGIN_NAME missing or not a non‑empty string")
                if not isinstance(description, str) or not description:
                    raise AttributeError("PLUGIN_DESCRIPTION missing or not a non‑empty string")
                if not callable(run_callable):
                    raise AttributeError("run(query, brain, memory) callable missing")
                # All good – store the module
                self._plugins[name] = module
                logger.info("Loaded plugin '%s' from %s", name, fname)
            except Exception as exc:
                err_msg = f"{type(exc).__name__}: {exc}"
                self._failed[fname] = err_msg
                logger.error("Failed to load plugin %s – %s", fname, err_msg)
                logger.debug(traceback.format_exc())

    # ------------------------------------------------------------------
    def list_plugins(self) -> list[str]:
        """Return the names of all successfully loaded plugins."""
        # Refresh scanning to catch any newly added files
        self._scan()
        return list(self._plugins.keys())

    def list_failed(self) -> dict[str, str]:
        """Return a mapping of plugin filenames that failed to load → error message."""
        self._scan()
        return dict(self._failed)

    def status(self) -> dict:
        """Convenient summary of plugin health.

        Example output::

            {
                "loaded": ["Weather", "Calculator"],
                "failed": {"broken.py": "ImportError: ..."}
            }
        """
        return {"loaded": self.list_plugins(), "failed": self.list_failed()}

    # ------------------------------------------------------------------
    def run(self, name: str, query: str) -> str:
        """Execute a plugin safely.

        * If the plugin is missing, a friendly message is returned.
        * Execution is wrapped in a ``ThreadPoolExecutor`` with a timeout to
          protect the main process from hanging plugins.
        * Any exception inside the plugin is caught, logged, and a concise
          error string is returned to the caller.
        """
        # Ensure we have the latest view of the filesystem
        self._scan()
        plugin = self._plugins.get(name)
        if not plugin:
            return f"Plugin '{name}' not found or failed to load."

        try:
            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(plugin.run, query, self.brain, self.memory)
                result = future.result(timeout=self.exec_timeout)
                return result
        except TimeoutError:
            logger.error("Plugin '%s' execution timed out after %s seconds", name, self.exec_timeout)
            return f"Plugin '{name}' timed out after {self.exec_timeout}s."
        except Exception as exc:
            logger.error("Plugin '%s' raised an exception: %s", name, exc)
            logger.debug(traceback.format_exc())
            return f"Plugin '{name}' error: {exc}"

