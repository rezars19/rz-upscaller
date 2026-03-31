"""
RZ Upscaller - Build Script
"""

import subprocess
import sys
import os
import shutil
import stat
import time


def remove_readonly(func, path, _):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def main():
    print("=" * 60)
    print("  RZ Upscaller - Build to EXE")
    print("=" * 60)
    print()

    for folder in ["build", "dist"]:
        if os.path.exists(folder):
            print(f"[*] Cleaning {folder}/...")
            try:
                shutil.rmtree(folder, onerror=remove_readonly)
            except Exception as e:
                print(f"[!] Warning: {e}")
                time.sleep(2)
                try:
                    shutil.rmtree(folder, onerror=remove_readonly)
                except Exception:
                    pass

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=RZ Upscaller",
        "--onefile",
        "--windowed",
        "--icon=icon.ico",
        "--add-data=icon.ico;.",
        "--add-data=logo.png;.",
        # Hidden imports
        "--hidden-import=customtkinter",
        "--hidden-import=PIL",
        "--hidden-import=PIL._tkinter_finder",
        "--hidden-import=cv2",
        "--hidden-import=numpy",
        "--hidden-import=packaging",
        "--hidden-import=packaging.version",
        "--hidden-import=tkinterdnd2",
        "--hidden-import=requests",
        # Collect all customtkinter data
        "--collect-all=customtkinter",
        "--collect-all=tkinterdnd2",
        # Main script
        "app.py"
    ]

    print("[*] Building exe... This may take a few minutes.")
    print()

    result = subprocess.run(cmd, cwd=os.path.dirname(os.path.abspath(__file__)))

    if result.returncode == 0:
        exe_path = os.path.join("dist", "RZ Upscaller.exe")
        if os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)
            print()
            print("=" * 60)
            print(f"  [OK] BUILD SUCCESSFUL!")
            print(f"  Output: {os.path.abspath(exe_path)}")
            print(f"  Size: {size_mb:.1f} MB")
            print("=" * 60)
        else:
            print("[!] Build finished but exe not found")
    else:
        print("[FAIL] BUILD FAILED!")
        sys.exit(1)


if __name__ == "__main__":
    main()
