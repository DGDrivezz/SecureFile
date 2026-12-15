
import streamlit as st
from html import escape


def show_verification(
    algorithms,
    get_temporary_file,
    verify_file,
    os
):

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
            SECUREFILE / INTEGRITY TOOLS
        </div>

        <div style="
            color: #f0f3ff;
            font-size: 30px;
            font-weight: 800;
        ">
            File Verification
        </div>

        <div style="
            color: #8795b8;
            font-size: 13px;
            margin-top: 7px;
        ">
            Verify file integrity by comparing calculated
            hashes with trusted expected values.
        </div>

    </div>
    """)

    # =====================================================
    # INFORMATION
    # =====================================================

    st.info(
        "A matching hash confirms that the file matches the supplied "
        "expected value. Only use expected hashes from a trusted source."
    )

    # =====================================================
    # FILE SELECTION
    # =====================================================

    st.html("""
    <div style="
        color: #f0f3ff;
        font-size: 19px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        01 / Select File
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 12px;
    ">
        Choose the file whose integrity you want to check.
    </div>
    """)

    with st.container(border=True):

        verify_upload = st.file_uploader(
            "Upload file for verification",
            key="verification_uploader"
        )

        if verify_upload is not None:

            st.success("File selected successfully.")

            col1, col2 = st.columns(2)

            with col1:
                st.caption("FILE NAME")
                st.write(verify_upload.name)

            with col2:
                st.caption("FILE SIZE")
                st.write(
                    f"{len(verify_upload.getvalue()) / 1024:.2f} KB"
                )

    # =====================================================
    # VERIFICATION SETTINGS
    # =====================================================

    st.write("")

    st.html("""
    <div style="
        color: #f0f3ff;
        font-size: 19px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        02 / Verification Settings
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 12px;
    ">
        Select the algorithm and provide the trusted hash.
    </div>
    """)

    with st.container(border=True):

        algorithm = st.selectbox(
            "Hash Algorithm",
            algorithms,
            key="verification_algorithm"
        )

        expected_hash = st.text_area(
            "Expected Hash",
            placeholder="Paste the expected hash value here...",
            height=110,
            key="verification_expected_hash"
        )

        st.caption(
            "Make sure the expected hash was generated using "
            "the same algorithm selected above."
        )

    # =====================================================
    # VERIFICATION ACTION
    # =====================================================

    st.write("")

    verify_clicked = st.button(
        "Verify File Integrity",
        type="primary",
        use_container_width=True,
        key="run_file_verification"
    )

    # =====================================================
    # VALIDATION AND VERIFICATION
    # =====================================================

    if verify_clicked:

        if verify_upload is None:

            st.warning("Please select a file first.")

        elif not expected_hash.strip():

            st.warning("Please enter the expected hash value.")

        else:

            temp_path = None

            try:

                with st.spinner("Calculating and comparing hashes..."):

                    temp_path = get_temporary_file(
                        verify_upload.getvalue(),
                        verify_upload.name
                    )

                    result = verify_file(
                        temp_path,
                        expected_hash.strip(),
                        algorithm
                    )

                st.session_state.verification_result = result
                st.session_state.verification_filename = verify_upload.name

            except Exception as error:

                st.session_state.pop(
                    "verification_result",
                    None
                )

                st.error(
                    f"Verification failed: {error}"
                )

            finally:

                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    # =====================================================
    # VERIFICATION RESULTS
    # =====================================================

    result = st.session_state.get(
        "verification_result"
    )

    if result:

        st.write("")

        st.html("""
        <div style="
            color: #f0f3ff;
            font-size: 19px;
            font-weight: 750;
            margin-bottom: 12px;
        ">
            03 / Verification Results
        </div>
        """)

        with st.container(border=True):

            if result["matches"]:

                st.success(
                    "INTEGRITY VERIFIED — Hash values match."
                )

                st.html("""
                <div style="
                    color: #46d7a5;
                    font-size: 13px;
                    font-weight: 700;
                    margin-top: 5px;
                ">
                    The calculated hash matches the expected hash.
                </div>
                """)

            else:

                st.error(
                    "INTEGRITY CHECK FAILED — Hash values do not match."
                )

                st.html("""
                <div style="
                    color: #ff7d91;
                    font-size: 13px;
                    font-weight: 700;
                    margin-top: 5px;
                ">
                    The calculated hash differs from the expected hash.
                </div>
                """)

            st.divider()

            col1, col2 = st.columns(2)

            with col1:

                st.caption("SELECTED ALGORITHM")
                st.write(result["algorithm"])

            with col2:

                st.caption("VERIFIED FILE")
                st.write(
                    st.session_state.get(
                        "verification_filename",
                        "Unknown"
                    )
                )

            st.divider()

            st.markdown("**Expected Hash**")

            st.code(
                result["expected_hash"],
                language="text"
            )

            st.markdown("**Calculated Hash**")

            st.code(
                result["actual_hash"],
                language="text"
            )

            st.caption(
                "Hash comparison is performed using the selected "
                "cryptographic algorithm."
            )
