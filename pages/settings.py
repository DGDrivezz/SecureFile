
import streamlit as st
from html import escape


def show_settings(clear_all_data):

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
            SECUREFILE / CONFIGURATION
        </div>

        <div style="
            color: #f0f3ff;
            font-size: 30px;
            font-weight: 800;
        ">
            Settings
        </div>

        <div style="
            color: #8795b8;
            font-size: 13px;
            margin-top: 7px;
        ">
            Application information, supported algorithms
            and data management.
        </div>

    </div>
    """)

    # =====================================================
    # APPLICATION INFORMATION
    # =====================================================

    st.html("""
    <div style="
        color: #f0f3ff;
        font-size: 19px;
        font-weight: 750;
        margin-bottom: 12px;
    ">
        Application Information
    </div>
    """)

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:

            st.caption("APPLICATION NAME")
            st.markdown("**SecureFile**")

            st.write("")

            st.caption("APPLICATION TYPE")
            st.markdown("**File Integrity Verification**")

        with col2:

            st.caption("DATABASE")
            st.markdown("**SQLite**")

            st.write("")

            st.caption("INTERFACE")
            st.markdown("**Python + Streamlit**")

    # =====================================================
    # SUPPORTED ALGORITHMS
    # =====================================================

    st.write("")

    st.html("""
    <div style="
        color: #f0f3ff;
        font-size: 19px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        Cryptographic Algorithms
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 12px;
    ">
        Hashing algorithms currently supported by SecureFile.
    </div>
    """)

    algorithms = [
        ("SHA-256", "SHA-2 family", "256-bit output"),
        ("SHA-512", "SHA-2 family", "512-bit output"),
        ("SHA3-256", "SHA-3 family", "256-bit output"),
        ("BLAKE2b-256", "BLAKE2 family", "256-bit output")
    ]

    cols = st.columns(2)

    for index, (name, family, output) in enumerate(algorithms):

        with cols[index % 2]:

            with st.container(border=True):

                st.html(f"""
                <div style="
                    color: #e9edff;
                    font-size: 15px;
                    font-weight: 750;
                ">
                    {escape(name)}
                </div>

                <div style="
                    color: #8795b8;
                    font-size: 11px;
                    margin-top: 7px;
                ">
                    {escape(family)}
                </div>

                <div style="
                    color: #9d8aff;
                    font-size: 11px;
                    font-weight: 700;
                    margin-top: 5px;
                ">
                    {escape(output)}
                </div>
                """)

    # =====================================================
    # DATA MANAGEMENT
    # =====================================================

    st.write("")

    st.html("""
    <div style="
        color: #f0f3ff;
        font-size: 19px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        Data Management
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 12px;
    ">
        Manage locally stored application data.
    </div>
    """)

    with st.container(border=True):

        st.html("""
        <div style="
            color: #e9edff;
            font-size: 16px;
            font-weight: 750;
        ">
            Clear Application Data
        </div>

        <div style="
            color: #8795b8;
            font-size: 12px;
            line-height: 1.7;
            margin-top: 8px;
        ">
            This removes saved analysis records, downloaded files
            and temporary session data. Your source code and
            project files will remain untouched.
        </div>
        """)

        st.write("")

        st.warning(
            "This action cannot be undone. Make sure you no longer "
            "need your saved analysis records or downloaded files."
        )

        if st.button(
            "Clear All Application Data",
            use_container_width=True,
            type="primary",
            key="settings_clear_data"
        ):

            st.session_state[
                "confirm_clear_application_data"
            ] = True

        if st.session_state.get(
            "confirm_clear_application_data",
            False
        ):

            st.error(
                "Are you sure? All saved analyses and downloaded "
                "files will be permanently deleted."
            )

            confirm_col, cancel_col = st.columns(2)

            with confirm_col:

                if st.button(
                    "Confirm Permanent Deletion",
                    type="primary",
                    use_container_width=True,
                    key="settings_confirm_clear"
                ):

                    try:

                        clear_all_data()

                        st.session_state.pop(
                            "confirm_clear_application_data",
                            None
                        )

                        st.success(
                            "Application data cleared successfully."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Could not clear application data: {error}"
                        )

            with cancel_col:

                if st.button(
                    "Cancel",
                    use_container_width=True,
                    key="settings_cancel_clear"
                ):

                    st.session_state.pop(
                        "confirm_clear_application_data",
                        None
                    )

                    st.rerun()
