
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import webview


# =========================================================
# PATHS
# =========================================================

APP_FOLDER = Path(__file__).resolve().parent

RESOURCE_FOLDER = (
    Path(sys._MEIPASS)
    if getattr(sys, "frozen", False)
    else APP_FOLDER
)

APP_FILE = RESOURCE_FOLDER / "app.py"

LOCAL_DATA = Path(
    os.environ.get("LOCALAPPDATA", Path.home())
) / "SecureFile"

LOCAL_DATA.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOCAL_DATA / "launcher.log"


# =========================================================
# CONFIGURATION
# =========================================================

HOST = "127.0.0.1"

WINDOW = None
SERVER_PROCESS = None
PORT = None


def log(message):

    with LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(f"{time.strftime('%H:%M:%S')} - {message}\n")


def find_free_port():

    with socket.socket() as sock:
        sock.bind((HOST, 0))
        return sock.getsockname()[1]


# =========================================================
# STREAMLIT CHILD PROCESS
# =========================================================

def run_streamlit_child():

    from streamlit.web.cli import main as streamlit_main

    sys.argv = [
        "streamlit",
        "run",
        str(APP_FILE),
        f"--server.address={HOST}",
        f"--server.port={PORT}",
        "--server.headless=true",
        "--server.fileWatcherType=none",
        "--browser.gatherUsageStats=false",
        "--global.developmentMode=false",
    ]

    log(f"Starting Streamlit child on port {PORT}")

    streamlit_main()


# =========================================================
# START SERVER
# =========================================================

def start_streamlit():

    global SERVER_PROCESS

    if getattr(sys, "frozen", False):

        command = [
            sys.executable,
            "--streamlit-child",
            str(PORT),
        ]

    else:

        command = [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(APP_FILE),
            f"--server.address={HOST}",
            f"--server.port={PORT}",
            "--server.headless=true",
            "--server.fileWatcherType=none",
            "--browser.gatherUsageStats=false",
            "--global.developmentMode=false",
        ]

    log(f"Launching server on port {PORT}")
    log(f"Command: {command}")

    with LOG_FILE.open("a", encoding="utf-8") as output:

        SERVER_PROCESS = subprocess.Popen(
            command,
            cwd=str(RESOURCE_FOLDER),
            stdout=output,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )


# =========================================================
# WAIT FOR SERVER
# =========================================================

def wait_and_load():

    start = time.time()

    server_url = f"http://{HOST}:{PORT}"

    while time.time() - start < 90:

        if SERVER_PROCESS.poll() is not None:

            log(
                f"Server exited with code "
                f"{SERVER_PROCESS.returncode}"
            )
            break

        try:

            with urllib.request.urlopen(
                server_url,
                timeout=2
            ):
                log("Streamlit server is ready")
                WINDOW.load_url(server_url)
                return

        except Exception:
            time.sleep(0.5)

    log("Server startup timed out")

    WINDOW.load_html("""
    <html>
    <body style="
        background:#080b14;
        color:white;
        font-family:Arial;
        display:flex;
        justify-content:center;
        align-items:center;
        height:100vh;
        text-align:center;
    ">
        <div>
            <h2>SecureFile could not start</h2>
            <p>Check the launcher log for the error.</p>
            <p style="color:#43d9f0;">
                %LOCALAPPDATA%\\SecureFile\\launcher.log
            </p>
        </div>
    </body>
    </html>
    """)


# =========================================================
# STOP SERVER
# =========================================================

def stop_streamlit():

    global SERVER_PROCESS

    if SERVER_PROCESS and SERVER_PROCESS.poll() is None:

        log("Stopping Streamlit server")

        SERVER_PROCESS.terminate()

        try:
            SERVER_PROCESS.wait(timeout=5)

        except subprocess.TimeoutExpired:
            SERVER_PROCESS.kill()


# =========================================================
# MAIN DESKTOP APPLICATION
# =========================================================

def main():

    global WINDOW, PORT

    if not APP_FILE.exists():
        raise FileNotFoundError(
            f"app.py not found: {APP_FILE}"
        )

    PORT = find_free_port()

    log("=" * 40)
    log("SecureFile starting")
    log(f"Application path: {APP_FILE}")
    log(f"Selected port: {PORT}")

    start_streamlit()

    WINDOW = webview.create_window(
        "SecureFile",
        html="""
        <html>
        <body style="
            margin:0;
            background:#080b14;
            color:white;
            font-family:Arial;
            display:flex;
            justify-content:center;
            align-items:center;
            height:100vh;
            text-align:center;
        ">
            <div>
                <h1 style="color:#8b9cff;">SECUREFILE</h1>
                <p>Initializing secure workspace...</p>
                <p style="color:#43d9f0;">Please wait</p>
            </div>
        </body>
        </html>
        """,
        width=1250,
        height=850,
        min_size=(950, 650),
        background_color="#080b14",
    )

    import threading

    threading.Thread(
        target=wait_and_load,
        daemon=True
    ).start()

    try:
        webview.start()

    finally:
        stop_streamlit()


# =========================================================
# ENTRY POINT
# =========================================================

if __name__ == "__main__":

    if (
        len(sys.argv) > 1
        and sys.argv[1] == "--streamlit-child"
    ):

        PORT = int(sys.argv[2])
        run_streamlit_child()

    else:

        main()
