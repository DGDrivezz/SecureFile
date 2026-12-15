
from core.hashing import calculate_single_hash


def verify_file(file_path, expected_hash, algorithm="SHA-256"):

    # Check whether an expected hash was provided
    if not expected_hash or not expected_hash.strip():
        raise ValueError("Expected hash cannot be empty.")

    # Calculate the current file hash
    actual_hash = calculate_single_hash(
        file_path,
        algorithm
    )

    # Compare both hashes
    matches = actual_hash.lower() == expected_hash.strip().lower()

    # Return verification results
    return {
        "algorithm": algorithm,
        "expected_hash": expected_hash.strip().lower(),
        "actual_hash": actual_hash,
        "matches": matches,
        "status": "MATCH" if matches else "MISMATCH"
    }
