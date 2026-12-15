
import streamlit as st


def show_project_overview(algorithms):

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
            SECUREFILE / PROJECT INFORMATION
        </div>

        <div style="
            color: #f0f3ff;
            font-size: 30px;
            font-weight: 800;
        ">
            Project Overview
        </div>

        <div style="
            color: #8795b8;
            font-size: 13px;
            margin-top: 7px;
        ">
            Explore the purpose, architecture and technology
            behind SecureFile.
        </div>

    </div>
    """)

    # =====================================================
    # PROJECT INTRODUCTION
    # =====================================================

    st.html("""
    <div style="
        color: #8b9cff;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.5px;
        margin-bottom: 9px;
    ">
        ABOUT THE PROJECT
    </div>
    """)

    with st.container(border=True):

        st.html("""
        <div style="
            color: #f0f3ff;
            font-size: 23px;
            font-weight: 800;
            margin-bottom: 12px;
        ">
            SecureFile
        </div>

        <div style="
            color: #a8b5d2;
            font-size: 13px;
            line-height: 1.9;
        ">
            A File Integrity Verification System Using
            Comparative Cryptographic Hashing Algorithms.
            <br><br>
            SecureFile calculates cryptographic hashes of files
            and allows users to check whether file contents have
            changed. It also compares the execution speed and
            resource usage of four hashing algorithms.
        </div>
        """)

        st.divider()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Algorithms", "04")

        with col2:
            st.metric("Core Purpose", "Integrity")

        with col3:
            st.metric("Application", "Streamlit")

    # =====================================================
    # PROJECT OBJECTIVES
    # =====================================================

    st.write("")

    st.html("""
    <div style="
        color: #f0f3ff;
        font-size: 21px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        Project Objectives
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 14px;
    ">
        The main goals and capabilities of SecureFile.
    </div>
    """)

    objectives = [
        (
            "01",
            "Hash Generation",
            "Calculate cryptographic hashes for uploaded files."
        ),
        (
            "02",
            "Integrity Verification",
            "Check whether a file matches a trusted hash value."
        ),
        (
            "03",
            "Speed Comparison",
            "Compare the execution time of different algorithms."
        ),
        (
            "04",
            "Memory Analysis",
            "Measure memory usage and resource performance."
        ),
        (
            "05",
            "Avalanche Effect",
            "Demonstrate how small input changes affect hash outputs."
        ),
        (
            "06",
            "Result Storage",
            "Save analysis records and export reports."
        )
    ]

    cols = st.columns(3)

    for index, (number, title, description) in enumerate(objectives):

        with cols[index % 3]:

            with st.container(border=True):

                st.html(f"""
                <div style="
                    color: #8b9cff;
                    font-size: 12px;
                    font-weight: 800;
                    letter-spacing: 1px;
                ">
                    OBJECTIVE {number}
                </div>

                <div style="
                    color: #e9edff;
                    font-size: 15px;
                    font-weight: 700;
                    margin-top: 12px;
                ">
                    {title}
                </div>

                <div style="
                    color: #8795b8;
                    font-size: 11px;
                    line-height: 1.7;
                    margin-top: 8px;
                    min-height: 55px;
                ">
                    {description}
                </div>
                """)

    # =====================================================
    # CRYPTOGRAPHIC ALGORITHMS
    # =====================================================

    st.write("")

    st.html("""
    <div style="
        color: #f0f3ff;
        font-size: 21px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        Cryptographic Algorithms
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 14px;
    ">
        Four hashing algorithms used in the comparison.
    </div>
    """)

    descriptions = {
        "SHA-256": (
            "SHA-2 family",
            "Produces a 256-bit hash output."
        ),

        "SHA-512": (
            "SHA-2 family",
            "Produces a 512-bit hash output."
        ),

        "SHA3-256": (
            "SHA-3 family",
            "Uses the SHA-3 construction with a 256-bit output."
        ),

        "BLAKE2b-256": (
            "BLAKE2 family",
            "Uses BLAKE2b with a 256-bit output."
        )
    }

    algorithm_colors = [
        "#9d8aff",
        "#6c9cff",
        "#39cde8",
        "#46d7a5"
    ]

    cols = st.columns(2)

    for index, algorithm in enumerate(algorithms):

        family, description = descriptions.get(
            algorithm,
            ("Cryptographic hash", "Hashing algorithm.")
        )

        accent = algorithm_colors[index % len(algorithm_colors)]

        with cols[index % 2]:

            with st.container(border=True):

                st.html(f"""
                <div style="
                    color: {accent};
                    font-size: 11px;
                    font-weight: 800;
                    letter-spacing: 1.2px;
                ">
                    {family.upper()}
                </div>

                <div style="
                    color: #edf0ff;
                    font-size: 19px;
                    font-weight: 800;
                    margin-top: 10px;
                ">
                    {algorithm}
                </div>

                <div style="
                    color: #9ba9c9;
                    font-size: 12px;
                    line-height: 1.7;
                    margin-top: 8px;
                    min-height: 42px;
                ">
                    {description}
                </div>
                """)

    # =====================================================
    # HOW IT WORKS
    # =====================================================

    st.write("")

    st.html("""
    <div style="
        color: #f0f3ff;
        font-size: 21px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        How SecureFile Works
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 15px;
    ">
        The main workflow from file selection to saved results.
    </div>
    """)

    steps = [
        (
            "01",
            "Upload File",
            "The user selects a file for analysis."
        ),
        (
            "02",
            "Calculate Hashes",
            "SecureFile generates hashes using four algorithms."
        ),
        (
            "03",
            "Compare Performance",
            "Execution time and resource usage are measured."
        ),
        (
            "04",
            "Verify Integrity",
            "The calculated hash is compared with a trusted value."
        ),
        (
            "05",
            "Save Results",
            "The user can save analysis records and export reports."
        )
    ]

    for number, title, description in steps:

        with st.container(border=True):

            col1, col2 = st.columns([1, 9])

            with col1:

                st.html(f"""
                <div style="
                    background: rgba(139,92,246,0.15);
                    border: 1px solid rgba(139,92,246,0.3);
                    border-radius: 12px;
                    color: #b9a7ff;
                    font-size: 16px;
                    font-weight: 800;
                    text-align: center;
                    padding: 12px 5px;
                ">
                    {number}
                </div>
                """)

            with col2:

                st.html(f"""
                <div style="
                    color: #e9edff;
                    font-size: 15px;
                    font-weight: 700;
                ">
                    {title}
                </div>

                <div style="
                    color: #8795b8;
                    font-size: 11px;
                    margin-top: 5px;
                ">
                    {description}
                </div>
                """)

    # =====================================================
    # TECHNOLOGY STACK
    # =====================================================

    st.write("")

    st.html("""
    <div style="
        color: #f0f3ff;
        font-size: 21px;
        font-weight: 750;
        margin-bottom: 5px;
    ">
        Technology Stack
    </div>

    <div style="
        color: #8795b8;
        font-size: 12px;
        margin-bottom: 14px;
    ">
        Technologies used to build the application.
    </div>
    """)

    technologies = [
        ("Python", "Main programming language"),
        ("Streamlit", "Application interface"),
        ("SQLite", "Local database storage"),
        ("Pandas", "Data handling and analysis"),
        ("Plotly", "Interactive charts"),
        ("Pytest", "Automated testing")
    ]

    cols = st.columns(3)

    for index, (name, description) in enumerate(technologies):

        with cols[index % 3]:

            with st.container(border=True):

                st.html(f"""
                <div style="
                    color: #e9edff;
                    font-size: 15px;
                    font-weight: 750;
                ">
                    {name}
                </div>

                <div style="
                    color: #8795b8;
                    font-size: 11px;
                    line-height: 1.6;
                    margin-top: 7px;
                    min-height: 35px;
                ">
                    {description}
                </div>
                """)
