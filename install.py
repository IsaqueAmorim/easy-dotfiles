#!/usr/bin/env python3
"""
Dotfiles Setup - Sistema automatizado de gerenciamento de dotfiles
"""

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import box

from utils.distro import DistroDetector
from utils import logger

console = Console()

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

def main():
    show_welcome()
    
    # Demonstrate logging system
    logger.header("System Check", "Verifying environment and dependencies")
    
    logger.info("Starting dotfiles setup system...")
    logger.step("Checking system compatibility", 1, 4)
    logger.success("System detection completed")
    
    logger.step("Validating dependencies", 2, 4)
    logger.info("All required packages are available")
    
    logger.step("Preparing installation environment", 3, 4)
    logger.warning("Development mode: Some features not yet implemented")
    
    logger.step("Ready for dotfiles installation", 4, 4)
    logger.success("System is ready!")
    
    logger.separator()
    logger.info("Use --help for available commands")
    logger.debug("Debug mode is enabled")

if __name__ == "__main__":
    main()