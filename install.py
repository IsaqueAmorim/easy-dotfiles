#!/usr/bin/env python3
"""
Dotfiles Setup - Automated dotfiles management system
"""

import typer
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import box

from utils.distro import DistroDetector
from utils.config import get_config_manager, ConfigError
from utils.symlinks import get_symlink_manager, SymlinkError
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
            
            # Show available package managers
            available_managers = config_manager.get_available_package_managers()
            logger.info(f"Available package managers: {', '.join(available_managers)}")
    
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
    
    # Phase 1: Package installation
    if not skip_packages:
        logger.step("Installing required packages", 1, 3)
        if dry_run:
            logger.info("Would install packages for detected applications")
        else:
            logger.warning("Package installation not yet implemented")
    else:
        logger.info("Skipping package installation")
    
    # Phase 2: Backup existing files
    logger.step("Creating backups of existing files", 2, 3)
    if dry_run:
        logger.info("Would create backups of existing dotfiles")
    else:
        logger.warning("Backup system not yet implemented")
    
    # Phase 3: Create symlinks
    logger.step("Creating symlinks", 3, 3)
    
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
                    continue
                
                # Create symlink
                if symlink_manager.create_symlink(
                    src=src_path,
                    dest=dest_path,
                    backup=not force,  # Don't backup if force is enabled
                    force=force
                ):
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


@app.command()
def status(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed information")
):
    """Check status of installed packages and dotfiles symlinks"""
    logger.set_verbose(verbose)
    
    show_welcome()
    
    logger.header("Dotfiles Status", "Checking packages and symlinks")
    
    logger.step("Checking installed packages", 1, 2)
    logger.warning("Package status checking not yet implemented")
    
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
    
    show_welcome()
    
    if dry_run:
        logger.warning("DRY RUN MODE - No changes will be made")
    
    logger.header("Dotfiles Uninstall", "Removing symlinks and restoring backups")
    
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
                    success_count += 1
                    continue
                
                if not dest_path.is_symlink():
                    logger.warning(f"  {dest_path.name}: Not a symlink, skipping")
                    continue
                
                # Remove symlink
                if symlink_manager.remove_symlink(dest_path, restore_backup=restore_backup):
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
        raise typer.Exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise typer.Exit(1)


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