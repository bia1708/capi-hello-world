import os
import subprocess
import tempfile

import pytest


@pytest.fixture
def reset_board():
    def _reset():
        device = os.environ.get("JLINK_DEVICE")
        if not device:
            pytest.fail("JLINK_DEVICE not set; export it to the J-Link device name "
                        "shown in `JLinkExe` (e.g. AE722F80F55D5XX_M55_HP)")
        with tempfile.NamedTemporaryFile("w", suffix=".jlink", delete=False) as f:
            f.write("r\ngo\nexit\n")
            script = f.name
        args = [
            "JLinkExe",
            "-device", device,
            "-if", "SWD",
            "-speed", "4000",
            "-AutoConnect", "1",
            "-CommanderScript", script,
        ]
        if (serial := os.environ.get("JLINK_SERIAL")):
            args[1:1] = ["-SelectEmuBySN", serial]
        subprocess.run(args, check=True)
    return _reset
