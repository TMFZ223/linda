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


def test_handoff_requires_a_graphical_user_on_the_active_seat(tmp_path: Path):
	done = harness.runChild(
		tmp_path,
		r"""
from pathlib import Path
from tempfile import TemporaryDirectory
from linuxPlatform import session

result = []
with TemporaryDirectory() as directory:
	seats = Path(directory) / "seats"
	sessions = Path(directory) / "sessions"
	seats.mkdir()
	sessions.mkdir()
	seat = seats / "seat0"
	(sessions / "c1").write_text("CLASS=greeter\nTYPE=wayland\n")
	(sessions / "c2").write_text("CLASS=user\nTYPE=tty\n")
	(sessions / "c3").write_text("CLASS=user\nTYPE=wayland\n")
	for active in ("c1", "c2", "c3", "missing"):
		seat.write_text(f"ACTIVE={active}\n")
		result.append(session._greeterHandedOff(seats, sessions))
""",
		prepare="appDir",
	)
	assert done.error is None, done.error
	assert done.value == [False, False, True, False]
