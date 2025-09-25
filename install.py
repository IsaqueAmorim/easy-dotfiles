#!/usr/bin/env python3
"""
Dotfiles Setup - Automated dotfiles management system
"""

import typer
from pathlib import Path
from typing import Optional
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import box

from utils.distro import DistroDetector
from utils.config import get_config_manager, ConfigError
from utils.symlinks import get_symlink_manager, SymlinkError
from utils.packages import get_package_registry, PackageManagerError
from utils.hooks import get_hook_manager, HookError
from utils.reports import get_report_manager, generate_installation_report, display_operation_summary
from utils import logger

console = Console()

# Create typer app
app = typer.Typer(
    name="dotfiles-setup",
    help="Automated system to manage dotfiles with package installation and symlinks",
    add_completion=False
)

def show_welcome():
    """Display colorful welcome message"""
    
    # Detect current system
    detector = DistroDetector()
    distro_info = detector.get_details()
    is_supported = detector.is_supported()
    
    title = Text("DOTFILES SETUP", style="bold cyan")
    subtitle = Text("Automated Dotfiles Management System", style="dim")
    
    content = Text()
    content.append("🚀 ", style="bold")
    content.append("Welcome to the dotfiles system!\n", style="bold white")
    content.append("\n")
    content.append("✨ Automated installation\n", style="green")
    content.append("🔒 Automatic backup\n", style="yellow") 
    content.append("🎯 Support for Arch & Ubuntu\n", style="blue")
    content.append("⚡ Modern and fast interface\n", style="magenta")
    content.append("\n")
    
    # System information
    content.append("System: ", style="dim")
    content.append(f"{distro_info['name']} ", style="bold white")
    content.append(f"({distro_info['version']})\n", style="dim")
    content.append("Status: ", style="dim")
    
    if is_supported:
        content.append("Supported ✓", style="bold green")
    else:
        content.append("Unsupported (development only)", style="bold yellow")
    
    content.append("\n")
    content.append("Development: ", style="dim")
    content.append("In Progress", style="bold red")
    
    panel = Panel(
        content,
        title=title,
        subtitle=subtitle,
        border_style="cyan",
        box=box.ROUNDED,
        padding=(1, 2)
    )
    
    console.print()
    console.print(panel)
    console.print()

@app.command()
def info(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed information")
):
    """Show system information and dotfiles status"""
    logger.set_verbose(verbose)
    
    show_welcome()
    
    logger.header("System Information", "Current environment details")
    
    # Detect and show system info
    detector = DistroDetector()
    details = detector.get_details()
    
    logger.info(f"Distribution: {details['name']}")
    logger.info(f"Version: {details['version']}")
    logger.info(f"Supported: {'Yes' if detector.is_supported() else 'No'}")
    
    # Check for .config directory
    config_dir = Path(".config")
    if config_dir.exists():
        logger.success("Found .config directory with dotfiles")
        apps = [d.name for d in config_dir.iterdir() if d.is_dir()]
        if apps:
            logger.info(f"Available configurations: {', '.join(apps)}")
        else:
            logger.warning("No configuration directories found in .config/")
    else:
        logger.warning("No .config directory found")
        logger.info("Create a .config directory with your dotfiles (nvim, zsh, tmux, etc.)")
    
    # Show configuration system information
    try:
        config_manager = get_config_manager()
        supported_apps = config_manager.get_available_apps()
        logger.info(f"Supported applications: {', '.join(supported_apps)}")
        
        # Show packages for current distribution
        if apps and detector.is_supported():
            logger.separator()
            logger.info("Package information:")
            distro_id = detector.detect()
            
            # Map distribution to primary package manager
            primary_pkg_manager = "pacman" if distro_id == "arch" else "apt"
            
            for app in apps:
                if app in supported_apps:
                    # Show all packages for this app
                    all_packages = config_manager.get_all_packages_for_app(app)
                    if all_packages:
                        logger.info(f"  {app}:")
                        for pkg_mgr, packages in all_packages.items():
                            if packages:  # Only show non-empty lists
                                logger.info(f"    {pkg_mgr}: {', '.join(packages)}")
                    else:
                        logger.warning(f"  {app}: No packages defined")
                else:
                    logger.warning(f"  {app}: Not configured (no package/mapping info)")
            
            # Show base packages
            base_packages = config_manager.get_base_packages(primary_pkg_manager)
            if base_packages:
                logger.separator()
                logger.info(f"Base system packages ({primary_pkg_manager}): {', '.join(base_packages)}")
            
            # Show available package managers (configured)
            available_managers = config_manager.get_available_package_managers()
            logger.info(f"Configured package managers: {', '.join(available_managers)}")
            
            # Show available package managers (system)
            package_registry = get_package_registry()
            system_managers = package_registry.get_available_managers()
            if system_managers:
                logger.success(f"System package managers: {', '.join(system_managers.keys())}")
            else:
                logger.warning("No package managers found on system")
        
        # Show system package managers (even for unsupported distros)
        if not detector.is_supported():
            logger.separator()
            logger.info("Package manager information:")
            
            # Show available package managers (configured)
            available_managers = config_manager.get_available_package_managers()
            logger.info(f"Configured package managers: {', '.join(available_managers)}")
            
            # Show available package managers (system)
            package_registry = get_package_registry()
            system_managers = package_registry.get_available_managers()
            if system_managers:
                logger.success(f"System package managers: {', '.join(system_managers.keys())}")
            else:
                logger.warning("No package managers found on system (this is normal on Windows)")
    
    except ConfigError as e:
        logger.error(f"Configuration error: {e}")
    except Exception as e:
        logger.error(f"Unexpected error loading configuration: {e}")


@app.command()
def install(
    dry_run: bool = typer.Option(False, "--dry-run", "-d", help="Simulate installation without applying changes"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed output"),
    skip_packages: bool = typer.Option(False, "--skip-packages", help="Skip package installation, only create symlinks"),
    force: bool = typer.Option(False, "--force", "-f", help="Overwrite existing files without backup")
):
    """Install packages and create dotfiles symlinks"""
    logger.set_verbose(verbose)
    
    # Initialize report manager
    report_manager = get_report_manager()
    report_manager.start_operation("install", dry_run)
    
    show_welcome()
    
    if dry_run:
        logger.warning("DRY RUN MODE - No changes will be made")
    
    logger.header("Dotfiles Installation", "Installing packages and creating symlinks")
    
    # Check if .config exists
    config_dir = Path(".config")
    if not config_dir.exists():
        logger.error("No .config directory found!")
        logger.info("Create a .config directory with your dotfiles first")
        raise typer.Exit(1)
    
    # Find all configurations
    apps = [d for d in config_dir.iterdir() if d.is_dir()]
    if not apps:
        logger.warning("No configuration directories found in .config/")
        raise typer.Exit(1)
    
    logger.info(f"Found {len(apps)} configuration(s): {', '.join([a.name for a in apps])}")
    
    # Initialize hook manager
    try:
        hook_manager = get_hook_manager(dry_run=dry_run)
    except HookError as e:
        logger.warning(f"Hook system unavailable: {e}")
        hook_manager = None
    
    # Phase 0: Pre-installation hooks
    if hook_manager:
        logger.step("Running pre-installation hooks", 0, 4)
        try:
            success, stats = hook_manager.execute_hooks_with_stats('pre_install')
            report_manager.track_hook_execution('pre_install', **stats)
            if not success and not dry_run:
                report_manager.add_error("Pre-installation hooks failed")
                raise typer.Exit(1)
        except HookError as e:
            logger.error(f"Pre-installation hook failed: {e}")
            report_manager.add_error(f"Pre-installation hook failed: {e}")
            if not dry_run:
                raise typer.Exit(1)
    
    # Phase 1: Package installation
    if not skip_packages:
        logger.step("Installing required packages", 1, 4)
        
        # Run pre-packages hooks
        if hook_manager:
            try:
                success, stats = hook_manager.execute_hooks_with_stats('pre_packages')
                report_manager.track_hook_execution('pre_packages', **stats)
            except HookError as e:
                logger.warning(f"Pre-packages hook failed: {e}")
                report_manager.add_warning(f"Pre-packages hook failed: {e}")
        
        try:
            # Get package manager registry and config manager
            package_registry = get_package_registry(dry_run=dry_run)
            config_manager = get_config_manager()
            
            # Show available package managers
            available_managers = package_registry.get_available_managers()
            total_managers = len(package_registry.managers)
            available_count = len(available_managers)
            
            # Track package manager stats
            report_manager.track_package_manager(total_managers, available_count)
            
            if available_managers:
                manager_names = ', '.join(available_managers.keys())
                logger.info(f"Available package managers: {manager_names}")
            else:
                logger.warning("No package managers available")
                report_manager.add_warning("No package managers available")
                if not dry_run:
                    logger.error("Cannot install packages without package managers")
                    report_manager.add_error("Cannot install packages without package managers")
                    raise typer.Exit(1)
            
            # Install base packages
            logger.info("Installing base system packages...")
            base_success = package_registry.install_base_packages(config_manager)
            report_manager.track_base_packages(base_success)
            
            if not base_success and not dry_run:
                logger.warning("Base package installation failed, continuing anyway...")
                report_manager.add_warning("Base package installation failed")
            
            # Install packages for each app
            package_success_count = 0
            package_total_count = 0
            
            for app_dir in apps:
                app_name = app_dir.name
                package_total_count += 1
                
                logger.info(f"Installing packages for {app_name}...")
                
                success = package_registry.install_packages_for_app(app_name, config_manager)
                report_manager.track_package_installation(app_name, success)
                
                if success:
                    package_success_count += 1
                    logger.success(f"✓ {app_name} packages installed")
                else:
                    logger.error(f"✗ Failed to install {app_name} packages")
            
            # Package installation summary
            if package_total_count > 0:
                if package_success_count == package_total_count:
                    logger.success(f"All application packages installed successfully!")
                else:
                    logger.warning(f"Package installation: {package_success_count}/{package_total_count} apps")
            
            # Run post-packages hooks
            if hook_manager:
                try:
                    success, stats = hook_manager.execute_hooks_with_stats('post_packages')
                    report_manager.track_hook_execution('post_packages', **stats)
                except HookError as e:
                    logger.warning(f"Post-packages hook failed: {e}")
                    report_manager.add_warning(f"Post-packages hook failed: {e}")
            
        except PackageManagerError as e:
            logger.error(f"Package manager error: {e}")
            report_manager.add_error(f"Package manager error: {e}")
            if not dry_run:
                logger.warning("Continuing with symlinks installation...")
                report_manager.add_warning("Continuing with symlinks installation after package error")
        except Exception as e:
            logger.error(f"Unexpected error during package installation: {e}")
            report_manager.add_error(f"Unexpected error during package installation: {e}")
            if not dry_run:
                logger.warning("Continuing with symlinks installation...")
                report_manager.add_warning("Continuing with symlinks installation after unexpected error")
    else:
        logger.info("Skipping package installation")
    
    # Phase 2: Backup existing files
    logger.step("Creating backups of existing files", 2, 4)
    if dry_run:
        logger.info("Would create backups of existing dotfiles")
    else:
        logger.warning("Backup system not yet implemented")
    
    # Phase 3: Create symlinks
    logger.step("Creating symlinks", 3, 4)
    
    # Run pre-symlinks hooks
    if hook_manager:
        try:
            success, stats = hook_manager.execute_hooks_with_stats('pre_symlinks')
            report_manager.track_hook_execution('pre_symlinks', **stats)
        except HookError as e:
            logger.warning(f"Pre-symlinks hook failed: {e}")
            report_manager.add_warning(f"Pre-symlinks hook failed: {e}")
    
    try:
        # Get configuration manager to read mappings
        config_manager = get_config_manager()
        symlink_manager = get_symlink_manager(dry_run=dry_run)
        
        success_count = 0
        total_count = 0
        
        for app_dir in apps:
            app_name = app_dir.name
            logger.info(f"Processing {app_name} configuration...")
            
            # Get mappings for this app
            mappings = config_manager.get_mappings_for_app(app_name)
            if not mappings:
                logger.warning(f"No mappings found for {app_name}")
                continue
            
            for mapping in mappings:
                total_count += 1
                
                # Build source and destination paths
                # The src path in mappings already includes the full path from project root
                src_path = Path(mapping['src'])
                dest_path = Path(mapping['dest']).expanduser()
                
                logger.debug(f"Linking {dest_path} -> {src_path}")
                
                # Check if source exists
                if not src_path.exists():
                    logger.error(f"Source file not found: {src_path}")
                    report_manager.track_symlink_creation(False)
                    continue
                
                # Check if file will be backed up
                will_backup = not force and dest_path.exists() and not dest_path.is_symlink()
                
                # Create symlink
                success = symlink_manager.create_symlink(
                    src=src_path,
                    dest=dest_path,
                    backup=not force,  # Don't backup if force is enabled
                    force=force
                )
                
                # Track symlink creation
                report_manager.track_symlink_creation(
                    success=success,
                    backed_up=will_backup and success,
                    overwritten=force and success,
                )
                
                if success:
                    success_count += 1
                    logger.success(f"✓ {dest_path.name}")
                else:
                    logger.error(f"✗ Failed to link {dest_path.name}")
        
        # Summary
        logger.separator()
        if total_count == 0:
            logger.warning("No files to link")
        elif success_count == total_count:
            logger.success(f"All {total_count} symlinks created successfully!")
        else:
            logger.warning(f"Created {success_count}/{total_count} symlinks")
            if success_count < total_count:
                logger.info("Some symlinks failed - check logs above for details")
        
        # Run post-symlinks hooks
        if hook_manager:
            try:
                success, stats = hook_manager.execute_hooks_with_stats('post_symlinks')
                report_manager.track_hook_execution('post_symlinks', **stats)
            except HookError as e:
                logger.warning(f"Post-symlinks hook failed: {e}")
                report_manager.add_warning(f"Post-symlinks hook failed: {e}")
        
        if dry_run:
            logger.info("This was a dry run - no actual changes were made")
        
    except ConfigError as e:
        logger.error(f"Configuration error: {e}")
        raise typer.Exit(1)
    except SymlinkError as e:
        logger.error(f"Symlink error: {e}")
        raise typer.Exit(1)
    except Exception as e:
        logger.error(f"Unexpected error during symlink creation: {e}")
        raise typer.Exit(1)
    
    # Phase 4: Post-installation hooks
    if hook_manager:
        logger.step("Running post-installation hooks", 4, 4)
        try:
            success, stats = hook_manager.execute_hooks_with_stats('post_install')
            report_manager.track_hook_execution('post_install', **stats)
        except HookError as e:
            logger.warning(f"Post-installation hook failed: {e}")
            report_manager.add_warning(f"Post-installation hook failed: {e}")
    
    # Generate and display final report
    logger.separator()
    logger.info("Generating installation report...")
    try:
        report = generate_installation_report("install", dry_run)
        display_operation_summary(report, detailed=verbose)
    except Exception as e:
        logger.error(f"Failed to generate report: {e}")
        report_manager.add_error(f"Failed to generate report: {e}")
    
    logger.success("Installation completed!")
    logger.info("Your dotfiles have been successfully installed")


def _check_package_status(available_managers: dict, verbose: bool = False):
    """Check status of packages defined in configurations"""
    try:
        # Get configuration manager
        config_manager = get_config_manager()
        
        # Find all configurations
        config_dir = Path(".config")
        if not config_dir.exists():
            logger.warning("No .config directory found")
            return
        
        apps = [d for d in config_dir.iterdir() if d.is_dir()]
        if not apps:
            logger.warning("No configuration directories found")
            return
        
        logger.separator()
        logger.info("📦 Checking individual package status...")
        
        total_packages = 0
        installed_packages = 0
        missing_packages = 0
        
        for app_dir in apps:
            app_name = app_dir.name
            all_packages = config_manager.get_all_packages_for_app(app_name)
            
            if not all_packages:
                continue
            
            logger.info(f"📁 {app_name}")
            
            for manager_name, packages in all_packages.items():
                if not packages:
                    continue
                
                manager = available_managers.get(manager_name)
                if not manager:
                    logger.warning(f"  ⚠ {manager_name}: Not available")
                    continue
                
                logger.info(f"  📋 {manager_name} packages:")
                
                for package in packages:
                    total_packages += 1
                    try:
                        is_installed = manager.is_package_installed(package)
                        if is_installed:
                            installed_packages += 1
                            logger.success(f"    ✓ {package}")
                        else:
                            missing_packages += 1
                            logger.warning(f"    ✗ {package}")
                    except Exception as e:
                        logger.error(f"    ⚠ {package}: Error checking status ({e})")
                        missing_packages += 1
        
        # Check base packages
        base_packages = config_manager.get_base_packages()
        if base_packages:
            logger.info(f"📁 Base system packages")
            
            for manager_name, packages in base_packages.items():
                if not packages:
                    continue
                
                manager = available_managers.get(manager_name)
                if not manager:
                    continue
                
                logger.info(f"  📋 {manager_name} packages:")
                
                for package in packages:
                    total_packages += 1
                    try:
                        is_installed = manager.is_package_installed(package)
                        if is_installed:
                            installed_packages += 1
                            logger.success(f"    ✓ {package}")
                        else:
                            missing_packages += 1
                            logger.warning(f"    ✗ {package}")
                    except Exception as e:
                        logger.error(f"    ⚠ {package}: Error checking status ({e})")
                        missing_packages += 1
        
        # Summary
        if total_packages > 0:
            logger.separator()
            logger.info(f"Package Summary: {total_packages} total packages")
            
            if installed_packages > 0:
                logger.success(f"✓ {installed_packages} packages installed")
            if missing_packages > 0:
                logger.warning(f"✗ {missing_packages} packages missing")
                logger.info("Run 'install' command to install missing packages")
        else:
            logger.info("No packages configured")
    
    except Exception as e:
        logger.error(f"Error checking package status: {e}")


@app.command()
def status(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed information")
):
    """Check status of installed packages and dotfiles symlinks"""
    logger.set_verbose(verbose)
    
    show_welcome()
    
    logger.header("Dotfiles Status", "Checking packages and symlinks")
    
    logger.step("Checking installed packages", 1, 2)
    
    try:
        # Get package registry and show available managers
        package_registry = get_package_registry()
        available_managers = package_registry.get_available_managers()
        
        if available_managers:
            logger.info(f"Available package managers: {', '.join(available_managers.keys())}")
            
            # Show primary manager
            primary_manager = package_registry.get_primary_manager()
            if primary_manager:
                logger.info(f"Primary package manager: {primary_manager.name}")
            
            # Check individual package status
            _check_package_status(available_managers, verbose)
        else:
            logger.warning("No package managers found on system")
    
    except Exception as e:
        logger.error(f"Error checking package managers: {e}")
    
    logger.step("Checking symlink status", 2, 2)
    
    try:
        # Check if .config exists
        config_dir = Path(".config")
        if not config_dir.exists():
            logger.error("No .config directory found!")
            raise typer.Exit(1)
        
        # Get configuration manager
        config_manager = get_config_manager()
        symlink_manager = get_symlink_manager()
        
        # Find all configurations
        apps = [d for d in config_dir.iterdir() if d.is_dir()]
        if not apps:
            logger.warning("No configuration directories found in .config/")
            raise typer.Exit(1)
        
        logger.info(f"Checking {len(apps)} configuration(s): {', '.join([a.name for a in apps])}")
        logger.separator()
        
        total_links = 0
        valid_links = 0
        invalid_links = 0
        missing_links = 0
        
        for app_dir in apps:
            app_name = app_dir.name
            mappings = config_manager.get_mappings_for_app(app_name)
            
            if not mappings:
                logger.warning(f"{app_name}: No mappings found")
                continue
            
            logger.info(f"📁 {app_name} ({len(mappings)} files)")
            
            for mapping in mappings:
                total_links += 1
                
                src_path = config_dir / app_name / mapping['src']
                dest_path = Path(mapping['dest']).expanduser()
                
                status = symlink_manager.get_symlink_status(dest_path)
                
                if not status['exists']:
                    missing_links += 1
                    logger.warning(f"  ✗ {dest_path.name}: Not linked")
                elif not status['is_symlink']:
                    invalid_links += 1
                    logger.error(f"  ⚠ {dest_path.name}: Exists but is not a symlink")
                elif not status['is_valid']:
                    invalid_links += 1
                    logger.error(f"  ✗ {dest_path.name}: Broken symlink")
                elif status['target'] != str(src_path):
                    invalid_links += 1
                    logger.warning(f"  ⚠ {dest_path.name}: Points to different target")
                    if verbose:
                        logger.info(f"    Expected: {src_path}")
                        logger.info(f"    Actual: {status['target']}")
                else:
                    valid_links += 1
                    logger.success(f"  ✓ {dest_path.name}: OK")
        
        # Summary
        logger.separator()
        logger.info(f"Summary: {total_links} total links")
        
        if valid_links > 0:
            logger.success(f"✓ {valid_links} valid symlinks")
        if missing_links > 0:
            logger.warning(f"✗ {missing_links} missing symlinks")
        if invalid_links > 0:
            logger.error(f"⚠ {invalid_links} invalid/broken symlinks")
        
        if total_links == 0:
            logger.warning("No dotfiles mappings found")
        elif valid_links == total_links:
            logger.success("All symlinks are working correctly!")
        else:
            logger.info("Run 'install' command to fix missing or broken symlinks")
    
    except ConfigError as e:
        logger.error(f"Configuration error: {e}")
        raise typer.Exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise typer.Exit(1)


@app.command()
def uninstall(
    restore_backup: bool = typer.Option(True, "--restore-backup", help="Restore backed up files"),
    dry_run: bool = typer.Option(False, "--dry-run", "-d", help="Simulate uninstall without applying changes"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed output")
):
    """Remove dotfiles symlinks and optionally restore backups"""
    logger.set_verbose(verbose)
    
    # Initialize report manager
    report_manager = get_report_manager()
    report_manager.start_operation("uninstall", dry_run)
    
    show_welcome()
    
    if dry_run:
        logger.warning("DRY RUN MODE - No changes will be made")
    
    logger.header("Dotfiles Uninstall", "Removing symlinks and restoring backups")
    
    # Initialize hook manager
    try:
        hook_manager = get_hook_manager(dry_run=dry_run)
    except HookError as e:
        logger.warning(f"Hook system unavailable: {e}")
        hook_manager = None
    
    # Run pre-uninstall hooks
    if hook_manager:
        logger.step("Running pre-uninstall hooks", 0, 2)
        try:
            success, stats = hook_manager.execute_hooks_with_stats('pre_uninstall')
            report_manager.track_hook_execution('pre_uninstall', **stats)
            if not success and not dry_run:
                report_manager.add_error("Pre-uninstall hooks failed")
                raise typer.Exit(1)
        except HookError as e:
            logger.error(f"Pre-uninstall hook failed: {e}")
            report_manager.add_error(f"Pre-uninstall hook failed: {e}")
            if not dry_run:
                raise typer.Exit(1)
    
    try:
        # Check if .config exists
        config_dir = Path(".config")
        if not config_dir.exists():
            logger.error("No .config directory found!")
            raise typer.Exit(1)
        
        # Get configuration manager
        config_manager = get_config_manager()
        symlink_manager = get_symlink_manager(dry_run=dry_run)
        
        # Find all configurations
        apps = [d for d in config_dir.iterdir() if d.is_dir()]
        if not apps:
            logger.warning("No configuration directories found in .config/")
            raise typer.Exit(1)
        
        logger.info(f"Processing {len(apps)} configuration(s): {', '.join([a.name for a in apps])}")
        logger.step("Removing symlinks", 1, 2)
        
        if not restore_backup:
            logger.warning("Backup restoration is disabled - original files will be lost!")
        
        success_count = 0
        total_count = 0
        
        for app_dir in apps:
            app_name = app_dir.name
            mappings = config_manager.get_mappings_for_app(app_name)
            
            if not mappings:
                logger.warning(f"No mappings found for {app_name}")
                continue
            
            logger.info(f"Processing {app_name}...")
            
            for mapping in mappings:
                total_count += 1
                
                dest_path = Path(mapping['dest']).expanduser()
                
                # Check if symlink exists
                if not dest_path.exists() and not dest_path.is_symlink():
                    logger.info(f"  {dest_path.name}: Already removed")
                    report_manager.track_symlink_creation(True, skipped=True)  # Track as successful removal
                    success_count += 1
                    continue
                
                if not dest_path.is_symlink():
                    logger.warning(f"  {dest_path.name}: Not a symlink, skipping")
                    report_manager.track_symlink_creation(False, skipped=True)
                    continue
                
                # Remove symlink
                success = symlink_manager.remove_symlink(dest_path, restore_backup=restore_backup)
                report_manager.track_symlink_creation(success, backed_up=restore_backup and success)
                
                if success:
                    success_count += 1
                    if restore_backup:
                        logger.success(f"  ✓ {dest_path.name}: Removed and restored")
                    else:
                        logger.success(f"  ✓ {dest_path.name}: Removed")
                else:
                    logger.error(f"  ✗ {dest_path.name}: Failed to remove")
        
        # Summary
        logger.separator()
        if total_count == 0:
            logger.warning("No symlinks found to remove")
        elif success_count == total_count:
            logger.success(f"Successfully removed all {total_count} symlinks!")
        else:
            logger.warning(f"Removed {success_count}/{total_count} symlinks")
        
        if restore_backup:
            logger.info("Original files have been restored from backups")
        else:
            logger.warning("Original files were NOT restored (backup restoration disabled)")
        
        logger.info("Note: This does NOT uninstall packages (too dangerous)")
        logger.info("Packages must be removed manually if desired")
        
        if dry_run:
            logger.info("This was a dry run - no actual changes were made")
    
    except ConfigError as e:
        logger.error(f"Configuration error: {e}")
        report_manager.add_error(f"Configuration error: {e}")
        raise typer.Exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        report_manager.add_error(f"Unexpected error: {e}")
        raise typer.Exit(1)
    
    # Run post-uninstall hooks
    if hook_manager:
        logger.step("Running post-uninstall hooks", 2, 2)
        try:
            success, stats = hook_manager.execute_hooks_with_stats('post_uninstall')
            report_manager.track_hook_execution('post_uninstall', **stats)
        except HookError as e:
            logger.warning(f"Post-uninstall hook failed: {e}")
            report_manager.add_warning(f"Post-uninstall hook failed: {e}")
    
    # Generate and display final report
    logger.separator()
    logger.info("Generating uninstall report...")
    try:
        report = generate_installation_report("uninstall", dry_run)
        display_operation_summary(report, detailed=verbose)
    except Exception as e:
        logger.error(f"Failed to generate report: {e}")
        report_manager.add_error(f"Failed to generate report: {e}")
    
    logger.success("Uninstall completed!")
    logger.info("Your dotfiles have been successfully removed")


@app.command()
def reports(
    limit: int = typer.Option(10, "--limit", "-l", help="Number of recent reports to show"),
    detailed: bool = typer.Option(False, "--detailed", "-d", help="Show detailed report information")
):
    """Show recent installation/uninstallation reports"""
    logger.set_verbose(detailed)
    
    show_welcome()
    
    logger.header("Installation Reports", "Recent dotfiles operations")
    
    try:
        report_manager = get_report_manager()
        report_files = report_manager.get_reports_history(limit)
        
        if not report_files:
            logger.warning("No reports found")
            logger.info("Reports are generated after install/uninstall operations")
            return
        
        logger.info(f"Found {len(report_files)} recent report(s)")
        logger.separator()
        
        for i, report_file in enumerate(report_files, 1):
            try:
                report = report_manager.load_report(report_file)
                
                # Show summary for each report
                operation_text = "INSTALAÇÃO" if report.operation == "install" else "DESINSTALAÇÃO"
                status_icon = "✅" if report.success else "❌"
                dry_run_text = " (DRY RUN)" if report.dry_run else ""
                
                timestamp = datetime.fromisoformat(report.timestamp)
                date_str = timestamp.strftime('%d/%m/%Y %H:%M:%S')
                
                logger.info(f"{i}. {status_icon} {operation_text}{dry_run_text} - {date_str}")
                logger.info(f"   Duração: {report.duration:.2f}s")
                
                if report.symlink_stats.total_links > 0:
                    logger.info(f"   Symlinks: {report.symlink_stats.successful_links}/{report.symlink_stats.total_links}")
                
                if report.hook_stats.total_hooks > 0:
                    logger.info(f"   Hooks: {report.hook_stats.executed_hooks}/{report.hook_stats.total_hooks}")
                
                if report.errors:
                    logger.info(f"   Erros: {len(report.errors)}")
                
                if report.warnings:
                    logger.info(f"   Avisos: {len(report.warnings)}")
                
                if detailed:
                    logger.info(f"   Arquivo: {report_file}")
                
                logger.info("")  # Empty line between reports
                
            except Exception as e:
                logger.error(f"Failed to load report {report_file.name}: {e}")
        
        logger.info(f"Reports are stored in: {report_manager.report_dir}")
        
    except Exception as e:
        logger.error(f"Failed to list reports: {e}")
        raise typer.Exit(1)


@app.command()
def check(
    packages: Optional[list[str]] = typer.Argument(None, help="Specific packages to check (optional)"),
    manager: Optional[str] = typer.Option(None, "--manager", "-m", help="Package manager to use (pacman, apt, yay, flatpak, brew)"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed information")
):
    """Check if specific packages are installed"""
    logger.set_verbose(verbose)
    
    show_welcome()
    
    logger.header("Package Check", "Verifying package installation status")
    
    try:
        # Get package registry and available managers
        package_registry = get_package_registry()
        available_managers = package_registry.get_available_managers()
        
        if not available_managers:
            logger.error("No package managers found on system")
            raise typer.Exit(1)
        
        # If specific manager requested, check if it's available
        if manager:
            if manager not in available_managers:
                logger.error(f"Package manager '{manager}' not available")
                logger.info(f"Available managers: {', '.join(available_managers.keys())}")
                raise typer.Exit(1)
            target_managers = {manager: available_managers[manager]}
        else:
            target_managers = available_managers
        
        # If specific packages provided, check them
        if packages:
            logger.info(f"Checking {len(packages)} specific package(s)...")
            _check_specific_packages(packages, target_managers, verbose)
        else:
            # Check all configured packages
            logger.info("Checking all configured packages...")
            _check_package_status(target_managers, verbose)
        
    except Exception as e:
        logger.error(f"Package check failed: {e}")
        raise typer.Exit(1)


def _check_specific_packages(packages: list[str], managers: dict, verbose: bool = False):
    """Check specific packages across given managers"""
    logger.separator()
    
    total_checks = 0
    found_packages = 0
    
    for package in packages:
        logger.info(f"🔍 Checking package: {package}")
        
        package_found = False
        
        for manager_name, manager in managers.items():
            total_checks += 1
            
            try:
                is_installed = manager.is_package_installed(package)
                if is_installed:
                    logger.success(f"  ✓ Found in {manager_name}")
                    package_found = True
                    if not verbose:  # If not verbose, stop at first match
                        break
                else:
                    if verbose:
                        logger.warning(f"  ✗ Not found in {manager_name}")
            except Exception as e:
                logger.error(f"  ⚠ Error checking {manager_name}: {e}")
        
        if package_found:
            found_packages += 1
        else:
            logger.warning(f"  Package '{package}' not found in any manager")
    
    # Summary
    logger.separator()
    logger.info(f"Check Summary: {len(packages)} package(s) checked")
    
    if found_packages > 0:
        logger.success(f"✓ {found_packages} packages found")
    
    missing_packages = len(packages) - found_packages
    if missing_packages > 0:
        logger.warning(f"✗ {missing_packages} packages missing")


@app.callback()
def main(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose output globally")
):
    """
    Dotfiles Setup - Automated dotfiles management
    
    Manages local dotfiles by installing required packages and creating symlinks.
    """
    if verbose:
        logger.set_verbose(True)


if __name__ == "__main__":
    app()