"""Tests for run_container.sh: the docker run must hand the container a token-file
path that exists INSIDE the container (under the mount destination)."""
import os
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "run_container.sh")
DEST = "/home/node/.openclaw"


def _print_args(openclaw_dir):
    env = dict(os.environ, OPENCLAW_DIR=openclaw_dir)
    return subprocess.run(["bash", SCRIPT, "--print"], env=env, capture_output=True, text=True)


class RunContainerTest(unittest.TestCase):
    def test_env_file_path_is_inside_the_mount(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "turtlewolfe.env"), "w").write("X=1\n")
            r = _print_args(d)
            self.assertEqual(r.returncode, 0, r.stderr)
            lines = r.stdout.splitlines()
            self.assertIn(f"OPENCLAW_TWITCH_ENV_FILE={DEST}/turtlewolfe.env", lines)
            self.assertFalse(any(d in l and l.startswith("OPENCLAW_TWITCH_ENV_FILE") for l in lines))

    def test_mounts_and_restart_policy(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "turtlewolfe.env"), "w").write("X=1\n")
            lines = _print_args(d).stdout.splitlines()
            self.assertIn(f"{d}:{DEST}", lines)
            self.assertIn(f"{HERE}:/w:ro", lines)
            i = lines.index("--restart")
            self.assertEqual(lines[i + 1], "unless-stopped")
            self.assertEqual(lines[-5:], ["python:3.12", "python", "-u", "stream_push.py", "run"])

    def test_missing_env_file_exits_2_and_names_it(self):
        with tempfile.TemporaryDirectory() as d:
            r = _print_args(d)
            self.assertEqual(r.returncode, 2)
            self.assertIn(os.path.join(d, "turtlewolfe.env"), r.stderr)


if __name__ == "__main__":
    unittest.main()
