
from core.analyzer import analyze_file


def test_analyzer():

    # Create a sample file
    with open("analyzer_sample.txt", "w") as file:
        file.write("SecureFile Complete Analysis")

    # Analyze the file without saving it
    results = analyze_file("analyzer_sample.txt")

    # Check file information
    assert results["file_info"]["filename"] == "analyzer_sample.txt"

    # Check all four hashes
    assert len(results["hashes"]) == 4

    # Check benchmark results
    assert len(results["benchmark_results"]) == 4

    # Confirm analysis is not automatically saved
    assert "analysis_id" not in results
