import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "compatibility" / "retro" / "retro_manager.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import retro_manager as rm


class RetroManagerTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.cfg_file = self.root / "retro_config.json"
        self.storage_root = self.root / "retro_storage"
        self.mgr = rm.RetroManager(config_file=self.cfg_file, storage_root=self.storage_root)

    def test_list_systems_returns_commodore_dos_and_retroarch(self):
        systems = self.mgr.list_systems()
        sys_ids = [s["id"] for s in systems]

        self.assertIn("c64", sys_ids)
        self.assertIn("c128", sys_ids)
        self.assertIn("vic20", sys_ids)
        self.assertIn("amiga", sys_ids)
        self.assertIn("dos", sys_ids)
        self.assertIn("snes", sys_ids)
        self.assertIn("genesis", sys_ids)
        self.assertIn("gameboy", sys_ids)
        self.assertIn("psx", sys_ids)

        c64 = next(s for s in systems if s["id"] == "c64")
        self.assertEqual(c64["name"], "Commodore 64")
        self.assertEqual(c64["runner"], "vice-x64sc")
        self.assertFalse(c64["requires_bios"])
        self.assertTrue(c64["bios_ready"])

    def test_bios_status_and_verification(self):
        # Amiga requires BIOS
        status = self.mgr.check_bios_status("amiga")
        self.assertTrue(status["requires_bios"])
        self.assertFalse(status["ready"])
        self.assertIn("kick34005.a500", status["missing"])

        # Create dummy file with Amiga Kickstart 1.3 known hash
        # Checksum: 8524eb537d11ec2773b457a66f06bfe46864f162706b14b77ed0479ab15c799d
        dummy_bios = self.root / "user_bios.rom"
        dummy_bios.write_bytes(b"TEST_AMIGA_KICKSTART_DATA")
        import hashlib
        calc_sha = hashlib.sha256(b"TEST_AMIGA_KICKSTART_DATA").hexdigest()

        # Check unknown hash
        res = self.mgr.verify_bios_file(dummy_bios)
        self.assertEqual(res["sha256"], calc_sha)
        self.assertFalse(res["verified"])

        # Inject known test hash for verification test
        rm.KNOWN_BIOS_CHECKSUMS[calc_sha] = {
            "filename": "kick34005.a500",
            "description": "Test Kickstart ROM",
            "system": "amiga",
        }

        res_verified = self.mgr.verify_bios_file(dummy_bios)
        self.assertTrue(res_verified["verified"])

        # Import verified BIOS
        imp = self.mgr.import_bios(dummy_bios)
        self.assertTrue(imp["verified"])
        self.assertTrue((self.mgr.bios_dir / "kick34005.a500").is_file())

        # Now Amiga status should be ready
        status_after = self.mgr.check_bios_status("amiga")
        self.assertTrue(status_after["ready"])
        self.assertIn("kick34005.a500", status_after["present"])

    def test_rom_directory_scanner(self):
        # Create ROM mock folder
        c64_roms = self.mgr.roms_dir / "c64"
        c64_roms.mkdir(parents=True, exist_ok=True)
        (c64_roms / "turrican.d64").write_bytes(b"D64_DATA")
        (c64_roms / "giana.prg").write_bytes(b"PRG_DATA")
        (c64_roms / "readme.txt").write_text("Instruction manual")

        discovered = self.mgr.scan_rom_directory("c64")
        discovered_files = [d["filename"] for d in discovered]

        self.assertIn("turrican.d64", discovered_files)
        self.assertIn("giana.prg", discovered_files)
        self.assertNotIn("readme.txt", discovered_files)

    def test_register_and_launch_c64_game(self):
        c64_rom = self.root / "gianasisters.d64"
        c64_rom.write_bytes(b"C64_DISK_IMAGE")

        game = self.mgr.register_game(
            game_id="giana_sisters",
            title="The Great Giana Sisters",
            system_id="c64",
            rom_path=str(c64_rom),
            shader_profile="black-gold-crt",
        )
        self.assertEqual(game["id"], "giana_sisters")
        self.assertEqual(game["shader_profile"], "black-gold-crt")

        cmd = self.mgr.generate_launch_command("giana_sisters", fullscreen=True)
        self.assertEqual(cmd["runner"], "vice-x64sc")
        self.assertIn("-autostart", cmd["args"])
        self.assertIn("-fullscreen", cmd["args"])
        self.assertIn("8580", cmd["args"])
        self.assertEqual(cmd["environment_variables"]["GOD_RETRO_SYSTEM"], "c64")
        self.assertEqual(cmd["environment_variables"]["GOD_SHADER_PROFILE"], "black-gold-crt")

    def test_register_and_launch_dos_game(self):
        dos_dir = self.root / "games" / "doom"
        dos_dir.mkdir(parents=True, exist_ok=True)
        exe_file = dos_dir / "DOOM.EXE"
        exe_file.write_bytes(b"MZ_DOS_EXECUTABLE")

        self.mgr.register_game(
            game_id="doom_classic",
            title="DOOM (1993)",
            system_id="dos",
            rom_path=str(exe_file),
            shader_profile="crt-scanlines",
        )

        cmd = self.mgr.generate_launch_command("doom_classic", fullscreen=False)
        self.assertEqual(cmd["runner"], "dosbox-staging")
        self.assertIn("-conf", cmd["args"])

        conf_file = Path(cmd["args"][2])
        self.assertTrue(conf_file.is_file())
        conf_text = conf_file.read_text(encoding="utf-8")
        self.assertIn("mount c", conf_text)
        self.assertIn("DOOM.EXE", conf_text)

    def test_amiga_launch_blocked_without_bios(self):
        adf_file = self.root / "lemmings.adf"
        adf_file.write_bytes(b"ADF_FLOPPY_IMAGE")

        self.mgr.register_game(
            game_id="lemmings_amiga",
            title="Lemmings (Amiga 500)",
            system_id="amiga",
            rom_path=str(adf_file),
        )

        # Launching without Kickstart must fail per REQ-0131
        with self.assertRaises(rm.RetroError) as ctx:
            self.mgr.generate_launch_command("lemmings_amiga")
        self.assertIn("REQ-0131", str(ctx.exception))

    def test_remove_game_from_library(self):
        rom = self.root / "mario.nes"
        rom.write_bytes(b"NES_ROM_DATA")

        self.mgr.register_game(
            game_id="smb_nes",
            title="Super Mario Bros",
            system_id="nes",
            rom_path=str(rom),
        )
        self.assertEqual(len(self.mgr.list_games("nes")), 1)

        self.mgr.remove_game("smb_nes")
        self.assertEqual(len(self.mgr.list_games("nes")), 0)


if __name__ == "__main__":
    unittest.main()
