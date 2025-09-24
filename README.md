# Dotfiles Setup

Automated system for managing dotfiles on Linux with beautiful interface and smart distribution detection.

## Features

- 🚀 **Automated Installation** - Clone and setup dotfiles with one command
- 🔒 **Safe Backup System** - Automatic backup before any changes
- 🎯 **Multi-Distribution Support** - Arch Linux and Ubuntu (+ derivatives)
- ⚡ **Modern Interface** - Colorful terminal output with rich
- 🔍 **Smart Detection** - Automatic Linux distribution detection
- � **Colorful Logging** - Beautiful logs with timestamps and icons
- �🛡️ **Dry-run Mode** - Simulate installation without applying changes

## Supported Distributions

- **Arch Linux** (including Manjaro, EndeavourOS, etc.)
- **Ubuntu** (including Pop!\_OS, Linux Mint, etc.)

## Supported Package Managers

- `pacman` (Arch Linux)
- `apt` (Ubuntu/Debian)
- `yay` (AUR Helper)
- `flatpak`
- `brew`

## Installation

```bash
git clone <this-repo>
cd dotfiles-setup
pip install -r requirements.txt
python install.py
```

## Usage

### Command Line Interface

```bash
# Show help and available commands
python install.py --help

# Show system information and available dotfiles
python install.py info

# Install packages and create symlinks (dry-run mode)
python install.py install --dry-run

# Install with verbose output
python install.py install --verbose

# Skip package installation, only create symlinks
python install.py install --skip-packages

# Check status of installed packages and symlinks
python install.py status

# Remove symlinks and restore backups
python install.py uninstall
```

### Expected Project Structure

```
your-dotfiles-project/
├── .config/                    # Your dotfiles directory
│   ├── nvim/                  # Neovim configuration
│   ├── zsh/                   # Zsh configuration
│   ├── tmux/                  # Tmux configuration
│   └── git/                   # Git configuration
├── dotfiles-setup/            # This management system
│   ├── install.py             # CLI entry point
│   └── utils/                 # System modules
```

### Using the Logger Module

```python
from utils.logger import Logger, info, success, warning, error

# Basic logging
info("Starting installation process")
success("Configuration file loaded successfully")
warning("Some packages not found, skipping")
error("Failed to create symlink")

# With custom logger
logger = Logger(verbose=True)
logger.debug("Debug information")
logger.step("Installing packages", 2, 5)
logger.header("System Configuration", "Setting up environment")
```

## Project Structure

```
dotfiles-setup/
├── install.py              # Main CLI entry point
├── requirements.txt         # Python dependencies
├── utils/                   # Utility modules
│   ├── __init__.py
│   ├── distro.py           # Distribution detection
│   └── logger.py           # Colorful logging system
├── configs/                 # Distribution-specific configs
├── scripts/                 # Custom hooks
│   ├── arch/               # Arch Linux hooks
│   └── ubuntu/             # Ubuntu hooks
└── README.md
```

## Development Status

- ✅ Project structure
- ✅ Dependencies system
- ✅ Distribution detection
- ✅ Colorful logging system
- ✅ CLI interface with typer
- 🚧 YAML configuration
- 🚧 Backup system
- 🚧 Symlink management
- 🚧 Package managers
- 🚧 Extensible hooks
- 🚧 Final reporting

## Current Implementation

### ✅ Completed Components

#### Distribution Detection (`utils/distro.py`)

- Automatic detection of Arch Linux and Ubuntu (including derivatives)
- Multiple detection methods: `/etc/os-release`, specific files, `lsb_release`
- Support for Manjaro, EndeavourOS, Pop!\_OS, Linux Mint, etc.
- Graceful fallback for unknown distributions

#### Colorful Logging System (`utils/logger.py`)

- 5 log levels with unique colors and icons:
  - 🔍 **DEBUG** - Development information (verbose mode only)
  - ℹ️ **INFO** - General information (blue)
  - ✅ **SUCCESS** - Successful operations (green)
  - ⚠️ **WARNING** - Important warnings (yellow)
  - ❌ **ERROR** - Critical errors (red)
- Automatic timestamps
- Headers and separators for organized output
- Step-by-step progress tracking
- Verbose mode support

#### Command Line Interface (`install.py`)

- **4 main commands** with professional help system:
  - `info` - Show system information and available dotfiles
  - `install` - Install packages and create symlinks (with dry-run)
  - `status` - Check installation status
  - `uninstall` - Remove symlinks and restore backups
- **Multiple options:** `--verbose`, `--dry-run`, `--skip-packages`, `--force`
- **Automatic detection** of `.config` directory and available configurations
- **3-phase installation:** packages → backup → symlinks
- **Built with typer** for modern CLI experience

## Testing Current Components

### Test Distribution Detection

```bash
python -c "from utils.distro import DistroDetector; d = DistroDetector(); print(f'Distro: {d.detect()}'); print(f'Details: {d.get_details()}'); print(f'Supported: {d.is_supported()}')"
```

### Test Logging System

```bash
# Test all log levels
python -c "from utils.logger import info, success, warning, error, debug; info('Info message'); success('Success!'); warning('Warning message'); error('Error message')"

# Test with verbose mode (shows debug messages)
python -c "from utils.logger import set_verbose, debug, info; set_verbose(True); debug('Debug message visible'); info('Regular info')"
```

### Test CLI Interface

```bash
# Show all available commands
python install.py --help

# Show system information
python install.py info

# Test installation in dry-run mode
python install.py install --dry-run --verbose

# Check status
python install.py status
```

## How It Works

### Current Workflow

1. **Detection Phase:** Automatically detects your Linux distribution
2. **Discovery Phase:** Scans `.config/` directory for available dotfiles
3. **Planning Phase:** Shows what will be installed (in dry-run mode)
4. **Installation Phase (Future):**
   - Install required packages via distribution package manager
   - Create backups of existing dotfiles
   - Create symlinks from `.config/` to system locations

### Supported Apps (Planned)

- **nvim** → `~/.config/nvim/`
- **zsh** → `~/.zshrc`, `~/.zshenv`
- **tmux** → `~/.tmux.conf`
- **git** → `~/.gitconfig`
- And more based on your `.config/` contents

## Contributing

This project is in active development. Feel free to contribute!

### Next Steps

1. CLI interface with typer
2. YAML configuration system
3. Backup functionality
4. Repository cloning
5. Symlink management
