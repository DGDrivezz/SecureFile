
import streamlit as st
from html import escape


def show_saved_analysis(
    get_history_records,
    display_hashes,
    display_benchmarks,
    page_header,
    delete_analysis
):

    # =====================================================
    # PAGE HEADER
    # =====================================================

    page_header(
        "Saved Analysis",
        "Your analysis archive. Search, inspect and manage saved records."
    )

    records = get_history_records()

    # =====================================================
    # EMPTY STATE
    # =====================================================

    if not records:

        with st.container(border=True):

            st.html("""
            <div style="
                text-align: center;
                padding: 35px 15px;
            ">

                <div style="
                    font-size: 35px;
                    margin-bottom: 15px;
                ">
                    ◫
                </div>

                <div style="
                    color: #edf0ff;
                    font-size: 19px;
                    font-weight: 750;
                ">
                    Your archive is empty
                </div>

                <div style="
                    color: #8795b8;
                    font-size: 12px;
                    margin-top: 9px;
                ">
                    Completed analyses will appear here
                    after you save them.
                </div>

            </div>
            """)

        return

    # =====================================================
    # ARCHIVE STATISTICS
    # =====================================================

    total_records = len(records)

    total_size = sum(
        int(record.get("file_size", 0))
        if str(record.get("file_size", "")).isdigit()
        else 0
        for record in records
    )

    size_mb = total_size / (1024 * 1024)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Analyses", total_records)

    with col2:
        st.metric("Stored File Data", f"{size_mb:.2f} MB")

    with col3:
        st.metric("Available Records", len(records))

    # =====================================================
    # SEARCH AND FILTER
    # =====================================================

    st.write("")

    st.html("""
    <div style="
        color: #f0f3ff;
        font-size: 19px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        Analysis Archive
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 12px;
    ">
        Find and inspect previously saved file analyses.
    </div>
    """)

    search_col, count_col = st.columns([4, 1])

    with search_col:

        search = st.text_input(
            "Search archive",
            placeholder="Search by analysis name or filename...",
            key="saved_analysis_search"
        )

    filtered_records = [
        record for record in records
        if search.lower() in (
            str(record.get("analysis_name", ""))
            + " "
            + str(record.get("filename", ""))
        ).lower()
    ]

    with count_col:

        st.html("""
        <div style="
            color: #8795b8;
            font-size: 11px;
            margin-top: 7px;
        ">
            MATCHING RECORDS
        </div>
        """)

        st.html(f"""
        <div style="
            color: #a995ff;
            font-size: 24px;
            font-weight: 800;
        ">
            {len(filtered_records):02d}
        </div>
        """)

    st.divider()

    # =====================================================
    # NO SEARCH RESULTS
    # =====================================================

    if not filtered_records:

        st.info("No saved analyses match your search.")
        return

    # =====================================================
    # RECORD CARDS
    # =====================================================

    for index, record in enumerate(filtered_records):

        analysis_name = record.get(
            "analysis_name",
            record.get("filename", "Unnamed")
        )

        analysis_id = record.get("id")

        filename = record.get("filename", "Unknown")
        file_size = record.get("file_size", "Unknown")
        file_type = record.get("file_type", "Unknown")

        # Escape dynamic values before inserting into HTML.
        safe_analysis_name = escape(str(analysis_name))
        safe_filename = escape(str(filename))

        with st.container(border=True):

            # ---------------------------------------------
            # RECORD HEADING
            # ---------------------------------------------

            col1, col2 = st.columns([5, 1])

            with col1:

                st.html(f"""
                <div style="
                    color: #e9edff;
                    font-size: 16px;
                    font-weight: 750;
                ">
                    {safe_analysis_name}
                </div>

                <div style="
                    color: #8795b8;
                    font-size: 11px;
                    margin-top: 5px;
                ">
                    {safe_filename}
                </div>
                """)

            with col2:

                st.html("""
                <div style="
                    text-align: right;
                    color: #46d7a5;
                    font-size: 10px;
                    font-weight: 800;
                    letter-spacing: 1px;
                    padding-top: 5px;
                ">
                    SAVED
                </div>
                """)

            st.divider()

            # ---------------------------------------------
            # FILE INFORMATION
            # ---------------------------------------------

            info1, info2, info3 = st.columns(3)

            with info1:
                st.caption("FILE SIZE")
                st.write(str(file_size))

            with info2:
                st.caption("FILE TYPE")
                st.write(str(file_type))

            with info3:
                st.caption("RECORD ID")
                st.write(str(analysis_id))

            # ---------------------------------------------
            # EXPANDABLE ANALYSIS DETAILS
            # ---------------------------------------------

            with st.expander(
                "View complete analysis details",
                expanded=False
            ):

                st.markdown("#### Cryptographic Hashes")

                if record.get("hashes"):

                    display_hashes(record["hashes"])

                else:

                    st.info(
                        "No hash information is available for this record."
                    )

                st.divider()

                st.markdown("#### Performance Results")

                if record.get("benchmark_results"):

                    display_benchmarks(
                        record["benchmark_results"]
                    )

                else:

                    st.info(
                        "No benchmark results are available for this record."
                    )

            # ---------------------------------------------
            # DELETE ACTION
            # ---------------------------------------------

            delete_col, spacer_col = st.columns([2, 5])

            with delete_col:

                if st.button(
                    "Delete Analysis",
                    key=f"delete_{analysis_id}_{index}",
                    use_container_width=True
                ):

                    st.session_state[
                        f"confirm_delete_{analysis_id}"
                    ] = True

            # ---------------------------------------------
            # DELETE CONFIRMATION
            # ---------------------------------------------

            if st.session_state.get(
                f"confirm_delete_{analysis_id}",
                False
            ):

                st.warning(
                    f"Are you sure you want to delete '{analysis_name}'?"
                )

                confirm_col, cancel_col = st.columns(2)

                with confirm_col:

                    if st.button(
                        "Confirm Delete",
                        key=f"confirm_{analysis_id}_{index}",
                        type="primary",
                        use_container_width=True
                    ):

                        try:

                            delete_analysis(analysis_id)

                            st.session_state.pop(
                                f"confirm_delete_{analysis_id}",
                                None
                            )

                            st.success(
                                "Analysis deleted successfully."
                            )

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Could not delete record: {error}"
                            )

                with cancel_col:

                    if st.button(
                        "Cancel",
                        key=f"cancel_{analysis_id}_{index}",
                        use_container_width=True
                    ):

                        st.session_state.pop(
                            f"confirm_delete_{analysis_id}",
                            None
                        )

                        st.rerun()
