
import socket

import pytest

from core import downloader


# -------------------------------------------------
# Fake HTTP response for testing without internet
# -------------------------------------------------

class FakeResponse:

    def __init__(self, content=b"SecureFile test content", headers=None):
        self.content = content
        self.headers = headers or {
            "Content-Length": str(len(content))
        }
        self.status_code = 200
        self.closed = False

    def iter_content(self, chunk_size):
        yield self.content

    def raise_for_status(self):
        pass

    def close(self):
        self.closed = True


class FakeSession:

    def __init__(self, response):
        self.response = response
        self.trust_env = True

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def get(self, *args, **kwargs):
        return self.response


# -------------------------------------------------
# URL validation tests
# -------------------------------------------------

def test_valid_public_url(monkeypatch):

    def fake_getaddrinfo(*args, **kwargs):
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", 443))
        ]

    monkeypatch.setattr(
        downloader.socket,
        "getaddrinfo",
        fake_getaddrinfo
    )

    result = downloader.validate_url("https://example.com/file.txt")

    assert result.scheme == "https"
    assert result.hostname == "example.com"


def test_invalid_scheme():

    with pytest.raises(ValueError):
        downloader.validate_url("ftp://example.com/file.txt")


def test_localhost_is_blocked():

    with pytest.raises(ValueError):
        downloader.validate_url("http://localhost/file.txt")


def test_private_ip_is_blocked(monkeypatch):

    def fake_getaddrinfo(*args, **kwargs):
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.168.1.1", 80))
        ]

    monkeypatch.setattr(
        downloader.socket,
        "getaddrinfo",
        fake_getaddrinfo
    )

    with pytest.raises(ValueError):
        downloader.validate_url("http://example.com/file.txt")


# -------------------------------------------------
# Filename tests
# -------------------------------------------------

def test_safe_filename():

    response = FakeResponse(
        headers={
            "Content-Disposition": 'attachment; filename="test file.txt"'
        }
    )

    filename = downloader.get_safe_filename(
        "https://example.com/file.txt",
        response
    )

    assert filename == "test file.txt"


def test_unsafe_filename_characters_are_removed():

    response = FakeResponse(
        headers={
            "Content-Disposition": 'attachment; filename="test/file?.txt"'
        }
    )

    filename = downloader.get_safe_filename(
        "https://example.com/file.txt",
        response
    )

    assert "/" not in filename
    assert "?" not in filename


# -------------------------------------------------
# Download tests
# -------------------------------------------------

def setup_fake_download(monkeypatch, response, tmp_path):

    fake_session = FakeSession(response)

    monkeypatch.setattr(
        downloader.requests,
        "Session",
        lambda: fake_session
    )

    def fake_validate_url(url):
        from urllib.parse import urlparse
        return urlparse(url)

    monkeypatch.setattr(
        downloader,
        "validate_url",
        fake_validate_url
    )

    monkeypatch.setattr(
        downloader,
        "calculate_hashes",
        lambda path: {
            "SHA-256": "test_hash_256",
            "SHA-512": "test_hash_512",
            "SHA3-256": "test_hash_sha3",
            "BLAKE2b-256": "test_hash_blake"
        }
    )


def test_successful_download(monkeypatch, tmp_path):

    content = b"SecureFile test content"

    response = FakeResponse(content)

    setup_fake_download(
        monkeypatch,
        response,
        tmp_path
    )

    result = downloader.download_file(
        "https://example.com/test.txt",
        tmp_path
    )

    assert result["filename"] == "test.txt"
    assert result["size"] == len(content)
    assert result["status"] == "Downloaded"
    assert result["hashes"]["SHA-256"] == "test_hash_256"

    downloaded_file = tmp_path / "test.txt"

    assert downloaded_file.exists()
    assert downloaded_file.read_bytes() == content


def test_download_size_mismatch(monkeypatch, tmp_path):

    response = FakeResponse(
        content=b"Short content",
        headers={"Content-Length": "1000"}
    )

    setup_fake_download(
        monkeypatch,
        response,
        tmp_path
    )

    with pytest.raises(ValueError, match="Content-Length"):

        downloader.download_file(
            "https://example.com/test.txt",
            tmp_path
        )

    assert not (tmp_path / "test.txt").exists()


def test_empty_download_is_rejected(monkeypatch, tmp_path):

    response = FakeResponse(
        content=b"",
        headers={"Content-Length": "0"}
    )

    setup_fake_download(
        monkeypatch,
        response,
        tmp_path
    )

    with pytest.raises(ValueError, match="empty"):

        downloader.download_file(
            "https://example.com/test.txt",
            tmp_path
        )

    assert not (tmp_path / "test.txt").exists()


def test_existing_file_is_not_overwritten(monkeypatch, tmp_path):

    existing_file = tmp_path / "test.txt"
    existing_file.write_text("Original file")

    response = FakeResponse(b"New content")

    setup_fake_download(
        monkeypatch,
        response,
        tmp_path
    )

    with pytest.raises(FileExistsError):

        downloader.download_file(
            "https://example.com/test.txt",
            tmp_path
        )

    assert existing_file.read_text() == "Original file"
