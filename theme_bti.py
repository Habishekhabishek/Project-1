import streamlit as st


# ============================================================
# BRIGHT TECH ERP
# PURE WHITE CORPORATE THEME
# ============================================================

THEMES = {
    "Light Gradient": {
        "app_bg": "#FFFFFF",
        "rail_bg": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "border": "#E2E8F0",
        "accent": "#2563EB",
    },

    "DeepKore Light": {
        "app_bg": "#FFFFFF",
        "rail_bg": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "border": "#E2E8F0",
        "accent": "#2563EB",
    },

    "Mint Slate": {
        "app_bg": "#FFFFFF",
        "rail_bg": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "border": "#E2E8F0",
        "accent": "#0D9488",
    },
}


def apply_bti_theme(theme_name: str = "Light Gradient"):

    t = THEMES.get(
        theme_name,
        THEMES["Light Gradient"]
    )

    st.markdown(
        f"""
<style>

/* ============================================================
   GLOBAL WHITE BACKGROUND
   ============================================================ */

:root {{
    color-scheme: light !important;
}}

html,
body,
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main {{
    background: #FFFFFF !important;
    color: #000000 !important;
}}

.block-container {{
    padding-top: 0.75rem;
    padding-bottom: 2rem;
    max-width: 1460px;
    background: #FFFFFF !important;
}}


/* ============================================================
   SIDEBAR
   ============================================================ */

section[data-testid="stSidebar"] {{
    background: #FFFFFF !important;
    border-right: 1px solid #E2E8F0 !important;
}}

section[data-testid="stSidebar"] > div {{
    background: #FFFFFF !important;
}}

section[data-testid="stSidebar"] * {{
    color: #000000 !important;
}}

section[data-testid="stSidebar"] button {{
    background: #FFFFFF !important;
    color: #000000 !important;
    border: 1px solid #CBD5E1 !important;
}}

section[data-testid="stSidebar"] button:hover {{
    background: #EFF6FF !important;
}}


/* ============================================================
   ALL TEXT
   ============================================================ */

.stApp p,
.stApp label,
.stApp span,
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp h5,
.stApp h6 {{
    color: #000000;
}}


/* ============================================================
   INPUT BOXES
   ============================================================ */

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea,
input,
textarea {{
    background: #FFFFFF !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    border-color: #CBD5E1 !important;
}}

input::placeholder,
textarea::placeholder {{
    color: #64748B !important;
    -webkit-text-fill-color: #64748B !important;
}}


/* ============================================================
   DROPDOWNS
   ============================================================ */

[data-baseweb="select"] > div,
[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"],
[role="option"] {{
    background: #FFFFFF !important;
    color: #000000 !important;
}}

[data-baseweb="select"] input {{
    color: #000000 !important;
}}


/* ============================================================
   BUTTONS
   ============================================================ */

.stButton button,
.stDownloadButton button,
[data-testid="stFormSubmitButton"] button {{
    background: #FFFFFF !important;
    color: #000000 !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 10px !important;
}}

.stButton button:hover,
.stDownloadButton button:hover {{
    background: #EFF6FF !important;
    color: #000000 !important;
    border-color: #93C5FD !important;
}}

.stButton button p,
.stDownloadButton button p {{
    color: #000000 !important;
}}


/* ============================================================
   RADIO BUTTONS AND CHECKBOXES
   ============================================================ */

[data-testid="stRadio"],
[data-testid="stCheckbox"],
[data-testid="stMultiSelect"] {{
    background: #FFFFFF !important;
    color: #000000 !important;
}}

[data-testid="stRadio"] label,
[data-testid="stCheckbox"] label {{
    color: #000000 !important;
}}


/* ============================================================
   KPI CARDS
   ============================================================ */

.bt-kpi,
.dk-strip-card,
.dk-panel,
[data-testid="stMetric"] {{
    background: #FFFFFF !important;
    color: #000000 !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 12px !important;
}}

.bt-kpi-value,
.dk-strip-val,
.dk-panel-title,
[data-testid="stMetricValue"] {{
    color: #000000 !important;
}}


/* ============================================================
   TABLES
   ============================================================ */

[data-testid="stDataFrame"],
[data-testid="stTable"] {{
    background: #FFFFFF !important;
    color: #000000 !important;
}}

[data-testid="stDataFrame"] {{
    border: 1px solid #E2E8F0 !important;
    border-radius: 10px !important;
}}


/* ============================================================
   CHART CONTAINERS
   ============================================================ */

[data-testid="stPlotlyChart"],
[data-testid="stPlotlyChart"] > div {{
    background: #FFFFFF !important;
}}


/* ============================================================
   EXPANDERS AND CONTAINERS
   ============================================================ */

[data-testid="stExpander"],
[data-testid="stVerticalBlockBorderWrapper"] {{
    background: #FFFFFF !important;
    color: #000000 !important;
    border-color: #E2E8F0 !important;
}}


/* ============================================================
   HEADER
   ============================================================ */

.bt-header,
.bt-header-bar {{
    background: #FFFFFF !important;
    color: #000000 !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 12px !important;
}}

.bt-header strong,
.bt-brand-txt {{
    color: #000000 !important;
}}


/* ============================================================
   LOGIN PAGE
   ============================================================ */

.st-key-bti_login_shell,
.st-key-bti_login_form,
.login-left,
.login-right {{
    background: #FFFFFF !important;
    color: #000000 !important;
}}

.bt-login-title,
.bt-login-sub,
.bt-login-overline {{
    color: #000000 !important;
}}


/* ============================================================
   ORIGINAL ERP CLASSES
   ============================================================ */

.dk-strip-card {{
    padding: 9px 12px;
}}

.dk-strip-lbl {{
    font-size: 0.65rem;
    font-weight: 700;
    color: #000000 !important;
    text-transform: uppercase;
}}

.dk-strip-val {{
    font-size: 1.12rem;
    font-weight: 800;
    color: #000000 !important;
    margin-top: 2px;
}}

.dk-panel {{
    padding: 12px 14px;
    margin-bottom: 12px;
}}

.dk-panel-title {{
    font-size: 0.96rem;
    font-weight: 800;
    color: #000000 !important;
}}

.dk-panel-sub {{
    font-size: 0.75rem;
    color: #000000 !important;
    margin-bottom: 6px;
}}

.dk-item-row {{
    background: #FFFFFF !important;
    color: #000000 !important;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 7px 11px;
    margin-top: 6px;
    display: flex;
    justify-content: space-between;
    font-size: 0.82rem;
}}


/* ============================================================
   TAB NAVIGATION
   ============================================================ */

[data-testid="stTabs"] {{
    background: #FFFFFF !important;
}}

[data-testid="stTabs"] button {{
    color: #000000 !important;
}}


/* ============================================================
   REMOVE DARK HOVER BACKGROUNDS
   ============================================================ */

button:hover,
[role="option"]:hover {{
    background-color: #EFF6FF !important;
}}


/* ============================================================
   MOBILE RESPONSIVE
   ============================================================ */

@media (max-width: 768px) {{

    .block-container {{
        padding-left: 10px;
        padding-right: 10px;
    }}

}}

</style>
""",
        unsafe_allow_html=True,
    )