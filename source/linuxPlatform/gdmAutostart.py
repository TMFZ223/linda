"""The machine-wide preference for starting Linda in the GNOME greeter."""

import os
import shutil
import subprocess

try:
	from linuxPlatform.installPaths import gdmHelper
except ImportError:
	gdmHelper = None

_FLAG = "/etc/linda-gdm-enabled"


def isAvailable() -> bool:
	return bool(gdmHelper and os.access(gdmHelper, os.X_OK) and shutil.which("pkexec"))


def isEnabled() -> bool:
	return os.path.isfile(_FLAG)


def setEnabled(enable: bool) -> None:
	if enable == isEnabled():
		return
	if not gdmHelper:
		raise OSError("the Linda GDM settings helper is missing")
	subprocess.run(
		["pkexec", "--disable-internal-agent", gdmHelper, "enable" if enable else "disable"], check=True
	)
	if enable != isEnabled():
		raise OSError("the Linda GDM settings helper did not update the preference")
