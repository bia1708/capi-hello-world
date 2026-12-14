# Labgrid PoC — stage 2

Reads the DK-E8 console UART (labgrid) **and** resets the board between runs
by shelling out to SEGGER's `JLinkExe` from a pytest fixture. The test now
asserts the counter restarts at `#1`, not just "any counter value".

Stage 3 will add automated flashing. A later cleanup can wrap the reset in a
proper labgrid custom driver (labgrid 26 doesn't ship a J-Link driver; the
built-in `OpenOCDDriver` would need an Alif-specific OpenOCD config).

## One-time setup (on the board host)

```bash
cd my-capi-hello-world/tests/labgrid
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

sudo usermod -aG dialout "$USER"   # for /dev/ttyACM*; log out + back in
```

Install SEGGER J-Link Software:

```bash
# Download J-Link Software and Documentation pack for Linux, DEB installer,
# from https://www.segger.com/downloads/jlink/
sudo dpkg -i ~/Downloads/JLink_Linux_*_x86_64.deb
# unplug + replug the board so the udev rule takes effect
```

Find your DK-E8's exact J-Link device name:

```bash
JLinkExe
# at the first prompt, when it asks for a device:
#   ?
# search "AE722" or "Alif" in the device picker, note the exact string,
# then type q to exit.
```

Export it (and optionally the probe serial if more than one J-Link is on this
host):

```bash
export JLINK_DEVICE=AE722F80F55D5XX_M55_HP   # replace with the string you picked
# export JLINK_SERIAL=0001234567              # optional, only if disambiguation is needed
```

## Per-session

1. Plug the DK-E8 in. The console UART (where `Hello, World!` is printed)
   should enumerate as `/dev/ttyACM0`; adjust `env.yaml` if your host is
   different (prefer the stable path under `/dev/serial/by-id/`).

2. Flash `hello_capi` to the board (manual CMake flow is fine for this
   stage; stage 3 automates it).

3. Run the test:
   ```bash
   source .venv/bin/activate
   pytest --lg-env env.yaml -s
   ```

   The fixture resets the board via `JLinkExe` before expecting output, so
   the counter starts at `#1` every run — no more manual reset button.

## What this stage proves

- SEGGER J-Link tools can drive the onboard J-Link OB to reset the SE.
- A pytest fixture integrates cleanly alongside labgrid's `target` fixture.
- The hello_capi app comes up deterministically after reset, within 15 s.

## Troubleshooting

- `JLinkExe: command not found` → the DEB didn't install, or install path
  isn't on `PATH`. Symlink `/opt/SEGGER/JLink/JLinkExe` into `~/.local/bin`.
- `Could not connect to target. Please check power, connection and settings`
  → make sure the J-Link is talking to the right connector on the DK-E8
  (there's an SWD header separate from the SE UART USB). The onboard J-Link
  OB drives SWD by default — no jumper changes.
- `expect` times out with no match → use `-s` to see what the console is
  actually printing. Confirm `hello_capi` is flashed (it may have been
  overwritten by a bad image).
