"""Build frontend and copy to backend/static for production deployment."""
import subprocess, shutil, sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
FRONTEND = ROOT / "frontend"
STATIC = ROOT / "backend" / "static"

# Build frontend
print("Building frontend...")
subprocess.run(["npm", "run", "build"], cwd=FRONTEND, check=True)

# Copy to static
if STATIC.exists():
    shutil.rmtree(STATIC)
shutil.copytree(FRONTEND / "dist", STATIC)
print(f"Copied to {STATIC}")
print("Ready for deployment!")
