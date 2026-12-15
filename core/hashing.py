import hashlib
from pathlib import Path


def calculate_hashes(file_path, chunk_size=1024 * 1024):
    """
    Calculate four cryptographic hashes of a file.

    The file is read in small chunks to avoid loading
    the entire file into memory.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError("The selected file does not exist.")

    if not file_path.is_file():
        raise ValueError("The selected path is not a file.")

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    # Create hash objects
    hashers = {
        "SHA-256": hashlib.sha256(),
        "SHA-512": hashlib.sha512(),
        "SHA3-256": hashlib.sha3_256(),
        "BLAKE2b-256": hashlib.blake2b(digest_size=32)
    }

    # Read the file in chunks
    with open(file_path, "rb") as file:

        while True:
            chunk = file.read(chunk_size)

            if not chunk:
                break

            # Update all four hash algorithms
            for hasher in hashers.values():
                hasher.update(chunk)

    # Store the final hash values
    results = {}

    for name, hasher in hashers.items():
        results[name] = hasher.hexdigest()

    return results

def calculate_single_hash(file_path, algorithm, chunk_size=1024 * 1024):
    """
    Calculate one selected hashing algorithm at a time.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError("File does not exist.")

    algorithms = {
        "SHA-256": lambda: hashlib.sha256(),
        "SHA-512": lambda: hashlib.sha512(),
        "SHA3-256": lambda: hashlib.sha3_256(),
        "BLAKE2b-256": lambda: hashlib.blake2b(digest_size=32)
    }

    if algorithm not in algorithms:
        raise ValueError("Unsupported hashing algorithm.")

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    hasher = algorithms[algorithm]()

    with open(file_path, "rb") as file:
        while True:
            chunk = file.read(chunk_size)

            if not chunk:
                break

            hasher.update(chunk)

    return hasher.hexdigest()


def calculate_hash_from_data(data, algorithm, chunk_size=1024 * 1024):
    """
    Calculate a hash directly from in-memory data.

    Used by the benchmark to exclude repeated file-reading
    and file-opening time from measurements.
    """

    algorithms = {
        "SHA-256": hashlib.sha256,
        "SHA-512": hashlib.sha512,
        "SHA3-256": hashlib.sha3_256,
        "BLAKE2b-256": lambda: hashlib.blake2b(digest_size=32)
    }

    if algorithm not in algorithms:
        raise ValueError("Unsupported hashing algorithm.")

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    hasher = algorithms[algorithm]()

    with memoryview(data) as view:

        for position in range(0, len(view), chunk_size):
            hasher.update(view[position:position + chunk_size])

    return hasher.hexdigest()
