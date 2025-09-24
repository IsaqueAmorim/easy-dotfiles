"""
Package managers system for dotfiles setup
Handles installation via pacman, apt, yay, flatpak, brew
"""

import subprocess
import shutil
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Tuple
from pathlib import Path

from .logger import get_logger
from .distro import DistroDetector

logger = get_logger()


class PackageManagerError(Exception):
    """Package manager related errors"""
    pass


class BasePackageManager(ABC):
    """Base class for package managers"""
    
    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self.name = self.__class__.__name__.lower().replace('packagemanager', '')
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if package manager is available on system"""
        pass
    
    @abstractmethod
    def install_packages(self, packages: List[str]) -> bool:
        """Install packages using this manager"""
        pass
    
    @abstractmethod
    def is_package_installed(self, package: str) -> bool:
        """Check if a package is installed"""
        pass
    
    @abstractmethod
    def get_install_command(self, packages: List[str]) -> List[str]:
        """Get the command to install packages"""
        pass
    
    def run_command(self, command: List[str]) -> Tuple[bool, str]:
        """Run a shell command and return success status and output"""
        try:
            if self.dry_run:
                logger.info(f"[DRY RUN] Would run: {' '.join(command)}")
                return True, "Dry run - command not executed"
            
            logger.debug(f"Running command: {' '.join(command)}")
            
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=False
            )
            
            success = result.returncode == 0
            output = result.stdout if success else result.stderr
            
            if success:
                logger.debug(f"Command succeeded: {output.strip()}")
            else:
                logger.error(f"Command failed (exit {result.returncode}): {output.strip()}")
            
            return success, output.strip()
            
        except Exception as e:
            logger.error(f"Error running command {' '.join(command)}: {e}")
            return False, str(e)


class PacmanPackageManager(BasePackageManager):
    """Pacman package manager (Arch Linux)"""
    
    def is_available(self) -> bool:
        """Check if pacman is available"""
        return shutil.which('pacman') is not None
    
    def get_install_command(self, packages: List[str]) -> List[str]:
        """Get pacman install command"""
        return ['sudo', 'pacman', '-S', '--noconfirm'] + packages
    
    def install_packages(self, packages: List[str]) -> bool:
        """Install packages with pacman"""
        if not packages:
            return True
        
        logger.info(f"Installing {len(packages)} packages with pacman...")
        
        # Update package database first
        if not self.dry_run:
            logger.debug("Updating package database...")
            success, _ = self.run_command(['sudo', 'pacman', '-Sy'])
            if not success:
                logger.warning("Failed to update package database, continuing anyway...")
        
        # Install packages
        command = self.get_install_command(packages)
        success, output = self.run_command(command)
        
        if success:
            logger.success(f"Successfully installed packages with pacman")
        else:
            logger.error(f"Failed to install packages with pacman: {output}")
        
        return success
    
    def is_package_installed(self, package: str) -> bool:
        """Check if package is installed with pacman"""
        if self.dry_run:
            return False  # In dry run, assume not installed
        
        success, _ = self.run_command(['pacman', '-Q', package])
        return success


class AptPackageManager(BasePackageManager):
    """APT package manager (Ubuntu/Debian)"""
    
    def is_available(self) -> bool:
        """Check if apt is available"""
        return shutil.which('apt') is not None
    
    def get_install_command(self, packages: List[str]) -> List[str]:
        """Get apt install command"""
        return ['sudo', 'apt', 'install', '-y'] + packages
    
    def install_packages(self, packages: List[str]) -> bool:
        """Install packages with apt"""
        if not packages:
            return True
        
        logger.info(f"Installing {len(packages)} packages with apt...")
        
        # Update package database first
        if not self.dry_run:
            logger.debug("Updating package database...")
            success, _ = self.run_command(['sudo', 'apt', 'update'])
            if not success:
                logger.warning("Failed to update package database, continuing anyway...")
        
        # Install packages
        command = self.get_install_command(packages)
        success, output = self.run_command(command)
        
        if success:
            logger.success(f"Successfully installed packages with apt")
        else:
            logger.error(f"Failed to install packages with apt: {output}")
        
        return success
    
    def is_package_installed(self, package: str) -> bool:
        """Check if package is installed with apt"""
        if self.dry_run:
            return False  # In dry run, assume not installed
        
        success, _ = self.run_command(['dpkg', '-l', package])
        return success


class YayPackageManager(BasePackageManager):
    """Yay AUR helper (Arch Linux)"""
    
    def is_available(self) -> bool:
        """Check if yay is available"""
        return shutil.which('yay') is not None
    
    def get_install_command(self, packages: List[str]) -> List[str]:
        """Get yay install command"""
        return ['yay', '-S', '--noconfirm'] + packages
    
    def install_packages(self, packages: List[str]) -> bool:
        """Install packages with yay"""
        if not packages:
            return True
        
        logger.info(f"Installing {len(packages)} packages with yay (AUR)...")
        
        # Update package database first
        if not self.dry_run:
            logger.debug("Updating AUR database...")
            success, _ = self.run_command(['yay', '-Sy'])
            if not success:
                logger.warning("Failed to update AUR database, continuing anyway...")
        
        # Install packages
        command = self.get_install_command(packages)
        success, output = self.run_command(command)
        
        if success:
            logger.success(f"Successfully installed packages with yay")
        else:
            logger.error(f"Failed to install packages with yay: {output}")
        
        return success
    
    def is_package_installed(self, package: str) -> bool:
        """Check if package is installed with yay"""
        if self.dry_run:
            return False  # In dry run, assume not installed
        
        success, _ = self.run_command(['yay', '-Q', package])
        return success


class FlatpakPackageManager(BasePackageManager):
    """Flatpak package manager"""
    
    def is_available(self) -> bool:
        """Check if flatpak is available"""
        return shutil.which('flatpak') is not None
    
    def get_install_command(self, packages: List[str]) -> List[str]:
        """Get flatpak install command"""
        return ['flatpak', 'install', '-y', 'flathub'] + packages
    
    def install_packages(self, packages: List[str]) -> bool:
        """Install packages with flatpak"""
        if not packages:
            return True
        
        logger.info(f"Installing {len(packages)} packages with flatpak...")
        
        # Ensure flathub repo is added
        if not self.dry_run:
            logger.debug("Ensuring flathub repository is available...")
            self.run_command(['flatpak', 'remote-add', '--if-not-exists', 'flathub', 
                            'https://flathub.org/repo/flathub.flatpakrepo'])
        
        # Install packages
        command = self.get_install_command(packages)
        success, output = self.run_command(command)
        
        if success:
            logger.success(f"Successfully installed packages with flatpak")
        else:
            logger.error(f"Failed to install packages with flatpak: {output}")
        
        return success
    
    def is_package_installed(self, package: str) -> bool:
        """Check if package is installed with flatpak"""
        if self.dry_run:
            return False  # In dry run, assume not installed
        
        success, output = self.run_command(['flatpak', 'list', '--app'])
        if success:
            return package in output
        return False


class BrewPackageManager(BasePackageManager):
    """Homebrew package manager"""
    
    def is_available(self) -> bool:
        """Check if brew is available"""
        return shutil.which('brew') is not None
    
    def get_install_command(self, packages: List[str]) -> List[str]:
        """Get brew install command"""
        return ['brew', 'install'] + packages
    
    def install_packages(self, packages: List[str]) -> bool:
        """Install packages with brew"""
        if not packages:
            return True
        
        logger.info(f"Installing {len(packages)} packages with brew...")
        
        # Update homebrew first
        if not self.dry_run:
            logger.debug("Updating homebrew...")
            success, _ = self.run_command(['brew', 'update'])
            if not success:
                logger.warning("Failed to update homebrew, continuing anyway...")
        
        # Install packages
        command = self.get_install_command(packages)
        success, output = self.run_command(command)
        
        if success:
            logger.success(f"Successfully installed packages with brew")
        else:
            logger.error(f"Failed to install packages with brew: {output}")
        
        return success
    
    def is_package_installed(self, package: str) -> bool:
        """Check if package is installed with brew"""
        if self.dry_run:
            return False  # In dry run, assume not installed
        
        success, output = self.run_command(['brew', 'list', package])
        return success


class PackageManagerRegistry:
    """Registry for all available package managers"""
    
    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self.managers = {
            'pacman': PacmanPackageManager(dry_run),
            'apt': AptPackageManager(dry_run),
            'yay': YayPackageManager(dry_run),
            'flatpak': FlatpakPackageManager(dry_run),
            'brew': BrewPackageManager(dry_run)
        }
    
    def get_available_managers(self) -> Dict[str, BasePackageManager]:
        """Get all available package managers on this system"""
        available = {}
        for name, manager in self.managers.items():
            if manager.is_available():
                available[name] = manager
                logger.debug(f"Package manager '{name}' is available")
            else:
                logger.debug(f"Package manager '{name}' is not available")
        
        return available
    
    def get_manager(self, name: str) -> Optional[BasePackageManager]:
        """Get specific package manager by name"""
        manager = self.managers.get(name)
        if manager and manager.is_available():
            return manager
        return None
    
    def get_primary_manager(self) -> Optional[BasePackageManager]:
        """Get the primary package manager for this distribution"""
        detector = DistroDetector()
        distro = detector.detect()
        
        # Map distributions to primary package managers
        primary_managers = {
            'arch': 'pacman',
            'ubuntu': 'apt',
            'debian': 'apt',
            'manjaro': 'pacman',
            'endeavouros': 'pacman',
            'pop': 'apt',
            'mint': 'apt'
        }
        
        primary_name = primary_managers.get(distro, 'pacman')  # Default to pacman
        return self.get_manager(primary_name)
    
    def install_packages_for_app(self, app_name: str, config_manager) -> bool:
        """
        Install all packages for a specific app using appropriate managers
        
        Args:
            app_name: Name of the application
            config_manager: ConfigManager instance
            
        Returns:
            True if all installations successful
        """
        logger.info(f"Installing packages for {app_name}...")
        
        # Get all packages for this app
        all_packages = config_manager.get_all_packages_for_app(app_name)
        
        if not all_packages:
            logger.warning(f"No packages configured for {app_name}")
            return True
        
        # Get available managers
        available_managers = self.get_available_managers()
        
        success = True
        installed_count = 0
        
        for manager_name, packages in all_packages.items():
            if not packages:  # Skip empty package lists
                continue
            
            manager = available_managers.get(manager_name)
            if not manager:
                logger.warning(f"Package manager '{manager_name}' not available, skipping {len(packages)} packages")
                continue
            
            logger.info(f"Using {manager_name} to install: {', '.join(packages)}")
            
            if manager.install_packages(packages):
                installed_count += len(packages)
                logger.success(f"✓ Installed {len(packages)} packages with {manager_name}")
            else:
                logger.error(f"✗ Failed to install packages with {manager_name}")
                success = False
        
        if installed_count > 0:
            logger.success(f"Total packages installed for {app_name}: {installed_count}")
        else:
            logger.warning(f"No packages were installed for {app_name}")
        
        return success
    
    def install_base_packages(self, config_manager) -> bool:
        """
        Install base system packages
        
        Args:
            config_manager: ConfigManager instance
            
        Returns:
            True if installation successful
        """
        logger.info("Installing base system packages...")
        
        # Get primary package manager
        primary_manager = self.get_primary_manager()
        if not primary_manager:
            logger.error("No primary package manager available")
            return False
        
        # Get base packages for this manager
        base_packages = config_manager.get_base_packages(primary_manager.name)
        
        if not base_packages:
            logger.info("No base packages configured")
            return True
        
        logger.info(f"Installing base packages with {primary_manager.name}: {', '.join(base_packages)}")
        
        if primary_manager.install_packages(base_packages):
            logger.success(f"✓ Installed {len(base_packages)} base packages")
            return True
        else:
            logger.error("✗ Failed to install base packages")
            return False


# Global package manager registry
_package_registry: Optional[PackageManagerRegistry] = None


def get_package_registry(dry_run: bool = False) -> PackageManagerRegistry:
    """Get global package manager registry instance"""
    global _package_registry
    if _package_registry is None or _package_registry.dry_run != dry_run:
        _package_registry = PackageManagerRegistry(dry_run)
    return _package_registry


# Convenience functions
def install_packages_for_app(app_name: str, config_manager, dry_run: bool = False) -> bool:
    """Install packages for app using global registry"""
    return get_package_registry(dry_run).install_packages_for_app(app_name, config_manager)


def install_base_packages(config_manager, dry_run: bool = False) -> bool:
    """Install base packages using global registry"""
    return get_package_registry(dry_run).install_base_packages(config_manager)


def get_available_package_managers(dry_run: bool = False) -> Dict[str, BasePackageManager]:
    """Get available package managers using global registry"""
    return get_package_registry(dry_run).get_available_managers()