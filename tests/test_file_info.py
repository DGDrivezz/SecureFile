from core.file_info import get_file_info


def test_file_info():

    # Create a sample file
    with open("info_sample.txt", "w") as file:
        file.write("Hello SecureFile!")

    # Get file information
    info = get_file_info("info_sample.txt")

    # Check returned information
    assert info["filename"] == "info_sample.txt"
    assert info["extension"] == ".txt"
    assert info["file_size"] == 17
    assert info["file_type"] == "text/plain"

    assert info["readable_size"] == "17 Bytes"
    assert "modified_time" in info