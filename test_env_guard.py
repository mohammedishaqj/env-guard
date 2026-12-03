import tempfile
import unittest
from pathlib import Path

from env_guard import cmd_check, cmd_init, cmd_scan


class TestEnvGuard(unittest.TestCase):
    def test_check_pass_and_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            env = p / ".env"
            ex = p / ".env.example"
            ex.write_text("DB_URL=\nAPI_KEY=\n", encoding="utf-8")
            env.write_text("DB_URL=postgres://localhost\nAPI_KEY=123\n", encoding="utf-8")
            self.assertEqual(cmd_check(env, ex), 0)

            env.write_text("DB_URL=postgres://localhost\n", encoding="utf-8")
            self.assertEqual(cmd_check(env, ex), 1)

    def test_init_strips_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            env = p / ".env"
            ex = p / ".env.example"
            env.write_text("# comment\nSECRET=supersecret\n", encoding="utf-8")
            self.assertEqual(cmd_init(env, ex), 0)
            self.assertEqual(ex.read_text(encoding="utf-8"), "# comment\nSECRET=\n")

    def test_scan_detects_secret(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            bad = p / "config.py"
            bad.write_text('TOKEN = "ghp_1234567890abcdefghij123456"\n', encoding="utf-8")
            self.assertEqual(cmd_scan(p), 1)


if __name__ == "__main__":
    unittest.main()
