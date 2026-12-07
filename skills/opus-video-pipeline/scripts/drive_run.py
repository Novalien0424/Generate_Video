#!/usr/bin/env python3
"""Run a command that can read Google Drive for desktop files from an SSH / headless session.

Over SSH (Tailscale SSH, tmux started from it) macOS starts processes with on-demand file
download switched off, so touching a Drive file or folder that is not cached locally fails with
"Resource deadlock avoided" (EDEADLK). This turns the per-process policy on and then runs the
command; child processes inherit it.

  drive_run.py ls "$DRIVE/AI_Stuff/AI_Video/Source"
  drive_run.py cp -n "$DRIVE/…/source.pptx" videos/<slug>/input/
  drive_run.py --root          print the "My Drive" path and exit

Copy inputs into the project and work on the copies; do not render from the mount.
"""
import ctypes
import glob
import os
import sys

IOPOL_TYPE_VFS_MATERIALIZE_DATALESS_FILES = 3
IOPOL_SCOPE_PROCESS = 0
IOPOL_MATERIALIZE_DATALESS_FILES_ON = 2


def enable_on_demand():
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.setiopolicy_np(IOPOL_TYPE_VFS_MATERIALIZE_DATALESS_FILES, IOPOL_SCOPE_PROCESS,
                           IOPOL_MATERIALIZE_DATALESS_FILES_ON) != 0:
        raise SystemExit(f"setiopolicy_np failed: errno {ctypes.get_errno()}")


def drive_root():
    # The folder carries the macOS language's name: "我的雲端硬碟" on a Traditional Chinese system.
    base = os.path.expanduser("~/Library/CloudStorage/GoogleDrive-*/")
    roots = sorted(r for name in ("My Drive", "我的雲端硬碟") for r in glob.glob(base + name))
    if not roots:
        raise SystemExit("Google Drive for desktop mount not found (is the app running and signed in?)")
    return roots[0]


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return
    if args[0] == "--root":
        print(drive_root())
        return
    if sys.platform != "darwin":
        raise SystemExit("drive_run.py is for macOS")
    enable_on_demand()
    os.environ.setdefault("DRIVE", drive_root())
    os.execvp(args[0], args)


if __name__ == "__main__":
    main()
