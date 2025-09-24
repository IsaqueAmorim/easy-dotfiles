"""
Hooks system for dotfiles setup
Allows running custom scripts before and after installation
"""

import os
import subprocess
import shutil
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Dict, Optional, Any, Union
from enum import Enum

from .logger import get_logger
from .distro import DistroDetector

logger = get_logger()


class HookType(Enum):
    """Types of hooks"""
    PRE_INSTALL = "pre_install"
    POST_INSTALL = "post_install"
    PRE_PACKAGES = "pre_packages"
    POST_PACKAGES = "post_packages"
    PRE_SYMLINKS = "pre_symlinks"
    POST_SYMLINKS = "post_symlinks"
    PRE_UNINSTALL = "pre_uninstall"
    POST_UNINSTALL = "post_uninstall"


class HookError(Exception):
    """Hook related errors"""
    pass


class BaseHook(ABC):
    """Base class for hooks"""
    
    def __init__(self, config: Dict[str, Any], dry_run: bool = False):
        self.config = config
        self.dry_run = dry_run
        self.name = config.get('name', 'unnamed_hook')
        self.description = config.get('description', 'No description')
        self.enabled = config.get('enabled', True)
        self.continue_on_error = config.get('continue_on_error', True)
        self.os = config.get('os', [])  # OS filter list
        self.timeout = config.get('timeout', 60)  # Default timeout
    
    @abstractmethod
    def execute(self) -> bool:
        """Execute the hook"""
        pass
    
    def should_run(self) -> bool:
        """Check if hook should run"""
        if not self.enabled:
            logger.debug(f"Hook '{self.name}' is disabled")
            return False
        
        # Check OS conditions
        os_filter = self.config.get('os')
        if os_filter:
            detector = DistroDetector()
            current_os = detector.detect()
            
            if isinstance(os_filter, str):
                os_filter = [os_filter]
            
            if current_os not in os_filter:
                logger.debug(f"Hook '{self.name}' skipped (OS filter: {os_filter}, current: {current_os})")
                return False
        
        return True
    
    def run(self) -> bool:
        """Run the hook with error handling"""
        if not self.should_run():
            return True
        
        logger.info(f"Running hook: {self.name}")
        if self.description != 'No description':
            logger.debug(f"Description: {self.description}")
        
        try:
            if self.dry_run:
                logger.info(f"[DRY RUN] Would execute hook: {self.name}")
                return True
            
            success = self.execute()
            
            if success:
                logger.success(f"✓ Hook '{self.name}' completed successfully")
            else:
                logger.error(f"✗ Hook '{self.name}' failed")
                if not self.continue_on_error:
                    raise HookError(f"Hook '{self.name}' failed and continue_on_error is False")
            
            return success
            
        except Exception as e:
            logger.error(f"✗ Hook '{self.name}' failed with error: {e}")
            if not self.continue_on_error:
                raise HookError(f"Hook '{self.name}' failed: {e}")
            return False


class ShellHook(BaseHook):
    """Execute shell commands"""
    
    def execute(self) -> bool:
        """Execute shell command"""
        command = self.config.get('command')
        if not command:
            logger.error(f"Shell hook '{self.name}' missing 'command' field")
            return False
        
        # Support both string and list commands
        if isinstance(command, str):
            shell_command = command
            use_shell = True
        else:
            shell_command = command
            use_shell = False
        
        logger.debug(f"Executing shell command: {shell_command}")
        
        try:
            # Set working directory if specified
            cwd = self.config.get('cwd', os.getcwd())
            if isinstance(cwd, str):
                cwd = Path(cwd).expanduser().resolve()
            
            # Set environment variables if specified
            env = os.environ.copy()
            hook_env = self.config.get('env', {})
            env.update(hook_env)
            
            # Execute command
            result = subprocess.run(
                shell_command,
                shell=use_shell,
                cwd=cwd,
                env=env,
                capture_output=True,
                text=True,
                timeout=self.config.get('timeout', 300)  # 5 minute default timeout
            )
            
            # Log output
            if result.stdout:
                logger.debug(f"Command output: {result.stdout.strip()}")
            if result.stderr:
                logger.warning(f"Command stderr: {result.stderr.strip()}")
            
            success = result.returncode == 0
            if not success:
                logger.error(f"Command failed with exit code {result.returncode}")
            
            return success
            
        except subprocess.TimeoutExpired:
            logger.error(f"Command timed out after {self.config.get('timeout', 300)} seconds")
            return False
        except Exception as e:
            logger.error(f"Failed to execute command: {e}")
            return False


class PythonHook(BaseHook):
    """Execute Python scripts"""
    
    def execute(self) -> bool:
        """Execute Python script"""
        script_path = self.config.get('script')
        code = self.config.get('code')
        
        if not script_path and not code:
            logger.error(f"Python hook '{self.name}' missing 'script' or 'code' field")
            return False
        
        try:
            if script_path:
                # Execute Python script file
                script_path = Path(script_path).expanduser().resolve()
                if not script_path.exists():
                    logger.error(f"Python script not found: {script_path}")
                    return False
                
                logger.debug(f"Executing Python script: {script_path}")
                
                # Create environment for script
                script_env = {
                    'logger': logger,
                    'Path': Path,
                    'os': os,
                    'config': self.config,
                    'dry_run': self.dry_run
                }
                
                # Add custom environment variables
                hook_env = self.config.get('env', {})
                script_env.update(hook_env)
                
                # Execute script
                with open(script_path, 'r') as f:
                    script_code = f.read()
                
                exec(script_code, script_env)
                
            else:
                # Execute inline Python code
                logger.debug(f"Executing inline Python code")
                
                # Create environment for code
                code_env = {
                    'logger': logger,
                    'Path': Path,
                    'os': os,
                    'config': self.config,
                    'dry_run': self.dry_run
                }
                
                # Add custom environment variables
                hook_env = self.config.get('env', {})
                code_env.update(hook_env)
                
                # Execute code
                exec(code, code_env)
            
            return True
            
        except Exception as e:
            logger.error(f"Python hook failed: {e}")
            return False


class FileHook(BaseHook):
    """File operations hook"""
    
    def execute(self) -> bool:
        """Execute file operations"""
        operations = self.config.get('operations', [])
        if not operations:
            logger.error(f"File hook '{self.name}' missing 'operations' field")
            return False
        
        success = True
        
        for operation in operations:
            op_type = operation.get('type')
            
            if op_type == 'copy':
                success &= self._copy_file(operation)
            elif op_type == 'move':
                success &= self._move_file(operation)
            elif op_type == 'delete':
                success &= self._delete_file(operation)
            elif op_type == 'mkdir':
                success &= self._create_directory(operation)
            elif op_type == 'chmod':
                success &= self._change_permissions(operation)
            else:
                logger.error(f"Unknown file operation: {op_type}")
                success = False
        
        return success
    
    def _copy_file(self, operation: Dict[str, Any]) -> bool:
        """Copy file or directory"""
        try:
            src = Path(operation['src']).expanduser().resolve()
            dest = Path(operation['dest']).expanduser().resolve()
            
            logger.debug(f"Copying {src} to {dest}")
            
            if src.is_dir():
                shutil.copytree(src, dest, dirs_exist_ok=operation.get('overwrite', False))
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to copy {operation.get('src')} to {operation.get('dest')}: {e}")
            return False
    
    def _move_file(self, operation: Dict[str, Any]) -> bool:
        """Move file or directory"""
        try:
            src = Path(operation['src']).expanduser().resolve()
            dest = Path(operation['dest']).expanduser().resolve()
            
            logger.debug(f"Moving {src} to {dest}")
            
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to move {operation.get('src')} to {operation.get('dest')}: {e}")
            return False
    
    def _delete_file(self, operation: Dict[str, Any]) -> bool:
        """Delete file or directory"""
        try:
            path = Path(operation['path']).expanduser().resolve()
            
            logger.debug(f"Deleting {path}")
            
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete {operation.get('path')}: {e}")
            return False
    
    def _create_directory(self, operation: Dict[str, Any]) -> bool:
        """Create directory"""
        try:
            path = Path(operation['path']).expanduser().resolve()
            mode = operation.get('mode', 0o755)
            
            logger.debug(f"Creating directory {path} with mode {oct(mode)}")
            
            path.mkdir(parents=True, exist_ok=True, mode=mode)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to create directory {operation.get('path')}: {e}")
            return False
    
    def _change_permissions(self, operation: Dict[str, Any]) -> bool:
        """Change file permissions"""
        try:
            path = Path(operation['path']).expanduser().resolve()
            mode = operation['mode']
            
            # Convert string mode to octal if needed
            if isinstance(mode, str):
                mode = int(mode, 8)
            
            logger.debug(f"Changing permissions of {path} to {oct(mode)}")
            
            path.chmod(mode)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to change permissions of {operation.get('path')}: {e}")
            return False


class HookManager:
    """Manages hooks execution"""
    
    def __init__(self, config_manager: 'ConfigManager', dry_run: bool = False):
        self.config_manager = config_manager
        self.dry_run = dry_run
        self.distro_detector = DistroDetector()
        self.hook_types = {
            'shell': ShellHook,
            'python': PythonHook,
            'file': FileHook
        }
        self.hooks = {}
        self._load_hooks()
    
    def _load_hooks(self):
        """Load hooks from configuration"""
        self.hooks = self.load_hooks_from_config(self.config_manager)
        
        total_hooks = sum(len(hook_list) for hook_list in self.hooks.values())
        logger.debug(f"Loaded {total_hooks} hooks from configuration")
    
    def load_hooks_from_config(self, config_manager) -> Dict[HookType, List[BaseHook]]:
        """Load hooks from configuration"""
        hooks = {}
        
        # Initialize all hook types
        for hook_type in HookType:
            hooks[hook_type] = []
        
        # Load hooks from config
        hooks_config = config_manager.load_hooks_config() if hasattr(config_manager, 'load_hooks_config') else {}
        
        for hook_type_name, hook_list in hooks_config.items():
            try:
                hook_type = HookType(hook_type_name)
            except ValueError:
                logger.warning(f"Unknown hook type: {hook_type_name}")
                continue
            
            for hook_config in hook_list:
                hook = self._create_hook(hook_config)
                if hook:
                    hooks[hook_type].append(hook)
        
        return hooks
    
    def _create_hook(self, hook_config: Dict[str, Any]) -> Optional[BaseHook]:
        """Create hook instance from configuration"""
        hook_class_name = hook_config.get('type')
        if not hook_class_name:
            logger.error("Hook configuration missing 'type' field")
            return None
        
        hook_class = self.hook_types.get(hook_class_name)
        if not hook_class:
            logger.error(f"Unknown hook type: {hook_class_name}")
            return None
        
        try:
            return hook_class(hook_config, self.dry_run)
        except Exception as e:
            logger.error(f"Failed to create hook: {e}")
            return None
    
    def _execute_hooks_internal(self, hook_type: HookType, hooks: List[BaseHook]) -> bool:
        """Execute hooks of specific type"""
        if not hooks:
            logger.debug(f"No hooks to execute for {hook_type.value}")
            return True
        
        logger.info(f"Executing {len(hooks)} {hook_type.value} hooks...")
        
        success = True
        executed_count = 0
        
        for hook in hooks:
            if hook.run():
                executed_count += 1
            else:
                success = False
                if not hook.continue_on_error:
                    logger.error(f"Hook execution stopped due to failure in '{hook.name}'")
                    break
        
        if executed_count > 0:
            logger.success(f"Executed {executed_count}/{len(hooks)} {hook_type.value} hooks")
        
        return success
    
    def execute_hooks_by_type(self, hook_type: HookType, config_manager) -> bool:
        """Execute hooks by type from configuration"""
        hooks = self.load_hooks_from_config(config_manager)
        return self._execute_hooks_internal(hook_type, hooks.get(hook_type, []))
    
    def execute_hooks_by_name(self, hook_type: str) -> bool:
        """Execute hooks by type name (convenience method)"""
        hook_type_enum = HookType(hook_type)
        hooks = self.hooks.get(hook_type_enum, [])
        return self._execute_hooks_internal(hook_type_enum, hooks)
    
    def execute_hooks_with_stats(self, hook_type: str) -> tuple[bool, dict]:
        """Execute hooks and return statistics"""
        hook_type_enum = HookType(hook_type)
        hooks = self.hooks.get(hook_type_enum, [])
        
        total_hooks = len(hooks)
        executed_hooks = 0
        failed_hooks = 0
        skipped_hooks = 0
        disabled_hooks = 0
        
        if total_hooks == 0:
            logger.debug(f"No {hook_type} hooks found")
            return True, {
                'total': 0, 'executed': 0, 'failed': 0, 
                'skipped': 0, 'disabled': 0
            }
        
        logger.info(f"Executing {total_hooks} {hook_type} hooks...")
        success = True
        
        for hook in hooks:
            if not hook.enabled:
                logger.debug(f"Hook '{hook.name}' is disabled")
                disabled_hooks += 1
                continue
            
            # OS filtering
            if hook.os and self.distro_detector.detect() not in hook.os:
                logger.debug(f"Hook '{hook.name}' skipped (OS filter)")
                skipped_hooks += 1
                continue
            
            executed_hooks += 1
            logger.info(f"Running hook: {hook.name}")
            logger.debug(f"Description: {hook.description}")
            
            try:
                if self.dry_run:
                    logger.info(f"[DRY RUN] Would execute hook: {hook.name}")
                else:
                    if not hook.execute():
                        failed_hooks += 1
                        success = False
                        if not hook.continue_on_error:
                            logger.error(f"Hook execution stopped due to failure in '{hook.name}'")
                            break
            except Exception as e:
                failed_hooks += 1
                logger.error(f"Hook '{hook.name}' failed with exception: {e}")
                success = False
                if not hook.continue_on_error:
                    logger.error(f"Hook execution stopped due to failure in '{hook.name}'")
                    break
        
        if executed_hooks > 0:
            logger.success(f"Executed {executed_hooks}/{total_hooks} {hook_type} hooks")
        
        stats = {
            'total': total_hooks,
            'executed': executed_hooks,
            'failed': failed_hooks,
            'skipped': skipped_hooks,
            'disabled': disabled_hooks
        }
        
        return success, stats


# Global hook manager instance
_hook_manager: Optional[HookManager] = None


def get_hook_manager(dry_run: bool = False) -> HookManager:
    """Get global hook manager instance"""
    global _hook_manager
    if _hook_manager is None or _hook_manager.dry_run != dry_run:
        from .config import get_config_manager
        config_manager = get_config_manager()
        _hook_manager = HookManager(config_manager, dry_run=dry_run)
    return _hook_manager


# Convenience functions
def execute_hooks(hook_type: HookType, config_manager, dry_run: bool = False) -> bool:
    """Execute hooks using global manager"""
    return get_hook_manager(dry_run).execute_hooks_by_type(hook_type, config_manager)