
import os
import tempfile
from pathlib import Path

from core.hashing import calculate_single_hash


def calculate_avalanche(file_path, algorithm="SHA-256"):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError("The selected file does not exist.")

    if not file_path.is_file():
        raise ValueError("The selected path is not a file.")

    if file_path.stat().st_size == 0:
        raise ValueError("File cannot be empty.")

    # Calculate original hash
    original_hash = calculate_single_hash(
        file_path,
        algorithm
    )

    temp_path = None

    try:
        # Create a temporary modified copy
        with tempfile.NamedTemporaryFile(
            delete=False
        ) as temp_file:

            temp_path = temp_file.name

            with open(file_path, "rb") as original_file:

                first_chunk = True

                while True:
                    chunk = original_file.read(1024 * 1024)

                    if not chunk:
                        break

                    # Flip one bit in the first byte only
                    if first_chunk:
                        modified_chunk = bytearray(chunk)
                        modified_chunk[0] ^= 1
                        chunk = modified_chunk
                        first_chunk = False

                    temp_file.write(chunk)

        # Calculate modified hash
        modified_hash = calculate_single_hash(
            temp_path,
            algorithm
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

    # Compare hash bits
    original_bits = bin(int(original_hash, 16))[2:].zfill(
        len(original_hash) * 4
    )

    modified_bits = bin(int(modified_hash, 16))[2:].zfill(
        len(modified_hash) * 4
    )

    changed_bits = sum(
        a != b
        for a, b in zip(original_bits, modified_bits)
    )

    total_bits = len(original_bits)

    percentage = (changed_bits / total_bits) * 100

    return {
        "algorithm": algorithm,
        "changed_bits": changed_bits,
        "total_bits": total_bits,
        "percentage": percentage,
        "original_hash": original_hash,
        "modified_hash": modified_hash
    }
