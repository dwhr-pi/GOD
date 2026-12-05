import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "ai" / "ai_provider.py"
import sys
sys.path.insert(0, str(SCRIPT.parent))
import ai_provider as aip


class AIProviderFrameworkTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.root = Path(self.tmpdir.name)

        self.cfg_file = self.root / "ai_cfg.json"
        self.mod_file = self.root / "models.json"
        self.framework = aip.AIProviderFramework(config_file=self.cfg_file, models_file=self.mod_file)

    def test_default_models_registered(self):
        models = self.framework.list_models()
        self.assertIn("deepseek-r1-distill-qwen-7b", models)
        self.assertIn("whisper-tiny-cpp", models)
        self.assertTrue(models["deepseek-r1-distill-qwen-7b"]["is_active"])

    def test_register_and_switch_active_model(self):
        self.framework.register_model(
            model_id="qwen-14b-custom",
            name="Qwen 14B Custom",
            modality="text_generation",
            ram_required_gib=8.0,
        )
        self.assertIn("qwen-14b-custom", self.framework.models)

        # Switch active model
        active = self.framework.set_active_model("qwen-14b-custom")
        self.assertEqual(active["id"], "qwen-14b-custom")
        self.assertEqual(self.framework.config["active_model"], "qwen-14b-custom")

    def test_offline_text_generation(self):
        res = self.framework.query_text_model("Wie ist der Systemstatus?")
        self.assertTrue(res["offline_verified"])
        self.assertEqual(res["provider"], "local_offline")
        self.assertIn("Antwort", res["response"])

    def test_unsupported_modality_raises_error(self):
        with self.assertRaises(aip.AIProviderError):
            self.framework.register_model("fail-model", "Fail", modality="unsupported_modality")


if __name__ == "__main__":
    unittest.main()
