
from core.benchmark import benchmark_hashes


def test_benchmark():

    # Create a sample file
    with open("benchmark_sample.txt", "w") as file:
        file.write("SecureFile Benchmark Test")

    # Run benchmark
    results = benchmark_hashes(
        "benchmark_sample.txt",
        iterations=2
    )

    # Check all four algorithms
    assert len(results) == 4

    for name, data in results.items():

        assert data["average_time"] > 0
        assert len(data["all_times"]) == 2
        assert data["min_time"] <= data["average_time"]
        assert data["max_time"] >= data["average_time"]
        assert data["std_dev"] >= 0

        # Median should be available after we add it
        assert data["median_time"] > 0
