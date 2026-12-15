
from core.hashing import calculate_hashes
from core.benchmark import benchmark_hashes
from core.file_info import get_file_info


def analyze_file(file_path):
    """Analyze a file without automatically saving its results."""

    # Step 1: Get file information
    file_info = get_file_info(file_path)

    # Step 2: Calculate all four hashes
    hashes = calculate_hashes(file_path)

    # Step 3: Benchmark hashing algorithms
    benchmark_results = benchmark_hashes(
        file_path,
        iterations=3
    )

    # Step 4: Return results without saving to database
    return {
        "file_info": file_info,
        "hashes": hashes,
        "benchmark_results": benchmark_results
    }
