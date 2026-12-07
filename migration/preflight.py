"""Read-only migration policy prototype. Evidence is supplied by the caller."""

from dataclasses import dataclass
from enum import Enum


class Architecture(str, Enum):
    X86_64 = "x86_64"
    ARM64 = "arm64"


@dataclass(frozen=True)
class BackupEvidence:
    source: str
    independent: bool
    integrity_verified: bool
    restore_tested: bool


@dataclass(frozen=True)
class MigrationPlan:
    source: str
    target: str
    source_arch: Architecture
    target_arch: Architecture
    target_compatible: bool = False
    target_capacity_checked: bool = False
    recovery_key_required: bool = False
    recovery_key_verified: bool = False


def assess_migration(
    plan: MigrationPlan,
    backup: BackupEvidence | None = None,
    package: BackupEvidence | None = None,
) -> tuple[str, ...]:
    """Return blockers for review. An empty result grants no write permission."""
    blockers = []
    if not plan.source or not plan.target or plan.source == plan.target:
        blockers.append("invalid_source_or_target")
    if not isinstance(plan.source_arch, Architecture) or not isinstance(plan.target_arch, Architecture):
        blockers.append("unsupported_architecture")
    if plan.target_compatible is not True:
        blockers.append("target_compatibility_unverified")
    if plan.target_capacity_checked is not True:
        blockers.append("target_capacity_unverified")
    if plan.recovery_key_required and plan.recovery_key_verified is not True:
        blockers.append("recovery_key_unverified")
    if (
        backup is None
        or backup.source != plan.source
        or backup.independent is not True
        or backup.integrity_verified is not True
    ):
        blockers.append("independent_backup_unverified")
    if plan.source_arch != plan.target_arch and (
        package is None
        or package.source != plan.source
        or package.integrity_verified is not True
        or package.restore_tested is not True
    ):
        blockers.append("migration_package_unverified")
    return tuple(blockers)
