"""
Configuration management for dotfiles setup
Handles loading and processing of YAML configuration files
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple

import yaml

from .logger import get_logger

logger = get_logger()


class ConfigError(Exception):
    """Configuration related errors"""
    pass


class ConfigManager:
    """Manages configuration loading and processing"""
    
    def __init__(self, config_dir: Optional[Path] = None):
        if config_dir is None:
            config_dir = Path(__file__).parent.parent / "configs"
        
        self.config_dir = Path(config_dir)
        self.packages_file = self.config_dir / "packages.yaml"
        self.mappings_file = self.config_dir / "mappings.yaml"
        self.hooks_file = self.config_dir / "hooks.yaml"
        
        self._packages_config = None
        self._mappings_config = None
        self._hooks_config = None
    
    def load_packages_config(self) -> Dict[str, Any]:
        """Load packages configuration from YAML file"""
        if self._packages_config is None:
            self._packages_config = self._load_yaml_file(self.packages_file)
        return self._packages_config
    
    def load_mappings_config(self) -> Dict[str, Any]:
        """Load mappings configuration from YAML file"""
        if self._mappings_config is None:
            self._mappings_config = self._load_yaml_file(self.mappings_file)
        return self._mappings_config
    
    def load_hooks_config(self) -> Dict[str, Any]:
        """Load hooks configuration from YAML file"""
        if self._hooks_config is None:
            if self.hooks_file.exists():
                self._hooks_config = self._load_yaml_file(self.hooks_file)
            else:
                self._hooks_config = {}
        return self._hooks_config
    
    def _load_yaml_file(self, file_path: Path) -> Dict[str, Any]:
        """Load and parse YAML file"""
        if not file_path.exists():
            raise ConfigError(f"Configuration file not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = yaml.safe_load(f)
            
            if content is None:
                return {}
            
            return content
            
        except yaml.YAMLError as e:
            raise ConfigError(f"Error parsing YAML file {file_path}: {e}")
        except Exception as e:
            raise ConfigError(f"Error reading file {file_path}: {e}")
    
    def get_packages_for_app(self, app_name: str, package_manager: str) -> List[str]:
        """
        Get list of packages for specific app and package manager
        
        Args:
            app_name: Name of the application (nvim, zsh, etc.)
            package_manager: Package manager name (pacman, apt, yay, flatpak, brew)
            
        Returns:
            List of package names
        """
        packages_config = self.load_packages_config()
        
        if app_name not in packages_config:
            logger.debug(f"No package configuration found for {app_name}")
            return []
        
        app_config = packages_config[app_name]
        
        if package_manager not in app_config:
            logger.debug(f"No packages defined for {app_name} with {package_manager}")
            return []
        
        packages = app_config[package_manager]
        
        # Ensure we return a list
        if isinstance(packages, str):
            return [packages]
        elif isinstance(packages, list):
            return packages
        else:
            logger.warning(f"Invalid package format for {app_name} with {package_manager}")
            return []
    
    def get_all_packages_for_app(self, app_name: str) -> Dict[str, List[str]]:
        """
        Get all packages for an app organized by package manager
        
        Args:
            app_name: Name of the application
            
        Returns:
            Dictionary mapping package manager -> list of packages
        """
        packages_config = self.load_packages_config()
        
        if app_name not in packages_config:
            return {}
        
        app_config = packages_config[app_name]
        result = {}
        
        for pkg_mgr, packages in app_config.items():
            if isinstance(packages, list) and packages:  # Only include non-empty lists
                result[pkg_mgr] = packages
            elif isinstance(packages, str):
                result[pkg_mgr] = [packages]
        
        return result
    
    def get_base_packages(self, package_manager: str) -> List[str]:
        """
        Get base system packages for package manager
        
        Args:
            package_manager: Package manager name
            
        Returns:
            List of base packages
        """
        packages_config = self.load_packages_config()
        
        base_config = packages_config.get('base', {})
        packages = base_config.get(package_manager, [])
        
        if isinstance(packages, str):
            return [packages]
        elif isinstance(packages, list):
            return packages
        else:
            return []
    
    def get_extra_packages(self, category: str, package_manager: str) -> List[str]:
        """
        Get extra packages for specific category and package manager
        
        Args:
            category: Category name (fonts, development, etc.)
            package_manager: Package manager name
            
        Returns:
            List of extra packages
        """
        packages_config = self.load_packages_config()
        
        extras_config = packages_config.get('extras', {})
        category_config = extras_config.get(category, {})
        packages = category_config.get(package_manager, [])
        
        if isinstance(packages, str):
            return [packages]
        elif isinstance(packages, list):
            return packages
        else:
            return []
    
    def get_available_package_managers(self) -> List[str]:
        """Get list of all package managers defined in config"""
        packages_config = self.load_packages_config()
        managers = set()
        
        for app_name, app_config in packages_config.items():
            if isinstance(app_config, dict):
                managers.update(app_config.keys())
        
        # Remove non-package-manager keys
        managers.discard('optional')  # legacy key
        
        return sorted(list(managers))
    
    def get_mappings_for_app(self, app_name: str) -> List[Dict[str, Any]]:
        """
        Get file mappings for specific app
        
        Args:
            app_name: Name of the application
            
        Returns:
            List of mapping dictionaries
        """
        mappings_config = self.load_mappings_config()
        
        if app_name not in mappings_config:
            logger.debug(f"No mapping configuration found for {app_name}")
            return []
        
        mappings = mappings_config[app_name]
        
        # Validate mapping structure
        validated_mappings = []
        for mapping in mappings:
            if not isinstance(mapping, dict):
                logger.warning(f"Invalid mapping format for {app_name}: {mapping}")
                continue
            
            if 'src' not in mapping or 'dest' not in mapping:
                logger.warning(f"Missing src/dest in mapping for {app_name}: {mapping}")
                continue
            
            # Set defaults
            mapping.setdefault('type', 'file')
            mapping.setdefault('optional', False)
            mapping.setdefault('description', f"Configuration for {app_name}")
            
            validated_mappings.append(mapping)
        
        return validated_mappings
    
    def get_available_apps(self) -> List[str]:
        """Get list of available applications from configurations"""
        packages_config = self.load_packages_config()
        mappings_config = self.load_mappings_config()
        
        # Combine apps from both configs
        apps = set()
        apps.update(packages_config.keys())
        apps.update(mappings_config.keys())
        
        # Remove special keys
        special_keys = {'optional', 'base', 'extras'}
        apps = apps - special_keys
        
        return sorted(list(apps))
    
    def get_optional_packages(self, package_manager: str) -> List[str]:
        """
        Get optional packages for specific package manager
        
        Args:
            package_manager: Package manager name (aur, flatpak)
            
        Returns:
            List of optional packages
        """
        packages_config = self.load_packages_config()
        
        optional_config = packages_config.get('optional', {})
        
        if package_manager not in optional_config:
            return []
        
        packages = optional_config[package_manager]
        
        if isinstance(packages, str):
            return [packages]
        elif isinstance(packages, list):
            return packages
        else:
            return []
    
    def validate_app_exists(self, app_name: str, config_dir: Path) -> bool:
        """
        Check if app configuration directory exists
        
        Args:
            app_name: Name of the application
            config_dir: Path to .config directory
            
        Returns:
            True if app directory exists
        """
        app_dir = config_dir / app_name
        return app_dir.exists() and app_dir.is_dir()
    
    def expand_path(self, path_str: str) -> Path:
        """
        Expand path with home directory and environment variables
        
        Args:
            path_str: Path string to expand
            
        Returns:
            Expanded Path object
        """
        # Expand ~ to home directory
        if path_str.startswith('~/'):
            path_str = str(Path.home()) + path_str[1:]
        
        # Expand environment variables
        path_str = os.path.expandvars(path_str)
        
        return Path(path_str)


# Global config manager instance
_config_manager: Optional[ConfigManager] = None


def get_config_manager() -> ConfigManager:
    """Get global config manager instance"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


# Convenience functions
def get_packages_for_app(app_name: str, package_manager: str) -> List[str]:
    """Get packages for app using global config manager"""
    return get_config_manager().get_packages_for_app(app_name, package_manager)


def get_mappings_for_app(app_name: str) -> List[Dict[str, Any]]:
    """Get mappings for app using global config manager"""
    return get_config_manager().get_mappings_for_app(app_name)


def get_available_apps() -> List[str]:
    """Get available apps using global config manager"""
    return get_config_manager().get_available_apps()