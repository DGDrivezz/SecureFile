
import streamlit as st


def show_hash_calculator(
    algorithms,
    get_temporary_file,
    calculate_single_hash,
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
            SECUREFILE / CRYPTOGRAPHY
        </div>

        <div style="
            color: #f0f3ff;
            font-size: 30px;
            font-weight: 800;
        ">
            Hash Calculator
        </div>

        <div style="
            color: #8795b8;
            font-size: 13px;
            margin-top: 7px;
        ">
            Generate a cryptographic fingerprint for any file
            using your selected hashing algorithm.
        </div>
    </div>
    """)

    # =====================================================
    # HASH GENERATOR
    # =====================================================

    st.html("""
    <div style="
        color: #e9edff;
        font-size: 20px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        Hash Generator
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 14px;
    ">
        Select a file and choose the algorithm you want to use.
    </div>
    """)

    with st.container(border=True):

        # ---------------------------------------------
        # FILE UPLOAD
        # ---------------------------------------------

        st.html("""
        <div style="
            color: #8b9cff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.3px;
            margin-bottom: 9px;
        ">
            SELECT FILE
        </div>
        """)

        hash_upload = st.file_uploader(
            "Choose a file",
            key="hash_calculator_uploader"
        )

        if hash_upload is not None:

            st.success(
                f"File selected: {hash_upload.name} "
                f"({hash_upload.size / 1024:.2f} KB)"
            )

        st.divider()

        # ---------------------------------------------
        # ALGORITHM SELECTION
        # ---------------------------------------------

        st.html("""
        <div style="
            color: #8b9cff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.3px;
            margin-bottom: 9px;
        ">
            HASHING ALGORITHM
        </div>
        """)

        algorithm = st.selectbox(
            "Select Algorithm",
            algorithms,
            key="calculator_algorithm"
        )

        algorithm_descriptions = {
            "SHA-256": "SHA-2 family · 256-bit output",
            "SHA-512": "SHA-2 family · 512-bit output",
            "SHA3-256": "SHA-3 family · 256-bit output",
            "BLAKE2b-256": "BLAKE2 family · 256-bit output"
        }

        st.caption(
            algorithm_descriptions.get(
                algorithm,
                "Cryptographic hash function"
            )
        )

        st.write("")

        calculate_button = st.button(
            "Generate Hash  →",
            type="primary",
            use_container_width=True
        )

    # =====================================================
    # HASH CALCULATION
    # =====================================================

    if calculate_button:

        if hash_upload is None:

            st.warning("Please upload a file first.")

        else:

            temp_path = None

            try:

                temp_path = get_temporary_file(
                    hash_upload.getvalue(),
                    hash_upload.name
                )

                with st.spinner(
                    f"Calculating {algorithm} hash..."
                ):

                    hash_value = calculate_single_hash(
                        temp_path,
                        algorithm
                    )

                st.session_state.hash_calculator_result = {
                    "filename": hash_upload.name,
                    "algorithm": algorithm,
                    "hash": hash_value,
                    "file_size": hash_upload.size
                }

                st.session_state.pop(
                    "hash_copy_message",
                    None
                )

                st.success("Hash calculated successfully.")

            except Exception as error:

                st.error(
                    f"Hash calculation failed: {error}"
                )

                st.session_state.pop(
                    "hash_calculator_result",
                    None
                )

            finally:

                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    # =====================================================
    # HASH RESULT
    # =====================================================

    result = st.session_state.get(
        "hash_calculator_result"
    )

    if result:

        st.write("")

        st.html("""
        <div style="
            color: #8b9cff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.5px;
            margin-bottom: 7px;
        ">
            CALCULATION OUTPUT
        </div>

        <div style="
            color: #f0f3ff;
            font-size: 23px;
            font-weight: 800;
            margin-bottom: 13px;
        ">
            Generated Hash
        </div>
        """)

        with st.container(border=True):

            col1, col2 = st.columns(2)

            with col1:

                st.caption("FILE NAME")
                st.write(f"**{result['filename']}**")

            with col2:

                st.caption("ALGORITHM")
                st.write(f"**{result['algorithm']}**")

            st.divider()

            st.caption("CRYPTOGRAPHIC HASH VALUE")

            st.code(
                result["hash"],
                language="text"
            )

            st.caption(
                f"Output length: {len(result['hash'])} hexadecimal characters"
            )

            st.button(
                "Copy Hash",
                key="copy_hash_button",
                use_container_width=True,
                on_click=lambda: st.session_state.update({
                    "hash_copy_message": result["hash"]
                })
            )

            if st.session_state.get("hash_copy_message") == result["hash"]:

                st.info(
                    "Select the hash above and copy it using Ctrl+C."
                )

            st.divider()

            st.caption(
                f"Original file size: {result['file_size'] / 1024:.2f} KB"
            )

        # =================================================
        # RESULT INFORMATION
        # =================================================

        st.write("")

        st.html("""
        <div style="
            color: #e9edff;
            font-size: 17px;
            font-weight: 750;
            margin-bottom: 10px;
        ">
            About This Result
        </div>
        """)

        st.info(
            "A cryptographic hash is a fixed-length fingerprint "
            "of file contents. Even a small change to the file "
            "will generally produce a different hash value."
        )
