"""
Linux distribution detection module
"""

import os
import subprocess
from pathlib import Path
from typing import Dict, Optional


class DistroDetector:
    """Detects Linux distribution and version"""
    
    SUPPORTED_DISTROS = ["arch", "ubuntu"]
    
    def __init__(self):
        self._distro_info = None
    
    def detect(self) -> str:
        """
        Detect the current Linux distribution
        
        Returns:
            str: Distribution name ("arch", "ubuntu", "unknown")
        """
        if self._distro_info is None:
            self._distro_info = self._detect_distro()
        
        return self._distro_info.get("id", "unknown")
    
    def get_version(self) -> str:
        """
        Get distribution version
        
        Returns:
            str: Version string or "unknown"
        """
        if self._distro_info is None:
            self._distro_info = self._detect_distro()
        
        return self._distro_info.get("version", "unknown")
    
    def get_details(self) -> Dict[str, str]:
        """
        Get detailed distribution information
        
        Returns:
            dict: Complete distribution information
        """
        if self._distro_info is None:
            self._distro_info = self._detect_distro()
        
        return self._distro_info.copy()
    
    def is_supported(self) -> bool:
        """
        Check if current distribution is supported
        
        Returns:
            bool: True if supported, False otherwise
        """
        return self.detect() in self.SUPPORTED_DISTROS
    
    def _detect_distro(self) -> Dict[str, str]:
        """Internal method to detect distribution"""
        
        # Method 1: Try /etc/os-release (standard)
        info = self._read_os_release()
        if info:
            return info
        
        # Method 2: Try specific release files
        info = self._check_release_files()
        if info:
            return info
        
        # Method 3: Try lsb_release command
        info = self._try_lsb_release()
        if info:
            return info
        
        # Fallback: unknown
        return {
            "id": "unknown",
            "name": "Unknown Linux",
            "version": "unknown"
        }
    
    def _read_os_release(self) -> Optional[Dict[str, str]]:
        """Read /etc/os-release file"""
        os_release_path = Path("/etc/os-release")
        
        if not os_release_path.exists():
            return None
        
        try:
            with open(os_release_path, 'r') as f:
                lines = f.readlines()
            
            data = {}
            for line in lines:
                line = line.strip()
                if '=' in line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    # Remove quotes
                    value = value.strip('"\'')
                    data[key] = value
            
            # Normalize distribution ID
            distro_id = data.get('ID', '').lower()
            if distro_id in ['arch', 'archlinux']:
                distro_id = 'arch'
            elif distro_id in ['ubuntu']:
                distro_id = 'ubuntu'
            elif 'arch' in distro_id:  # Manjaro, etc.
                distro_id = 'arch'
            elif 'ubuntu' in data.get('ID_LIKE', '').lower():  # Pop!_OS, Mint, etc.
                distro_id = 'ubuntu'
            
            return {
                "id": distro_id,
                "name": data.get('NAME', 'Unknown'),
                "version": data.get('VERSION_ID', data.get('VERSION', 'unknown'))
            }
            
        except Exception:
            return None
    
    def _check_release_files(self) -> Optional[Dict[str, str]]:
        """Check for distribution-specific release files"""
        
        # Check for Arch Linux
        if Path("/etc/arch-release").exists():
            return {
                "id": "arch",
                "name": "Arch Linux",
                "version": "rolling"
            }
        
        # Check for Ubuntu/Debian
        lsb_release_path = Path("/etc/lsb-release")
        if lsb_release_path.exists():
            try:
                with open(lsb_release_path, 'r') as f:
                    content = f.read()
                
                if 'Ubuntu' in content:
                    return {
                        "id": "ubuntu",
                        "name": "Ubuntu",
                        "version": "unknown"
                    }
            except Exception:
                pass
        
        return None
    
    def _try_lsb_release(self) -> Optional[Dict[str, str]]:
        """Try lsb_release command if available"""
        try:
            result = subprocess.run(
                ['lsb_release', '-si'], 
                capture_output=True, 
                text=True, 
                timeout=5
            )
            
            if result.returncode == 0:
                distro_name = result.stdout.strip().lower()
                
                if 'arch' in distro_name:
                    return {
                        "id": "arch",
                        "name": "Arch Linux",
                        "version": "rolling"
                    }
                elif 'ubuntu' in distro_name:
                    return {
                        "id": "ubuntu", 
                        "name": "Ubuntu",
                        "version": "unknown"
                    }
            
        except Exception:
            pass
        
        return None


# Convenience function
def detect_distro() -> str:
    """
    Quick function to detect distribution
    
    Returns:
        str: Distribution ID
    """
    detector = DistroDetector()
    return detector.detect()