import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "assembler" / "asm_toolchain.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import asm_toolchain as at


class AssemblerToolchainTests(unittest.TestCase):
    def setUp(self):
        self.mgr = at.AssemblerEditionManager()

    def test_check_toolchain_availability(self):
        res = self.mgr.check_toolchain_availability()
        self.assertIn(res["status"], ("READY", "PLANNING_MODE"))
        self.assertEqual(set(res["target_architectures"]), {"x86_64", "aarch64", "riscv64"})

    def test_generate_syscall_table_x86_64(self):
        tbl = self.mgr.generate_syscall_table("x86_64")
        self.assertEqual(tbl["instruction"], "syscall")
        self.assertEqual(tbl["syscalls"][0], "sys_read")
        self.assertEqual(tbl["syscalls"][1], "sys_write")
        self.assertEqual(tbl["syscalls"][60], "sys_exit")

    def test_generate_syscall_table_aarch64_and_riscv(self):
        arm = self.mgr.generate_syscall_table("aarch64")
        self.assertEqual(arm["instruction"], "svc #0x0")
        self.assertEqual(arm["syscalls"][64], "sys_write")

        rv = self.mgr.generate_syscall_table("riscv64")
        self.assertEqual(rv["instruction"], "ecall")
        self.assertEqual(rv["syscalls"][93], "sys_exit")

    def test_unsupported_arch_raises_error(self):
        with self.assertRaises(at.AssemblerToolchainError):
            self.mgr.generate_syscall_table("sparc")

    def test_validate_asm_sources_in_repo(self):
        repo_root = SCRIPT.parents[1]
        x86_asm = repo_root / "assembler" / "x86_64" / "god_entry.asm"
        arm_asm = repo_root / "assembler" / "aarch64" / "god_entry.S"
        rv_asm = repo_root / "assembler" / "riscv64" / "god_entry.S"

        for f in (x86_asm, arm_asm, rv_asm):
            res = self.mgr.validate_asm_source(f)
            self.assertEqual(res["status"], "PASS", f"Failed for {f}")
            self.assertTrue(res["has_entry_point"])
            self.assertTrue(res["has_posix_exit"])


if __name__ == "__main__":
    unittest.main()