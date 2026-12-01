"""Desktop application launcher for the 3D Printer Queue Manager.

Starts the FastAPI backend if it is not already listening on port 5000 and
opens the React SPA inside a standalone Chromium App Mode desktop window
(without browser tabs, address bar, or toolbars).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path
from typing import Optional

APP_URL = "http://127.0.0.1:5000"
HEALTH_URL = f"{APP_URL}/health"
PROJECT_ROOT = Path(__file__).resolve().parent
BACKEND_DIR = PROJECT_ROOT / "backend"
INSTANCE_DIR = PROJECT_ROOT / "instance"
PROFILE_DIR = INSTANCE_DIR / "desktop_app_profile"


def is_server_healthy(timeout_sec: float = 1.5) -> bool:
    """Return True if the backend /health endpoint responds with HTTP 200."""
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=timeout_sec) as resp:
            return resp.status == 200
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def find_chromium_browser() -> Optional[Path]:
    """Locate Microsoft Edge or Google Chrome on Windows for App Mode."""
    candidates = [
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
        Path(os.environ.get("ProgramFiles", "")) / "Microsoft" / "Edge" / "Application" / "msedge.exe",
        Path(os.environ.get("ProgramFiles", "")) / "Google" / "Chrome" / "Application" / "chrome.exe",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Google" / "Chrome" / "Application" / "chrome.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "Application" / "chrome.exe",
    ]
    for path in candidates:
        if path and path.is_file():
            return path

    for exe in ("msedge.exe", "chrome.exe", "google-chrome", "chromium"):
        found = shutil.which(exe)
        if found:
            return Path(found)
    return None


def start_backend_server() -> subprocess.Popen[bytes]:
    """Launch the FastAPI uvicorn server from the backend directory."""
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    log_path = INSTANCE_DIR / "desktop_server.log"
    log_file = open(log_path, "ab")

    creation_flags = 0
    if sys.platform == "win32" and hasattr(subprocess, "CREATE_NO_WINDOW"):
        creation_flags = subprocess.CREATE_NO_WINDOW

    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "5000",
        ],
        cwd=str(BACKEND_DIR),
        stdout=log_file,
        stderr=subprocess.STDOUT,
        creationflags=creation_flags,
    )

    deadline = time.monotonic() + 25.0
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(
                f"Backend server exited unexpectedly (code {proc.returncode}). Check {log_path}"
            )
        if is_server_healthy():
            return proc
        time.sleep(0.4)

    proc.terminate()
    raise TimeoutError("Timed out waiting for 3D Printer Queue Manager backend to become healthy.")


def launch_app_window(browser_path: Optional[Path]) -> Optional[subprocess.Popen[bytes]]:
    """Open the UI in a standalone desktop application window."""
    if browser_path is None:
        webbrowser.open(APP_URL)
        return None

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    args = [
        str(browser_path),
        f"--app={APP_URL}",
        f"--user-data-dir={PROFILE_DIR}",
        "--window-size=1440,920",
        "--window-position=80,40",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-features=Translate",
    ]
    return subprocess.Popen(args, cwd=str(PROJECT_ROOT))


def main() -> int:
    parser = argparse.ArgumentParser(description="Launch 3D Printer Queue Manager as a desktop application.")
    parser.add_argument(
        "--no-wait",
        action="store_true",
        help="Exit after launching the desktop window instead of waiting for window close.",
    )
    args = parser.parse_args()

    started_server: Optional[subprocess.Popen[bytes]] = None
    if not is_server_healthy():
        print("[*] Starting 3D Printer Queue Manager backend server...")
        started_server = start_backend_server()
        print("[+] Backend is healthy at", APP_URL)
    else:
        print("[+] Connected to active backend at", APP_URL)

    browser_path = find_chromium_browser()
    if browser_path:
        print(f"[*] Launching standalone Application UI via {browser_path.name}...")
    else:
        print("[!] Edge/Chrome not found; opening default browser...")

    window_proc = launch_app_window(browser_path)

    if args.no_wait or window_proc is None:
        return 0

    try:
        if started_server is not None:
            print("[*] Desktop Application UI is active. Close the app window to shut down the server.")
            window_proc.wait()
    finally:
        if started_server is not None and started_server.poll() is None:
            print("[*] Stopping backend server...")
            started_server.terminate()
            try:
                started_server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                started_server.kill()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
