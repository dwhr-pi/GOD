import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "hardware" / "embedded_debugger.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import embedded_debugger as ed


class EmbeddedDebuggerTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.cfg_file = self.root / "embedded_debug_config.json"
        self.audit_log = self.root / "debug_audit.log"
        self.mgr = ed.EmbeddedDebugManager(config_file=self.cfg_file, audit_log=self.audit_log)

    def test_list_targets(self):
        targets = self.mgr.list_targets()
        t_names = [t["name"] for t in targets]
        self.assertTrue(any("STM32F4" in n for n in t_names))
        self.assertTrue(any("RP2040" in n for n in t_names))
        self.assertTrue(any("ESP32" in n for n in t_names))
        self.assertTrue(any("RISC-V" in n for n in t_names))

    def test_generate_openocd_and_gdb_commands(self):
        ocd = self.mgr.generate_openocd_server_command("stm32f4", gdb_port=3333)
        self.assertIn("openocd", ocd["args"])
        self.assertIn("interface/stlink.cfg", ocd["args"])
        self.assertIn("target/stm32f4x.cfg", ocd["args"])

        gdb = self.mgr.generate_gdb_attach_command("stm32f4", elf_binary="firmware.elf", port=3333)
        self.assertIn("gdb-multiarch", gdb["args"])
        self.assertIn("target extended-remote localhost:3333", gdb["command_string"])

    def test_generate_qemu_emulation_command(self):
        qemu = self.mgr.generate_qemu_emulation_command("riscv32_qemu", kernel_bin="kernel.bin")
        self.assertEqual(qemu["runner"], "qemu-system-riscv32")
        self.assertIn("-M", qemu["args"])
        self.assertIn("virt", qemu["args"])
        self.assertIn("-s", qemu["args"])
        self.assertIn("-S", qemu["args"])

    def test_req0121_read_only_memory_inspection_allowed(self):
        res = self.mgr.inspect_memory_read_only("stm32f4", "0x20000000", size_bytes=32)
        self.assertEqual(res["access_level"], "READ_ONLY")
        self.assertEqual(res["status"], "APPROVED")
        self.assertIn("0x20000000", res["gdb_eval_command"])

    def test_req0121_flash_firmware_blocked_without_confirmation(self):
        # Flash without confirmation MUST raise DebugSecurityViolationError
        with self.assertRaises(ed.DebugSecurityViolationError) as ctx:
            self.mgr.flash_firmware("stm32f4", "firmware.bin", confirmed=False)
        self.assertIn("REQ-0121", str(ctx.exception))

    def test_req0121_flash_firmware_authorized_with_confirmation(self):
        res = self.mgr.flash_firmware("stm32f4", "firmware.bin", confirmed=True)
        self.assertEqual(res["access_level"], "READ_WRITE")
        self.assertEqual(res["status"], "AUTHORIZED")
        self.assertIn("program firmware.bin", res["command_string"])

    def test_audit_log_records_operations(self):
        self.mgr.inspect_memory_read_only("rp2040", "0x10000000")
        try:
            self.mgr.flash_firmware("rp2040", "bad.bin", confirmed=False)
        except ed.DebugSecurityViolationError:
            pass

        self.assertTrue(self.audit_log.is_file())
        lines = self.audit_log.read_text(encoding="utf-8").strip().splitlines()
        self.assertGreaterEqual(len(lines), 2)

        last_entry = json.loads(lines[-1])
        self.assertEqual(last_entry["action"], "flash_firmware")
        self.assertEqual(last_entry["status"], "BLOCKED")
        self.assertEqual(last_entry["target"], "rp2040")

    def test_list_ebpf_profiles(self):
        profiles = self.mgr.list_ebpf_profiles()
        p_names = [p["name"] for p in profiles]
        self.assertTrue(any("System Call" in n for n in p_names))
        self.assertTrue(all(p.get("safe_read_only") for p in profiles))


if __name__ == "__main__":
    unittest.main()
