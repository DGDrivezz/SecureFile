import streamlit as st
import pandas as pd
import plotly.express as px
import tempfile
import os

from pathlib import Path

# =========================================================
# PAGE MODULES
# =========================================================

from pages.dashboard import show_dashboard
from pages.project_overview import show_project_overview
from pages.file_analysis import show_file_analysis
from pages.saved_analysis import show_saved_analysis
from pages.verification import show_verification
from pages.hash_calculator import show_hash_calculator
from pages.performance_lab import show_performance_lab
from pages.download_manager import show_download_manager
from pages.settings import show_settings

# =========================================================
# CORE MODULES
# =========================================================

from core.avalanche import calculate_avalanche
from core.analyzer import analyze_file
from core.hashing import calculate_single_hash
from core.benchmark import benchmark_hashes
from core.verification import verify_file

# =========================================================
# DATABASE
# =========================================================

from database.db import (
    initialize_database,
    save_analysis,
    get_history,
    delete_analysis
)

# =========================================================
# REPORTS
# =========================================================

from core.report_generator import (
    generate_pdf_report,
    generate_csv_report
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SecureFile | File Integrity Suite",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# INITIALIZATION
# =========================================================

initialize_database()

DEFAULTS = {
    "current_analysis": None,
    "saved_analysis_id": None,
    "save_name": "",
    "uploaded_file_data": None,
    "uploaded_file_name": None,
    "upload_version": 0,
    "selected_page": "Dashboard"
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# LOAD CSS
# =========================================================

CSS_PATH = Path(__file__).parent / "assets" / "style.css"

with open(CSS_PATH, "r", encoding="utf-8") as css_file:
    css = css_file.read()

st.markdown(
    f"<style>{css}</style>",
    unsafe_allow_html=True
)


# =========================================================
# SHARED SETTINGS
# =========================================================

ALGORITHMS = [
    "SHA-256",
    "SHA-512",
    "SHA3-256",
    "BLAKE2b-256"
]


# =========================================================
# TEMPORARY FILE
# =========================================================

def get_temporary_file(file_data, filename):
    """Create a temporary file from uploaded bytes."""

    suffix = Path(filename).suffix

    temp = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=suffix
    )

    temp.write(file_data)
    temp.close()

    return temp.name


# =========================================================
# REMEMBER UPLOADED FILE
# =========================================================

def remember_uploaded_file():
    """Store uploaded file in session state."""

    uploader_key = (
        f"securefile_uploader_{st.session_state.upload_version}"
    )

    uploaded = st.session_state.get(uploader_key)

    if uploaded is None:
        return

    new_data = uploaded.getvalue()
    new_name = uploaded.name

    old_data = st.session_state.uploaded_file_data
    old_name = st.session_state.uploaded_file_name

    if new_data != old_data or new_name != old_name:
        st.session_state.current_analysis = None
        st.session_state.saved_analysis_id = None
        st.session_state.save_name = ""

    st.session_state.uploaded_file_data = new_data
    st.session_state.uploaded_file_name = new_name


# =========================================================
# CLEAR CURRENT FILE
# =========================================================

def clear_current_file():
    """Clear the uploaded file and current analysis."""

    st.session_state.uploaded_file_data = None
    st.session_state.uploaded_file_name = None
    st.session_state.current_analysis = None
    st.session_state.saved_analysis_id = None
    st.session_state.save_name = ""

    st.session_state.upload_version += 1

    st.rerun()


# =========================================================
# GET HISTORY
# =========================================================

def get_history_records():
    """Get saved records safely."""

    try:
        records = get_history()
        return records if records else []

    except Exception as error:
        st.error(f"Could not load saved analyses: {error}")
        return []


# =========================================================
# DISPLAY HASHES
# =========================================================

def display_hashes(hashes):

    st.subheader("Cryptographic Hashes")
    st.caption("Select and copy any hash value.")

    descriptions = {
        "SHA-256": "256-bit hash output",
        "SHA-512": "512-bit hash output",
        "SHA3-256": "SHA-3 family",
        "BLAKE2b-256": "BLAKE2b with 256-bit output"
    }

    columns = st.columns(2)

    for index, algorithm in enumerate(ALGORITHMS):

        value = hashes.get(algorithm, "Not available")

        with columns[index % 2]:

            with st.container(border=True):

                st.markdown(f"**{algorithm}**")
                st.caption(descriptions[algorithm])
                st.code(str(value), language=None)


# =========================================================
# DISPLAY BENCHMARKS
# =========================================================

def display_benchmarks(benchmark_results):

    st.subheader("Performance Comparison")

    if not benchmark_results:
        st.info("No benchmark results available.")
        return

    rows = []
    round_data = []

    for algorithm, result in benchmark_results.items():

        if isinstance(result, dict):

            average_time = result.get("average_time", 0)
            median_time = result.get("median_time", average_time)
            min_time = result.get("min_time", 0)
            max_time = result.get("max_time", 0)
            std_dev = result.get("std_dev", 0)
            all_times = result.get("all_times", [])
            iterations = result.get("iterations", len(all_times))

        else:

            average_time = result
            median_time = average_time
            min_time = 0
            max_time = 0
            std_dev = 0
            all_times = []
            iterations = 0

        consistency = (
            (std_dev / average_time) * 100
            if average_time > 0 else 0
        )

        rows.append({
            "Algorithm": algorithm,
            "Average (s)": average_time,
            "Median (s)": median_time,
            "Minimum (s)": min_time,
            "Maximum (s)": max_time,
            "Std Deviation (s)": std_dev,
            "Consistency (%)": consistency,
            "Iterations": iterations
        })

        for round_number, execution_time in enumerate(
            all_times, start=1
        ):

            round_data.append({
                "Algorithm": algorithm,
                "Round": round_number,
                "Execution Time (s)": execution_time
            })

    df = pd.DataFrame(rows)

    if df.empty:
        st.info("No benchmark results available.")
        return

    df = df.sort_values("Median (s)").reset_index(drop=True)
    df["Speed Rank"] = range(1, len(df) + 1)

    fastest_time = df.iloc[0]["Median (s)"]

    df["Slower Than Fastest (%)"] = df["Median (s)"].apply(
        lambda value: (
            ((value / fastest_time) - 1) * 100
            if fastest_time > 0 else 0
        )
    )

    df["Consistency Rank"] = (
        df["Consistency (%)"]
        .rank(method="min")
        .astype(int)
    )

    fastest = df.iloc[0]
    slowest = df.iloc[-1]

    most_consistent = df.loc[
        df["Consistency (%)"].idxmin()
    ]

    st.markdown("### Benchmark Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Fastest Algorithm",
        fastest["Algorithm"]
    )

    col2.metric(
        "Fastest Median Time",
        f"{fastest_time:.6f} s"
    )

    col3.metric(
        "Most Consistent",
        most_consistent["Algorithm"]
    )

    st.markdown("### Performance Ranking")

    ranking_df = df[
        [
            "Speed Rank",
            "Algorithm",
            "Average (s)",
            "Median (s)",
            "Slower Than Fastest (%)"
        ]
    ].copy()

    ranking_df["Slower Than Fastest (%)"] = (
        ranking_df["Slower Than Fastest (%)"].round(2)
    )

    st.dataframe(
        ranking_df,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Consistency Ranking")

    consistency_df = df[
        [
            "Consistency Rank",
            "Algorithm",
            "Std Deviation (s)",
            "Consistency (%)"
        ]
    ].sort_values("Consistency Rank")

    st.dataframe(
        consistency_df,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Detailed Statistics")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Average Execution Time")

    fig = px.bar(
        df,
        x="Algorithm",
        y="Average (s)",
        color="Algorithm",
        title="Average Hashing Time",
        template="plotly_dark",
        text_auto=".6f"
    )

    fig.update_layout(
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis_title="Execution Time (seconds)"
    )

    st.plotly_chart(fig, use_container_width=True)

    if round_data:

        round_df = pd.DataFrame(round_data)

        st.markdown("### Execution Time Distribution")

        fig_rounds = px.box(
            round_df,
            x="Algorithm",
            y="Execution Time (s)",
            color="Algorithm",
            title="Benchmark Results Across Individual Rounds",
            points="all",
            template="plotly_dark"
        )

        fig_rounds.update_layout(
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            fig_rounds,
            use_container_width=True
        )

        st.markdown("### Round-by-Round Results")

        round_table = round_df.pivot(
            index="Round",
            columns="Algorithm",
            values="Execution Time (s)"
        )

        st.dataframe(
            round_table,
            use_container_width=True
        )

    else:

        st.caption(
            "Individual round timings are unavailable "
            "for older saved benchmark records."
        )

    st.markdown("### Automatic Benchmark Analysis")

    if fastest_time > 0:

        st.write(
            f"**{fastest['Algorithm']}** achieved the lowest "
            f"median execution time of {fastest_time:.6f} seconds. "
            f"It ranked first in speed among the tested algorithms."
        )

        st.write(
            f"**{slowest['Algorithm']}** had the highest median "
            f"execution time of {slowest['Median (s)']:.6f} seconds."
        )

    else:

        st.warning(
            "Benchmark timings are unavailable for a reliable comparison."
        )

    st.write(
        f"**{most_consistent['Algorithm']}** showed the lowest "
        f"relative variation in execution time."
    )

    st.caption(
        "Lower execution time means faster hashing. "
        "Rankings use median execution time. Consistency (%) "
        "is the standard deviation divided by average execution "
        "time. Lower values indicate more consistent results."
    )


# =========================================================
# DISPLAY ANALYSIS
# =========================================================

def display_analysis(results):

    if not results:
        return

    file_info = results.get("file_info", {})
    hashes = results.get("hashes", {})
    benchmarks = results.get("benchmark_results", {})
    avalanche = results.get("avalanche")

    st.subheader("File Information")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "File Name",
        file_info.get("filename", "Unknown")
    )

    col2.metric(
        "File Size",
        file_info.get("readable_size", "Unknown")
    )

    col3.metric(
        "File Type",
        file_info.get("file_type", "Unknown")
    )

    st.divider()

    tab1, tab2, tab3 = st.tabs([
        "Hash Results",
        "Performance",
        "Avalanche Effect"
    ])

    with tab1:
        display_hashes(hashes)

    with tab2:
        display_benchmarks(benchmarks)

    with tab3:

        st.subheader("Avalanche Effect Test")

        if avalanche:

            st.metric(
                "Changed Output Bits",
                f"{avalanche['percentage']:.2f}%"
            )

            st.write(f"**Algorithm:** {avalanche['algorithm']}")
            st.write(f"**Changed bits:** {avalanche['changed_bits']}")
            st.write(f"**Total bits:** {avalanche['total_bits']}")

            st.write("**Original Hash**")
            st.code(avalanche["original_hash"])

            st.write("**Modified Hash**")
            st.code(avalanche["modified_hash"])

            st.caption(
                "This is a demonstration using one modified input. "
                "It is not a complete statistical evaluation of the algorithm."
            )

        else:

            st.warning(
                results.get(
                    "avalanche_error",
                    "Avalanche test is unavailable."
                )
            )


# =========================================================
# PAGE HEADER
# =========================================================

def page_header(title, description):

    st.title(title)

    st.markdown(
        f'<div class="section-description">{description}</div>',
        unsafe_allow_html=True
    )


# =========================================================
# CLEAR ALL DATA
# =========================================================

def clear_all_data():
    """Clear user data without deleting application files."""

    download_folder = (
        Path(__file__).parent / "storage" / "downloads"
    )

    if download_folder.exists():

        for file in download_folder.iterdir():

            if file.is_file():
                file.unlink()

    records = get_history()

    for record in records:

        analysis_id = record.get("id")

        if analysis_id is not None:
            delete_analysis(analysis_id)

    st.session_state.uploaded_file_data = None
    st.session_state.uploaded_file_name = None
    st.session_state.current_analysis = None
    st.session_state.saved_analysis_id = None
    st.session_state.save_name = ""

    st.session_state.upload_version += 1

    st.session_state.pop("last_download", None)
    st.session_state.pop("pending_download_delete", None)

    keys_to_clear = [
        "verification_uploader",
        "hash_calculator_uploader",
        "calculator_algorithm",
        "performance_uploader",
        "download_url",
        "download_search",
        "download_expected_hash",
        "verification_enabled",
        "download_algorithm"
    ]

    for key in keys_to_clear:
        st.session_state.pop(key, None)



# =========================================================
# BRAND HEADER
# =========================================================

brand_col, status_col = st.columns([3, 1])

with brand_col:
    st.html("""
        <div class="brand-lockup">
            <div class="brand-mark">✓</div>
            <div>
                <div class="brand-name">
                    Secure<span>File</span>
                </div>
                <div class="brand-caption">
                    CRYPTOGRAPHIC ANALYSIS SUITE
                </div>
            </div>
        </div>
    """)

with status_col:
    st.html("""
        <div class="system-status" style="
            display: flex;
            justify-content: flex-end;
            align-items: center;
            padding-top: 12px;
        ">
            <span class="online-dot"></span>
            System Online
        </div>
    """)


# =========================================================
# HORIZONTAL TOP NAVIGATION
# =========================================================

NAV_ITEMS = [
    ("Dashboard", "⌁", "Dashboard"),
    ("File Analysis", "⌕", "Analysis"),
    ("Verification", "◇", "Verify"),
    ("Hash Calculator", "#", "Hashes"),
    ("Performance Lab", "◷", "Performance"),
    ("Saved Analysis", "◴", "History"),
    ("Download Manager", "↓", "Downloads"),
    ("Project Overview", "▣", "Overview"),
    ("Settings", "⚙", "Settings"),
]

nav_columns = st.columns(9, gap="small")

for index, (page, symbol, label) in enumerate(NAV_ITEMS):

    with nav_columns[index]:

        if st.button(
            f"{symbol}  {label}",
            key=f"top_nav_{page.replace(' ', '_')}",
            type=(
                "primary"
                if st.session_state.selected_page == page
                else "secondary"
            ),
            use_container_width=True
        ):
            st.session_state.selected_page = page
            st.rerun()


# =========================================================
# NAVIGATION DIVIDER
# =========================================================

st.html("""
    <div class="nav-divider"></div>
""")



# =========================================================
# PAGE ROUTING
# =========================================================

selected_page = st.session_state.selected_page


if selected_page == "Dashboard":

    show_dashboard(
        get_history_records
    )


elif selected_page == "Project Overview":

    show_project_overview(
        ALGORITHMS
    )


elif selected_page == "File Analysis":

    show_file_analysis(
        get_temporary_file=get_temporary_file,
        remember_uploaded_file=remember_uploaded_file,
        clear_current_file=clear_current_file,
        analyze_file=analyze_file,
        calculate_avalanche=calculate_avalanche,
        display_analysis=display_analysis,
        generate_pdf_report=generate_pdf_report,
        generate_csv_report=generate_csv_report,
        save_analysis=save_analysis
    )


elif selected_page == "Saved Analysis":

    show_saved_analysis(
        get_history_records=get_history_records,
        display_hashes=display_hashes,
        display_benchmarks=display_benchmarks,
        page_header=page_header,
        delete_analysis=delete_analysis
    )


elif selected_page == "Verification":

    show_verification(
        ALGORITHMS,
        get_temporary_file,
        verify_file,
        os
    )


elif selected_page == "Hash Calculator":

    show_hash_calculator(
        ALGORITHMS,
        get_temporary_file,
        calculate_single_hash,
        os
    )


elif selected_page == "Performance Lab":

    show_performance_lab(
        get_temporary_file,
        benchmark_hashes,
        display_benchmarks,
        os
    )


elif selected_page == "Download Manager":

    show_download_manager()


elif selected_page == "Settings":

    show_settings(
        clear_all_data
    )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align: center;
        color: #64748b;
        font-size: 12px;
        padding: 10px;">
        SecureFile • File Integrity Verification System
    </div>
    """,
    unsafe_allow_html=True
)