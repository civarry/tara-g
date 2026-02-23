"""
Inventory System — Main Application Entry Point
Streamlit app with authentication and tab-based navigation.
"""

import streamlit as st
import streamlit_authenticator as stauth
from views import staff_transactions, admin_dashboard, master_list

# ── Page Config ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Inventory System",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ─────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Hide the sidebar completely */
    section[data-testid="stSidebar"] {
        display: none;
    }
    [data-testid="collapsedControl"] {
        display: none;
    }

    /* Full-width layout */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        padding-left: 2rem;
        padding-right: 2rem;
        max-width: 100%;
    }

    /* Metric card styling — uniform height */
    div[data-testid="stMetric"] {
        background: #1A1D23;
        border: 1px solid #333;
        border-radius: 8px;
        padding: 1rem;
        min-height: 100px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    div[data-testid="stMetric"] label {
        font-size: 0.85rem;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-size: 2rem;
    }

    /* Tab styling — larger & bolder for POS feel, centered */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        background: #1A1D23;
        border-radius: 8px;
        padding: 4px;
        justify-content: center;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 12px 32px;
        font-size: 1rem;
        font-weight: 600;
        border-radius: 6px;
    }
    .stTabs [aria-selected="true"] {
        background: #FF6B35 !important;
        color: white !important;
    }

    /* Button styling */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1rem;
        font-size: 0.95rem;
    }

    /* Form styling */
    .stForm {
        border: 1px solid #333;
        border-radius: 8px;
        padding: 0.75rem;
    }

    /* Top bar */
    .top-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }
    .top-bar-left {
        font-size: 1.3rem;
        font-weight: 700;
        color: #FF6B35;
    }
    .top-bar-right {
        font-size: 0.85rem;
        color: #999;
    }

    /* Mobile adjustments */
    @media (max-width: 768px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
        .stTabs [data-baseweb="tab"] {
            padding: 10px 16px;
            font-size: 0.85rem;
        }
        h2 { font-size: 1.3rem !important; }
        h3 { font-size: 1.1rem !important; }
    }
</style>
""", unsafe_allow_html=True)


# ── Authentication Config (read from secrets.toml) ─────────────────
auth_users = st.secrets.get("auth", {}).get("users", {})

credentials = {"usernames": {}}
USER_ROLES = {}

for username, user_data in auth_users.items():
    credentials["usernames"][username] = {
        "email": user_data["email"],
        "name": user_data["name"],
        "password": stauth.Hasher.hash(user_data["password"]),
    }
    USER_ROLES[username] = user_data.get("role", "staff")

authenticator = stauth.Authenticate(
    credentials=credentials,
    cookie_name="inventory_auth",
    cookie_key="inventory_secret_key_2024",
    cookie_expiry_days=7,
)


# ── Login ──────────────────────────────────────────────────────────
if not st.session_state.get("authentication_status"):
    # Login page — centered card layout
    st.markdown("""
    <style>
        /* Login form card — centered, wider */
        [data-testid="stForm"] {
            max-width: 480px !important;
            margin: 0 auto !important;
            background: #1A1D23 !important;
            border: 1px solid #444 !important;
            border-radius: 12px !important;
            padding: 2rem 2.5rem !important;
        }
        /* Hide default "Login" header from authenticator */
        [data-testid="stForm"] h2,
        [data-testid="stForm"] h1,
        [data-testid="stForm"] h3 {
            display: none !important;
        }
        /* Force ALL elements inside the form to full width */
        [data-testid="stForm"] > div,
        [data-testid="stForm"] [data-testid="stTextInput"],
        [data-testid="stForm"] [data-testid="stTextInput"] > div,
        [data-testid="stForm"] [data-testid="stTextInput"] > div > div,
        [data-testid="stForm"] [data-baseweb="input"],
        [data-testid="stForm"] .stTextInput,
        [data-testid="stForm"] .stTextInput > div,
        [data-testid="stForm"] .stButton {
            width: 100% !important;
            min-width: 100% !important;
        }
        /* Input styling */
        [data-testid="stForm"] [data-baseweb="input"] {
            border: 1px solid #555 !important;
            border-radius: 6px !important;
            background: #252830 !important;
        }
        [data-testid="stForm"] input {
            padding: 0.75rem !important;
            font-size: 1rem !important;
            width: 100% !important;
        }
        [data-testid="stForm"] [data-baseweb="input"]:focus-within {
            border-color: #FF6B35 !important;
            box-shadow: 0 0 0 1px #FF6B35 !important;
        }
        /* Login button */
        [data-testid="stForm"] .stButton > button {
            width: 100% !important;
            background: #FF6B35 !important;
            color: white !important;
            border: none !important;
            padding: 0.75rem !important;
            font-size: 1.05rem !important;
            font-weight: 600 !important;
            margin-top: 0.5rem !important;
            border-radius: 8px !important;
        }
        [data-testid="stForm"] .stButton > button:hover {
            background: #e55a28 !important;
        }
        /* Title and subtitle */
        .login-title {
            text-align: center;
            margin-top: 12vh;
            margin-bottom: 0.25rem;
        }
        .login-title h1 {
            font-size: 2rem;
            font-weight: 700;
            color: #FF6B35;
            margin-bottom: 0;
        }
        .login-subtitle {
            text-align: center;
            color: #888;
            font-size: 0.95rem;
            margin-bottom: 2rem;
        }
    </style>
    <div class="login-title"><h1>Inventory System</h1></div>
    <div class="login-subtitle">Enter your credentials to continue</div>
    """, unsafe_allow_html=True)

    try:
        authenticator.login()
    except Exception as e:
        st.error(f"Authentication error: {e}")

    if st.session_state.get("authentication_status") is False:
        st.markdown('<p style="text-align:center; color:#ff4b4b; margin-top:1rem;">Invalid username or password.</p>', unsafe_allow_html=True)

else:
    username = st.session_state.get("username", "")
    name = st.session_state.get("name", "")
    role = USER_ROLES.get(username, "staff")

    # ── Top Bar ────────────────────────────────────────────────
    top_left, top_right = st.columns([4, 1])
    with top_left:
        st.markdown(f'<div class="top-bar-left">Inventory System</div>', unsafe_allow_html=True)
    with top_right:
        col_name, col_logout = st.columns([2, 1])
        with col_name:
            st.markdown(f'<div class="top-bar-right">{name} ({role.upper()})</div>', unsafe_allow_html=True)
        with col_logout:
            authenticator.logout("Logout")

    # ── Tab Navigation ─────────────────────────────────────────
    if role == "admin":
        tabs = st.tabs(["Dashboard", "Stock In/Out", "Master List"])
        with tabs[0]:
            admin_dashboard.render(role)
        with tabs[1]:
            staff_transactions.render(role)
        with tabs[2]:
            master_list.render(role)
    else:
        tabs = st.tabs(["Stock In/Out"])
        with tabs[0]:
            staff_transactions.render(role)
