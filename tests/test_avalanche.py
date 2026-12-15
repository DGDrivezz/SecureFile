from core.avalanche import calculate_avalanche


def test_avalanche():

    # Create sample file
    with open("avalanche_sample.txt", "wb") as file:
        file.write(b"Hello SecureFile")

    # Calculate avalanche effect
    result = calculate_avalanche(
        "avalanche_sample.txt",
        "SHA-256"
    )

    # Check results
    assert result["algorithm"] == "SHA-256"
    assert result["total_bits"] == 256
    assert 0 <= result["changed_bits"] <= 256
    assert 0 <= result["percentage"] <= 100

    assert result["original_hash"] != result["modified_hash"]