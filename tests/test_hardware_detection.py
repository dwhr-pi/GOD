"""Unit-Tests für die GOD Hardware Detection Engine (Phase 0).

Ausführung:
    python -m unittest tests.test_hardware_detection
oder:
    python -m pytest tests/

Die Tests sind nicht destruktiv und benötigen keine Adminrechte.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from hardware import hardware_detection as hd  # noqa: E402


class TestHardwareDetection(unittest.TestCase):
    def test_build_profile_structure(self):
        profile = hd.build_profile()
        for key in ("os", "cpu", "memory", "storage", "network", "firmware", "gpu"):
            self.assertIn(key, profile)
        self.assertEqual(profile["schema_version"], 1)
        self.assertFalse(profile["tested"])  # Phase 0: nichts real getestet

    def test_classification_values_are_known(self):
        profile = hd.build_profile()
        legend = set(profile["classification_legend"])
        self.assertEqual(
            legend, {hd.DETECTED, hd.TESTED, hd.UNKNOWN, hd.UNSUPPORTED}
        )
        # jeder Bereich hat ein status-Feld mit gültigem Wert
        for section in ("os", "cpu", "memory", "firmware", "gpu"):
            self.assertIn(profile[section]["status"], legend)

    def test_memory_detected_or_unknown(self):
        mem = hd.detect_memory()
        self.assertIn(mem["status"], (hd.DETECTED, hd.UNKNOWN))
        if mem["status"] == hd.DETECTED:
            self.assertIsInstance(mem["ram_bytes"], int)
            self.assertGreater(mem["ram_bytes"], 0)

    def test_cpu_has_logical_cores(self):
        cpu = hd.detect_cpu()
        self.assertIn("cores_logical", cpu)
        # os.cpu_count() kann None sein; dann akzeptieren wir unknown
        self.assertTrue(cpu["cores_logical"] is None or cpu["cores_logical"] >= 1)

    def test_storage_returns_list(self):
        disks = hd.detect_disks()
        self.assertIsInstance(disks, list)
        self.assertGreaterEqual(len(disks), 1)

    def test_to_yaml_is_valid_text(self):
        profile = hd.build_profile()
        text = hd.to_yaml(profile)
        self.assertIsInstance(text, str)
        self.assertIn("schema_version:", text)
        self.assertIn("cpu:", text)
        # keine Zeile beginnt mit einem Tabulator (YAML verbietet Tabs)
        for line in text.splitlines():
            self.assertFalse(line.startswith("\t"))

    def test_main_writes_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "hardware-profile.yaml")
            rc = hd.main([out])
            self.assertEqual(rc, 0)
            self.assertTrue(os.path.exists(out))
            with open(out, encoding="utf-8") as fh:
                content = fh.read()
            self.assertIn("schema_version:", content)


if __name__ == "__main__":
    unittest.main()