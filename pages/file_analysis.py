
import streamlit as st
import os
from pathlib import Path


def show_file_analysis(
    get_temporary_file,
    remember_uploaded_file,
    clear_current_file,
    analyze_file,
    calculate_avalanche,
    display_analysis,
    generate_pdf_report,
    generate_csv_report,
    save_analysis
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
            SECUREFILE / WORKSPACE
        </div>

        <div style="
            color: #f0f3ff;
            font-size: 30px;
            font-weight: 800;
        ">
            File Analysis
        </div>

        <div style="
            color: #8795b8;
            font-size: 13px;
            margin-top: 7px;
        ">
            Generate cryptographic fingerprints and
            inspect your file's integrity.
        </div>
    </div>
    """)

    # =====================================================
    # UPLOAD WORKSPACE
    # =====================================================

    st.html("""
    <div style="
        color: #e9edff;
        font-size: 19px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        Upload Workspace
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 14px;
    ">
        Select a file from your computer to begin.
    </div>
    """)

    with st.container(border=True):

        uploader_key = (
            f"securefile_uploader_{st.session_state.upload_version}"
        )

        st.html("""
        <div style="
            text-align: center;
            padding: 15px 5px 8px 5px;
        ">
            <div style="font-size: 38px;">
                📂
            </div>

            <div style="
                color: #e9edff;
                font-size: 17px;
                font-weight: 700;
                margin-top: 8px;
            ">
                Choose a file to analyze
            </div>

            <div style="
                color: #8795b8;
                font-size: 12px;
                margin-top: 6px;
            ">
                Your file will be processed locally by SecureFile.
            </div>
        </div>
        """)

        st.file_uploader(
            "Select File",
            key=uploader_key,
            on_change=remember_uploaded_file,
            help="Your selected file remains available while navigating this session."
        )

    # =====================================================
    # SELECTED FILE INFORMATION
    # =====================================================

    if st.session_state.uploaded_file_data is not None:

        filename = st.session_state.uploaded_file_name
        file_data = st.session_state.uploaded_file_data

        file_size = len(file_data)
        file_size_kb = file_size / 1024
        file_size_mb = file_size / (1024 * 1024)

        if file_size_mb >= 1:
            readable_size = f"{file_size_mb:.2f} MB"
        else:
            readable_size = f"{file_size_kb:.2f} KB"

        file_extension = Path(filename).suffix.upper()

        st.write("")

        st.html("""
        <div style="
            color: #e9edff;
            font-size: 19px;
            font-weight: 750;
            margin-bottom: 12px;
        ">
            Selected File
        </div>
        """)

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:

                st.html(f"""
                <div style="
                    color: #e9edff;
                    font-size: 16px;
                    font-weight: 700;
                ">
                    📄 {filename}
                </div>

                <div style="
                    color: #8795b8;
                    font-size: 12px;
                    margin-top: 8px;
                ">
                    {file_extension if file_extension else "Unknown type"}
                    &nbsp; • &nbsp;
                    {readable_size}
                </div>
                """)

            with col2:

                if st.button(
                    "Clear File",
                    key="analysis_clear_file",
                    use_container_width=True
                ):
                    clear_current_file()
                    st.rerun()

            st.success("File successfully loaded and ready for analysis.")

        # =================================================
        # ANALYSIS CONTROLS
        # =================================================

        st.write("")

        st.html("""
        <div style="
            color: #e9edff;
            font-size: 19px;
            font-weight: 750;
            margin-bottom: 5px;
        ">
            Analysis Controls
        </div>

        <div style="
            color: #8795b8;
            font-size: 12px;
            margin-bottom: 13px;
        ">
            Start the analysis to calculate hashes and
            benchmark the supported algorithms.
        </div>
        """)

        if st.button(
            "Run File Analysis  →",
            type="primary",
            use_container_width=True,
            key="run_file_analysis"
        ):

            temp_path = None

            try:

                with st.spinner("Analyzing file..."):

                    temp_path = get_temporary_file(
                        file_data,
                        filename
                    )

                    results = analyze_file(temp_path)

                    results["file_info"]["filename"] = filename

                    try:

                        results["avalanche"] = calculate_avalanche(
                            temp_path
                        )

                        results["avalanche_error"] = None

                    except Exception as error:

                        results["avalanche"] = None
                        results["avalanche_error"] = str(error)

                    st.session_state.current_analysis = results
                    st.session_state.saved_analysis_id = None
                    st.session_state.save_name = Path(filename).stem

                st.success("Analysis completed successfully.")

            except Exception as error:

                st.error(f"Analysis failed: {error}")

            finally:

                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    else:

        st.info("No file selected. Upload a file to begin.")

    # =====================================================
    # ANALYSIS RESULTS
    # =====================================================

    if st.session_state.current_analysis:

        st.write("")

        st.html("""
        <div style="
            color: #8b9cff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.5px;
            margin-bottom: 7px;
        ">
            ANALYSIS OUTPUT
        </div>

        <div style="
            color: #f0f3ff;
            font-size: 25px;
            font-weight: 800;
            margin-bottom: 5px;
        ">
            Analysis Results
        </div>

        <div style="
            color: #8795b8;
            font-size: 12px;
            margin-bottom: 15px;
        ">
            Your file analysis and cryptographic results.
        </div>
        """)

        with st.container(border=True):

            display_analysis(
                st.session_state.current_analysis
            )

        # =================================================
        # EXPORT REPORTS
        # =================================================

        st.write("")

        st.html("""
        <div style="
            color: #e9edff;
            font-size: 19px;
            font-weight: 750;
            margin-bottom: 5px;
        ">
            Export Reports
        </div>

        <div style="
            color: #8795b8;
            font-size: 12px;
            margin-bottom: 13px;
        ">
            Download your analysis results.
        </div>
        """)

        col1, col2 = st.columns(2)

        with col1:

            with st.container(border=True):

                st.html("""
                <div style="font-size: 25px;">📕</div>

                <div style="
                    color: #e9edff;
                    font-weight: 700;
                    margin-top: 7px;
                ">
                    PDF Report
                </div>

                <div style="
                    color: #8795b8;
                    font-size: 11px;
                    margin-top: 5px;
                    margin-bottom: 12px;
                ">
                    Formatted analysis report.
                </div>
                """)

                st.download_button(
                    label="Download PDF",
                    data=generate_pdf_report(
                        st.session_state.current_analysis
                    ),
                    file_name="SecureFile_Report.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

        with col2:

            with st.container(border=True):

                st.html("""
                <div style="font-size: 25px;">📊</div>

                <div style="
                    color: #e9edff;
                    font-weight: 700;
                    margin-top: 7px;
                ">
                    CSV Report
                </div>

                <div style="
                    color: #8795b8;
                    font-size: 11px;
                    margin-top: 5px;
                    margin-bottom: 12px;
                ">
                    Spreadsheet-compatible results.
                </div>
                """)

                st.download_button(
                    label="Download CSV",
                    data=generate_csv_report(
                        st.session_state.current_analysis
                    ),
                    file_name="SecureFile_Report.csv",
                    mime="text/csv",
                    use_container_width=True
                )

        # =================================================
        # SAVE ANALYSIS
        # =================================================

        st.write("")

        st.html("""
        <div style="
            color: #e9edff;
            font-size: 19px;
            font-weight: 750;
            margin-bottom: 5px;
        ">
            Save Analysis
        </div>

        <div style="
            color: #8795b8;
            font-size: 12px;
            margin-bottom: 13px;
        ">
            Store this analysis in your local history.
        </div>
        """)

        with st.container(border=True):

            if st.session_state.saved_analysis_id:

                st.success("This analysis has already been saved.")

            else:

                st.text_input(
                    "Analysis Name",
                    key="save_name",
                    placeholder="Enter a name for this analysis"
                )

                if st.button(
                    "Save to History",
                    type="primary",
                    use_container_width=True,
                    key="save_file_analysis"
                ):

                    name = st.session_state.save_name.strip()

                    if not name:

                        st.warning("Please enter an analysis name.")

                    else:

                        results = st.session_state.current_analysis
                        info = results["file_info"]

                        try:

                            analysis_id = save_analysis(
                                filename=info["filename"],
                                file_size=info["file_size"],
                                file_type=info["file_type"],
                                hashes=results["hashes"],
                                benchmark_results=results["benchmark_results"],
                                analysis_name=name
                            )

                            st.session_state.saved_analysis_id = analysis_id

                            st.success("Analysis saved successfully.")
                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Could not save analysis: {error}"
                            )
