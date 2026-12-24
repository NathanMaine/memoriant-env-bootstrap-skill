"""The skill's `.nvmrc` command must work inside the bootstrap.sh it describes.

nvm is a shell function loaded from $NVM_DIR/nvm.sh, so a new non-interactive
script does not have it. A stub nvm.sh stands in for the real one.
"""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills/env-bootstrap/SKILL.md"


class NvmStepTest(unittest.TestCase):
    def test_nvmrc_command_runs_in_generated_script(self):
        command = re.search(r"^\| `\.nvmrc` \| `(.+)` \|$",
                            SKILL.read_text(), re.M).group(1)
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / ".nvm").mkdir()
            (home / ".nvm/nvm.sh").write_text(
                'nvm() { echo "$1" >> "$HOME/nvm-calls"; }\n')
            (home / ".nvmrc").write_text("20\n")
            script = home / "bootstrap.sh"
            script.write_text("#!/usr/bin/env bash\nset -euo pipefail\n"
                              f"{command}\n")
            result = subprocess.run(
                ["bash", str(script)], cwd=home, capture_output=True,
                text=True, timeout=30,
                env={"HOME": tmp, "PATH": os.environ["PATH"]})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((home / "nvm-calls").exists(), "nvm never ran")


if __name__ == "__main__":
    unittest.main()
