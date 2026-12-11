"""The GDM preference belongs to the machine and uses the installed administrator helper."""

from pathlib import Path

import harness


def test_preference_changes_only_when_requested(tmp_path: Path):
	done = harness.runChild(
		tmp_path,
		"""
from pathlib import Path
from linuxPlatform import gdmAutostart

marker = Path.cwd() / "enabled"
gdmAutostart._FLAG = marker
gdmAutostart.gdmHelper = "/usr/lib/linda/linda-set-gdm-autostart"
calls = []


def run(argv, *, check):
	assert check
	calls.append(argv)
	if argv[-1] == "enable":
		marker.touch()
	else:
		marker.unlink()


gdmAutostart.subprocess.run = run
assert not gdmAutostart.isEnabled()
gdmAutostart.setEnabled(False)
gdmAutostart.setEnabled(True)
assert gdmAutostart.isEnabled()
gdmAutostart.setEnabled(True)
gdmAutostart.setEnabled(False)
assert not gdmAutostart.isEnabled()
result = calls
""",
		prepare="none",
	)
	assert done.error is None, done.error
	assert done.value == [
		["pkexec", "--disable-internal-agent", "/usr/lib/linda/linda-set-gdm-autostart", "enable"],
		["pkexec", "--disable-internal-agent", "/usr/lib/linda/linda-set-gdm-autostart", "disable"],
	]
