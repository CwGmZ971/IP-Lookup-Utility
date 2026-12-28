"""Build IP Lookup Utility as a one-folder Windows app with PyInstaller.

Run this with the project's own interpreter (.venv).
Output: dist/IP Lookup Utility/IP Lookup Utility.exe
"""
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "IP Lookup Utility"
ICON = ROOT / "Icon" / "LOGO.ico"


def main() -> None:
    print(f"Python: {sys.executable}")
    missing = [m for m in ("requests", "appdirs") if importlib.util.find_spec(m) is None]
    if missing:
        sys.exit(f"Missing packages: {', '.join(missing)}. Run this with the project's .venv.")

    if importlib.util.find_spec("PyInstaller") is None:
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)

    subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--noconfirm", "--onedir", "--windowed",
         "--name", NAME, "--icon", str(ICON), str(ROOT / f"{NAME}.py")],
        cwd=ROOT, check=True,
    )

    # The app loads LOGO.ico from beside the exe for its window icon.
    app_dir = ROOT / "dist" / NAME
    shutil.copy2(ICON, app_dir / "LOGO.ico")
    print(f"\nBUILD OK: {app_dir}")


if __name__ == "__main__":
    main()
