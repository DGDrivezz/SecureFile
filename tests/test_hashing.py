import hashlib
from core.hashing import calculate_hashes


def test_hashing():

    # Create a sample text file
    with open("sample.txt", "w") as file:
        file.write("Hello SecureFile!")

    # Calculate hashes
    results = calculate_hashes("sample.txt")

    # Check that all four algorithms produced results
    assert len(results) == 4

    assert results["SHA-256"] == hashlib.sha256(
        b"Hello SecureFile!"
    ).hexdigest()

    assert results["SHA-512"] == hashlib.sha512(
        b"Hello SecureFile!"
    ).hexdigest()

    assert results["SHA3-256"] == hashlib.sha3_256(
        b"Hello SecureFile!"
    ).hexdigest()

    assert results["BLAKE2b-256"] == hashlib.blake2b(
        b"Hello SecureFile!", digest_size=32
    ).hexdigest()