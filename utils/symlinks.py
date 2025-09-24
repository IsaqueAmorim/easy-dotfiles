"""
Symlink management system for dotfiles
Handles safe creation, backup, and rollback of symbolic links
"""

import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Tuple

from .logger import get_logger

logger = get_logger()


class SymlinkError(Exception):
    """Symlink related errors"""
    pass


class SymlinkManager:
    """Manages symbolic links with backup and rollback capabilities"""
    
    def __init__(self, backup_dir: Optional[Path] = None, dry_run: bool = False):
        """
        Initialize symlink manager
        
        Args:
            backup_dir: Directory to store backups (default: ~/.dotfiles-backup)
            dry_run: If True, only simulate operations
        """
        self.dry_run = dry_run
        
        if backup_dir is None:
            backup_dir = Path.home() / ".dotfiles-backup"
        
        self.backup_dir = Path(backup_dir)
        self.created_symlinks = []  # Track created symlinks for rollback
        self.created_backups = []   # Track created backups for cleanup
    
    def create_symlink(
        self, 
        src: Path, 
        dest: Path, 
        backup: bool = True, 
        force: bool = False
    ) -> bool:
        """
        Create a symbolic link with optional backup
        
        Args:
            src: Source path (target of the symlink)
            dest: Destination path (where symlink will be created)
            backup: Whether to backup existing files
            force: Whether to overwrite existing files without asking
            
        Returns:
            True if successful, False otherwise
        """
        src = Path(src).resolve()
        dest = Path(dest).expanduser().resolve()
        
        logger.debug(f"Creating symlink: {dest} -> {src}")
        
        # Validate source exists
        if not src.exists():
            logger.error(f"Source path does not exist: {src}")
            return False
        
        # Check if destination already exists
        if dest.exists() or dest.is_symlink():
            if dest.is_symlink():
                current_target = dest.readlink()
                if current_target == src:
                    logger.info(f"Symlink already exists and points to correct target: {dest}")
                    return True
                else:
                    logger.warning(f"Symlink exists but points to different target: {current_target}")
            
            if not force:
                logger.warning(f"Destination already exists: {dest}")
                if not backup:
                    logger.error("Cannot proceed without backup or force option")
                    return False
            
            # Create backup if requested
            if backup:
                backup_path = self._create_backup(dest)
                if backup_path is None:
                    logger.error(f"Failed to create backup for {dest}")
                    return False
                logger.success(f"Created backup: {backup_path}")
        
        # Create parent directories if they don't exist
        dest.parent.mkdir(parents=True, exist_ok=True)
        
        # Remove existing file/symlink if it exists
        if dest.exists() or dest.is_symlink():
            if self.dry_run:
                logger.info(f"[DRY RUN] Would remove existing: {dest}")
            else:
                if dest.is_dir() and not dest.is_symlink():
                    shutil.rmtree(dest)
                else:
                    dest.unlink()
        
        # Create the symlink
        try:
            if self.dry_run:
                logger.info(f"[DRY RUN] Would create symlink: {dest} -> {src}")
                return True
            else:
                dest.symlink_to(src)
                logger.success(f"Created symlink: {dest} -> {src}")
                
                # Track created symlink for potential rollback
                self.created_symlinks.append((dest, src))
                
                # Verify the symlink was created correctly
                if not self._verify_symlink(dest, src):
                    logger.error(f"Verification failed for symlink: {dest}")
                    return False
                
                return True
                
        except OSError as e:
            logger.error(f"Failed to create symlink {dest} -> {src}: {e}")
            return False
    
    def _create_backup(self, path: Path) -> Optional[Path]:
        """
        Create a backup of an existing file or directory
        
        Args:
            path: Path to backup
            
        Returns:
            Path to backup file, or None if backup failed
        """
        if not path.exists() and not path.is_symlink():
            return None
        
        # Create backup directory if it doesn't exist
        if not self.dry_run:
            self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate backup filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{path.name}_{timestamp}"
        backup_path = self.backup_dir / backup_name
        
        # Handle naming conflicts
        counter = 1
        while backup_path.exists():
            backup_name = f"{path.name}_{timestamp}_{counter}"
            backup_path = self.backup_dir / backup_name
            counter += 1
        
        try:
            if self.dry_run:
                logger.info(f"[DRY RUN] Would create backup: {path} -> {backup_path}")
                return backup_path
            else:
                if path.is_dir() and not path.is_symlink():
                    shutil.copytree(path, backup_path, symlinks=True)
                else:
                    shutil.copy2(path, backup_path)
                
                # Track created backup
                self.created_backups.append((backup_path, path))
                
                return backup_path
                
        except OSError as e:
            logger.error(f"Failed to create backup {path} -> {backup_path}: {e}")
            return None
    
    def _verify_symlink(self, dest: Path, expected_src: Path) -> bool:
        """
        Verify that a symlink points to the expected target
        
        Args:
            dest: Symlink path
            expected_src: Expected target path
            
        Returns:
            True if symlink is correct, False otherwise
        """
        if not dest.is_symlink():
            logger.error(f"Path is not a symlink: {dest}")
            return False
        
        try:
            actual_target = dest.readlink().resolve()
            expected_target = expected_src.resolve()
            
            if actual_target == expected_target:
                return True
            else:
                logger.error(f"Symlink points to wrong target: {actual_target} != {expected_target}")
                return False
                
        except OSError as e:
            logger.error(f"Failed to verify symlink {dest}: {e}")
            return False
    
    def remove_symlink(self, dest: Path, restore_backup: bool = True) -> bool:
        """
        Remove a symlink and optionally restore from backup
        
        Args:
            dest: Symlink path to remove
            restore_backup: Whether to restore from backup
            
        Returns:
            True if successful, False otherwise
        """
        dest = Path(dest).expanduser().resolve()
        
        if not dest.is_symlink():
            logger.warning(f"Path is not a symlink: {dest}")
            return False
        
        try:
            if self.dry_run:
                logger.info(f"[DRY RUN] Would remove symlink: {dest}")
            else:
                dest.unlink()
                logger.success(f"Removed symlink: {dest}")
            
            # Try to restore from backup if requested
            if restore_backup:
                backup_path = self._find_backup_for_path(dest)
                if backup_path:
                    return self._restore_from_backup(backup_path, dest)
            
            return True
            
        except OSError as e:
            logger.error(f"Failed to remove symlink {dest}: {e}")
            return False
    
    def _find_backup_for_path(self, original_path: Path) -> Optional[Path]:
        """
        Find the most recent backup for a given path
        
        Args:
            original_path: Original path to find backup for
            
        Returns:
            Path to backup file, or None if not found
        """
        if not self.backup_dir.exists():
            return None
        
        # Look for backups with the same name
        backup_pattern = f"{original_path.name}_*"
        backup_files = list(self.backup_dir.glob(backup_pattern))
        
        if not backup_files:
            return None
        
        # Return the most recent backup (by modification time)
        return max(backup_files, key=lambda p: p.stat().st_mtime)
    
    def _restore_from_backup(self, backup_path: Path, dest: Path) -> bool:
        """
        Restore a file or directory from backup
        
        Args:
            backup_path: Path to backup file
            dest: Destination path to restore to
            
        Returns:
            True if successful, False otherwise
        """
        if not backup_path.exists():
            logger.error(f"Backup file does not exist: {backup_path}")
            return False
        
        try:
            if self.dry_run:
                logger.info(f"[DRY RUN] Would restore from backup: {backup_path} -> {dest}")
                return True
            else:
                # Create parent directories if needed
                dest.parent.mkdir(parents=True, exist_ok=True)
                
                if backup_path.is_dir():
                    shutil.copytree(backup_path, dest, symlinks=True)
                else:
                    shutil.copy2(backup_path, dest)
                
                logger.success(f"Restored from backup: {backup_path} -> {dest}")
                return True
                
        except OSError as e:
            logger.error(f"Failed to restore from backup {backup_path} -> {dest}: {e}")
            return False
    
    def rollback_all(self) -> bool:
        """
        Rollback all symlinks created in this session
        
        Returns:
            True if all rollbacks successful, False otherwise
        """
        if not self.created_symlinks:
            logger.info("No symlinks to rollback")
            return True
        
        logger.warning(f"Rolling back {len(self.created_symlinks)} symlinks...")
        
        success = True
        for dest, src in reversed(self.created_symlinks):
            if not self.remove_symlink(dest, restore_backup=True):
                success = False
        
        if success:
            logger.success("All symlinks rolled back successfully")
        else:
            logger.error("Some rollbacks failed")
        
        return success
    
    def get_symlink_status(self, dest: Path) -> Dict[str, any]:
        """
        Get detailed status of a symlink
        
        Args:
            dest: Path to check
            
        Returns:
            Dictionary with status information
        """
        dest = Path(dest).expanduser().resolve()
        
        status = {
            'exists': dest.exists(),
            'is_symlink': dest.is_symlink(),
            'target': None,
            'target_exists': False,
            'is_valid': False
        }
        
        if dest.is_symlink():
            try:
                target = dest.readlink()
                status['target'] = str(target)
                status['target_exists'] = target.exists()
                status['is_valid'] = status['target_exists']
            except OSError:
                status['is_valid'] = False
        
        return status


# Global symlink manager instance
_symlink_manager: Optional[SymlinkManager] = None


def get_symlink_manager(dry_run: bool = False) -> SymlinkManager:
    """Get global symlink manager instance"""
    global _symlink_manager
    if _symlink_manager is None or _symlink_manager.dry_run != dry_run:
        _symlink_manager = SymlinkManager(dry_run=dry_run)
    return _symlink_manager


# Convenience functions
def create_symlink(src: Path, dest: Path, backup: bool = True, force: bool = False, dry_run: bool = False) -> bool:
    """Create symlink using global manager"""
    return get_symlink_manager(dry_run).create_symlink(src, dest, backup, force)


def remove_symlink(dest: Path, restore_backup: bool = True, dry_run: bool = False) -> bool:
    """Remove symlink using global manager"""
    return get_symlink_manager(dry_run).remove_symlink(dest, restore_backup)