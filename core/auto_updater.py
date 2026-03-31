"""
RZ Upscaller - Auto Updater (GitHub-only)
"""

import os
import sys
import tempfile
import logging
import subprocess

logger = logging.getLogger(__name__)

CURRENT_VERSION = "1.0.0"
GITHUB_REPO = "rezars19/rz-upscaller"
GITHUB_API_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"


def get_app_path():
    if getattr(sys, 'frozen', False):
        return sys.executable
    return os.path.abspath(sys.argv[0])


def is_frozen():
    return getattr(sys, 'frozen', False)


def get_current_version():
    return CURRENT_VERSION


def check_for_updates():
    try:
        from packaging.version import Version
    except ImportError:
        return None
    try:
        import requests
        resp = requests.get(GITHUB_API_URL, timeout=15, headers={
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "RZUpscaller-Updater/1.0"
        })
        if resp.status_code != 200:
            return None
        data = resp.json()
        tag = data.get("tag_name", "")
        version = tag.lstrip("v")
        if not version:
            return None
        if Version(version) <= Version(CURRENT_VERSION):
            return None
        release_notes = data.get("body", "")
        is_mandatory = "[MANDATORY]" in release_notes.upper() if release_notes else False
        download_url = None
        for asset in data.get("assets", []):
            if asset.get("name", "").lower().endswith(".exe"):
                download_url = asset.get("browser_download_url", "")
                break
        if not download_url:
            return None
        return {
            "version": version,
            "release_notes": release_notes,
            "download_url": download_url,
            "is_mandatory": is_mandatory,
        }
    except Exception as e:
        logger.warning(f"Update check failed: {e}")
        return None


def download_update(download_url, on_progress=None):
    try:
        import requests
        temp_file = os.path.join(tempfile.gettempdir(), "RZUpscaller_update.exe")
        resp = requests.get(download_url, stream=True, timeout=120, headers={
            "User-Agent": "RZUpscaller-Updater/1.0",
            "Accept": "application/octet-stream"
        })
        resp.raise_for_status()
        if "text/html" in resp.headers.get("Content-Type", ""):
            return None
        total = int(resp.headers.get('Content-Length', 0))
        if 0 < total < 1_000_000:
            return None
        downloaded = 0
        with open(temp_file, 'wb') as f:
            for chunk in resp.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if on_progress and total > 0:
                        on_progress(
                            (downloaded / total) * 100,
                            downloaded / (1024*1024),
                            total / (1024*1024),
                        )
        if os.path.getsize(temp_file) < 1_000_000:
            os.remove(temp_file)
            return None
        with open(temp_file, 'rb') as f:
            if f.read(2) != b'MZ':
                os.remove(temp_file)
                return None
        return temp_file
    except Exception as e:
        logger.error(f"Download failed: {e}")
        return None


def apply_update_and_restart(downloaded_file):
    if not is_frozen():
        return False
    current_exe = get_app_path()
    backup_exe = current_exe + ".old"
    batch = os.path.join(tempfile.gettempdir(), "rz_upscaller_updater.bat")
    pid = str(os.getpid())
    script = f"""@echo off
title RZ Upscaller - Updating...
echo Waiting for application to close...
:wait_loop
timeout /t 1 /nobreak >nul
tasklist /FI "PID eq {pid}" 2>nul | find /i "{pid}" >nul
if not errorlevel 1 goto wait_loop
timeout /t 2 /nobreak >nul
if exist "{backup_exe}" del /f /q "{backup_exe}"
move /y "{current_exe}" "{backup_exe}"
move /y "{downloaded_file}" "{current_exe}"
start "" "{current_exe}"
timeout /t 3 /nobreak >nul
if exist "{backup_exe}" del /f /q "{backup_exe}"
del /f /q "%~f0"
exit
"""
    try:
        with open(batch, 'w', encoding='utf-8') as f:
            f.write(script)
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 0
        subprocess.Popen(['cmd', '/c', batch], startupinfo=si,
                         creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        return True
    except Exception as e:
        logger.error(f"Failed to start updater: {e}")
        return False
