import streamlit as st
import os
from pathlib import Path
from core.paths import REPORT_FOLDER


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

                    # Clear previous report state.
                    st.session_state.pop("generated_pdf_report", None)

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
            Generate and save your reports directly to your computer.
        </div>
        """)

        col1, col2 = st.columns(2)

        # =================================================
        # PDF REPORT
        # =================================================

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

                default_pdf_name = (
                    Path(
                        st.session_state.current_analysis[
                            "file_info"
                        ]["filename"]
                    ).stem + "_Report"
                )

                pdf_filename = st.text_input(
                    "Report Name",
                    value=default_pdf_name,
                    key="pdf_report_filename"
                )

                if st.button(
                    "Generate PDF Report",
                    type="primary",
                    width="stretch",
                    key="generate_pdf_report"
                ):

                    try:

                        if not pdf_filename.strip():
                            raise ValueError(
                                "Please enter a report name."
                            )

                        safe_name = pdf_filename.strip()

                        if safe_name.lower().endswith(".pdf"):
                            safe_name = safe_name[:-4]

                        for char in '<>:"/\\|?*':
                            safe_name = safe_name.replace(char, "_")

                        safe_name = safe_name.strip().rstrip(".")

                        if not safe_name:
                            raise ValueError(
                                "Please enter a valid report name."
                            )

                        with st.spinner("Generating PDF report..."):

                            pdf_data = generate_pdf_report(
                                st.session_state.current_analysis
                            )

                        if (
                            not isinstance(pdf_data, bytes)
                            or not pdf_data.startswith(b"%PDF")
                        ):
                            raise ValueError(
                                "The report generator did not return a valid PDF file."
                            )

                        REPORT_FOLDER.mkdir(
                            parents=True,
                            exist_ok=True
                        )

                        pdf_path = (
                            REPORT_FOLDER / f"{safe_name}.pdf"
                        )

                        with pdf_path.open("wb") as pdf_file:
                            pdf_file.write(pdf_data)

                        st.success(
                            "PDF report saved successfully!"
                        )

                        st.info(
                            f"Saved location: {pdf_path}"
                        )

                    except Exception as error:

                        import traceback

                        st.error(
                            f"Could not generate PDF report: {error}"
                        )

                        # Save diagnostic details.
                        try:

                            local_data = Path(
                                os.environ.get(
                                    "LOCALAPPDATA",
                                    str(Path.home() / "AppData" / "Local")
                                )
                            ) / "SecureFile"

                            local_data.mkdir(
                                parents=True,
                                exist_ok=True
                            )

                            with (
                                local_data / "report_error.log"
                            ).open(
                                "a",
                                encoding="utf-8"
                            ) as log_file:

                                log_file.write(
                                    "\n" + "=" * 60 + "\n"
                                )

                                log_file.write(
                                    traceback.format_exc()
                                )

                        except Exception:
                            pass

        # =================================================
        # CSV REPORT
        # =================================================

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

                if st.button(
                    "Generate CSV Report",
                    type="primary",
                    width="stretch",
                    key="generate_csv_report"
                ):

                    try:

                        with st.spinner("Generating CSV report..."):

                            csv_data = generate_csv_report(
                                st.session_state.current_analysis
                            )

                        REPORT_FOLDER.mkdir(
                            parents=True,
                            exist_ok=True
                        )

                        csv_path = (
                            REPORT_FOLDER / "SecureFile_Report.csv"
                        )

                        if isinstance(csv_data, str):

                            with csv_path.open(
                                "w",
                                encoding="utf-8-sig",
                                newline=""
                            ) as csv_file:

                                csv_file.write(csv_data)

                        else:

                            with csv_path.open("wb") as csv_file:
                                csv_file.write(csv_data)

                        st.success(
                            "CSV report saved successfully!"
                        )

                        st.info(
                            f"Saved location: {csv_path}"
                        )

                    except Exception as error:

                        st.error(
                            f"Could not generate CSV report: {error}"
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