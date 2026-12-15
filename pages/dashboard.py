
import streamlit as st
from html import escape


def show_dashboard(get_history_records):

    # =====================================================
    # LOAD HISTORY
    # =====================================================

    records = get_history_records()

    # =====================================================
    # HERO SECTION
    # =====================================================

    st.html("""
    <div class="hero">
        <div style="
            color: #8c9cff;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 2px;
            margin-bottom: 14px;
        ">
            SECUREFILE WORKSPACE
        </div>

        <div class="hero-title">
            File Integrity.
            <span style="color: #43d9f0;">Verified.</span>
        </div>

        <div class="hero-subtitle">
            Analyze files, generate cryptographic hashes,
            verify file integrity and compare algorithm
            performance — all in one workspace.
        </div>

        <div style="
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 24px;
        ">
            <span style="background: rgba(139,92,246,0.2); border: 1px solid rgba(139,92,246,0.4); border-radius: 20px; padding: 7px 13px; color: #c7b5ff; font-size: 11px;">SHA-256</span>
            <span style="background: rgba(66,133,255,0.2); border: 1px solid rgba(66,133,255,0.4); border-radius: 20px; padding: 7px 13px; color: #a9c6ff; font-size: 11px;">SHA-512</span>
            <span style="background: rgba(40,217,239,0.13); border: 1px solid rgba(40,217,239,0.35); border-radius: 20px; padding: 7px 13px; color: #80eafa; font-size: 11px;">SHA3-256</span>
            <span style="background: rgba(53,214,160,0.13); border: 1px solid rgba(53,214,160,0.35); border-radius: 20px; padding: 7px 13px; color: #7ce8c1; font-size: 11px;">BLAKE2b-256</span>
        </div>
    </div>
    """)

    # =====================================================
    # STATISTICS
    # =====================================================

    st.html("""
    <div style="
        color: #8795b8;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.5px;
        margin-bottom: 12px;
    ">
        WORKSPACE OVERVIEW
    </div>
    """)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.html(f"""
        <div class="stat-card">
            <div class="stat-label">SAVED ANALYSES</div>
            <div class="stat-value">{len(records)}</div>
            <div style="color: #7889ae; font-size: 11px; margin-top: 7px;">
                Stored analysis records
            </div>
        </div>
        """)

    with col2:
        st.html("""
        <div class="stat-card">
            <div class="stat-label">SUPPORTED ALGORITHMS</div>
            <div class="stat-value">04</div>
            <div style="color: #7889ae; font-size: 11px; margin-top: 7px;">
                Cryptographic hash functions
            </div>
        </div>
        """)

    with col3:
        st.html("""
        <div class="stat-card">
            <div class="stat-label">APPLICATION STATUS</div>
            <div class="stat-value" style="font-size: 25px; color: #35d6a0;">
                Ready
            </div>
            <div style="color: #7889ae; font-size: 11px; margin-top: 7px;">
                Ready for file analysis
            </div>
        </div>
        """)

    st.write("")

    # =====================================================
    # QUICK TOOLS
    # =====================================================

    st.html("""
    <div style="color: #f0f3ff; font-size: 20px; font-weight: 750; margin-bottom: 5px;">
        Quick Tools
    </div>
    <div style="color: #8795b8; font-size: 12px; margin-bottom: 15px;">
        Access SecureFile's main features.
    </div>
    """)

    tool_columns = st.columns(3)

    tools = [
        ("File Analysis", "📁", "Generate hashes and analyze files.", "File Analysis"),
        ("Verification", "🛡️", "Check whether a file has changed.", "Verification"),
        ("Hash Calculator", "#", "Calculate individual hash values.", "Hash Calculator"),
        ("Performance Lab", "📊", "Compare hashing algorithm speed.", "Performance Lab"),
        ("Saved Analysis", "🗂️", "View your previous analysis records.", "Saved Analysis"),
        ("Download Manager", "⬇️", "Manage downloaded files.", "Download Manager")
    ]

    for index, (name, symbol, description, page) in enumerate(tools):

        with tool_columns[index % 3]:

            with st.container(border=True):

                st.html(f"""
                <div style="font-size: 25px; margin-bottom: 9px;">
                    {symbol}
                </div>
                <div style="color: #e7ebff; font-size: 15px; font-weight: 700;">
                    {name}
                </div>
                <div style="
                    color: #8291b3;
                    font-size: 11px;
                    line-height: 1.5;
                    min-height: 35px;
                    margin-top: 7px;
                    margin-bottom: 10px;
                ">
                    {description}
                </div>
                """)

                if st.button(
                    "Open Tool →",
                    key=f"dashboard_tool_{index}",
                    use_container_width=True
                ):
                    st.session_state.selected_page = page
                    st.rerun()

    # =====================================================
    # RECENT ACTIVITY
    # =====================================================

    st.write("")

    st.html("""
    <div style="color: #f0f3ff; font-size: 20px; font-weight: 750; margin-bottom: 5px;">
        Recent Activity
    </div>
    <div style="color: #8795b8; font-size: 12px; margin-bottom: 15px;">
        Your latest saved file analyses.
    </div>
    """)

    if records:

        for record in records[:5]:

            with st.container(border=True):

                analysis_name = escape(str(
                    record.get(
                        "analysis_name",
                        record.get("filename", "Unnamed")
                    )
                ))

                filename = escape(str(
                    record.get("filename", "Unknown")
                ))

                st.html(f"""
                <div style="color: #e8edff; font-size: 14px; font-weight: 700;">
                    {analysis_name}
                </div>
                <div style="color: #8190b2; font-size: 11px; margin-top: 5px;">
                    File: {filename}
                </div>
                """)

    else:

        with st.container(border=True):

            st.html("""
            <div style="text-align: center; padding: 20px;">
                <div style="font-size: 28px; margin-bottom: 10px;">◷</div>
                <div style="color: #e8edff; font-weight: 700;">
                    No recent activity
                </div>
                <div style="color: #8190b2; font-size: 12px; margin-top: 6px;">
                    Your saved analyses will appear here.
                </div>
            </div>
            """)
