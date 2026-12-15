
import streamlit as st


def show_performance_lab(
    get_temporary_file,
    benchmark_hashes,
    display_benchmarks,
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
            SECUREFILE / BENCHMARKING
        </div>

        <div style="
            color: #f0f3ff;
            font-size: 30px;
            font-weight: 800;
        ">
            Performance Lab
        </div>

        <div style="
            color: #8795b8;
            font-size: 13px;
            margin-top: 7px;
        ">
            Measure execution time and compare the performance
            of four cryptographic hashing algorithms.
        </div>

    </div>
    """)

    # =====================================================
    # INFORMATION
    # =====================================================

    st.info(
        "Benchmark results can vary depending on file size, "
        "computer hardware, operating system and background activity. "
        "For reliable comparisons, use the same file and iteration "
        "count for each algorithm."
    )

    # =====================================================
    # BENCHMARK CONFIGURATION
    # =====================================================

    st.html("""
    <div style="
        color: #e9edff;
        font-size: 20px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        Benchmark Configuration
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 14px;
    ">
        Configure your test before running the benchmark.
    </div>
    """)

    with st.container(border=True):

        # ---------------------------------------------
        # FILE SELECTION
        # ---------------------------------------------

        st.html("""
        <div style="
            color: #8b9cff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.3px;
            margin-bottom: 9px;
        ">
            TEST FILE
        </div>
        """)

        performance_upload = st.file_uploader(
            "Select a file for benchmarking",
            key="performance_uploader"
        )

        if performance_upload is not None:

            st.success(
                f"Selected: {performance_upload.name} "
                f"({performance_upload.size / 1024:.2f} KB)"
            )

        st.divider()

        # ---------------------------------------------
        # ITERATIONS
        # ---------------------------------------------

        st.html("""
        <div style="
            color: #8b9cff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.3px;
            margin-bottom: 9px;
        ">
            TEST INTENSITY
        </div>
        """)

        iterations = st.slider(
            "Number of benchmark iterations",
            min_value=1,
            max_value=100,
            value=10,
            step=1,
            key="benchmark_iterations"
        )

        st.html(f"""
        <div style="
            background: rgba(139,92,246,0.10);
            border: 1px solid rgba(139,92,246,0.22);
            border-radius: 10px;
            padding: 12px 15px;
            margin-top: 5px;
        ">
            <div style="
                color: #9ba9c9;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1px;
            ">
                SELECTED ITERATIONS
            </div>

            <div style="
                color: #c7b5ff;
                font-size: 25px;
                font-weight: 800;
                margin-top: 3px;
            ">
                {iterations}
            </div>
        </div>
        """)

        st.write("")

        run_benchmark = st.button(
            "Run Performance Benchmark  →",
            type="primary",
            use_container_width=True
        )

    # =====================================================
    # BENCHMARK EXECUTION
    # =====================================================

    if run_benchmark:

        if performance_upload is None:

            st.warning("Please select a file first.")

        else:

            temp_path = None

            try:

                temp_path = get_temporary_file(
                    performance_upload.getvalue(),
                    performance_upload.name
                )

                with st.spinner(
                    f"Running {iterations} benchmark iterations..."
                ):

                    results = benchmark_hashes(
                        temp_path,
                        iterations=iterations
                    )

                st.session_state.performance_results = results

                st.session_state.performance_file_name = (
                    performance_upload.name
                )

                st.session_state.performance_iterations = iterations

                st.success("Benchmark completed successfully.")

            except Exception as error:

                st.error(
                    f"Benchmark failed: {error}"
                )

            finally:

                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    # =====================================================
    # BENCHMARK RESULTS
    # =====================================================

    results = st.session_state.get(
        "performance_results"
    )

    if results:

        st.write("")

        st.html("""
        <div style="
            color: #8b9cff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1.5px;
            margin-bottom: 7px;
        ">
            BENCHMARK OUTPUT
        </div>

        <div style="
            color: #f0f3ff;
            font-size: 25px;
            font-weight: 800;
            margin-bottom: 5px;
        ">
            Performance Results
        </div>

        <div style="
            color: #8795b8;
            font-size: 12px;
            margin-bottom: 15px;
        ">
            Execution measurements from your latest benchmark.
        </div>
        """)

        with st.container(border=True):

            col1, col2 = st.columns(2)

            with col1:

                st.caption("TEST FILE")

                st.write(
                    f"**{st.session_state.get('performance_file_name', 'Unknown')}**"
                )

            with col2:

                st.caption("ITERATIONS")

                st.write(
                    f"**{st.session_state.get('performance_iterations', 0)}**"
                )

            st.divider()

            display_benchmarks(results)

        st.caption(
            "Measurements are specific to this test environment "
            "and should not be treated as universal algorithm speeds."
        )
