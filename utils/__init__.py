"""
Utilities for dotfiles setup system
"""

from .distro import DistroDetector, detect_distro
from .logger import Logger, get_logger, set_verbose
from . import logger

__all__ = [
    'DistroDetector', 'detect_distro',
    'Logger', 'get_logger', 'set_verbose', 'logger'
]