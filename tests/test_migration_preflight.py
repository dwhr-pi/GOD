import unittest
from dataclasses import replace

from migration.preflight import Architecture, BackupEvidence, MigrationPlan, assess_migration


class MigrationPreflightTests(unittest.TestCase):
    plan = MigrationPlan("source", "target", Architecture.X86_64, Architecture.X86_64, True, True)
    backup = BackupEvidence("source", True, True, False)
    package = BackupEvidence("source", False, True, True)

    def test_same_architecture_is_ready_for_review(self):
        self.assertEqual(assess_migration(self.plan, self.backup), ())

    def test_invalid_or_missing_backup_blocks(self):
        for evidence in (
            None,
            replace(self.backup, independent=False),
            replace(self.backup, integrity_verified=False),
            replace(self.backup, source="other"),
        ):
            with self.subTest(evidence=evidence):
                self.assertIn("independent_backup_unverified", assess_migration(self.plan, evidence))

    def test_cross_architecture_requires_tested_package_in_both_directions(self):
        for source, target in (
            (Architecture.X86_64, Architecture.ARM64),
            (Architecture.ARM64, Architecture.X86_64),
        ):
            with self.subTest(source=source, target=target):
                plan = replace(self.plan, source_arch=source, target_arch=target)
                for package in (
                    None,
                    replace(self.package, restore_tested=False),
                    replace(self.package, integrity_verified=False),
                    replace(self.package, source="other"),
                ):
                    self.assertIn("migration_package_unverified", assess_migration(plan, self.backup, package))
                self.assertEqual(assess_migration(plan, self.backup, self.package), ())

    def test_unchecked_target_and_required_key_block(self):
        plan = replace(self.plan, target_compatible=False, target_capacity_checked=False, recovery_key_required=True)
        self.assertEqual(assess_migration(plan, self.backup), (
            "target_compatibility_unverified", "target_capacity_unverified", "recovery_key_unverified",
        ))

    def test_same_device_and_unknown_architecture_block(self):
        plan = replace(self.plan, target="source", target_arch="unknown")
        self.assertEqual(assess_migration(plan, self.backup, self.package), (
            "invalid_source_or_target", "unsupported_architecture",
        ))
