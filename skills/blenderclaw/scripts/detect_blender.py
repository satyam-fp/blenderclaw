#!/usr/bin/env python3
"""Detect Blender installation and verify it works."""

import os
import platform
import shutil
import subprocess
import sys
import json


COMMON_PATHS = {
    "Darwin": [
        "/Applications/Blender.app/Contents/MacOS/Blender",
        os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
    ],
    "Linux": [
        "/usr/bin/blender",
        "/usr/local/bin/blender",
        "/snap/bin/blender",
        os.path.expanduser("~/.local/bin/blender"),
    ],
    "Windows": [
        r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe",
        r"C:\Program Files\Blender Foundation\Blender 4.4\blender.exe",
    ],
}

CACHE_FILE = os.path.join("output", ".blender_path")


def find_blender():
    """Find the Blender executable."""
    # Check cache first
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE) as f:
            cached = f.read().strip()
        if os.path.isfile(cached) and os.access(cached, os.X_OK):
            return cached

    # Check PATH
    path_blender = shutil.which("blender")
    if path_blender:
        return path_blender

    # Check common install locations
    system = platform.system()
    for path in COMMON_PATHS.get(system, []):
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path

    return None


def verify_blender(blender_path):
    """Verify Blender works and get version info."""
    try:
        result = subprocess.run(
            [blender_path, "--background", "--python-expr",
             "import bpy; import json; print('BLENDER_INFO:' + json.dumps({'version': '.'.join(map(str, bpy.app.version))}))"],
            capture_output=True, text=True, timeout=30
        )
        for line in (result.stdout + result.stderr).split("\n"):
            line = line.strip()
            if line.startswith("BLENDER_INFO:"):
                return json.loads(line[len("BLENDER_INFO:"):])
    except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError):
        pass

    # Fallback: just check --version flag
    try:
        result = subprocess.run(
            [blender_path, "--version"],
            capture_output=True, text=True, timeout=10
        )
        for line in result.stdout.split("\n"):
            if "Blender" in line and any(c.isdigit() for c in line):
                version = line.strip().split()[-1] if line.strip().split() else "unknown"
                return {"version": version}
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass

    return None


def main():
    blender_path = find_blender()

    if not blender_path:
        print(json.dumps({
            "status": "not_found",
            "message": "Blender not found. Install from https://www.blender.org/download/",
            "hint_macos": "brew install blender",
            "hint_linux": "sudo apt install blender  OR  sudo snap install blender",
            "hint_windows": "Download from blender.org and install to default location",
        }))
        sys.exit(1)

    info = verify_blender(blender_path)
    if not info:
        print(json.dumps({
            "status": "error",
            "message": f"Blender found at {blender_path} but failed to run.",
            "path": blender_path,
        }))
        sys.exit(1)

    # Cache the path
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
    with open(CACHE_FILE, "w") as f:
        f.write(blender_path)

    print(json.dumps({
        "status": "ok",
        "path": blender_path,
        "version": info["version"],
        "cached": CACHE_FILE,
    }))


if __name__ == "__main__":
    main()
