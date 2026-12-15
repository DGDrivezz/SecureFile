
import time
import random
import statistics
import mmap

from pathlib import Path

from core.hashing import calculate_hash_from_data


ALGORITHMS = [
    "SHA-256",
    "SHA-512",
    "SHA3-256",
    "BLAKE2b-256"
]


def benchmark_hashes(file_path, iterations=10):
    """
    Compare hashing algorithms using memory-mapped file data.

    Features:
    - Three warm-up runs.
    - Randomized algorithm execution order.
    - Same input data for every algorithm.
    - File reading excluded from timed measurements.
    - Average, median, minimum, maximum and standard deviation.
    """

    if iterations < 1:
        raise ValueError("Iterations must be at least 1.")

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError("The selected file does not exist.")

    if not file_path.is_file():
        raise ValueError("The selected path is not a file.")

    file_size = file_path.stat().st_size

    timings = {
        algorithm: []
        for algorithm in ALGORITHMS
    }

    # Open and map the file only once.
    with open(file_path, "rb") as file:

        if file_size > 0:

            with mmap.mmap(
                file.fileno(),
                0,
                access=mmap.ACCESS_READ
            ) as data:

                _run_benchmark(data, timings, iterations)

        else:
            # Empty files cannot be memory-mapped.
            _run_benchmark(b"", timings, iterations)

    # Calculate statistics.
    results = {}

    for algorithm in ALGORITHMS:

        algorithm_times = timings[algorithm]

        results[algorithm] = {
            "average_time": statistics.mean(algorithm_times),

            "median_time": statistics.median(algorithm_times),

            "min_time": min(algorithm_times),

            "max_time": max(algorithm_times),

            "std_dev": (
                statistics.stdev(algorithm_times)
                if len(algorithm_times) > 1
                else 0.0
            ),

            "all_times": algorithm_times,

            "iterations": iterations,

            "warmup_runs": 3,

            "file_size_bytes": file_size,

            "measurement": "In-memory hashing"
        }

    return results


def _run_benchmark(data, timings, iterations):

    # Warm-up: three runs per algorithm.
    for algorithm in ALGORITHMS:

        for _ in range(3):

            calculate_hash_from_data(
                data,
                algorithm
            )

    # Actual benchmark rounds.
    for round_number in range(iterations):

        current_order = ALGORITHMS.copy()
        random.shuffle(current_order)

        for algorithm in current_order:

            start_time = time.perf_counter()

            calculate_hash_from_data(
                data,
                algorithm
            )

            end_time = time.perf_counter()

            timings[algorithm].append(
                end_time - start_time
            )
