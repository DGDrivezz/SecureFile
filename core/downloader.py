
import os
import re
import time
import ipaddress
import socket
import tempfile

from pathlib import Path
from urllib.parse import urlparse, unquote, urljoin

import requests

from core.hashing import calculate_hashes


CHUNK_SIZE = 1024 * 1024
TIMEOUT = (10, 30)
MAX_REDIRECTS = 5


def validate_url(url):
    """Allow only HTTP and HTTPS URLs pointing to public addresses."""

    if not isinstance(url, str) or not url.strip():
        raise ValueError("A valid URL is required.")

    parsed = urlparse(url)

    if parsed.scheme.lower() not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    if not parsed.hostname:
        raise ValueError("Invalid URL.")

    if parsed.username or parsed.password:
        raise ValueError(
            "URLs containing login credentials are not allowed."
        )

    hostname = parsed.hostname.lower().rstrip(".")

    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("Local addresses are not allowed.")

    try:
        addresses = socket.getaddrinfo(
            hostname,
            parsed.port or (443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM
        )

    except (socket.gaierror, ValueError):
        raise ValueError("Could not resolve the server address.")

    if not addresses:
        raise ValueError("The server address could not be resolved.")

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0].split("%")[0])

        if not ip.is_global:
            raise ValueError(
                "Private or non-public server addresses are blocked."
            )

    return parsed


def get_safe_filename(url, response):
    """Create a safe filename from the URL or response headers."""

    content_disposition = response.headers.get(
        "Content-Disposition", ""
    )

    match = re.search(
        r'filename="?([^";]+)',
        content_disposition,
        re.IGNORECASE
    )

    if match:
        filename = unquote(match.group(1))

    else:
        filename = Path(
            unquote(urlparse(url).path)
        ).name

    filename = re.sub(
        r'[<>:"/\\|?*\x00-\x1f]',
        "_",
        filename
    )

    filename = filename.strip(" .")

    if not filename:
        filename = "downloaded_file"

    reserved_names = {
        "CON", "PRN", "AUX", "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10))
    }

    stem = Path(filename).stem

    if stem.upper() in reserved_names:
        filename = f"download_{filename}"

    return filename[:150]


def download_file(url, destination_folder, progress_callback=None):
    """
    Download a file and calculate its four cryptographic hashes.

    No artificial file-size limit is applied.

    progress_callback receives:
    {
        "downloaded": downloaded_bytes,
        "total": total_bytes_or_None,
        "speed": bytes_per_second,
        "percentage": percentage_or_None
    }
    """

    validate_url(url)

    destination = Path(destination_folder).resolve()
    destination.mkdir(parents=True, exist_ok=True)

    downloaded_path = None
    temporary_path = None
    response = None
    finalized_by_us = False

    try:
        with requests.Session() as session:

            session.trust_env = False

            current_url = url

            for redirect_number in range(MAX_REDIRECTS + 1):

                validate_url(current_url)

                response = session.get(
                    current_url,
                    stream=True,
                    allow_redirects=False,
                    timeout=TIMEOUT,
                    verify=True,
                    headers={
                        "Accept-Encoding": "identity"
                    }
                )

                if response.status_code in (
                    301, 302, 303, 307, 308
                ):

                    next_url = response.headers.get("Location")

                    response.close()
                    response = None

                    if not next_url:
                        raise ValueError("Invalid redirect.")

                    if redirect_number >= MAX_REDIRECTS:
                        raise ValueError("Too many redirects.")

                    current_url = urljoin(
                        current_url,
                        next_url
                    )

                    continue

                response.raise_for_status()
                break

            else:
                raise ValueError("Too many redirects.")

            filename = get_safe_filename(
                current_url,
                response
            )

            downloaded_path = destination / filename

            if downloaded_path.exists():
                raise FileExistsError(
                    "A file with this name already exists."
                )

            total_header = response.headers.get("Content-Length")

            total = (
                int(total_header)
                if total_header and total_header.isdigit()
                else None
            )

            temporary_file = tempfile.NamedTemporaryFile(
                mode="wb",
                delete=False,
                dir=destination,
                suffix=".part"
            )

            temporary_path = Path(temporary_file.name)

            downloaded = 0
            start_time = time.monotonic()

            with temporary_file:

                for chunk in response.iter_content(
                    chunk_size=CHUNK_SIZE
                ):

                    if not chunk:
                        continue

                    downloaded += len(chunk)

                    temporary_file.write(chunk)

                    elapsed = max(
                        time.monotonic() - start_time,
                        0.001
                    )

                    speed = downloaded / elapsed

                    percentage = (
                        downloaded / total * 100
                        if total is not None and total > 0
                        else None
                    )

                    if progress_callback:
                        progress_callback({
                            "downloaded": downloaded,
                            "total": total,
                            "speed": speed,
                            "percentage": percentage
                        })

            response.close()
            response = None

        if total is not None and downloaded != total:
            raise ValueError(
                "Downloaded file size does not match Content-Length."
            )

        if downloaded == 0:
            raise ValueError("The downloaded file is empty.")

        # Create the final file without overwriting an existing file.
        try:
            os.link(
                temporary_path,
                downloaded_path
            )

        except FileExistsError:
            raise FileExistsError(
                "A file with this name already exists."
            )

        except OSError as error:
            raise OSError(
                "Could not safely finalize the downloaded file."
            ) from error

        finalized_by_us = True

        temporary_path.unlink()
        temporary_path = None

        # Calculate all four cryptographic hashes.
        hashes = calculate_hashes(downloaded_path)

        return {
            "filename": downloaded_path.name,
            "path": str(downloaded_path),
            "size": downloaded,
            "hashes": hashes,
            "status": "Downloaded"
        }

    except Exception:

        if response is not None:
            response.close()

        if temporary_path and temporary_path.exists():
            temporary_path.unlink()

        # Only remove a final file created by this download.
        if (
            finalized_by_us
            and downloaded_path
            and downloaded_path.exists()
        ):
            downloaded_path.unlink()

        raise
