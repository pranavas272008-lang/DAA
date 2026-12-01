"""Main application entry point for 3D Queue Manager DAA Capstone Platform."""

import os
import sys
from pathlib import Path

# Set working directory to backend folder so all imports and DB paths resolve cleanly
backend_dir = Path(__file__).resolve().parent / "backend"
os.chdir(backend_dir)
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import uvicorn

if __name__ == "__main__":
    print("\n=======================================================")
    print("  3D Queue Manager - Print Farm Fleet Platform")
    print("  DAA Capstone Project")
    print("  URL: http://127.0.0.1:5000")
    print("  Default Admin: admin@lab.local / AdminPass123!")
    print("=======================================================\n")
    uvicorn.run("app.main:app", host="0.0.0.0", port=5000, reload=True)
