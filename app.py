"""
Domain Admin UI - Corporate/Professional Design
Optimized for large scale (1M+ domains)
"""

import math
import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from datastore import (
    DATASTORE_URL,
    bulk_update_domains,
    delete_domain,
    delete_domain_file,
    delete_domain_image,
    delete_template,
    get_all_domain_names,
    get_domain,
    get_domain_data_parallel,
    get_domain_file_content,
    get_domain_files_with_fallback,
    get_domain_image_base64,
    get_domain_images_with_fallback,
    get_domains_by_offset,
    get_image_base64,
    get_industries,
    get_industry_file_content,
    get_industry_files,
    get_industry_images,
    get_industry_list,
    get_template,
    get_template_styles,
    get_templates,
    get_total_count,
    save_domain_file,
    save_domain_image,
    save_industry_file,
    save_template,
    search_domains,
    search_industry_files,
    update_domain,
)

# Page config
st.set_page_config(
    page_title="Domain Management System",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS - Clean navbar design
st.markdown(
    """
<style>
    /* Remove default padding/margin */
    .block-container {
        padding-top: 0 !important;
        padding-bottom: 0 !important;
    }

    .stApp {
        background-color: #f5f7fa;
    }

    /* Hide default streamlit elements */
    #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
        height: 0;
    }

    /* Navbar */
    .navbar {
        background: #1e3a5f;
        padding: 0 1rem;
        margin: -1rem -1rem 1rem -1rem;
        display: flex;
        align-items: center;
        height: 48px;
        gap: 2rem;
    }

    .navbar-brand {
        color: white;
        font-weight: 600;
        font-size: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .navbar-nav {
        display: flex;
        gap: 0.25rem;
        flex: 1;
    }

    .nav-item {
        color: rgba(255,255,255,0.7);
        padding: 0.5rem 1rem;
        text-decoration: none;
        font-size: 0.85rem;
        border-radius: 4px;
        cursor: pointer;
        transition: all 0.2s;
    }

    .nav-item:hover {
        color: white;
        background: rgba(255,255,255,0.1);
    }

    .nav-item.active {
        color: white;
        background: rgba(255,255,255,0.15);
    }

    .navbar-right {
        display: flex;
        align-items: center;
        gap: 1rem;
    }

    .navbar-right select {
        background: rgba(255,255,255,0.1);
        border: 1px solid rgba(255,255,255,0.2);
        color: white;
        padding: 0.25rem 0.5rem;
        border-radius: 4px;
        font-size: 0.8rem;
    }

    .logout-btn {
        color: rgba(255,255,255,0.8);
        background: transparent;
        border: 1px solid rgba(255,255,255,0.3);
        padding: 0.25rem 0.75rem;
        border-radius: 4px;
        font-size: 0.8rem;
        cursor: pointer;
    }

    .logout-btn:hover {
        background: rgba(255,255,255,0.1);
        color: white;
    }

    /* Stats bar */
    .stats-bar {
        display: flex;
        gap: 1.5rem;
        padding: 0.5rem 0;
        margin-bottom: 0.5rem;
        font-size: 0.8rem;
        color: #6c757d;
    }

    .stats-bar span {
        display: flex;
        align-items: center;
        gap: 0.3rem;
    }

    .stats-bar strong {
        color: #1e3a5f;
    }

    /* Tabs - minimal */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        background: transparent;
        border-bottom: 1px solid #dee2e6;
        padding: 0;
    }

    .stTabs [data-baseweb="tab"] {
        padding: 0.6rem 1rem;
        font-size: 0.85rem;
        font-weight: 500;
        color: #6c757d;
        background: transparent;
        border: none;
    }

    .stTabs [data-baseweb="tab"]:hover {
        color: #1e3a5f;
    }

    .stTabs [aria-selected="true"] {
        color: #1e3a5f !important;
        border-bottom: 2px solid #1e3a5f !important;
        background: transparent !important;
    }

    /* Table */
    .stDataFrame {
        font-size: 0.85rem;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 4px;
        font-size: 0.85rem;
        padding: 0.4rem 1rem;
    }

    .stButton > button[kind="primary"] {
        background: #1e3a5f;
        border-color: #1e3a5f;
    }

    /* Inputs */
    .stTextInput input, .stSelectbox select {
        font-size: 0.85rem;
        padding: 0.4rem 0.75rem;
    }

    /* Section header */
    .section-header {
        font-size: 0.95rem;
        font-weight: 600;
        color: #1e3a5f;
        margin-bottom: 0.75rem;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid #e9ecef;
    }

    /* Align stats bar items vertically */
    [data-testid="column"] {
        display: flex;
        align-items: center;
    }

    /* Popover button alignment */
    .stPopover > button {
        margin-top: 0 !important;
    }

    /* Auto-select text in selectbox input on focus */
    [data-baseweb="select"] input {
        user-select: all !important;
    }

    /* Replace screen fade with centered spinner */
    div[data-testid="stAppViewBlockContainer"] > div[data-stale="true"] {
        opacity: 1 !important;
    }

    /* Custom centered loading spinner */
    .stSpinner {
        position: fixed !important;
        top: 50% !important;
        left: 50% !important;
        transform: translate(-50%, -50%) !important;
        z-index: 9999 !important;
    }

    .stSpinner > div {
        border-color: #1e3a5f transparent transparent transparent !important;
    }

    /* Hide the "Running..." text */
    .stStatusWidget {
        display: none !important;
    }

    /* JSON Editor - Light expanders */
    .stExpander {
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 4px;
        margin-bottom: 0.5rem;
    }

    .stExpander > details > summary {
        background: #f8f9fa !important;
        color: #1e3a5f !important;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }

    .stExpander > details > summary:hover {
        background: #e9ecef !important;
    }

    .stExpander > details[open] > summary {
        border-bottom: 1px solid #e0e0e0;
    }

    /* Expander content padding */
    .stExpander > details > div {
        padding: 0.75rem;
    }

    /* Input labels in JSON editor */
    .stTextInput label, .stNumberInput label, .stTextArea label, .stCheckbox label {
        color: #495057 !important;
        font-size: 0.85rem;
    }
</style>
<script>
    // Auto-select selectbox input text on focus
    document.addEventListener('focusin', function(e) {
        if (e.target.matches('[data-baseweb="select"] input')) {
            setTimeout(() => e.target.select(), 0);
        }
    });
</script>
""",
    unsafe_allow_html=True,
)

DEFAULT_PAGE_SIZE = 50
SESSION_TOKEN_KEY = "auth_token"
VALID_TOKEN = "domain_admin_session_active"


def is_authenticated():
    """Check if user is authenticated via session or query params"""
    params = st.query_params
    if params.get(SESSION_TOKEN_KEY) == VALID_TOKEN:
        st.session_state.authenticated = True

    return st.session_state.get("authenticated", False)


def show_login_page():
    """Show login page and return False, or return True if already authenticated"""
    # Centered login
    st.markdown(
        """
    <style>
        .login-container {
            max-width: 400px;
            margin: 5rem auto;
            padding: 2rem;
            background: white;
            border-radius: 8px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        }
        .login-header {
            text-align: center;
            margin-bottom: 2rem;
        }
        .login-header h1 {
            color: #1e3a5f;
            font-size: 1.5rem;
            margin-bottom: 0.5rem;
        }
        .login-header p {
            color: #6c757d;
            font-size: 0.9rem;
        }
    </style>
    """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown(
            '<div class="login-header"><h1>🏢 Domain Management</h1><p>Sign in to continue</p></div>',
            unsafe_allow_html=True,
        )

        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input(
                "Password", type="password", placeholder="Enter password"
            )
            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button(
                "Sign In", use_container_width=True, type="primary"
            )

            if submitted:
                if username == os.getenv(
                    "ADMIN_USERNAME", "admin"
                ) and password == os.getenv("ADMIN_PASSWORD", "admin123"):
                    st.session_state.authenticated = True
                    st.query_params[SESSION_TOKEN_KEY] = VALID_TOKEN
                    st.rerun()
                else:
                    st.error("Invalid credentials")


def init_session_state():
    defaults = {
        "current_page": 1,
        "page_size": DEFAULT_PAGE_SIZE,
        "search_filter": "",
        "industry_filter": "All Industries",
        "total_domains": None,
        "all_domain_names": None,
        "active_tab": "All Domains",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_stats_bar(
    total: int,
    current_page: int,
    total_pages: int,
    showing: str,
):
    """Render stats bar with page size selector"""
    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
    with col1:
        st.caption(f"Total: **{total:,}**")
    with col2:
        st.caption(f"Page: **{current_page}** of **{total_pages}**")
    with col3:
        st.caption(f"Showing: **{showing}**")
    with col4:
        st.session_state.page_size = st.selectbox(
            "Rows per page",
            [25, 50, 100, 200],
            index=[25, 50, 100, 200].index(st.session_state.page_size),
            label_visibility="collapsed",
        )


def main():
    # Check authentication first
    if not is_authenticated():
        show_login_page()
        st.stop()
        return

    init_session_state()

    # Navbar - simple header with logout
    col1, col2 = st.columns([8, 1])
    with col1:
        st.markdown("**🏢 Domain Management**")
    with col2:
        if st.button("Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.query_params.clear()
            st.rerun()

    # Main navigation tabs
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
        [
            "📋 All Domains",
            "🔍 Search",
            "➕ Add / Update",
            "🌐 Domain Data",
            "🏭 Industry Defaults",
            "🎨 Templates",
            "📖 Documentation",
        ]
    )

    with tab1:
        _safe_render(all_domains_page)
    with tab2:
        _safe_render(search_page)
    with tab3:
        _safe_render(add_update_page)
    with tab4:
        _safe_render(domain_data_page)
    with tab5:
        _safe_render(industry_defaults_page)
    with tab6:
        _safe_render(templates_page)
    with tab7:
        docs_page()


def _safe_render(page_func):
    """Wrap page rendering with error handling"""
    import traceback

    try:
        page_func()
    except Exception as e:
        # Log full error to terminal
        print(f"[ERROR] {page_func.__name__}: {e}")
        traceback.print_exc()
        # Show friendly message to user
        st.error("Server error. Please check your connection and try again.")
        if st.button("🔄 Retry"):
            st.rerun()


def all_domains_page():
    """Browse ALL domains with pagination"""

    # Filter section
    industries = ["All Industries"] + (get_industries() or [])

    # Column config
    all_cols_map = {
        "domain_link": "Domain",
        "industry": "Industry",
        "template": "Template",
        "phone": "Phone",
        "gtm_id": "GTM ID",
        "email": "Email",
        "company_name": "Company",
        "template_style": "Style",
    }
    default_cols = ["domain_link", "industry", "template", "phone", "gtm_id"]

    with st.container():
        col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 1, 0.5])
        with col1:
            filter_prefix = st.text_input(
                "Filter",
                value=st.session_state.search_filter,
                placeholder="Filter by domain prefix",
                label_visibility="collapsed",
            )
        with col2:
            current_industry = st.session_state.get("industry_filter", "All Industries")
            filter_industry = st.selectbox(
                "Industry",
                industries,
                index=industries.index(current_industry)
                if current_industry in industries
                else 0,
                label_visibility="collapsed",
            )
        with col3:
            if st.button("Apply", use_container_width=True, type="primary"):
                st.session_state.search_filter = filter_prefix
                st.session_state.industry_filter = filter_industry
                st.session_state.current_page = 1
                st.session_state.total_domains = None
                st.rerun()
        with col4:
            if st.button("Clear", use_container_width=True):
                st.session_state.search_filter = ""
                st.session_state.industry_filter = "All Industries"
                st.session_state.current_page = 1
                st.session_state.total_domains = None
                st.rerun()
        with col5:
            with st.popover("⚙"):
                selected_cols = st.multiselect(
                    "Columns",
                    options=list(all_cols_map.keys()),
                    default=st.session_state.get("visible_columns", default_cols),
                    format_func=lambda x: all_cols_map.get(x, x),
                )
                st.session_state.visible_columns = selected_cols

    prefix = st.session_state.search_filter if st.session_state.search_filter else None
    industry_filter = st.session_state.get("industry_filter", "All Industries")

    # Get total count
    if st.session_state.total_domains is None:
        with st.spinner("Loading..."):
            st.session_state.total_domains = get_total_count(prefix=prefix)

    total = st.session_state.total_domains
    page_size = st.session_state.page_size
    total_pages = max(1, math.ceil(total / page_size))

    if st.session_state.current_page > total_pages:
        st.session_state.current_page = total_pages
    if st.session_state.current_page < 1:
        st.session_state.current_page = 1

    current_page = st.session_state.current_page
    offset = (current_page - 1) * page_size

    # Stats bar
    showing = f"{offset + 1}-{min(offset + page_size, total)}" if total > 0 else "0"
    render_stats_bar(total, current_page, total_pages, showing)

    # Fetch data
    with st.spinner("Loading domains..."):
        result = get_domains_by_offset(offset=offset, limit=page_size, prefix=prefix)

    domains = result.get("domains", [])

    # Apply industry filter client-side
    if industry_filter and industry_filter != "All Industries":
        domains = [d for d in domains if d.get("industry") == industry_filter]

    if not domains:
        st.info("No domains found")
        return

    # Data table
    df = pd.DataFrame(domains)

    string_cols = [
        "domain",
        "industry",
        "template",
        "phone",
        "gtm_id",
        "email",
        "template_style",
        "company_name",
    ]
    for col in string_cols:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str)

    # Create clickable domain column (domain name that links to the site)
    df["domain_link"] = df["domain"].apply(lambda x: f"https://{x}" if x else "")

    selected_cols = st.session_state.get("visible_columns", default_cols)
    display_cols = [c for c in selected_cols if c in df.columns]

    edited_df = st.data_editor(
        df[display_cols],
        column_config={
            "domain_link": st.column_config.LinkColumn(
                "Domain ↗",
                width="medium",
                disabled=True,
            ),
            "industry": st.column_config.TextColumn("Industry", width="medium"),
            "template": st.column_config.TextColumn(
                "Template", width="small", disabled=True
            ),
            "phone": st.column_config.TextColumn("Phone", width="small"),
            "gtm_id": st.column_config.TextColumn("GTM ID", width="small"),
            "email": st.column_config.TextColumn("Email", width="medium"),
            "company_name": st.column_config.TextColumn("Company", width="large"),
            "template_style": st.column_config.SelectboxColumn(
                "Style",
                options=["style_1", "style_2", "style_3", "style_4"],
                width="small",
            ),
        },
        hide_index=True,
        use_container_width=True,
        height=400,
    )

    # Action bar
    col1, col2, col3 = st.columns([2, 4, 2])
    with col1:
        if st.button("💾 Save Changes", type="primary", use_container_width=True):
            updated = edited_df.to_dict("records")
            for i, row in enumerate(updated):
                for key in domains[i]:
                    if key not in row:
                        row[key] = domains[i][key]
            result = bulk_update_domains(updated)
            if result.get("success"):
                st.success(f"Saved {result.get('updated')} domains")
            else:
                st.error(f"Error: {result.get('error')}")

    # Pagination
    st.markdown("<br>", unsafe_allow_html=True)
    render_pagination(current_page, total_pages)


def render_pagination(current_page: int, total_pages: int):
    """Render pagination controls"""
    col1, col2, col3, col4, col5, col6, col7 = st.columns([1, 1, 1, 2, 1, 1, 1])

    with col1:
        if st.button(
            "⏮", disabled=current_page <= 1, use_container_width=True, help="First page"
        ):
            st.session_state.current_page = 1
            st.rerun()

    with col2:
        if st.button(
            "◀", disabled=current_page <= 1, use_container_width=True, help="Previous"
        ):
            st.session_state.current_page = current_page - 1
            st.rerun()

    with col3:
        st.markdown(
            f"<div style='text-align:center; padding:0.5rem; color:#6c757d;'>Page</div>",
            unsafe_allow_html=True,
        )

    with col4:
        new_page = st.number_input(
            "Page",
            min_value=1,
            max_value=total_pages,
            value=current_page,
            label_visibility="collapsed",
        )
        if new_page != current_page:
            st.session_state.current_page = new_page
            st.rerun()

    with col5:
        st.markdown(
            f"<div style='text-align:center; padding:0.5rem; color:#6c757d;'>of {total_pages}</div>",
            unsafe_allow_html=True,
        )

    with col6:
        if st.button(
            "▶",
            disabled=current_page >= total_pages,
            use_container_width=True,
            help="Next",
        ):
            st.session_state.current_page = current_page + 1
            st.rerun()

    with col7:
        if st.button(
            "⏭",
            disabled=current_page >= total_pages,
            use_container_width=True,
            help="Last page",
        ):
            st.session_state.current_page = total_pages
            st.rerun()


def search_page():
    """Search and edit domains"""
    st.markdown(
        '<div class="section-header">Search Domains</div>', unsafe_allow_html=True
    )

    # Initialize search state
    if "search_results" not in st.session_state:
        st.session_state.search_results = None
    if "search_query_saved" not in st.session_state:
        st.session_state.search_query_saved = ""

    col1, col2, col3 = st.columns([4, 1, 1])
    with col1:
        search_query = st.text_input(
            "Search",
            value=st.session_state.search_query_saved,
            placeholder="Enter domain prefix to search (e.g., 'acme', 'style')",
            label_visibility="collapsed",
        )
    with col2:
        search_limit = st.selectbox(
            "Limit", [50, 100, 200, 500], index=0, label_visibility="collapsed"
        )
    with col3:
        search_clicked = st.button("Search", type="primary", use_container_width=True)

    # Perform search when button clicked
    if search_clicked and search_query:
        with st.spinner(""):
            domains = search_domains(search_query, limit=search_limit)
        st.session_state.search_results = domains
        st.session_state.search_query_saved = search_query

    # Display results if we have them
    domains = st.session_state.search_results
    if domains:
        st.success(f"Found {len(domains)} domains")

        df = pd.DataFrame(domains)
        string_cols = [
            "domain",
            "industry",
            "template",
            "phone",
            "gtm_id",
            "email",
            "template_style",
        ]
        for col in string_cols:
            if col in df.columns:
                df[col] = df[col].fillna("").astype(str)

        display_cols = [
            "domain",
            "industry",
            "template",
            "phone",
            "gtm_id",
            "email",
            "template_style",
        ]
        display_cols = [c for c in display_cols if c in df.columns]

        edited_df = st.data_editor(
            df[display_cols],
            column_config={
                "domain": st.column_config.TextColumn("Domain", disabled=True),
                "industry": st.column_config.TextColumn("Industry"),
                "template": st.column_config.TextColumn("Template", disabled=True),
                "phone": st.column_config.TextColumn("Phone"),
                "gtm_id": st.column_config.TextColumn("GTM ID"),
                "email": st.column_config.TextColumn("Email"),
                "template_style": st.column_config.SelectboxColumn(
                    "Style", options=["style_1", "style_2", "style_3", "style_4"]
                ),
            },
            hide_index=True,
            use_container_width=True,
            height=350,
        )

        if st.button("💾 Save All Changes", type="primary"):
            with st.spinner(""):
                updated = edited_df.to_dict("records")
                for i, row in enumerate(updated):
                    for key in domains[i]:
                        if key not in row:
                            row[key] = domains[i][key]
                result = bulk_update_domains(updated)
            if result.get("success"):
                st.success(f"Saved {result.get('updated')} domains")
                # Refresh search results
                with st.spinner(""):
                    st.session_state.search_results = search_domains(
                        st.session_state.search_query_saved, limit=search_limit
                    )
                st.rerun()
            else:
                st.error(f"Error: {result.get('error')}")
    elif st.session_state.search_query_saved and domains == []:
        st.warning(f"No domains found matching '{st.session_state.search_query_saved}'")


def add_update_page():
    """Add or update domains (upsert)"""
    st.markdown(
        '<div class="section-header">Add / Update Domains</div>',
        unsafe_allow_html=True,
    )

    industries = get_industries() or []

    add_tab1, add_tab2, add_tab3 = st.tabs(
        ["Single Domain", "Bulk CSV (Upsert)", "Style"]
    )

    with add_tab1:
        # Initialize session state
        if "selected_domain_data" not in st.session_state:
            st.session_state.selected_domain_data = None

        prefill = st.session_state.selected_domain_data or {}
        is_edit = bool(prefill)

        if is_edit:
            col1, col2 = st.columns([6, 1])
            with col1:
                st.info(
                    f"Editing: **{prefill.get('domain')}** ({prefill.get('industry')})"
                )
            with col2:
                if st.button("✕ Clear", use_container_width=True):
                    st.session_state.selected_domain_data = None
                    st.rerun()
            # Show domain as disabled text when editing
            domain_input = prefill.get("domain", "")
            st.text_input("Domain", value=domain_input, disabled=True)
        else:
            # Domain search with button
            col1, col2 = st.columns([5, 1])
            with col1:
                domain_input = st.text_input(
                    "Domain",
                    placeholder="Type domain to search or add new...",
                    label_visibility="collapsed",
                )
            with col2:
                search_clicked = st.button(
                    "Search",
                    type="primary",
                    use_container_width=True,
                    key="add_update_search",
                )

            # Live search results - trigger on button click or 2+ chars
            if (search_clicked or len(domain_input or "") >= 2) and domain_input:
                with st.spinner(""):
                    search_results = search_domains(domain_input, limit=10)
                if search_results:
                    st.caption(f"Found {len(search_results)} domains:")
                    cols = st.columns(5)
                    for i, d in enumerate(search_results):
                        with cols[i % 5]:
                            domain_name = d.get("domain", "")
                            if st.button(
                                domain_name[:18],
                                key=f"sel_{domain_name}",
                                use_container_width=True,
                                help=f"{domain_name} ({d.get('industry')})",
                            ):
                                # Fetch fresh data on click
                                with st.spinner(""):
                                    domain_data = get_domain(f"{domain_name}.json")
                                if domain_data:
                                    st.session_state.selected_domain_data = domain_data
                                    st.rerun()

        # Industry → Template → Style selection (outside form for interactivity)
        templates = _get_templates_cached()
        template_map = {t.get("id"): t for t in templates}
        template_ids = [t.get("id") for t in templates] if templates else ["standalone"]

        st.markdown("##### Configuration")
        sel_col1, sel_col2, sel_col3 = st.columns(3)

        with sel_col1:
            new_industry = st.selectbox(
                "Industry *",
                industries if industries else ["fireplace"],
                index=(
                    industries.index(prefill.get("industry"))
                    if prefill.get("industry") in industries
                    else 0
                ),
                key="domain_industry",
            )

        with sel_col2:
            prefill_template = prefill.get("template", "standalone")
            new_template = st.selectbox(
                "Template *",
                template_ids,
                index=(
                    template_ids.index(prefill_template)
                    if prefill_template in template_ids
                    else 0
                ),
                key="domain_template",
            )

        with sel_col3:
            # Get styles for selected template
            selected_tpl = template_map.get(new_template, {})
            style_list = selected_tpl.get("styles", [])
            style_ids = [s.get("id") for s in style_list] if style_list else ["style_1"]
            style_names = {s.get("id"): s.get("name", s.get("id")) for s in style_list}

            prefill_style = prefill.get("template_style", "style_1")
            new_style = st.selectbox(
                "Style *",
                style_ids,
                index=(
                    style_ids.index(prefill_style) if prefill_style in style_ids else 0
                ),
                format_func=lambda x: style_names.get(x, x),
                key="domain_style",
            )

        with st.form("add_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_phone = st.text_input("Phone", value=prefill.get("phone", ""))
                new_gtm = st.text_input("GTM ID", value=prefill.get("gtm_id", ""))
            with col2:
                new_email = st.text_input("Email", value=prefill.get("email", ""))
                new_company = st.text_input(
                    "Company Name",
                    value=prefill.get("company_name", ""),
                    placeholder="Auto-generated if empty",
                )

            if st.form_submit_button("Save", type="primary", use_container_width=True):
                if not domain_input or not new_industry:
                    st.error("Domain and Industry are required")
                else:
                    domain_clean = domain_input.lower().strip()
                    if domain_clean.startswith("http"):
                        domain_clean = domain_clean.split("//")[1].split("/")[0]

                    existing = get_domain(f"{domain_clean}.json")
                    if existing:
                        # Update fields
                        existing["industry"] = new_industry
                        existing["template"] = new_template
                        existing["template_style"] = new_style
                        if new_company:
                            existing["company_name"] = new_company
                        if new_phone:
                            existing["phone"] = new_phone
                        if new_email:
                            existing["email"] = new_email
                        if new_gtm:
                            existing["gtm_id"] = new_gtm
                        result = bulk_update_domains([existing])
                        if result.get("success"):
                            st.success(f"Updated: {domain_clean}")
                            st.session_state.selected_domain_data = None
                        else:
                            st.error(f"Failed: {result.get('error')}")
                    else:
                        # Create new
                        domain_data = {
                            "domain": domain_clean,
                            "industry": new_industry,
                            "template": new_template,
                            "template_style": new_style,
                            "company_name": new_company
                            or domain_clean.split(".")[0].replace("-", " ").title(),
                            "phone": new_phone or "",
                            "email": new_email or None,
                            "gtm_id": new_gtm or None,
                            "has_custom_data": False,
                            "_file": f"{domain_clean}.json",
                        }
                        domain_data = {
                            k: v for k, v in domain_data.items() if v is not None
                        }
                        result = bulk_update_domains([domain_data])
                        if result.get("success"):
                            st.success(f"Added: {domain_clean}")
                            st.session_state.total_domains = None
                        else:
                            st.error(f"Failed: {result.get('error')}")

    with add_tab2:
        st.caption(
            "CSV import uses upsert logic: adds new domains and updates existing ones"
        )

        col1, col2 = st.columns([3, 1])
        with col1:
            st.code(
                "domain,industry,template,phone,gtm_id,template_style,email,company_name",
                language=None,
            )
        with col2:
            if industries:
                with st.popover("Industries"):
                    st.caption("Available industries:")
                    for ind in sorted(industries):
                        st.text(ind)

        uploaded = st.file_uploader("Upload CSV", type=["csv"], key="upsert_csv")

        if uploaded:
            df = pd.read_csv(uploaded)

            if "domain" not in df.columns or "industry" not in df.columns:
                st.error("CSV must have 'domain' and 'industry' columns")
            else:
                st.dataframe(df, height=150, hide_index=True)
                st.caption(f"{len(df)} rows")

                default_style = st.selectbox(
                    "Default style (for new domains without template_style)",
                    ["style_1", "style_2", "style_3", "style_4"],
                    key="csv_style",
                )

                if st.button("Import / Update", type="primary"):
                    rows = df.to_dict("records")
                    added, updated, errors = 0, 0, 0

                    progress = st.progress(0)
                    to_save = []

                    for i, row in enumerate(rows):
                        domain = str(row.get("domain", "")).lower().strip()
                        industry = str(row.get("industry", "")).strip()

                        if not domain or not industry:
                            errors += 1
                            continue

                        if domain.startswith("http"):
                            domain = domain.split("//")[1].split("/")[0]

                        existing = get_domain(f"{domain}.json")
                        if existing:
                            # Update only non-empty fields from CSV
                            for k, v in row.items():
                                if k != "domain" and pd.notna(v) and str(v).strip():
                                    existing[k] = str(v).strip()
                            to_save.append(existing)
                            updated += 1
                        else:
                            # Create new
                            data = {
                                "domain": domain,
                                "industry": industry,
                                "template": str(row.get("template", "")).strip()
                                or "template1",
                                "company_name": str(row.get("company_name", "")).strip()
                                or domain.split(".")[0].replace("-", " ").title(),
                                "phone": str(row.get("phone", "")).strip() or "",
                                "template_style": str(
                                    row.get("template_style", "")
                                ).strip()
                                or default_style,
                                "has_custom_data": False,
                                "_file": f"{domain}.json",
                            }
                            if pd.notna(row.get("email")):
                                data["email"] = str(row["email"]).strip()
                            if pd.notna(row.get("gtm_id")):
                                data["gtm_id"] = str(row["gtm_id"]).strip()
                            if pd.notna(row.get("tagline")):
                                data["tagline"] = str(row["tagline"]).strip()
                            to_save.append(data)
                            added += 1

                        progress.progress((i + 1) / len(rows))

                    progress.empty()

                    if to_save:
                        result = bulk_update_domains(to_save)
                        if result.get("success"):
                            st.success(f"Added: {added}, Updated: {updated}")
                            st.session_state.total_domains = None
                        else:
                            st.error(f"Error: {result.get('error')}")

                    if errors:
                        st.warning(f"{errors} rows skipped (missing domain/industry)")

    with add_tab3:
        st.caption("Change template style for multiple domains")

        col1, col2 = st.columns(2)
        with col1:
            update_method = st.radio(
                "Select domains by", ["Domain Prefix", "Industry"], horizontal=True
            )
        with col2:
            bulk_style = st.selectbox(
                "New Template Style",
                ["style_1", "style_2", "style_3", "style_4"],
                key="bulk_style",
            )

        if update_method == "Domain Prefix":
            col1, col2 = st.columns([3, 1])
            with col1:
                search_prefix = st.text_input(
                    "Domain Prefix",
                    placeholder="e.g., 'premium-' or 'acme'",
                    label_visibility="collapsed",
                )
            with col2:
                max_domains = st.number_input(
                    "Max", value=1000, min_value=10, max_value=10000
                )
        else:
            search_prefix = None
            max_domains = 5000
            selected_industry = st.selectbox(
                "Industry",
                industries if industries else ["No industries"],
                label_visibility="collapsed",
            )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Preview", use_container_width=True):
                if update_method == "Domain Prefix" and search_prefix:
                    domains = search_domains(search_prefix, limit=min(50, max_domains))
                elif update_method == "Industry":
                    result = get_domains_by_offset(offset=0, limit=50)
                    domains = [
                        d
                        for d in result.get("domains", [])
                        if d.get("industry") == selected_industry
                    ]
                else:
                    domains = []

                if domains:
                    st.info(f"Found {len(domains)} domains (showing max 50)")
                    st.dataframe(
                        pd.DataFrame(domains)[["domain", "industry", "template_style"]],
                        height=200,
                        hide_index=True,
                    )
                else:
                    st.warning("No domains found")

        with col2:
            if st.button("Apply Style", type="primary", use_container_width=True):
                with st.spinner("Updating..."):
                    if update_method == "Domain Prefix" and search_prefix:
                        domains = search_domains(search_prefix, limit=max_domains)
                    elif update_method == "Industry":
                        result = get_domains_by_offset(offset=0, limit=max_domains)
                        domains = [
                            d
                            for d in result.get("domains", [])
                            if d.get("industry") == selected_industry
                        ]
                    else:
                        domains = []

                    if domains:
                        for d in domains:
                            d["template_style"] = bulk_style
                        result = bulk_update_domains(domains)
                        if result.get("success"):
                            st.success(
                                f"Updated {result.get('updated')} domains to {bulk_style}"
                            )
                        else:
                            st.error(f"Error: {result.get('error')}")
                    else:
                        st.warning("No domains found")


def domain_data_page():
    """Edit domain-specific JSON files and images with fallback to industry defaults"""
    import json as json_module

    st.markdown(
        '<div class="section-header">Domain-Specific Data</div>',
        unsafe_allow_html=True,
    )

    # Initialize session state
    if "dom_domain" not in st.session_state:
        st.session_state.dom_domain = None
    if "dom_industry" not in st.session_state:
        st.session_state.dom_industry = None
    if "dom_file" not in st.session_state:
        st.session_state.dom_file = None
    if "dom_content" not in st.session_state:
        st.session_state.dom_content = None
    if "dom_content_source" not in st.session_state:
        st.session_state.dom_content_source = None
    if "dom_files" not in st.session_state:
        st.session_state.dom_files = None
    if "dom_images" not in st.session_state:
        st.session_state.dom_images = None
    if "dom_image" not in st.session_state:
        st.session_state.dom_image = None
    if "dom_image_data" not in st.session_state:
        st.session_state.dom_image_data = None
    if "dom_editor_mode" not in st.session_state:
        st.session_state.dom_editor_mode = "visual"

    # Domain search/select
    col1, col2 = st.columns([4, 1])
    with col1:
        domain_search = st.text_input(
            "Domain",
            placeholder="Search for a domain...",
            label_visibility="collapsed",
        )
    with col2:
        search_clicked = st.button(
            "Search", type="primary", use_container_width=True, key="dom_search_btn"
        )

    # Show search results
    if (search_clicked or len(domain_search or "") >= 2) and domain_search:
        with st.spinner("Searching..."):
            results = search_domains(domain_search, limit=10)
        if results:
            st.caption(f"Found {len(results)} domains:")
            cols = st.columns(5)
            for i, d in enumerate(results):
                with cols[i % 5]:
                    domain_name = d.get("domain", "")
                    industry = d.get("industry", "")
                    if st.button(
                        domain_name[:20],
                        key=f"dom_sel_{domain_name}",
                        use_container_width=True,
                        help=f"{domain_name} ({industry})",
                    ):
                        st.session_state.dom_domain = domain_name
                        st.session_state.dom_industry = industry
                        st.session_state.dom_file = None
                        st.session_state.dom_content = None
                        st.session_state.dom_files = None
                        st.session_state.dom_images = None
                        st.session_state.dom_image = None
                        st.rerun()
        else:
            st.warning("No domains found")

    # Show selected domain info
    if st.session_state.dom_domain:
        col1, col2 = st.columns([6, 1])
        with col1:
            st.info(
                f"**{st.session_state.dom_domain}** (Industry: {st.session_state.dom_industry})"
            )
        with col2:
            if st.button("✕ Clear", use_container_width=True, key="dom_clear"):
                st.session_state.dom_domain = None
                st.session_state.dom_industry = None
                st.session_state.dom_file = None
                st.session_state.dom_content = None
                st.session_state.dom_files = None
                st.session_state.dom_images = None
                st.rerun()

        # Load files/images if needed (parallel fetch for speed)
        if st.session_state.dom_files is None:
            with st.spinner("Loading files and images..."):
                data = get_domain_data_parallel(
                    st.session_state.dom_industry, st.session_state.dom_domain
                )
                st.session_state.dom_files = data["files"]
                st.session_state.dom_images = data["images"]
            st.rerun()

        # Tabs for Files and Images
        files_tab, images_tab = st.tabs(["📄 Files", "🖼 Images"])

        with files_tab:
            _render_domain_files_editor(json_module)

        with images_tab:
            _render_domain_images_editor()
    else:
        st.info("Search and select a domain to edit its data")


def _render_domain_files_editor(json_module):
    """Domain file editor with fallback indication"""
    files = st.session_state.dom_files or []
    json_files = [f for f in files if f["type"] == "json"]
    text_files = [f for f in files if f["type"] == "text"]

    col_list, col_editor = st.columns([1, 3])

    with col_list:
        st.caption(f"{len(json_files)} files")
        for f in json_files:
            fname = f["path"].replace(".json", "")
            is_sel = st.session_state.dom_file == f["path"]
            # Show indicator for source
            icon = "🔷" if f["source"] == "domain" else "⬜"
            if st.button(
                f"{icon} {fname}",
                key=f"df_{f['path']}",
                use_container_width=True,
                type="primary" if is_sel else "secondary",
                help="Domain override"
                if f["source"] == "domain"
                else "Inherited from default",
            ):
                st.session_state.dom_file = f["path"]
                st.session_state.dom_content = None
                st.session_state.dom_content_source = None
                st.rerun()

        if text_files:
            st.divider()
            for f in text_files:
                is_sel = st.session_state.dom_file == f["path"]
                icon = "🔷" if f["source"] == "domain" else "⬜"
                if st.button(
                    f"{icon} {f['path']}",
                    key=f"df_{f['path']}",
                    use_container_width=True,
                    type="primary" if is_sel else "secondary",
                    help="Domain override"
                    if f["source"] == "domain"
                    else "Inherited from default",
                ):
                    st.session_state.dom_file = f["path"]
                    st.session_state.dom_content = None
                    st.session_state.dom_content_source = None
                    st.rerun()

        st.divider()
        st.caption("🔷 = Domain override")
        st.caption("⬜ = Inherited default")

    with col_editor:
        if not st.session_state.dom_file:
            st.info("Select a file to edit")
            return

        fname = st.session_state.dom_file
        domain = st.session_state.dom_domain
        industry = st.session_state.dom_industry

        # Load content if not loaded yet
        if st.session_state.dom_content is None:
            with st.spinner("Loading file..."):
                content, source = get_domain_file_content(industry, domain, fname)
                st.session_state.dom_content = content
                st.session_state.dom_content_source = source
            if st.session_state.dom_content is None:
                st.warning("Failed to load file")
                return
            st.rerun()

        content = st.session_state.dom_content
        source = st.session_state.dom_content_source
        is_json = fname.endswith(".json")
        is_xml = fname.endswith(".xml")

        # Header with filename, source indicator, and editor mode toggle
        header_col1, header_col2, header_col3 = st.columns([2, 2, 2])
        with header_col1:
            st.markdown(f"**{fname}**")
        with header_col2:
            if source == "domain":
                st.success("🔷 Domain Override", icon=None)
            else:
                st.warning("⬜ Inherited from Default", icon=None)
        with header_col3:
            if is_json:
                col_v, col_r = st.columns(2)
                with col_v:
                    if st.button(
                        "📝 Visual",
                        use_container_width=True,
                        type="primary"
                        if st.session_state.dom_editor_mode == "visual"
                        else "secondary",
                        key="dom_mode_visual",
                    ):
                        st.session_state.dom_editor_mode = "visual"
                        st.rerun()
                with col_r:
                    if st.button(
                        "{ } Raw",
                        use_container_width=True,
                        type="primary"
                        if st.session_state.dom_editor_mode == "raw"
                        else "secondary",
                        key="dom_mode_raw",
                    ):
                        st.session_state.dom_editor_mode = "raw"
                        st.rerun()

        # Note about saving
        if source == "default":
            st.caption("💡 Saving will create a domain-specific override")

        if is_json:
            if st.session_state.dom_editor_mode == "raw":
                # Raw JSON editor
                try:
                    data = json_module.loads(content)
                    pretty_content = json_module.dumps(data, indent=2)
                except json_module.JSONDecodeError:
                    pretty_content = content

                edited_raw = st.text_area(
                    "Raw JSON",
                    value=pretty_content,
                    height=450,
                    label_visibility="collapsed",
                    key=f"dom_raw_json_{fname}",
                )

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    if st.button(
                        "💾 Save",
                        type="primary",
                        use_container_width=True,
                        key="dom_sv_raw",
                    ):
                        try:
                            json_module.loads(edited_raw)  # Validate
                            with st.spinner("Saving..."):
                                ok = save_domain_file(
                                    industry, domain, fname, edited_raw
                                )
                            if ok:
                                st.success("Saved!")
                                st.session_state.dom_content = edited_raw
                                st.session_state.dom_content_source = "domain"
                                # Refresh file list to update icons
                                st.session_state.dom_files = None
                            else:
                                st.error("Failed to save")
                        except json_module.JSONDecodeError as e:
                            st.error(f"Invalid JSON: {e}")
                with col2:
                    if st.button(
                        "🔄 Reload", use_container_width=True, key="dom_rl_raw"
                    ):
                        st.session_state.dom_content = None
                        st.rerun()
                with col3:
                    if st.button("📋 Format", use_container_width=True, key="dom_fmt"):
                        try:
                            data = json_module.loads(edited_raw)
                            st.session_state.dom_content = json_module.dumps(
                                data, indent=2
                            )
                            st.rerun()
                        except json_module.JSONDecodeError as e:
                            st.error(f"Cannot format: {e}")
                with col4:
                    if source == "domain":
                        if st.button(
                            "🗑 Revert",
                            use_container_width=True,
                            key="dom_del_raw",
                            help="Delete override, revert to default",
                        ):
                            with st.spinner("Reverting..."):
                                ok = delete_domain_file(industry, domain, fname)
                            if ok:
                                st.success("Reverted to default")
                                st.session_state.dom_content = None
                                st.session_state.dom_files = None
                                st.rerun()
                            else:
                                st.error("Failed to delete")
            else:
                # Visual JSON editor
                try:
                    data = json_module.loads(content)
                    edited = _render_visual_json_editor(data, json_module)

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button(
                            "💾 Save",
                            type="primary",
                            use_container_width=True,
                            key="dom_sv",
                        ):
                            new_content = json_module.dumps(edited, indent=2)
                            with st.spinner("Saving..."):
                                ok = save_domain_file(
                                    industry, domain, fname, new_content
                                )
                            if ok:
                                st.success("Saved!")
                                st.session_state.dom_content = new_content
                                st.session_state.dom_content_source = "domain"
                                st.session_state.dom_files = None
                            else:
                                st.error("Failed")
                    with col2:
                        if st.button(
                            "🔄 Reload", use_container_width=True, key="dom_rl"
                        ):
                            st.session_state.dom_content = None
                            st.rerun()
                    with col3:
                        if source == "domain":
                            if st.button(
                                "🗑 Revert",
                                use_container_width=True,
                                key="dom_del",
                                help="Delete override, revert to default",
                            ):
                                with st.spinner("Reverting..."):
                                    ok = delete_domain_file(industry, domain, fname)
                                if ok:
                                    st.success("Reverted to default")
                                    st.session_state.dom_content = None
                                    st.session_state.dom_files = None
                                    st.rerun()
                                else:
                                    st.error("Failed to delete")

                except json_module.JSONDecodeError as e:
                    st.error(f"Invalid JSON: {e}")
                    st.info("Switch to 'Raw JSON' mode to fix the syntax")
        elif is_xml:
            st.caption("XML Editor")
            edited = st.text_area(
                "XML",
                value=content,
                height=450,
                label_visibility="collapsed",
                key="dom_xml_editor",
            )
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button(
                    "💾 Save",
                    type="primary",
                    use_container_width=True,
                    key="dom_sv_xml",
                ):
                    with st.spinner("Saving..."):
                        ok = save_domain_file(industry, domain, fname, edited)
                    if ok:
                        st.success("Saved!")
                        st.session_state.dom_content = edited
                        st.session_state.dom_content_source = "domain"
                        st.session_state.dom_files = None
                    else:
                        st.error("Failed")
            with col2:
                if st.button("🔄 Reload", use_container_width=True, key="dom_rl_xml"):
                    st.session_state.dom_content = None
                    st.rerun()
            with col3:
                if source == "domain":
                    if st.button(
                        "🗑 Revert", use_container_width=True, key="dom_del_xml"
                    ):
                        with st.spinner("Reverting..."):
                            ok = delete_domain_file(industry, domain, fname)
                        if ok:
                            st.success("Reverted")
                            st.session_state.dom_content = None
                            st.session_state.dom_files = None
                            st.rerun()
        else:
            st.caption("Text Editor")
            edited = st.text_area(
                "Content",
                value=content,
                height=450,
                label_visibility="collapsed",
                key="dom_text_editor",
            )
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button(
                    "💾 Save",
                    type="primary",
                    use_container_width=True,
                    key="dom_sv_txt",
                ):
                    with st.spinner("Saving..."):
                        ok = save_domain_file(industry, domain, fname, edited)
                    if ok:
                        st.success("Saved!")
                        st.session_state.dom_content = edited
                        st.session_state.dom_content_source = "domain"
                        st.session_state.dom_files = None
                    else:
                        st.error("Failed")
            with col2:
                if st.button("🔄 Reload", use_container_width=True, key="dom_rl_txt"):
                    st.session_state.dom_content = None
                    st.rerun()
            with col3:
                if source == "domain":
                    if st.button(
                        "🗑 Revert", use_container_width=True, key="dom_del_txt"
                    ):
                        with st.spinner("Reverting..."):
                            ok = delete_domain_file(industry, domain, fname)
                        if ok:
                            st.success("Reverted")
                            st.session_state.dom_content = None
                            st.session_state.dom_files = None
                            st.rerun()


def _render_domain_images_editor():
    """Domain images gallery with fallback indication"""
    import base64

    images = st.session_state.dom_images or []
    domain = st.session_state.dom_domain
    industry = st.session_state.dom_industry

    if not images:
        st.info("No images found")
        return

    # Group by folder
    folders = {}
    for img in images:
        path = img["path"]
        folder = path.rsplit("/", 1)[0] if "/" in path else "root"
        folders.setdefault(folder, []).append(img)

    st.caption(f"{len(images)} images (🔷 = override, ⬜ = inherited)")

    col_list, col_preview = st.columns([1, 2])

    with col_list:
        for folder, imgs in sorted(folders.items()):
            with st.expander(f"📁 {folder} ({len(imgs)})", expanded=True):
                for img in imgs:
                    img_key = img["path"]
                    fname = img_key.split("/")[-1]
                    is_sel = st.session_state.dom_image == img_key
                    icon = "🔷" if img["source"] == "domain" else "⬜"
                    if st.button(
                        f"{icon} {fname}",
                        key=f"di_{img_key}",
                        use_container_width=True,
                        type="primary" if is_sel else "secondary",
                        help="Domain override"
                        if img["source"] == "domain"
                        else "Inherited",
                    ):
                        st.session_state.dom_image = img_key
                        st.session_state.dom_image_data = None
                        st.rerun()

    with col_preview:
        if st.session_state.dom_image:
            img_key = st.session_state.dom_image

            # Load image data if not cached
            if st.session_state.dom_image_data is None:
                with st.spinner("Loading image..."):
                    img_data, source = get_domain_image_base64(
                        industry, domain, img_key
                    )
                    st.session_state.dom_image_data = {
                        "data": img_data,
                        "source": source,
                    }

            img_info = st.session_state.dom_image_data
            img_data = img_info.get("data")
            source = img_info.get("source", "default")

            st.markdown(f"**{img_key}**")
            if source == "domain":
                st.success("🔷 Domain Override")
            else:
                st.warning("⬜ Inherited from Default")

            # Display image
            if img_data and img_data.get("content"):
                try:
                    image_bytes = base64.b64decode(img_data["content"])
                    st.image(image_bytes, width=400)
                except Exception:
                    st.error("Failed to decode image")
            else:
                st.warning("Image not found")

            # Upload/Replace section
            st.caption(
                "💡 Uploading will create a domain-specific override"
                if source == "default"
                else ""
            )
            col_upload, col_btn1, col_btn2 = st.columns([3, 1, 1])
            with col_upload:
                uploaded = st.file_uploader(
                    "Replace",
                    type=["png", "jpg", "jpeg", "webp", "gif", "svg", "ico"],
                    key=f"dom_up_{img_key}",
                    label_visibility="collapsed",
                )
            with col_btn1:
                if uploaded:
                    if st.button(
                        "📤 Upload",
                        type="primary",
                        use_container_width=True,
                        key="dom_img_upload",
                    ):
                        with st.spinner("Uploading..."):
                            content_b64 = base64.b64encode(uploaded.read()).decode(
                                "utf-8"
                            )
                            ok = save_domain_image(
                                industry, domain, img_key, content_b64, uploaded.type
                            )
                        if ok:
                            st.success("Uploaded!")
                            st.session_state.dom_image_data = None
                            st.session_state.dom_images = None
                            st.rerun()
                        else:
                            st.error("Failed")
            with col_btn2:
                if source == "domain":
                    if st.button(
                        "🗑 Revert",
                        use_container_width=True,
                        key="dom_img_del",
                        help="Delete override",
                    ):
                        with st.spinner("Reverting..."):
                            ok = delete_domain_image(industry, domain, img_key)
                        if ok:
                            st.success("Reverted")
                            st.session_state.dom_image_data = None
                            st.session_state.dom_images = None
                            st.rerun()
                        else:
                            st.error("Failed")

            if uploaded:
                st.image(uploaded, caption="New image preview", width=200)
        else:
            st.info("Select an image to preview")


def industry_defaults_page():
    """Edit industry default JSON files and images"""
    import json as json_module

    st.markdown(
        '<div class="section-header">Industry Default Data</div>',
        unsafe_allow_html=True,
    )

    # Initialize session state
    if "ind_industry" not in st.session_state:
        st.session_state.ind_industry = None
    if "ind_file" not in st.session_state:
        st.session_state.ind_file = None
    if "ind_content" not in st.session_state:
        st.session_state.ind_content = None
    if "ind_files" not in st.session_state:
        st.session_state.ind_files = None
    if "ind_images" not in st.session_state:
        st.session_state.ind_images = None
    if "ind_image" not in st.session_state:
        st.session_state.ind_image = None
    if "ind_image_data" not in st.session_state:
        st.session_state.ind_image_data = None

    # Get industries
    with (
        st.spinner("Loading industries...")
        if not st.session_state.ind_industry
        else st.container()
    ):
        industries = get_industry_list()

    if not industries:
        st.warning("No industries found in datastore")
        return

    # Industry selector
    selected = st.selectbox(
        "Industry",
        [None] + industries,
        index=0
        if st.session_state.ind_industry is None
        else (
            industries.index(st.session_state.ind_industry) + 1
            if st.session_state.ind_industry in industries
            else 0
        ),
        format_func=lambda x: "-- Select Industry --"
        if x is None
        else x.replace("_", " ").title(),
        label_visibility="collapsed",
    )

    # Handle industry change
    if selected != st.session_state.ind_industry:
        st.session_state.ind_industry = selected
        st.session_state.ind_file = None
        st.session_state.ind_content = None
        st.session_state.ind_image = None
        st.session_state.ind_image_data = None
        st.session_state.ind_files = None
        st.session_state.ind_images = None

    if not selected:
        st.info("Select an industry to view and edit its default data")
        return

    # Load files/images if needed (with spinner)
    if st.session_state.ind_files is None:
        with st.spinner("Loading files and images..."):
            st.session_state.ind_files = get_industry_files(selected)
            st.session_state.ind_images = get_industry_images(selected)
        st.rerun()

    # Tabs for Files and Images
    files_tab, images_tab = st.tabs(["📄 Files", "🖼 Images"])

    with files_tab:
        _render_files_editor(json_module)

    with images_tab:
        _render_images_editor()


def _render_files_editor(json_module):
    """File list and JSON/text editor"""
    files = st.session_state.ind_files or []
    json_files = [f for f in files if f["type"] == "json"]
    text_files = [f for f in files if f["type"] == "text"]

    # Initialize editor mode state
    if "ind_editor_mode" not in st.session_state:
        st.session_state.ind_editor_mode = "visual"  # "visual" or "raw"

    col_list, col_editor = st.columns([1, 3])

    with col_list:
        st.caption(f"{len(json_files)} files")
        for f in json_files:
            fname = f["path"].replace(".json", "")
            is_sel = st.session_state.ind_file == f["path"]
            if st.button(
                fname,
                key=f"f_{f['path']}",
                use_container_width=True,
                type="primary" if is_sel else "secondary",
            ):
                st.session_state.ind_file = f["path"]
                st.session_state.ind_content = None  # Clear to show loading
                st.rerun()

        if text_files:
            st.divider()
            for f in text_files:
                is_sel = st.session_state.ind_file == f["path"]
                if st.button(
                    f["path"],
                    key=f"f_{f['path']}",
                    use_container_width=True,
                    type="primary" if is_sel else "secondary",
                ):
                    st.session_state.ind_file = f["path"]
                    st.session_state.ind_content = None  # Clear to show loading
                    st.rerun()

    with col_editor:
        if not st.session_state.ind_file:
            st.info("Select a file to edit")
            return

        fname = st.session_state.ind_file

        # Load content if not loaded yet
        if st.session_state.ind_content is None:
            with st.spinner("Loading file..."):
                st.session_state.ind_content = get_industry_file_content(
                    st.session_state.ind_industry, fname
                )
            if st.session_state.ind_content is None:
                st.warning("Failed to load file")
                return
            st.rerun()

        content = st.session_state.ind_content
        is_json = fname.endswith(".json")
        is_xml = fname.endswith(".xml")

        # Header with filename and editor mode toggle
        header_col1, header_col2 = st.columns([3, 2])
        with header_col1:
            st.markdown(f"**{fname}**")
        with header_col2:
            if is_json:
                mode = st.radio(
                    "Editor Mode",
                    ["Visual", "Raw JSON"],
                    index=0 if st.session_state.ind_editor_mode == "visual" else 1,
                    horizontal=True,
                    label_visibility="collapsed",
                    key="editor_mode_radio",
                )
                st.session_state.ind_editor_mode = (
                    "visual" if mode == "Visual" else "raw"
                )

        if is_json:
            if st.session_state.ind_editor_mode == "raw":
                # Raw JSON editor
                try:
                    # Pretty print the JSON for raw editing
                    data = json_module.loads(content)
                    pretty_content = json_module.dumps(data, indent=2)
                except json_module.JSONDecodeError:
                    pretty_content = content

                edited_raw = st.text_area(
                    "Raw JSON",
                    value=pretty_content,
                    height=500,
                    label_visibility="collapsed",
                    key=f"raw_json_{fname}",
                )

                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button(
                        "💾 Save",
                        type="primary",
                        use_container_width=True,
                        key="sv_raw",
                    ):
                        # Validate JSON before saving
                        try:
                            json_module.loads(edited_raw)  # Validate
                            with st.spinner("Saving..."):
                                ok = save_industry_file(
                                    st.session_state.ind_industry, fname, edited_raw
                                )
                            if ok:
                                st.success("Saved!")
                                st.session_state.ind_content = edited_raw
                            else:
                                st.error("Failed to save")
                        except json_module.JSONDecodeError as e:
                            st.error(f"Invalid JSON: {e}")
                with col2:
                    if st.button("🔄 Reload", use_container_width=True, key="rl_raw"):
                        with st.spinner("Reloading..."):
                            st.session_state.ind_content = get_industry_file_content(
                                st.session_state.ind_industry, fname
                            )
                        st.rerun()
                with col3:
                    if st.button("📋 Format", use_container_width=True, key="fmt"):
                        try:
                            data = json_module.loads(edited_raw)
                            st.session_state.ind_content = json_module.dumps(
                                data, indent=2
                            )
                            st.rerun()
                        except json_module.JSONDecodeError as e:
                            st.error(f"Cannot format - Invalid JSON: {e}")
            else:
                # Visual JSON editor
                try:
                    data = json_module.loads(content)
                    edited = _render_visual_json_editor(data, json_module)

                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button(
                            "💾 Save",
                            type="primary",
                            use_container_width=True,
                            key="sv",
                        ):
                            new_content = json_module.dumps(edited, indent=2)
                            with st.spinner("Saving..."):
                                ok = save_industry_file(
                                    st.session_state.ind_industry, fname, new_content
                                )
                            if ok:
                                st.success("Saved!")
                                st.session_state.ind_content = new_content
                            else:
                                st.error("Failed")
                    with col2:
                        if st.button("🔄 Reload", use_container_width=True, key="rl"):
                            with st.spinner("Reloading..."):
                                st.session_state.ind_content = (
                                    get_industry_file_content(
                                        st.session_state.ind_industry, fname
                                    )
                                )
                            st.rerun()

                except json_module.JSONDecodeError as e:
                    st.error(f"Invalid JSON: {e}")
                    st.info("Switch to 'Raw JSON' mode to fix the syntax")
                    edited = st.text_area("Raw", value=content, height=400)
                    if st.button("💾 Save Raw", type="primary"):
                        with st.spinner("Saving..."):
                            ok = save_industry_file(
                                st.session_state.ind_industry, fname, edited
                            )
                        if ok:
                            st.success("Saved!")
                            st.session_state.ind_content = edited
        elif is_xml:
            # XML editor with syntax highlighting hint
            st.caption("XML Editor")
            edited = st.text_area(
                "XML Content",
                value=content,
                height=500,
                label_visibility="collapsed",
                key="xml_editor",
            )
            col1, col2 = st.columns(2)
            with col1:
                if st.button(
                    "💾 Save", type="primary", use_container_width=True, key="sv_xml"
                ):
                    with st.spinner("Saving..."):
                        ok = save_industry_file(
                            st.session_state.ind_industry, fname, edited
                        )
                    if ok:
                        st.success("Saved!")
                        st.session_state.ind_content = edited
                    else:
                        st.error("Failed")
            with col2:
                if st.button("🔄 Reload", use_container_width=True, key="rl_xml"):
                    with st.spinner("Reloading..."):
                        st.session_state.ind_content = get_industry_file_content(
                            st.session_state.ind_industry, fname
                        )
                    st.rerun()
        else:
            # Plain text editor (txt, md, etc.)
            st.caption("Text Editor")
            edited = st.text_area(
                "Content",
                value=content,
                height=500,
                label_visibility="collapsed",
                key="text_editor",
            )
            col1, col2 = st.columns(2)
            with col1:
                if st.button(
                    "💾 Save", type="primary", use_container_width=True, key="sv_txt"
                ):
                    with st.spinner("Saving..."):
                        ok = save_industry_file(
                            st.session_state.ind_industry, fname, edited
                        )
                    if ok:
                        st.success("Saved!")
                        st.session_state.ind_content = edited
                    else:
                        st.error("Failed")
            with col2:
                if st.button("🔄 Reload", use_container_width=True, key="rl_txt"):
                    with st.spinner("Reloading..."):
                        st.session_state.ind_content = get_industry_file_content(
                            st.session_state.ind_industry, fname
                        )
                    st.rerun()


def _render_visual_json_editor(data, json_module, prefix="", level=0):
    """Visual JSON editor - forms for non-technical users"""
    if isinstance(data, dict):
        edited = {}
        for key, value in data.items():
            full_key = f"{prefix}.{key}" if prefix else key
            label = key.replace("_", " ").replace("-", " ").title()

            if isinstance(value, dict):
                with st.expander(f"📁 {label}", expanded=(level == 0)):
                    edited[key] = _render_visual_json_editor(
                        value, json_module, full_key, level + 1
                    )
            elif isinstance(value, list):
                with st.expander(f"📋 {label} ({len(value)} items)", expanded=False):
                    edited[key] = _render_json_array(value, json_module, full_key)
            else:
                edited[key] = _render_field(key, value, full_key)
        return edited
    return data


def _render_json_array(arr, json_module, prefix):
    """Render JSON array editor"""
    edited = []
    for i, item in enumerate(arr):
        key = f"{prefix}[{i}]"
        if isinstance(item, dict):
            st.caption(f"**Item {i + 1}**")
            edited.append(_render_visual_json_editor(item, json_module, key, level=2))
            if i < len(arr) - 1:
                st.divider()
        elif isinstance(item, list):
            edited.append(_render_json_array(item, json_module, key))
        else:
            edited.append(_render_field(f"[{i}]", item, key))
    return edited


def _render_field(label, value, key):
    """Render single field with appropriate input type"""
    display = label.replace("_", " ").replace("-", " ").title()

    if isinstance(value, bool):
        return st.checkbox(display, value=value, key=f"j_{key}")
    elif isinstance(value, int):
        return st.number_input(display, value=value, step=1, key=f"j_{key}")
    elif isinstance(value, float):
        return st.number_input(display, value=value, key=f"j_{key}")
    elif isinstance(value, str):
        if len(value) > 100 or "\n" in value:
            return st.text_area(display, value=value, key=f"j_{key}", height=100)
        return st.text_input(display, value=value, key=f"j_{key}")
    elif value is None:
        return st.text_input(display, value="", key=f"j_{key}") or None
    return st.text_input(display, value=str(value), key=f"j_{key}")


def _render_images_editor():
    """Images gallery with upload/replace"""
    import base64

    images = st.session_state.ind_images or []

    if not images:
        st.info("No images found")
        return

    # Initialize image data cache in session state
    if "ind_image_data" not in st.session_state:
        st.session_state.ind_image_data = None

    # Group by folder
    folders = {}
    for img in images:
        folder = img.rsplit("/", 1)[0] if "/" in img else "root"
        folders.setdefault(folder, []).append(img)

    st.caption(f"{len(images)} images")

    col_list, col_preview = st.columns([1, 2])

    with col_list:
        for folder, imgs in sorted(folders.items()):
            with st.expander(f"📁 {folder} ({len(imgs)})", expanded=True):
                for img_key in imgs:
                    fname = img_key.split("/")[-1]
                    is_sel = st.session_state.ind_image == img_key
                    if st.button(
                        fname,
                        key=f"i_{img_key}",
                        use_container_width=True,
                        type="primary" if is_sel else "secondary",
                    ):
                        st.session_state.ind_image = img_key
                        st.session_state.ind_image_data = (
                            None  # Clear to trigger reload
                        )
                        st.rerun()

    with col_preview:
        if st.session_state.ind_image:
            img_key = st.session_state.ind_image

            # Load image data if not cached
            if st.session_state.ind_image_data is None:
                with st.spinner("Loading image..."):
                    st.session_state.ind_image_data = get_image_base64(
                        st.session_state.ind_industry, img_key
                    )

            st.markdown(f"**{img_key}**")

            # Display image from base64 (constrained height)
            img_data = st.session_state.ind_image_data
            if img_data and img_data.get("content"):
                try:
                    image_bytes = base64.b64decode(img_data["content"])
                    st.image(image_bytes, width=400)
                except Exception:
                    st.error("Failed to decode image")
            else:
                st.warning("Image not found")

            # Replace image section
            col_upload, col_btn = st.columns([3, 1])
            with col_upload:
                uploaded = st.file_uploader(
                    "Replace",
                    type=["png", "jpg", "jpeg", "webp", "gif", "svg", "ico"],
                    key=f"up_{img_key}",
                    label_visibility="collapsed",
                )
            with col_btn:
                if uploaded:
                    if st.button("📤 Upload", type="primary", use_container_width=True):
                        with st.spinner("Uploading..."):
                            ok = _upload_image(
                                st.session_state.ind_industry, img_key, uploaded
                            )
                        if ok:
                            st.success("Replaced!")
                            st.session_state.ind_image_data = None
                            st.rerun()
                        else:
                            st.error("Failed")

            if uploaded:
                st.image(uploaded, caption="New image preview", width=200)
        else:
            st.info("Select an image to preview")


def _upload_image(industry, img_key, uploaded_file):
    """Upload image to datastore objects API"""
    import base64

    import requests

    try:
        content = uploaded_file.read()
        b64 = base64.b64encode(content).decode("utf-8")

        url = f"{DATASTORE_URL}/objects"
        payload = {
            "namespace": industry,
            "scope": "_default",
            "key": img_key,
            "content": b64,
            "content_type": uploaded_file.type,
        }
        headers = {
            "Content-Type": "application/json",
            "X-API-Key": os.getenv("DATASTORE_API_KEY", ""),
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=30)
        return resp.status_code in [200, 201]
    except Exception:
        return False


# ============================================================================
# Templates Page
# ============================================================================


@st.cache_data(ttl=300)  # Cache for 5 minutes
def _get_templates_cached():
    """Cached template list to avoid repeated API calls"""
    return get_templates()


def templates_page():
    """Manage template definitions"""
    st.markdown('<div class="section-header">Templates</div>', unsafe_allow_html=True)

    # Load templates (cached)
    if st.button("🔄 Refresh", key="refresh_templates"):
        _get_templates_cached.clear()
        st.rerun()

    templates = _get_templates_cached()

    col1, col2 = st.columns([2, 1])

    with col1:
        st.caption(f"{len(templates)} templates registered")

        if templates:
            for t in templates:
                with st.expander(f"**{t.get('name', t.get('id'))}** ({t.get('id')})"):
                    st.text(f"ID: {t.get('id')}")
                    st.text(f"Backend: {t.get('haproxy_backend', 'N/A')}")
                    st.text(f"Active: {t.get('active', True)}")
                    if t.get("description"):
                        st.caption(t.get("description"))

                    styles = t.get("styles", [])
                    if styles:
                        st.markdown("**Styles:**")
                        for s in styles:
                            st.text(f"  • {s.get('id')}: {s.get('name', '')}")

                    # Delete button
                    if st.button(f"🗑 Delete", key=f"del_tpl_{t.get('id')}"):
                        if delete_template(t.get("id")):
                            _get_templates_cached.clear()
                            st.success(f"Deleted {t.get('id')}")
                            st.rerun()
                        else:
                            st.error("Delete failed")
        else:
            st.info("No templates found. Add one using the form.")

    with col2:
        st.markdown("**Add / Edit Template**")

        with st.form("template_form"):
            tpl_id = st.text_input("Template ID *", placeholder="e.g., standalone")
            tpl_name = st.text_input(
                "Display Name *", placeholder="e.g., Standalone Classic"
            )
            tpl_desc = st.text_area("Description", height=68)
            tpl_backend = st.text_input(
                "Backend", placeholder="e.g., standalone_backend"
            )
            tpl_active = st.checkbox("Active", value=True)

            st.markdown("**Styles** (one per line: `id|name`)")
            styles_input = st.text_area(
                "Styles",
                value="style_1|Default\nstyle_2|Alternative",
                height=100,
                label_visibility="collapsed",
            )

            if st.form_submit_button("Save Template", type="primary"):
                if not tpl_id or not tpl_name:
                    st.error("ID and Name are required")
                else:
                    # Parse styles
                    styles = []
                    for line in styles_input.strip().split("\n"):
                        if "|" in line:
                            sid, sname = line.split("|", 1)
                            styles.append({"id": sid.strip(), "name": sname.strip()})

                    template_data = {
                        "id": tpl_id.strip().lower(),
                        "name": tpl_name.strip(),
                        "description": tpl_desc.strip() or None,
                        "haproxy_backend": tpl_backend.strip() or f"{tpl_id}_backend",
                        "styles": styles,
                        "active": tpl_active,
                    }
                    template_data = {
                        k: v for k, v in template_data.items() if v is not None
                    }

                    if save_template(template_data):
                        _get_templates_cached.clear()
                        st.success(f"Saved: {tpl_id}")
                        st.rerun()
                    else:
                        st.error("Save failed")


def docs_page():
    """Documentation"""
    st.markdown(
        '<div class="section-header">Documentation</div>', unsafe_allow_html=True
    )

    st.markdown("""
    ## Quick Reference

    | Page | Description |
    |------|-------------|
    | **All Domains** | Browse and edit domains with pagination |
    | **Search** | Find domains by prefix and edit inline |
    | **Add / Update** | Add new or update existing domains (upsert) |

    ---

    ## Domain Fields

    | Field | Required | Description |
    |-------|----------|-------------|
    | `domain` | Yes | Domain name (e.g., example.com) |
    | `industry` | Yes | Industry identifier |
    | `company_name` | No | Display name (auto-generated if empty) |
    | `phone` | No | Contact phone |
    | `email` | No | Contact email |
    | `gtm_id` | No | Google Tag Manager ID |
    | `template_style` | No | style_1, style_2, style_3, or style_4 |

    ---

    ## Template Styles

    | Style | Theme Color |
    |-------|-------------|
    | style_1 | #1A2956 (Dark Blue) |
    | style_2 | #2E7D32 (Green) |
    | style_3 | #E65100 (Orange) |
    | style_4 | #0ea5e9 (Sky Blue) |

    ---

    ## CSV Format (Upsert)

    CSV import uses upsert logic: adds new domains and updates existing ones.

    ```
    domain,industry,phone,gtm_id,template_style,email,company_name
    acme-plumbing.com,plumbing,(555) 123-4567,GTM-XXX,style_1,info@acme.com,Acme Plumbing
    new-domain.com,fireplace,(555) 999-8888,,style_2,,
    ```

    - **New domains**: All fields are used, `company_name` auto-generated if empty
    - **Existing domains**: Only non-empty fields are updated

    ---

    ## Tips

    1. Use **Search** for large datasets instead of browsing all pages
    2. **Preview** before bulk updates
    3. Use consistent domain naming (lowercase, hyphens)
    4. Validate CSV files before import
    """)

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Configuration**")
        st.code(f"Datastore: {os.getenv('DATASTORE_URL', 'Not set')}")
    with col2:
        st.markdown("**Industries**")
        industries = get_industries()
        st.write(f"{len(industries)} configured" if industries else "None found")


if __name__ == "__main__":
    main()
