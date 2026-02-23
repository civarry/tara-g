"""
Inventory System — Main Application Entry Point
Streamlit app with custom authentication and tab-based navigation.
"""

import streamlit as st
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

    /* Tab styling — centered */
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


# ── Authentication helpers ─────────────────────────────────────────
def load_users():
    """Load users from secrets.toml"""
    auth_users = st.secrets.get("auth", {}).get("users", {})
    users = {}
    for username, data in auth_users.items():
        users[username] = {
            "name": data["name"],
            "email": data["email"],
            "password": data["password"],
            "role": data.get("role", "staff"),
        }
    return users


def verify_password(plain_password, stored_password):
    """Check plain text password against stored password."""
    return plain_password == stored_password


def do_logout():
    """Clear session state for logout."""
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["name"] = ""
    st.session_state["role"] = ""


# ── Initialize session state ──────────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["name"] = ""
    st.session_state["role"] = ""


# ── Login Page ────────────────────────────────────────────────────
if not st.session_state["logged_in"]:
    # Spacer to push content toward center
    st.markdown("")
    st.markdown("")
    st.markdown("")

    # Centered layout using columns
    col_left, col_center, col_right = st.columns([1, 1.5, 1])

    with col_center:
        st.markdown(
            '<h1 style="text-align:center; color:#FF6B35; font-size:2rem; '
            'margin-bottom:0.25rem;">Inventory System</h1>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<p style="text-align:center; color:#888; margin-bottom:2rem;">'
            'Enter your credentials to continue</p>',
            unsafe_allow_html=True,
        )

        # Login form using native Streamlit inputs
        with st.form("login_form"):
            username_input = st.text_input("Username", placeholder="Enter username")
            password_input = st.text_input(
                "Password", type="password", placeholder="Enter password"
            )
            st.markdown("")
            login_btn = st.form_submit_button(
                "Login", use_container_width=True, type="primary"
            )

        if login_btn:
            users = load_users()
            if username_input in users and verify_password(
                password_input, users[username_input]["password"]
            ):
                st.session_state["logged_in"] = True
                st.session_state["username"] = username_input
                st.session_state["name"] = users[username_input]["name"]
                st.session_state["role"] = users[username_input]["role"]
                st.rerun()
            else:
                st.error("Invalid username or password.")

# ── Main App (Authenticated) ──────────────────────────────────────
else:
    username = st.session_state["username"]
    name = st.session_state["name"]
    role = st.session_state["role"]

    # ── Top Bar ────────────────────────────────────────────────
    top_left, top_right = st.columns([4, 1])
    with top_left:
        st.markdown(
            '<div class="top-bar-left">Inventory System</div>',
            unsafe_allow_html=True,
        )
    with top_right:
        col_name, col_logout = st.columns([2, 1])
        with col_name:
            st.markdown(
                f'<div class="top-bar-right">{name} ({role.upper()})</div>',
                unsafe_allow_html=True,
            )
        with col_logout:
            if st.button("Logout"):
                do_logout()
                st.rerun()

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
