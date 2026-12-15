import hashlib
import pytest

from core.verification import verify_file


def test_successful_verification():

    content = b"SecureFile Verification Test"

    with open("verify_sample.txt", "wb") as file:
        file.write(content)

    expected_hash = hashlib.sha256(content).hexdigest()

    result = verify_file(
        "verify_sample.txt",
        expected_hash,
        "SHA-256"
    )

    assert result["matches"] is True
    assert result["status"] == "MATCH"


def test_failed_verification():

    with open("verify_sample.txt", "wb") as file:
        file.write(b"Changed file content")

    result = verify_file(
        "verify_sample.txt",
        "incorrect_hash",
        "SHA-256"
    )

    assert result["matches"] is False
    assert result["status"] == "MISMATCH"


def test_empty_expected_hash():

    with pytest.raises(ValueError):
        verify_file("verify_sample.txt", "", "SHA-256")