from database.db import (
    initialize_database,
    save_analysis,
    get_history,
    delete_analysis
)


def test_database():

    # Initialize database
    initialize_database()

    # Sample analysis data
    hashes = {
        "SHA-256": "abc123",
        "SHA-512": "def456",
        "SHA3-256": "ghi789",
        "BLAKE2b-256": "xyz123"
    }

    benchmark = {
        "SHA-256": {
            "average_time": 0.01,
            "all_times": [0.01, 0.01]
        }
    }

    # Save analysis
    record_id = save_analysis(
        "sample.txt",
        100,
        ".txt",
        hashes,
        benchmark
    )

    assert record_id > 0

    # Retrieve history
    history = get_history()

    assert len(history) > 0
    assert history[0]["filename"] == "sample.txt"
    assert history[0]["hashes"] == hashes

    # Delete test record
    assert delete_analysis(record_id)