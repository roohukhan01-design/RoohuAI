"""Plugin System - Automatic plugin discovery and loading."""

import importlib.util
import json
import os
import sys
from dataclasses import dataclass
from typing import Any

from config.logging_config import logger


@dataclass
class PluginManifest:
    """Plugin manifest metadata."""
    name: str
    version: str
    description: str
    author: str
    entry_point: str
    dependencies: list[str]
    api_version: str = "1.0"


@dataclass
class PluginInfo:
    """Loaded plugin information."""
    manifest: PluginManifest
    module: Any
    instance: Any


class PluginManager:
    """Manages plugin discovery, loading, and lifecycle."""

    def __init__(self, plugins_dir: str = "plugins"):
        self.plugins_dir = plugins_dir
        self.plugins: dict[str, PluginInfo] = {}
        self._ensure_plugins_dir()

    def _ensure_plugins_dir(self):
        """Ensure plugins directory exists."""
        os.makedirs(self.plugins_dir, exist_ok=True)

    def discover_plugins(self) -> list[str]:
        """Discover available plugins in plugins directory."""
        plugin_dirs = []

        for item in os.listdir(self.plugins_dir):
            plugin_path = os.path.join(self.plugins_dir, item)
            if os.path.isdir(plugin_path):
                manifest_path = os.path.join(plugin_path, "manifest.json")
                if os.path.exists(manifest_path):
                    plugin_dirs.append(item)

        return plugin_dirs

    def load_plugin(self, plugin_name: str) -> bool:
        """Load a specific plugin."""
        try:
            plugin_path = os.path.join(self.plugins_dir, plugin_name)
            manifest_path = os.path.join(plugin_path, "manifest.json")

            # Load manifest
            with open(manifest_path) as f:
                manifest_data = json.load(f)
            manifest = PluginManifest(**manifest_data)

            # Check dependencies
            if not self._check_dependencies(manifest.dependencies):
                logger.warning(f"Plugin {plugin_name} missing dependencies: {manifest.dependencies}")
                return False

            # Add plugin directory to Python path
            if plugin_path not in sys.path:
                sys.path.insert(0, plugin_path)

            # Import plugin module
            spec = importlib.util.spec_from_file_location(
                f"plugin_{plugin_name}",
                os.path.join(plugin_path, manifest.entry_point)
            )
            if not spec or not spec.loader:
                logger.error(f"Could not load plugin module: {plugin_name}")
                return False

            module = importlib.util.module_from_spec(spec)
            sys.modules[f"plugin_{plugin_name}"] = module
            spec.loader.exec_module(module)

            # Create plugin instance
            if hasattr(module, 'Plugin'):
                instance = module.Plugin()
            else:
                # Try to find a class with same name as plugin
                class_name = ''.join(word.capitalize() for word in plugin_name.split('_'))
                if hasattr(module, class_name):
                    instance = getattr(module, class_name)()
                else:
                    logger.error(f"Plugin {plugin_name} has no Plugin class or {class_name}")
                    return False

            # Initialize plugin
            if hasattr(instance, 'initialize'):
                instance.initialize()

            # Store plugin info
            self.plugins[plugin_name] = PluginInfo(
                manifest=manifest,
                module=module,
                instance=instance
            )

            logger.info(f"Loaded plugin: {plugin_name} v{manifest.version}")
            return True

        except Exception:
            logger.exception(f"Failed to load plugin {plugin_name}")
            return False

    def load_all_plugins(self) -> int:
        """Load all discovered plugins."""
        loaded = 0
        for plugin_name in self.discover_plugins():
            if self.load_plugin(plugin_name):
                loaded += 1
        return loaded

    def unload_plugin(self, plugin_name: str) -> bool:
        """Unload a specific plugin."""
        if plugin_name not in self.plugins:
            return False

        try:
            plugin_info = self.plugins[plugin_name]
            if hasattr(plugin_info.instance, 'shutdown'):
                plugin_info.instance.shutdown()

            del self.plugins[plugin_name]
            logger.info(f"Unloaded plugin: {plugin_name}")
            return True
        except Exception:
            logger.exception(f"Failed to unload plugin {plugin_name}")
            return False

    def get_plugin(self, plugin_name: str) -> PluginInfo | None:
        """Get loaded plugin info."""
        return self.plugins.get(plugin_name)

    def list_plugins(self) -> list[dict[str, Any]]:
        """List all loaded plugins."""
        return [
            {
                "name": name,
                "version": info.manifest.version,
                "description": info.manifest.description,
                "author": info.manifest.author,
                "enabled": True
            }
            for name, info in self.plugins.items()
        ]

    def _check_dependencies(self, dependencies: list[str]) -> bool:
        """Check if all dependencies are available."""
        for dep in dependencies:
            try:
                importlib.import_module(dep)
            except ImportError:
                return False
        return True


# Global plugin manager
plugin_manager = PluginManager()


def load_all_plugins() -> int:
    """Load all available plugins."""
    return plugin_manager.load_all_plugins()


def get_plugin(plugin_name: str) -> PluginInfo | None:
    """Get a loaded plugin."""
    return plugin_manager.get_plugin(plugin_name)


def list_plugins() -> list[dict[str, Any]]:
    """List all loaded plugins."""
    return plugin_manager.list_plugins()
