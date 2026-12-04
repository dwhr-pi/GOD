import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "mini-god" / "source" / "cpu-detect" / "cpu_detect.py"
)


class CpuDetectTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

    def run_scan(self, cpuinfo_path=None, sysfs_cpu=None, sysfs_node=None):
        cmd = [sys.executable, str(SCRIPT)]
        if cpuinfo_path is not None:
            cmd.extend(["--cpuinfo", str(cpuinfo_path)])
        if sysfs_cpu is not None:
            cmd.extend(["--sysfs-cpu", str(sysfs_cpu)])
        if sysfs_node is not None:
            cmd.extend(["--sysfs-node", str(sysfs_node)])

        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return res.returncode, json.loads(res.stdout)

    def test_intel_x86_64_fixture(self):
        cpuinfo = self.root / "cpuinfo_intel"
        cpuinfo.write_text(
            "processor\t: 0\n"
            "vendor_id\t: GenuineIntel\n"
            "model name\t: Intel(R) Core(TM) i7-10700K CPU @ 3.80GHz\n"
            "cpu cores\t: 8\n"
            "flags\t\t: fpu vme de pse tsc msr pae mce cx8 apic sep mtrr pge mca cmov pat pse36 clflush dts acpi mmx fxsr sse sse2 ss ht tm pbe syscall nx pdpe1gb rdtscp lm constant_tsc art arch_perfmon pebs bts rep_good nopl xtopology nonstop_tsc cpuid aperfmperf pni pclmulqdq dtes64 monitor ds_cpl vmx smx est tm2 ssse3 sdbg fma cx16 xtpr pdcm pcid sse4_1 sse4_2 x2apic movbe popcnt tsc_deadline_timer aes xsave avx f16c rdrand lahf_lm abm 3dnowprefetch cpuid_fault epb invpcid_single ssbd ibrs ibpb stibp ibrs_enhanced tpr_shadow vnmi flexpriority ept vpid ept_ad fsgsbase tsc_adjust bmi1 avx2 smep bmi2 erms invpcid mpx rdseed adx smap clflushopt intel_pt xsaveopt xsavec xgetbv1 xsaves dtherm ida arat pln pts hwp hwp_notify hwp_act_window hwp_epp md_clear flush_l1d arch_capabilities\n\n"
            "processor\t: 1\n"
            "vendor_id\t: GenuineIntel\n"
            "model name\t: Intel(R) Core(TM) i7-10700K CPU @ 3.80GHz\n"
            "cpu cores\t: 8\n"
            "flags\t\t: fpu vme vmx avx avx2\n",
            encoding="utf-8"
        )
        code, out = self.run_scan(cpuinfo_path=cpuinfo)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(out["vendor"], "GenuineIntel")
        self.assertIn("Core(TM) i7-10700K", out["model_name"])
        self.assertEqual(out["cores_logical"], 2)
        self.assertEqual(out["cores_physical"], 8)
        self.assertIn("avx2", out["features"])
        self.assertEqual(out["virtualization"], "vmx")

    def test_amd_svm_fixture(self):
        cpuinfo = self.root / "cpuinfo_amd"
        cpuinfo.write_text(
            "processor\t: 0\n"
            "vendor_id\t: AuthenticAMD\n"
            "model name\t: AMD Ryzen 9 5950X 16-Core Processor\n"
            "cpu cores\t: 16\n"
            "flags\t\t: fpu vme de pse tsc msr pae mce cx8 apic sep mtrr pge mca cmov pat pse36 clflush mmx fxsr sse sse2 ht syscall nx mmxext fxsr_opt pdpe1gb rdtscp lm constant_tsc rep_good nopl nonstop_tsc cpuid extd_apicid aperfmperf rapl pni pclmulqdq monitor ssse3 fma cx16 sse4_1 sse4_2 x2apic movbe popcnt aes xsave avx f16c rdrand lahf_lm cmp_legacy svm extapic cr8_legacy abm sse4a misalignsse 3dnowprefetch osvw ibs skinit wdt tce topoext perfctr_core perfctr_nb bpext perfctr_llc mwaitx cpb cat_l3 cdp_l3 hw_pstate ssbd mba ibrs ibpb stibp vmmcall fsgsbase bmi1 avx2 smep bmi2 erms invpcid cqm rdt_a rdseed adx smap clflushopt clwb sha_ni xsaveopt xsavec xgetbv1 xsaves cqm_llc cqm_occup_llc cqm_mbm_total cqm_mbm_local clzero irperf xsaveerptr rdpru wbnoinvd cppc arat npt lbrv svm_lock nrip_save tsc_scale vmcb_clean flushbyasid decodeassists pausefilter pfthreshold v_vmsave_vmload vgif v_spec_ctrl umip pku ospke vaes vpclmulqdq rdpid overflow_recov succor smca fsrm\n",
            encoding="utf-8"
        )
        code, out = self.run_scan(cpuinfo_path=cpuinfo)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(out["vendor"], "AuthenticAMD")
        self.assertIn("Ryzen 9 5950X", out["model_name"])
        self.assertEqual(out["cores_physical"], 16)
        self.assertIn("svm", out["features"])
        self.assertEqual(out["virtualization"], "svm")

    def test_arm64_fixture(self):
        cpuinfo = self.root / "cpuinfo_arm"
        cpuinfo.write_text(
            "processor\t: 0\n"
            "BogoMIPS\t: 108.00\n"
            "Features\t: fp asimd evtstrm aes pmull sha1 sha2 crc32 cpuid\n"
            "CPU implementer\t: 0x41\n"
            "CPU architecture: 8\n"
            "CPU variant\t: 0x0\n"
            "CPU part\t: 0xd08\n"
            "CPU revision\t: 3\n\n"
            "Hardware\t: BCM2835\n"
            "Revision\t: c03112\n"
            "Model\t\t: Raspberry Pi 4 Model B Rev 1.2\n",
            encoding="utf-8"
        )
        code, out = self.run_scan(cpuinfo_path=cpuinfo)
        self.assertEqual(code, 0)
        self.assertEqual(out["status"], "detected")
        self.assertEqual(out["vendor"], "0x41")
        self.assertIn("asimd", out["features"])
        self.assertEqual(out["virtualization"], "none")

    def test_missing_cpuinfo_reports_error(self):
        missing = self.root / "does_not_exist"
        code, out = self.run_scan(cpuinfo_path=missing)
        self.assertEqual(code, 1)
        self.assertTrue(out["errors"])
        self.assertIn(out["status"], ("partial", "unreadable"))

    def test_sysfs_topology_and_numa(self):
        cpu_dir = self.root / "sysfs_cpu"
        cpu_dir.mkdir()
        for idx in range(4):
            c = cpu_dir / f"cpu{idx}"
            t = c / "topology"
            t.mkdir(parents=True)
            (t / "core_id").write_text(f"{idx // 2}\n", encoding="ascii")
            (t / "physical_package_id").write_text("0\n", encoding="ascii")

        node_dir = self.root / "sysfs_node"
        node_dir.mkdir()
        (node_dir / "node0").mkdir()
        (node_dir / "node1").mkdir()

        code, out = self.run_scan(sysfs_cpu=cpu_dir, sysfs_node=node_dir)
        self.assertEqual(code, 0)
        self.assertEqual(out["cores_logical"], 4)
        self.assertEqual(out["cores_physical"], 2)
        self.assertEqual(out["numa_nodes"], 2)


if __name__ == "__main__":
    unittest.main()
