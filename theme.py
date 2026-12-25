"""Shared Seoul Smart-City Midnight Dark CSS theme for SeoulPulse Mobility.
Self-contained dark styling with split-layout & telemetry-panel components,
structurally distinct from EcoTherm Architect.
"""
import streamlit as st

PALETTE = {
    "bg": "#0B1120",
    "surface": "#111C33",
    "surface_alt": "#162442",
    "border": "#23385E",
    "cyan": "#22D3EE",
    "coral": "#FB7185",
    "amber": "#FBBF24",
    "emerald": "#34D399",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
}


def inject_theme():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap');

        html, body, .stApp, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: #F1F5F9;
        }
        h1, h2, h3, h4 {
            font-family: 'Space Grotesk', sans-serif !important;
            color: #F8FAFC !important;
        }
        p, li, label, span, [data-testid="stMarkdownContainer"] {
            color: #E2E8F0;
        }

        .stApp {
            background: radial-gradient(circle at top right, #162447 0%, #0B1120 48%, #070C17 100%) !important;
        }
        [data-testid="stHeader"] {
            background: rgba(11, 17, 32, 0.86) !important;
            backdrop-filter: blur(8px);
            border-bottom: 1px solid #1E3254;
        }
        [data-testid="stToolbar"] button, [data-testid="stHeader"] svg {
            color: #CBD5E1 !important;
            fill: #CBD5E1 !important;
        }
        .block-container {
            padding-top: 4.2rem !important;
            padding-bottom: 2.5rem !important;
            max-width: 1240px;
        }

        
        code {
            background-color: rgba(34, 211, 238, 0.14) !important;
            color: #67E8F9 !important;
            border: 1px solid rgba(34, 211, 238, 0.25);
            border-radius: 6px;
            padding: 0.1rem 0.4rem;
            font-size: 0.86em;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: #0D1528 !important;
            border-right: 1px solid #1E3254 !important;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
            border-radius: 10px;
            margin: 2px 6px;
            color: #CBD5E1 !important;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {
            background: rgba(34, 211, 238, 0.12) !important;
            color: #FFFFFF !important;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {
            background: rgba(34, 211, 238, 0.18) !important;
            border: 1px solid rgba(34, 211, 238, 0.38);
            color: #67E8F9 !important;
            font-weight: 600;
        }
        [data-testid="stSidebar"] span {
            color: inherit !important;
        }

        /* Editorial Minimalist Header (distinct from boxed hero banner) */
        .seoul-header {
            border-left: 4px solid #22D3EE;
            padding: 0.2rem 0 0.2rem 1.25rem;
            margin-bottom: 1.4rem;
        }
        .seoul-kicker {
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: #22D3EE !important;
            margin-bottom: 0.3rem;
        }
        .seoul-header h1 {
            margin: 0 0 0.35rem 0;
            font-size: 2.05rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            line-height: 1.15;
        }
        .seoul-header p {
            margin: 0;
            font-size: 0.94rem;
            color: #94A3B8 !important;
            line-height: 1.58;
            max-width: 780px;
        }

        /* Vertical Telemetry Card (right-hand summary stack) */
        .telemetry-panel {
            background: linear-gradient(160deg, rgba(17, 28, 51, 0.95) 0%, rgba(14, 48, 72, 0.65) 100%);
            border: 1px solid rgba(34, 211, 238, 0.32);
            border-radius: 16px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 10px 26px rgba(2, 6, 23, 0.4);
        }
        .telemetry-row {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            padding: 0.65rem 0;
            border-bottom: 1px solid rgba(148, 163, 184, 0.16);
        }
        .telemetry-row:last-child { border-bottom: none; padding-bottom: 0; }
        .telemetry-label {
            font-size: 0.82rem;
            color: #94A3B8 !important;
            font-weight: 500;
        }
        .telemetry-val {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.18rem;
            font-weight: 700;
            color: #F8FAFC !important;
        }
        .telemetry-val.cyan { color: #22D3EE !important; }
        .telemetry-val.coral { color: #FB7185 !important; }
        .telemetry-val.emerald { color: #34D399 !important; }

        /* Forecast Result Panel (right column on hal_2) */
        .forecast-card {
            background: linear-gradient(155deg, #111C33 0%, #172554 60%, #0E4F6E 100%);
            border: 1px solid rgba(34, 211, 238, 0.45);
            border-radius: 18px;
            padding: 1.6rem 1.5rem;
            box-shadow: 0 14px 32px rgba(6, 182, 212, 0.16);
            margin-bottom: 1rem;
        }
        .forecast-number {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2.9rem;
            font-weight: 700;
            color: #FFFFFF !important;
            line-height: 1.05;
            margin: 0.35rem 0 0.25rem 0;
        }
        .status-chip {
            display: inline-block;
            padding: 0.3rem 0.85rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.8rem;
            letter-spacing: 0.04em;
            margin-top: 0.6rem;
        }

        /* Native st.metric styled as sleek dark tiles */
        [data-testid="stMetric"] {
            background: rgba(17, 28, 51, 0.92) !important;
            border: 1px solid #23385E !important;
            border-left: 4px solid #22D3EE !important;
            border-radius: 12px !important;
            padding: 0.85rem 1.05rem !important;
        }
        [data-testid="stMetricLabel"] p {
            color: #94A3B8 !important;
            font-size: 0.76rem !important;
            font-weight: 600 !important;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        [data-testid="stMetricValue"] {
            color: #F8FAFC !important;
            font-family: 'Space Grotesk', sans-serif !important;
            font-size: 1.48rem !important;
            font-weight: 700 !important;
        }

        /* Panels, forms, widgets — full dark contrast */
        .info-card, [data-testid="stForm"] {
            background: rgba(17, 28, 51, 0.88) !important;
            border: 1px solid #23385E !important;
            border-radius: 15px !important;
            padding: 1.25rem 1.35rem !important;
            margin-bottom: 1rem;
        }
        [data-baseweb="select"] > div,
        [data-baseweb="input"] > div,
        [data-baseweb="base-input"] {
            background-color: #0F1A30 !important;
            border-color: #2A436F !important;
            color: #F1F5F9 !important;
            border-radius: 10px !important;
        }
        [data-baseweb="select"] input,
        [data-baseweb="input"] input,
        [data-baseweb="select"] span {
            color: #F1F5F9 !important;
        }
        [data-baseweb="popover"] ul, [data-baseweb="menu"] {
            background-color: #111C33 !important;
            border: 1px solid #23385E !important;
        }
        [data-baseweb="menu"] li { color: #F1F5F9 !important; }
        [data-baseweb="menu"] li:hover { background-color: #1E3254 !important; }
        [data-baseweb="tag"] {
            background-color: rgba(34, 211, 238, 0.2) !important;
            border: 1px solid rgba(34, 211, 238, 0.45) !important;
            color: #E0F2FE !important;
        }
        [data-testid="stTabs"] button[role="tab"] {
            color: #94A3B8 !important;
            font-weight: 600 !important;
        }
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: #22D3EE !important;
            border-bottom-color: #22D3EE !important;
        }
        [data-testid="stExpander"] {
            background: rgba(17, 28, 51, 0.85) !important;
            border: 1px solid #23385E !important;
            border-radius: 12px !important;
        }
        [data-testid="stAlert"] {
            background: rgba(17, 28, 51, 0.92) !important;
            border: 1px solid #2A436F !important;
            border-radius: 12px !important;
            color: #E2E8F0 !important;
        }

        .sidebar-box {
            background: #111C33;
            border: 1px solid #23385E;
            border-radius: 12px;
            padding: 0.9rem 1rem;
            margin-top: 0.5rem;
            font-size: 0.83rem;
            color: #CBD5E1 !important;
            line-height: 1.55;
        }
        .sidebar-box strong { color: #22D3EE !important; }

        div.stButton > button[kind="primary"],
        [data-testid="stFormSubmitButton"] > button {
            background: linear-gradient(135deg, #06B6D4 0%, #3B82F6 100%) !important;
            color: #04101C !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
            padding: 0.6rem 1.2rem !important;
            box-shadow: 0 8px 20px rgba(6, 182, 212, 0.25);
        }
        div.stButton > button[kind="secondary"] {
            background: #111C33 !important;
            color: #E2E8F0 !important;
            border: 1px solid #2A436F !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
        }
        div.stButton > button[kind="secondary"]:hover {
            border-color: #22D3EE !important;
            color: #22D3EE !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_dark_axes(ax, fig=None):
    if fig is not None:
        fig.patch.set_facecolor(PALETTE["surface"])
    ax.set_facecolor(PALETTE["surface"])
    ax.tick_params(colors=PALETTE["muted"], labelsize=9)
    ax.xaxis.label.set_color(PALETTE["text"])
    ax.yaxis.label.set_color(PALETTE["text"])
    ax.title.set_color(PALETTE["text"])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(PALETTE["border"])
    ax.spines["bottom"].set_color(PALETTE["border"])
    ax.grid(axis="y", linestyle="--", alpha=0.25, color="#475569")


def render_sidebar_footer(page_label: str):
    st.sidebar.markdown(f"#### {page_label}")
    st.sidebar.markdown(
        """
        <div class="sidebar-box">
            <strong>SeoulPulse Mobility</strong><br/>
            Proyek UAS Machine Learning<br/><br/>
            <strong>Mahasiswa:</strong> Muhammad Lutfi<br/>
            <strong>Dataset:</strong> UCI Seoul Bike (ID 560)<br/>
            <strong>Model:</strong> HistGradientBoosting
        </div>
        """,
        unsafe_allow_html=True,
    )
