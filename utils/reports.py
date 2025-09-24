#!/usr/bin/env python3
"""
Report system for dotfiles installation/uninstallation
Provides detailed statistics and summaries
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

from . import logger
from .distro import DistroDetector


@dataclass
class PackageStats:
    """Statistics for package installation"""
    total_managers: int = 0
    available_managers: int = 0
    installed_apps: int = 0
    total_apps: int = 0
    base_packages_success: bool = False
    failed_packages: List[str] = None
    
    def __post_init__(self):
        if self.failed_packages is None:
            self.failed_packages = []


@dataclass
class SymlinkStats:
    """Statistics for symlink creation"""
    total_links: int = 0
    successful_links: int = 0
    failed_links: int = 0
    backed_up_files: int = 0
    overwritten_files: int = 0
    skipped_links: int = 0
    
    @property
    def success_rate(self) -> float:
        if self.total_links == 0:
            return 0.0
        return (self.successful_links / self.total_links) * 100


@dataclass
class HookStats:
    """Statistics for hook execution"""
    total_hooks: int = 0
    executed_hooks: int = 0
    skipped_hooks: int = 0
    failed_hooks: int = 0
    disabled_hooks: int = 0
    hook_types_executed: List[str] = None
    
    def __post_init__(self):
        if self.hook_types_executed is None:
            self.hook_types_executed = []
    
    @property
    def success_rate(self) -> float:
        if self.executed_hooks == 0:
            return 0.0
        return ((self.executed_hooks - self.failed_hooks) / self.executed_hooks) * 100


@dataclass
class InstallationReport:
    """Complete installation report"""
    timestamp: str
    operation: str  # 'install' or 'uninstall'
    dry_run: bool
    duration: float
    system_info: Dict[str, Any]
    package_stats: PackageStats
    symlink_stats: SymlinkStats
    hook_stats: HookStats
    success: bool
    errors: List[str] = None
    warnings: List[str] = None
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []


class ReportManager:
    """Manages installation/uninstallation reports"""
    
    def __init__(self):
        self.console = Console()
        self.distro_detector = DistroDetector()
        self.report_dir = Path.home() / ".dotfiles-reports"
        self.report_dir.mkdir(exist_ok=True)
        
        # Statistics tracking
        self.start_time: Optional[datetime] = None
        self.package_stats = PackageStats()
        self.symlink_stats = SymlinkStats()
        self.hook_stats = HookStats()
        self.errors: List[str] = []
        self.warnings: List[str] = []
    
    def start_operation(self, operation: str, dry_run: bool = False):
        """Start tracking an operation"""
        self.start_time = datetime.now()
        self.operation = operation
        self.dry_run = dry_run
        logger.debug(f"Started tracking {operation} operation")
    
    def track_package_manager(self, total_managers: int, available_managers: int):
        """Track package manager statistics"""
        self.package_stats.total_managers = total_managers
        self.package_stats.available_managers = available_managers
    
    def track_package_installation(self, app_name: str, success: bool):
        """Track package installation for an app"""
        self.package_stats.total_apps += 1
        if success:
            self.package_stats.installed_apps += 1
        else:
            self.package_stats.failed_packages.append(app_name)
    
    def track_base_packages(self, success: bool):
        """Track base package installation"""
        self.package_stats.base_packages_success = success
    
    def track_symlink_creation(self, success: bool, backed_up: bool = False, 
                             overwritten: bool = False, skipped: bool = False):
        """Track symlink creation"""
        self.symlink_stats.total_links += 1
        
        if success:
            self.symlink_stats.successful_links += 1
        else:
            self.symlink_stats.failed_links += 1
        
        if backed_up:
            self.symlink_stats.backed_up_files += 1
        if overwritten:
            self.symlink_stats.overwritten_files += 1
        if skipped:
            self.symlink_stats.skipped_links += 1
    
    def track_hook_execution(self, hook_type: str, total: int, executed: int, 
                           failed: int = 0, skipped: int = 0, disabled: int = 0):
        """Track hook execution statistics"""
        self.hook_stats.total_hooks += total
        self.hook_stats.executed_hooks += executed
        self.hook_stats.failed_hooks += failed
        self.hook_stats.skipped_hooks += skipped
        self.hook_stats.disabled_hooks += disabled
        
        if executed > 0 and hook_type not in self.hook_stats.hook_types_executed:
            self.hook_stats.hook_types_executed.append(hook_type)
    
    def add_error(self, error: str):
        """Add an error to the report"""
        self.errors.append(error)
        logger.debug(f"Added error to report: {error}")
    
    def add_warning(self, warning: str):
        """Add a warning to the report"""
        self.warnings.append(warning)
        logger.debug(f"Added warning to report: {warning}")
    
    def _get_system_info(self) -> Dict[str, Any]:
        """Get system information for the report"""
        return {
            "distribution": self.distro_detector.detect(),
            "version": self.distro_detector.get_version(),
            "supported": self.distro_detector.is_supported(),
            "python_version": f"{__import__('sys').version_info.major}.{__import__('sys').version_info.minor}.{__import__('sys').version_info.micro}",
            "platform": __import__('platform').system(),
        }
    
    def generate_report(self) -> InstallationReport:
        """Generate the final installation report"""
        if not self.start_time:
            raise ValueError("Operation not started - call start_operation() first")
        
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds()
        
        # Determine overall success
        success = (
            self.symlink_stats.failed_links == 0 and
            self.hook_stats.failed_hooks == 0 and
            len(self.errors) == 0
        )
        
        report = InstallationReport(
            timestamp=end_time.isoformat(),
            operation=self.operation,
            dry_run=self.dry_run,
            duration=duration,
            system_info=self._get_system_info(),
            package_stats=self.package_stats,
            symlink_stats=self.symlink_stats,
            hook_stats=self.hook_stats,
            success=success,
            errors=self.errors.copy(),
            warnings=self.warnings.copy()
        )
        
        return report
    
    def save_report(self, report: InstallationReport) -> Path:
        """Save report to JSON file"""
        timestamp = datetime.fromisoformat(report.timestamp)
        filename = f"{report.operation}_{timestamp.strftime('%Y%m%d_%H%M%S')}.json"
        report_file = self.report_dir / filename
        
        # Convert dataclass to dict for JSON serialization
        report_dict = asdict(report)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_dict, f, indent=2, ensure_ascii=False)
        
        logger.debug(f"Report saved to {report_file}")
        return report_file
    
    def display_summary_report(self, report: InstallationReport):
        """Display a beautiful summary report in the terminal"""
        # Header
        operation_text = "INSTALAÇÃO" if report.operation == "install" else "DESINSTALAÇÃO"
        status_text = "✅ SUCESSO" if report.success else "❌ FALHOU"
        
        if report.dry_run:
            operation_text += " (DRY RUN)"
        
        header = f"{operation_text} CONCLUÍDA - {status_text}"
        
        # Create main panel
        content = []
        
        # System Info
        content.append(f"🖥️  Sistema: {report.system_info['distribution']} {report.system_info['version']}")
        content.append(f"⏱️  Duração: {report.duration:.2f}s")
        content.append(f"📅 Data: {datetime.fromisoformat(report.timestamp).strftime('%d/%m/%Y %H:%M:%S')}")
        content.append("")
        
        # Package Statistics
        if report.operation == "install" and report.package_stats.total_apps > 0:
            content.append("📦 PACOTES:")
            content.append(f"   ✅ Apps instalados: {report.package_stats.installed_apps}/{report.package_stats.total_apps}")
            content.append(f"   🛠️  Gerenciadores: {report.package_stats.available_managers}/{report.package_stats.total_managers}")
            
            if report.package_stats.base_packages_success:
                content.append("   ✅ Pacotes base: Instalados")
            else:
                content.append("   ❌ Pacotes base: Falhou")
            
            if report.package_stats.failed_packages:
                content.append(f"   ⚠️  Falhas: {', '.join(report.package_stats.failed_packages)}")
            content.append("")
        
        # Symlink Statistics
        if report.symlink_stats.total_links > 0:
            content.append("🔗 SYMLINKS:")
            content.append(f"   ✅ Criados: {report.symlink_stats.successful_links}/{report.symlink_stats.total_links}")
            content.append(f"   📈 Taxa sucesso: {report.symlink_stats.success_rate:.1f}%")
            
            if report.symlink_stats.backed_up_files > 0:
                content.append(f"   💾 Backups: {report.symlink_stats.backed_up_files}")
            if report.symlink_stats.overwritten_files > 0:
                content.append(f"   ♻️  Sobrescritos: {report.symlink_stats.overwritten_files}")
            if report.symlink_stats.failed_links > 0:
                content.append(f"   ❌ Falhas: {report.symlink_stats.failed_links}")
            content.append("")
        
        # Hook Statistics
        if report.hook_stats.total_hooks > 0:
            content.append("🎣 HOOKS:")
            content.append(f"   ✅ Executados: {report.hook_stats.executed_hooks}/{report.hook_stats.total_hooks}")
            content.append(f"   📈 Taxa sucesso: {report.hook_stats.success_rate:.1f}%")
            
            if report.hook_stats.hook_types_executed:
                content.append(f"   🔄 Tipos: {', '.join(report.hook_stats.hook_types_executed)}")
            if report.hook_stats.disabled_hooks > 0:
                content.append(f"   ⏸️  Desabilitados: {report.hook_stats.disabled_hooks}")
            if report.hook_stats.failed_hooks > 0:
                content.append(f"   ❌ Falhas: {report.hook_stats.failed_hooks}")
            content.append("")
        
        # Errors and Warnings
        if report.errors:
            content.append("❌ ERROS:")
            for error in report.errors:
                content.append(f"   • {error}")
            content.append("")
        
        if report.warnings:
            content.append("⚠️  AVISOS:")
            for warning in report.warnings:
                content.append(f"   • {warning}")
            content.append("")
        
        # Footer
        if report.dry_run:
            content.append("ℹ️  Este foi um DRY RUN - nenhuma alteração foi aplicada")
        else:
            content.append("✨ Operação concluída com sucesso!")
        
        # Display the panel
        panel = Panel(
            "\n".join(content),
            title=f"📊 {header}",
            border_style="green" if report.success else "red",
            box=box.ROUNDED
        )
        
        self.console.print()
        self.console.print(panel)
        self.console.print()
    
    def display_detailed_report(self, report: InstallationReport):
        """Display a detailed tabular report"""
        # Create statistics table
        table = Table(title="📊 Estatísticas Detalhadas", box=box.ROUNDED)
        table.add_column("Categoria", style="cyan", width=15)
        table.add_column("Métrica", style="white", width=20)
        table.add_column("Valor", style="green", width=15)
        table.add_column("Status", style="bold", width=10)
        
        # System info
        table.add_row("Sistema", "Distribuição", report.system_info['distribution'], "ℹ️")
        table.add_row("", "Versão", report.system_info['version'], "ℹ️")
        table.add_row("", "Suportado", "Sim" if report.system_info['supported'] else "Não", 
                     "✅" if report.system_info['supported'] else "⚠️")
        
        # Operation info
        table.add_row("Operação", "Tipo", report.operation, "ℹ️")
        table.add_row("", "Modo", "Dry Run" if report.dry_run else "Real", "ℹ️")
        table.add_row("", "Duração", f"{report.duration:.2f}s", "ℹ️")
        
        # Package stats
        if report.package_stats.total_apps > 0:
            table.add_row("Pacotes", "Total Apps", str(report.package_stats.total_apps), "ℹ️")
            table.add_row("", "Apps Instalados", str(report.package_stats.installed_apps), 
                         "✅" if report.package_stats.installed_apps == report.package_stats.total_apps else "⚠️")
            table.add_row("", "Gerenciadores", f"{report.package_stats.available_managers}/{report.package_stats.total_managers}", 
                         "✅" if report.package_stats.available_managers > 0 else "❌")
        
        # Symlink stats
        if report.symlink_stats.total_links > 0:
            table.add_row("Symlinks", "Total", str(report.symlink_stats.total_links), "ℹ️")
            table.add_row("", "Sucessos", str(report.symlink_stats.successful_links), 
                         "✅" if report.symlink_stats.failed_links == 0 else "⚠️")
            table.add_row("", "Taxa Sucesso", f"{report.symlink_stats.success_rate:.1f}%", 
                         "✅" if report.symlink_stats.success_rate >= 100 else "⚠️")
            table.add_row("", "Backups", str(report.symlink_stats.backed_up_files), "ℹ️")
        
        # Hook stats
        if report.hook_stats.total_hooks > 0:
            table.add_row("Hooks", "Total", str(report.hook_stats.total_hooks), "ℹ️")
            table.add_row("", "Executados", str(report.hook_stats.executed_hooks), 
                         "✅" if report.hook_stats.failed_hooks == 0 else "⚠️")
            table.add_row("", "Taxa Sucesso", f"{report.hook_stats.success_rate:.1f}%", 
                         "✅" if report.hook_stats.success_rate >= 100 else "⚠️")
            table.add_row("", "Tipos", str(len(report.hook_stats.hook_types_executed)), "ℹ️")
        
        self.console.print()
        self.console.print(table)
        self.console.print()
    
    def get_reports_history(self, limit: int = 10) -> List[Path]:
        """Get list of recent report files"""
        report_files = list(self.report_dir.glob("*.json"))
        report_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        return report_files[:limit]
    
    def load_report(self, report_file: Path) -> InstallationReport:
        """Load a report from JSON file"""
        with open(report_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Reconstruct the dataclass
        package_stats = PackageStats(**data['package_stats'])
        symlink_stats = SymlinkStats(**data['symlink_stats'])
        hook_stats = HookStats(**data['hook_stats'])
        
        return InstallationReport(
            timestamp=data['timestamp'],
            operation=data['operation'],
            dry_run=data['dry_run'],
            duration=data['duration'],
            system_info=data['system_info'],
            package_stats=package_stats,
            symlink_stats=symlink_stats,
            hook_stats=hook_stats,
            success=data['success'],
            errors=data.get('errors', []),
            warnings=data.get('warnings', [])
        )


# Global report manager instance
_report_manager: Optional[ReportManager] = None


def get_report_manager() -> ReportManager:
    """Get or create global report manager instance"""
    global _report_manager
    if _report_manager is None:
        _report_manager = ReportManager()
    return _report_manager


def generate_installation_report(operation: str, dry_run: bool = False) -> InstallationReport:
    """Generate and save an installation report"""
    manager = get_report_manager()
    report = manager.generate_report()
    
    # Save report to file
    report_file = manager.save_report(report)
    logger.success(f"Relatório salvo em: {report_file}")
    
    return report


def display_operation_summary(report: InstallationReport, detailed: bool = False):
    """Display operation summary to the user"""
    manager = get_report_manager()
    
    # Always show summary
    manager.display_summary_report(report)
    
    # Show detailed table if requested
    if detailed:
        manager.display_detailed_report(report)