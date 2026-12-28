"""Build the Windows installer with Inno Setup. Run build_exe.py first.

Output: dist/IPLookupSetup.exe
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP = ROOT / "IP Lookup Utility.py"
EXE = ROOT / "dist" / "IP Lookup Utility" / "IP Lookup Utility.exe"


def find_iscc() -> Path:
    for var in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        base = Path(os.environ.get(var, ""))
        for folder in ("Inno Setup 7", "Programs/Inno Setup 7"):
            if (base / folder / "ISCC.exe").is_file():
                return base / folder / "ISCC.exe"
    sys.exit("Inno Setup 7 not found. Get it from https://jrsoftware.org/isdl.php")


def main() -> None:
    if not EXE.is_file():
        sys.exit("No build found. Run build_exe.py first.")
    sources = [APP, ROOT / "utils.py", ROOT / "public_ip.py"]
    if any(s.exists() and s.stat().st_mtime > EXE.stat().st_mtime for s in sources):
        sys.exit("The code has changed since the exe was built. Run build_exe.py again first.")

    match = re.search(r'self\.ver = "([\d.]+)"', APP.read_text(encoding="utf-8"))
    if not match:
        sys.exit(f"Could not find self.ver in {APP.name}")
    version = match.group(1)

    subprocess.run([str(find_iscc()), f"/DAppVersion={version}", str(ROOT / "installer.iss")],
                   cwd=ROOT, check=True)
    print(f"\nSETUP OK: {ROOT / 'dist' / 'IPLookupSetup.exe'} (version {version})")


if __name__ == "__main__":
    main()
