
import streamlit as st
from pathlib import Path

from core.downloader import download_file


DOWNLOAD_FOLDER = Path("storage/downloads")

ALGORITHMS = [
    "SHA-256",
    "SHA-512",
    "SHA3-256",
    "BLAKE2b-256"
]


def format_size(size):
    """Convert bytes into a readable size."""

    if size is None:
        return "Unknown"

    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(size)

    for unit in units:
        if size < 1024:
            return f"{size:.2f} {unit}"

        size /= 1024

    return f"{size:.2f} PB"


def format_speed(speed):
    return f"{format_size(speed)}/s"


def show_download_manager():

    if "pending_download_delete" not in st.session_state:
        st.session_state.pending_download_delete = None

    DOWNLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    # =====================================================
    # PAGE HEADER
    # =====================================================

    st.html("""
    <div style="margin-bottom: 25px;">
        <div style="
            color: #8b9cff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 2px;
            margin-bottom: 9px;
        ">
            SECUREFILE / STORAGE
        </div>

        <div style="
            color: #f0f3ff;
            font-size: 30px;
            font-weight: 800;
        ">
            Download Manager
        </div>

        <div style="
            color: #8795b8;
            font-size: 13px;
            margin-top: 7px;
        ">
            Download files, verify checksums and manage
            your local storage.
        </div>
    </div>
    """)

    # =====================================================
    # NEW DOWNLOAD
    # =====================================================

    st.html("""
    <div style="
        color: #e9edff;
        font-size: 20px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        New Download
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 14px;
    ">
        Enter a file URL and configure integrity verification.
    </div>
    """)

    with st.container(border=True):

        st.html("""
        <div style="
            color: #8b9cff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.3px;
            margin-bottom: 9px;
        ">
            DOWNLOAD SOURCE
        </div>
        """)

        url = st.text_input(
            "Download URL",
            placeholder="https://example.com/file.zip",
            key="download_url"
        )

        st.divider()

        st.html("""
        <div style="
            color: #e9edff;
            font-size: 15px;
            font-weight: 700;
            margin-bottom: 5px;
        ">
            Integrity Verification
        </div>

        <div style="
            color: #8795b8;
            font-size: 11px;
            margin-bottom: 10px;
        ">
            Optionally compare the downloaded file against
            a checksum from a trusted source.
        </div>
        """)

        verification_enabled = st.toggle(
            "Verify downloaded file using an expected checksum",
            value=False,
            key="verification_enabled"
        )

        selected_algorithm = None
        expected_hash = ""

        if verification_enabled:

            selected_algorithm = st.selectbox(
                "Verification Algorithm",
                ALGORITHMS,
                key="download_algorithm"
            )

            expected_hash = st.text_input(
                f"Expected {selected_algorithm} Checksum",
                placeholder="Paste the trusted checksum here",
                key="download_expected_hash"
            )

            st.caption(
                "A matching checksum confirms that the downloaded "
                "file matches the supplied value."
            )

        else:

            st.info(
                "Verification is disabled. SecureFile will still "
                "calculate all four hashes after downloading."
            )

        start_download = st.button(
            "Start Download  →",
            type="primary",
            use_container_width=True
        )

    # =====================================================
    # DOWNLOAD PROCESS
    # =====================================================

    if start_download:

        if not url.strip():

            st.warning("Please enter a download URL.")

        elif verification_enabled and not expected_hash.strip():

            st.warning("Please enter the expected checksum.")

        elif verification_enabled and (
            len(expected_hash.strip()) != (
                128 if selected_algorithm == "SHA-512" else 64
            )
            or any(
                character not in "0123456789abcdefABCDEF"
                for character in expected_hash.strip()
            )
        ):

            st.warning(
                f"Invalid {selected_algorithm} checksum. "
                "Check its length and hexadecimal characters."
            )

        else:

            st.write("")

            st.html("""
            <div style="
                color: #e9edff;
                font-size: 19px;
                font-weight: 750;
                margin-bottom: 12px;
            ">
                Download Progress
            </div>
            """)

            with st.container(border=True):

                progress_bar = st.progress(0)
                status_text = st.empty()
                details_text = st.empty()

                def update_progress(data):

                    percentage = data.get("percentage")

                    if percentage is not None:

                        progress_bar.progress(
                            min(int(percentage), 100)
                        )

                        status_text.write(
                            f"Downloading: {percentage:.2f}%"
                        )

                    else:

                        status_text.write(
                            "Downloading: "
                            f"{format_size(data['downloaded'])}"
                        )

                    total = data.get("total")

                    total_text = (
                        format_size(total)
                        if total is not None
                        else "Unknown"
                    )

                    details_text.write(
                        f"{format_size(data['downloaded'])} / "
                        f"{total_text}  |  "
                        f"{format_speed(data['speed'])}"
                    )

                try:

                    with st.spinner("Downloading file..."):

                        result = download_file(
                            url.strip(),
                            DOWNLOAD_FOLDER,
                            progress_callback=update_progress
                        )

                    progress_bar.progress(100)
                    status_text.success("Download completed.")

                    st.session_state.last_download = result

                    if verification_enabled:

                        actual_hash = result["hashes"][
                            selected_algorithm
                        ]

                        matches = (
                            actual_hash.lower()
                            == expected_hash.strip().lower()
                        )

                        if matches:

                            st.success(
                                f"{selected_algorithm} checksum matches."
                            )

                        else:

                            st.error(
                                f"{selected_algorithm} checksum does not "
                                "match. The file is not verified."
                            )

                    else:

                        st.info(
                            "Hashes calculated successfully. "
                            "The file has not been independently verified."
                        )

                    st.success("File added to Download Storage.")

                except Exception as error:

                    st.error(f"Download failed: {error}")

    # =====================================================
    # DOWNLOAD STORAGE
    # =====================================================

    st.write("")

    st.html("""
    <div style="
        color: #e9edff;
        font-size: 20px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        Download Storage
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 14px;
    ">
        Browse and manage files stored locally by SecureFile.
    </div>
    """)

    files = sorted(
        [
            file for file in DOWNLOAD_FOLDER.iterdir()
            if file.is_file()
            and file.suffix.lower() != ".part"
        ],
        key=lambda item: item.stat().st_mtime,
        reverse=True
    )

    total_size = sum(
        file.stat().st_size for file in files
    )

    # =====================================================
    # STORAGE STATISTICS
    # =====================================================

    col1, col2 = st.columns(2)

    with col1:

        st.html(f"""
        <div class="stat-card">
            <div class="stat-label">DOWNLOADED FILES</div>
            <div class="stat-value">{len(files)}</div>
            <div style="
                color: #8795b8;
                font-size: 11px;
                margin-top: 7px;
            ">
                Files in local storage
            </div>
        </div>
        """)

    with col2:

        st.html(f"""
        <div class="stat-card">
            <div class="stat-label">STORAGE USED</div>
            <div class="stat-value" style="font-size: 25px;">
                {format_size(total_size)}
            </div>
            <div style="
                color: #8795b8;
                font-size: 11px;
                margin-top: 7px;
            ">
                Combined file size
            </div>
        </div>
        """)

    # =====================================================
    # SEARCH
    # =====================================================

    st.write("")

    search = st.text_input(
        "Search Downloads",
        placeholder="Search by filename...",
        key="download_search"
    )

    filtered_files = [
        file for file in files
        if search.lower() in file.name.lower()
    ]

    st.caption(
        f"Showing {len(filtered_files)} of {len(files)} files"
    )

    # =====================================================
    # FILE LIST
    # =====================================================

    if filtered_files:

        for index, file in enumerate(filtered_files):

            file_size = file.stat().st_size

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.html(f"""
                    <div style="
                        color: #e9edff;
                        font-size: 15px;
                        font-weight: 700;
                    ">
                        📄 {file.name}
                    </div>

                    <div style="
                        color: #8795b8;
                        font-size: 11px;
                        margin-top: 7px;
                    ">
                        {format_size(file_size)}
                        &nbsp; • &nbsp;
                        {file.suffix.upper() or "Unknown type"}
                    </div>

                    <div style="
                        color: #7182a7;
                        font-size: 10px;
                        margin-top: 5px;
                    ">
                        storage/downloads
                    </div>
                    """)

                with col2:

                    st.html("""
                    <div style="
                        color: #35d6a0;
                        font-size: 11px;
                        font-weight: 700;
                        text-align: right;
                    ">
                        LOCAL FILE
                    </div>
                    """)

                st.divider()

                save_col, analyze_col, delete_col = st.columns(3)

                with save_col:

                    st.download_button(
                        "Save",
                        data=file.read_bytes(),
                        file_name=file.name,
                        key=f"save_download_{index}_{file.name}",
                        use_container_width=True
                    )

                with analyze_col:

                    if st.button(
                        "Analyze",
                        key=f"analyze_download_{index}_{file.name}",
                        use_container_width=True
                    ):

                        try:

                            st.session_state.uploaded_file_data = (
                                file.read_bytes()
                            )

                            st.session_state.uploaded_file_name = (
                                file.name
                            )

                            st.session_state.current_analysis = None
                            st.session_state.saved_analysis_id = None
                            st.session_state.save_name = file.stem

                            st.session_state.upload_version += 1

                            st.session_state.selected_page = "File Analysis"

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Could not load file for analysis: {error}"
                            )

                with delete_col:

                    if st.button(
                        "Delete",
                        key=f"delete_download_{index}_{file.name}",
                        use_container_width=True
                    ):

                        st.session_state.pending_download_delete = file.name
                        st.rerun()

                # -----------------------------------------
                # DELETE CONFIRMATION
                # -----------------------------------------

                if (
                    st.session_state.get("pending_download_delete")
                    == file.name
                ):

                    st.warning(
                        f"Are you sure you want to permanently delete "
                        f"'{file.name}' from SecureFile storage?"
                    )

                    confirm_col, cancel_col = st.columns(2)

                    with confirm_col:

                        if st.button(
                            "Confirm Delete",
                            key=f"confirm_delete_{index}_{file.name}",
                            type="primary",
                            use_container_width=True
                        ):

                            try:

                                safe_folder = DOWNLOAD_FOLDER.resolve()
                                safe_file = file.resolve()

                                if safe_file.parent != safe_folder:

                                    raise ValueError(
                                        "This file is outside the download folder."
                                    )

                                if not safe_file.is_file():

                                    raise FileNotFoundError(
                                        "The download no longer exists."
                                    )

                                safe_file.unlink()

                                st.session_state.pending_download_delete = None

                                st.success(f"Deleted {file.name}.")
                                st.rerun()

                            except Exception as error:

                                st.error(
                                    f"Could not delete file: {error}"
                                )

                    with cancel_col:

                        if st.button(
                            "Cancel",
                            key=f"cancel_delete_{index}_{file.name}",
                            use_container_width=True
                        ):

                            st.session_state.pending_download_delete = None
                            st.rerun()

    else:

        with st.container(border=True):

            if search:

                st.info("No downloads match your search.")

            else:

                st.html("""
                <div style="
                    text-align: center;
                    padding: 25px 10px;
                ">
                    <div style="font-size: 32px;">📂</div>

                    <div style="
                        color: #e9edff;
                        font-size: 15px;
                        font-weight: 700;
                        margin-top: 10px;
                    ">
                        No downloaded files
                    </div>

                    <div style="
                        color: #8795b8;
                        font-size: 12px;
                        margin-top: 6px;
                    ">
                        Completed downloads will appear here.
                    </div>
                </div>
                """)
