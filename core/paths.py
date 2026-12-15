
import os
import shutil
from pathlib import Path

# =========================================================
# SECUREFILE USER DATA DIRECTORY
# =========================================================

LOCAL_APP_DATA = Path(
    os.environ.get(
        "LOCALAPPDATA",
        Path.home() / "AppData" / "Local"
    )
)

APP_DATA_DIR = LOCAL_APP_DATA / "SecureFile"

# =========================================================
# APPLICATION DATA FOLDERS
# =========================================================

DATABASE_PATH = APP_DATA_DIR / "securefile.db"

DOWNLOAD_FOLDER = APP_DATA_DIR / "downloads"

TEMP_FOLDER = APP_DATA_DIR / "temporary"

REPORT_FOLDER = APP_DATA_DIR / "reports"


# =========================================================
# CREATE REQUIRED DIRECTORIES
# =========================================================

def initialize_storage():

    APP_DATA_DIR.mkdir(parents=True, exist_ok=True)

    DOWNLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    TEMP_FOLDER.mkdir(parents=True, exist_ok=True)

    REPORT_FOLDER.mkdir(parents=True, exist_ok=True)

    # Preserve an existing development database
    # when moving to the new storage location.

    old_database = (
        Path(__file__).resolve().parent.parent
        / "database"
        / "securefile.db"
    )

    if old_database.exists() and not DATABASE_PATH.exists():

        shutil.copy2(
            old_database,
            DATABASE_PATH
        )
