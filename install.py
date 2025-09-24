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
    for app_dir in apps:
        if dry_run:
            logger.info(f"Would create symlinks for {app_dir.name}")
        else:
            logger.warning(f"Symlink creation not yet implemented for {app_dir.name}")
    
    if dry_run:
        logger.success("Dry run completed successfully")
    else:
        logger.warning("Installation logic not yet fully implemented")


@app.command()
def status():
    """Check status of installed packages and dotfiles symlinks"""
    show_welcome()
    
    logger.header("Dotfiles Status", "Checking packages and symlinks")
    
    logger.step("Checking installed packages", 1, 2)
    logger.warning("Package status checking not yet implemented")
    
    logger.step("Checking symlink status", 2, 2)
    logger.warning("Symlink status checking not yet implemented")
    
    logger.info("This will show:")
    logger.info("- Which packages are installed")
    logger.info("- Which dotfiles are linked and their status")
    logger.info("- Any missing or broken links")


@app.command()
def uninstall(
    restore_backup: bool = typer.Option(True, "--restore-backup", help="Restore backed up files"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed output")
):
    """Remove dotfiles symlinks and optionally restore backups"""
    logger.set_verbose(verbose)
    
    show_welcome()
    
    logger.header("Dotfiles Uninstall", "Removing symlinks and restoring backups")
    
    logger.warning("Uninstall logic not yet implemented")
    
    if restore_backup:
        logger.info("Would restore backed up files")
    
    logger.info("Note: This will NOT uninstall packages (too dangerous)")
    logger.info("Packages must be removed manually if desired")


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