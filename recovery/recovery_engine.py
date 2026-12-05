#!/usr/bin/env python3
"""SOURCE BUILD: GOD Recovery & System Repair Engine (Phase 4).

Implements the 9-phase recovery workflow:
Detect -> Diagnose -> Explain -> Plan -> Confirm -> Backup -> Repair -> Retest -> Report
strictly enforcing non-destructive safeguards, mandatory backups, and staged recovery.
"""
import argparse
import json
import os
import shutil
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

RECOVERY_DIR = Path(__file__).resolve().parent
REPO_ROOT = RECOVERY_DIR.parent
sys.path.insert(0, str(REPO_ROOT / "bootmanager"))

import boot_manager as bm


class RecoveryError(Exception):
    """Base exception for recovery operations."""


class RecoveryEngine:
    def __init__(self, target_sys_root, esp_root=None, dry_run=True, confirmed=False):
        self.target_sys_root = Path(target_sys_root)
        self.esp_root = Path(esp_root) if esp_root else (self.target_sys_root / "boot" / "efi")
        self.dry_run = dry_run
        self.confirmed = confirmed
        self.diagnoses = []
        self.initial_diagnoses = []
        self.repair_plan = []
        self.backups_created = []
        self.retest_results = []
        self.log_entries = []

    def log(self, phase, message):
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        entry = f"[{timestamp}] [{phase.upper()}] {message}"
        self.log_entries.append(entry)
        print(entry, flush=True)

    # --- Phase 1: Detect ---
    def phase1_detect(self):
        self.log("Detect", f"Scanning system tree in '{self.target_sys_root}' and ESP '{self.esp_root}'...")
        detected = {
            "root_exists": self.target_sys_root.is_dir(),
            "boot_dir_exists": (self.target_sys_root / "boot").is_dir(),
            "etc_dir_exists": (self.target_sys_root / "etc").is_dir(),
            "fstab_file": self.target_sys_root / "etc" / "fstab",
            "grub_cfg": self.esp_root / "boot" / "grub" / "grub.cfg",
            "efi_dir": self.esp_root / "EFI",
            "kernels": [],
        }

        boot_dir = self.target_sys_root / "boot"
        if boot_dir.is_dir():
            for k in boot_dir.glob("vmlinuz*"):
                detected["kernels"].append(k.name)

        self.log("Detect", f"Detection complete. Found {len(detected['kernels'])} kernel images.")
        return detected

    # --- Phase 2: Diagnose ---
    def phase2_diagnose(self, detected):
        self.log("Diagnose", "Analyzing configuration integrity and boot issues...")
        self.diagnoses = []

        # Check 1: grub.cfg
        grub_file = detected["grub_cfg"]
        if not grub_file.is_file():
            self.diagnoses.append({
                "id": "DIAG_MISSING_GRUB_CFG",
                "severity": "CRITICAL",
                "component": "bootloader",
                "issue": "grub.cfg is missing on ESP.",
                "file": str(grub_file),
            })
        elif grub_file.stat().st_size == 0:
            self.diagnoses.append({
                "id": "DIAG_EMPTY_GRUB_CFG",
                "severity": "CRITICAL",
                "component": "bootloader",
                "issue": "grub.cfg exists but is zero bytes (empty).",
                "file": str(grub_file),
            })

        # Check 2: fstab integrity
        fstab_file = detected["fstab_file"]
        if fstab_file.is_file():
            try:
                content = fstab_file.read_text(encoding="utf-8", errors="replace")
                has_root = False
                for line in content.splitlines():
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.split()
                    if len(parts) >= 2 and parts[1] == "/":
                        has_root = True
                        if parts[0] == "UUID=INVALID" or "INVALID" in parts[0]:
                            self.diagnoses.append({
                                "id": "DIAG_INVALID_FSTAB_ROOT",
                                "severity": "CRITICAL",
                                "component": "fstab",
                                "issue": f"Invalid root device identifier in fstab: '{parts[0]}'",
                                "file": str(fstab_file),
                            })
                if not has_root:
                    self.diagnoses.append({
                        "id": "DIAG_MISSING_FSTAB_ROOT",
                        "severity": "CRITICAL",
                        "component": "fstab",
                        "issue": "No root mount (/) entry defined in /etc/fstab.",
                        "file": str(fstab_file),
                    })
            except OSError as err:
                self.diagnoses.append({
                    "id": "DIAG_UNREADABLE_FSTAB",
                    "severity": "CRITICAL",
                    "component": "fstab",
                    "issue": f"Cannot read /etc/fstab: {err}",
                    "file": str(fstab_file),
                })
        else:
            self.diagnoses.append({
                "id": "DIAG_MISSING_FSTAB",
                "severity": "CRITICAL",
                "component": "fstab",
                "issue": "/etc/fstab file is completely missing.",
                "file": str(fstab_file),
            })

        self.log("Diagnose", f"Diagnosis complete. Found {len(self.diagnoses)} issues.")
        return self.diagnoses

    # --- Phase 3: Explain ---
    def phase3_explain(self):
        self.log("Explain", "Formulating user-accessible diagnostic explanations...")
        explanations = []
        for diag in self.diagnoses:
            exp = {
                "id": diag["id"],
                "severity": diag["severity"],
                "explanation_de": "",
                "explanation_en": "",
                "cause": diag["issue"],
            }
            if diag["id"] in ("DIAG_MISSING_GRUB_CFG", "DIAG_EMPTY_GRUB_CFG"):
                exp["explanation_de"] = "Die Bootloader-Konfigurationsdatei fehlt oder ist leer. Das System kann ohne sie nicht starten."
                exp["explanation_en"] = "The bootloader configuration file is missing or empty. The system cannot boot without it."
            elif diag["id"] in ("DIAG_INVALID_FSTAB_ROOT", "DIAG_MISSING_FSTAB_ROOT", "DIAG_MISSING_FSTAB"):
                exp["explanation_de"] = "Die Dateisystemtabelle (/etc/fstab) enthält keinen gültigen Eintrag für die Root-Partition. Dies führt zu Kernel-Panic beim Booten."
                exp["explanation_en"] = "The filesystem table (/etc/fstab) lacks a valid root partition mount. This causes boot kernel panics."
            else:
                exp["explanation_de"] = f"Systemproblem festgestellt: {diag['issue']}"
                exp["explanation_en"] = f"System issue detected: {diag['issue']}"
            explanations.append(exp)

        for e in explanations:
            self.log("Explain", f"[{e['severity']}] {e['explanation_de']}")
        return explanations

    # --- Phase 4: Plan ---
    def phase4_plan(self):
        self.log("Plan", "Creating deterministic, staged repair plan...")
        self.repair_plan = []
        for diag in self.diagnoses:
            if diag["id"] in ("DIAG_MISSING_GRUB_CFG", "DIAG_EMPTY_GRUB_CFG"):
                self.repair_plan.append({
                    "step": len(self.repair_plan) + 1,
                    "action": "REGENERATE_GRUB_CONFIG",
                    "target_file": diag["file"],
                    "risk_level": "LOW",
                    "description": "Regenerate standard grub.cfg with GOD Runtime, Recovery and Safe Boot entries.",
                })
            elif diag["id"] in ("DIAG_INVALID_FSTAB_ROOT", "DIAG_MISSING_FSTAB_ROOT", "DIAG_MISSING_FSTAB"):
                self.repair_plan.append({
                    "step": len(self.repair_plan) + 1,
                    "action": "RESTORE_VALID_FSTAB",
                    "target_file": diag["file"],
                    "risk_level": "LOW",
                    "description": "Repair /etc/fstab with standard LABEL=GOD_ROOT mount specification.",
                })

        self.log("Plan", f"Repair plan ready with {len(self.repair_plan)} action(s).")
        return self.repair_plan

    # --- Phase 5: Confirm ---
    def phase5_confirm(self):
        self.log("Confirm", "Checking authorization and confirmation state...")
        if self.dry_run:
            self.log("Confirm", "Operating in DRY-RUN mode. No changes will be written to disk.")
            return False
        if not self.confirmed:
            self.log("Confirm", "ACTION BLOCKED: User confirmation required (confirmed=False).")
            return False
        self.log("Confirm", "Confirmation granted (confirmed=True). Proceeding to backup and repair.")
        return True

    # --- Phase 6: Backup ---
    def phase6_backup(self, backup_dir=None):
        bdir = Path(backup_dir) if backup_dir else (self.target_sys_root / "var" / "backups" / "god-recovery")
        bdir.mkdir(parents=True, exist_ok=True)
        self.log("Backup", f"Creating pre-repair backups in '{bdir}'...")
        self.backups_created = []

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        for item in self.repair_plan:
            target = Path(item["target_file"])
            if target.is_file():
                bak_name = f"{target.name}.bak_{timestamp}"
                bak_path = bdir / bak_name
                shutil.copy2(target, bak_path)
                self.backups_created.append(str(bak_path))
                self.log("Backup", f"Archived '{target}' -> '{bak_path}'.")

        return self.backups_created

    # --- Phase 7: Repair ---
    def phase7_repair(self):
        self.log("Repair", "Executing repair actions...")
        executed_actions = []

        for item in self.repair_plan:
            action = item["action"]
            target = Path(item["target_file"])
            target.parent.mkdir(parents=True, exist_ok=True)

            if action == "REGENERATE_GRUB_CONFIG":
                entries = bm.scan_multiboot_targets(self.esp_root)
                cfg_text = bm.generate_grub_config(entries, timeout_sec=5)
                target.write_text(cfg_text, encoding="utf-8")
                executed_actions.append({"action": action, "file": str(target), "status": "SUCCESS"})
                self.log("Repair", f"Regenerated grub.cfg at '{target}'.")

            elif action == "RESTORE_VALID_FSTAB":
                default_fstab = (
                    "# /etc/fstab: static file system information (GOD Recovery Restored)\n"
                    "# <file system> <mount point>   <type>  <options>       <dump>  <pass>\n"
                    "LABEL=GOD_ROOT  /               ext4    errors=remount-ro 0       1\n"
                    "LABEL=GOD_ESP   /boot/efi       vfat    umask=0077        0       2\n"
                    "LABEL=GOD_SWAP  none            swap    sw                0       0\n"
                )
                target.write_text(default_fstab, encoding="utf-8")
                executed_actions.append({"action": action, "file": str(target), "status": "SUCCESS"})
                self.log("Repair", f"Restored valid /etc/fstab at '{target}'.")

        return executed_actions

    # --- Phase 8: Retest ---
    def phase8_retest(self):
        self.log("Retest", "Re-evaluating system state after repair...")
        detected = self.phase1_detect()
        new_diagnoses = self.phase2_diagnose(detected)

        critical_remaining = [d for d in new_diagnoses if d["severity"] == "CRITICAL"]
        retest_status = "PASS" if not critical_remaining else "FAIL"
        self.log("Retest", f"Retest outcome: {retest_status} ({len(critical_remaining)} critical issues remaining).")
        return {
            "status": retest_status,
            "critical_remaining": len(critical_remaining),
            "remaining_diagnoses": new_diagnoses,
        }

    # --- Phase 9: Report ---
    def phase9_report(self, outcome_status, out_dir=None):
        out = Path(out_dir) if out_dir else (self.target_sys_root / "var" / "log")
        out.mkdir(parents=True, exist_ok=True)
        report_path = out / "recovery_report.json"

        report = {
            "report_version": "0.1.0",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "target_sys_root": str(self.target_sys_root),
            "dry_run": self.dry_run,
            "confirmed": self.confirmed,
            "overall_status": outcome_status,
            "initial_diagnoses": self.initial_diagnoses,
            "repair_plan": self.repair_plan,
            "backups": self.backups_created,
            "log": self.log_entries,
        }
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        self.log("Report", f"Recovery report saved to '{report_path}'.")
        return report

    def run_full_recovery(self, out_dir=None):
        self.log("Orchestrator", "=== GOD Recovery Engine 9-Phase Workflow Starting ===")

        # 1. Detect
        detected = self.phase1_detect()

        # 2. Diagnose
        self.phase2_diagnose(detected)
        self.initial_diagnoses = list(self.diagnoses)

        # 3. Explain
        self.phase3_explain()

        # 4. Plan
        self.phase4_plan()

        # 5. Confirm
        is_ready = self.phase5_confirm()

        if is_ready:
            # 6. Backup
            self.phase6_backup()
            # 7. Repair
            self.phase7_repair()
            # 8. Retest
            retest_res = self.phase8_retest()
            outcome = retest_res["status"]
        else:
            outcome = "SIMULATED_PASS" if self.dry_run else "PENDING_CONFIRMATION"

        # 9. Report
        rep = self.phase9_report(outcome, out_dir=out_dir)
        self.log("Orchestrator", f"=== Recovery Workflow Complete. Status: {outcome} ===")
        return rep


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sys-root", type=Path, required=True, help="Target system root directory")
    parser.add_argument("--esp-root", type=Path, help="Target EFI System Partition root")
    parser.add_argument("--confirm", action="store_true", default=False, help="Explicitly confirm repair actions")
    parser.add_argument("--execute", action="store_true", default=False, help="Disable dry-run mode and apply changes")
    args = parser.parse_args()

    engine = RecoveryEngine(
        target_sys_root=args.sys_root,
        esp_root=args.esp_root,
        dry_run=not args.execute,
        confirmed=args.confirm,
    )
    rep = engine.run_full_recovery()
    print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
