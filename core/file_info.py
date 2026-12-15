from pathlib import Path
import mimetypes
from datetime import datetime


def get_file_info(file_path):

    file_path = Path(file_path)

    # Check whether file exists
    if not file_path.exists():
        raise FileNotFoundError("File does not exist.")

    if not file_path.is_file():
        raise ValueError("Selected path is not a file.")

    # Get file details
    file_size = file_path.stat().st_size
    file_type, encoding = mimetypes.guess_type(file_path.name)

    # Convert file size into readable format
    if file_size < 1024:
        readable_size = f"{file_size} Bytes"

    elif file_size < 1024 ** 2:
        readable_size = f"{file_size / 1024:.2f} KB"

    elif file_size < 1024 ** 3:
        readable_size = f"{file_size / (1024 ** 2):.2f} MB"

    else:
        readable_size = f"{file_size / (1024 ** 3):.2f} GB"

    # Get modification time
    modified_time = datetime.fromtimestamp(
        file_path.stat().st_mtime
    )

    # Return file information
    return {
        "filename": file_path.name,
        "extension": file_path.suffix.lower(),
        "file_size": file_size,
        "readable_size": readable_size,
        "file_type": file_type or "Unknown",
        "modified_time": modified_time.strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    }