"""
BloodScan AI — One-Click Launcher
==================================
Starts both the FastAPI backend and the Vite React frontend
in parallel. Press Ctrl+C to shut down both servers.

Usage:  python run.py
"""

import subprocess
import sys
import os
import signal
import time
import webbrowser
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT        = Path(__file__).resolve().parent
BACKEND_DIR = ROOT / "backend"
FRONTEND_DIR = ROOT / "frontend"
VENV_DIR    = BACKEND_DIR / "venv"

# ── Resolve venv Python & pip ──────────────────────────────────────────────
if sys.platform == "win32":
    VENV_PYTHON = VENV_DIR / "Scripts" / "python.exe"
    VENV_PIP    = VENV_DIR / "Scripts" / "pip.exe"
else:
    VENV_PYTHON = VENV_DIR / "bin" / "python"
    VENV_PIP    = VENV_DIR / "bin" / "pip"

# ── Config ─────────────────────────────────────────────────────────────────
BACKEND_PORT  = 8000
FRONTEND_PORT = 5173
OPEN_BROWSER  = True

processes: list[subprocess.Popen] = []


def log(tag: str, msg: str):
    colors = {"INFO": "\033[96m", "OK": "\033[92m", "WARN": "\033[93m", "ERR": "\033[91m"}
    reset = "\033[0m"
    color = colors.get(tag, "")
    print(f"{color}[{tag}]{reset} {msg}")


def ensure_venv():
    """Create the backend virtual-env if it doesn't exist."""
    if VENV_PYTHON.exists():
        return
    log("INFO", "Creating backend virtual environment …")
    subprocess.check_call([sys.executable, "-m", "venv", str(VENV_DIR)])
    log("OK", "Virtual environment created.")


def install_backend_deps():
    """Install backend Python dependencies inside the venv."""
    req = BACKEND_DIR / "requirements.txt"
    if not req.exists():
        log("WARN", "requirements.txt not found — skipping pip install.")
        return
    log("INFO", "Installing backend dependencies (this may take a moment) …")
    subprocess.check_call(
        [str(VENV_PIP), "install", "-q", "-r", str(req)],
        cwd=str(BACKEND_DIR),
    )
    log("OK", "Backend dependencies installed.")


def install_frontend_deps():
    """Run npm install if node_modules is missing."""
    if (FRONTEND_DIR / "node_modules").exists():
        return
    log("INFO", "Installing frontend dependencies …")
    subprocess.check_call(["npm", "install"], cwd=str(FRONTEND_DIR), shell=True)
    log("OK", "Frontend dependencies installed.")


def start_backend() -> subprocess.Popen:
    """Launch uvicorn via the venv Python."""
    log("INFO", f"Starting backend on http://localhost:{BACKEND_PORT} …")
    proc = subprocess.Popen(
        [
            str(VENV_PYTHON), "-m", "uvicorn",
            "main:app", "--reload",
            "--host", "0.0.0.0",
            "--port", str(BACKEND_PORT),
        ],
        cwd=str(BACKEND_DIR),
        # Merge stdout/stderr so everything shows in one console
        stdout=sys.stdout,
        stderr=sys.stderr,
    )
    return proc


def start_frontend() -> subprocess.Popen:
    """Launch Vite dev server."""
    log("INFO", f"Starting frontend on http://localhost:{FRONTEND_PORT} …")
    proc = subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=str(FRONTEND_DIR),
        stdout=sys.stdout,
        stderr=sys.stderr,
        shell=True,
    )
    return proc


def cleanup(*_):
    """Terminate all child processes gracefully."""
    log("INFO", "Shutting down …")
    for proc in processes:
        try:
            if sys.platform == "win32":
                proc.terminate()
            else:
                os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except (ProcessLookupError, OSError):
            pass
    log("OK", "All servers stopped. Goodbye!")
    sys.exit(0)


# ── Main ───────────────────────────────────────────────────────────────────
def main():
    print()
    print("================================================")
    print("        BloodScan AI  -- Launcher               ")
    print("================================================")
    print("  Backend : FastAPI + Uvicorn (port 8000)       ")
    print("  Frontend: Vite + React     (port 5173)        ")
    print("  Press Ctrl+C to stop both servers.            ")
    print("================================================")
    print()

    # 1. Ensure dependencies
    ensure_venv()
    install_backend_deps()
    install_frontend_deps()

    # 2. Register signal handlers for clean shutdown
    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)

    # 3. Start servers
    backend_proc = start_backend()
    processes.append(backend_proc)

    time.sleep(2)  # Give the backend a moment to boot

    frontend_proc = start_frontend()
    processes.append(frontend_proc)

    # 4. Open browser
    if OPEN_BROWSER:
        time.sleep(3)
        url = f"http://localhost:{FRONTEND_PORT}"
        log("OK", f"Opening {url} in your browser …")
        webbrowser.open(url)

    # 5. Wait for either process to exit
    log("OK", "Both servers running. Press Ctrl+C to stop.\n")
    try:
        while True:
            # Check if either process died unexpectedly
            if backend_proc.poll() is not None:
                log("ERR", f"Backend exited with code {backend_proc.returncode}")
                cleanup()
            if frontend_proc.poll() is not None:
                log("ERR", f"Frontend exited with code {frontend_proc.returncode}")
                cleanup()
            time.sleep(1)
    except KeyboardInterrupt:
        cleanup()


if __name__ == "__main__":
    main()
