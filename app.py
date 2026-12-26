"""Finora: a polished Streamlit interface for the local expense tracker."""
from datetime import date

import plotly.express as px
import streamlit as st

import database
from services import (
    CATEGORIES,
    expenses_frame,
    filter_expenses,
    money_to_paise,
    summarize_month,
    validate_expense,
    validate_month,
    validate_savings_goal,
)


st.set_page_config(
    page_title="Finora | Personal Finance",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_PATH = database.DEFAULT_DB_PATH
database.initialize_database(DB_PATH)

# All styling lives in the UI layer. No external fonts, scripts, or packages
# are needed, so the application remains fully local and easy to run.
st.markdown(
    """
    <style>
    :root {
        --navy: #0B1020; --navy-soft: #151d34;
        --purple: #7C3AED; --blue: #2563EB; --electric: #3B82F6;
        --cyan: #06B6D4; --teal: #10B981; --pink: #F472B6;
        --ink: #172033; --muted: #596579; --line: #e3e8f1; --surface: #ffffff;
    }
    html, body, [class*="css"] {
        font-family: Inter, "Segoe UI", ui-sans-serif, system-ui, sans-serif;
    }
    .stApp {
        color: var(--ink);
        background: radial-gradient(ellipse at 8% 0%, rgba(124,58,237,.09), transparent 34%),
            radial-gradient(ellipse at 95% 18%, rgba(6,182,212,.07), transparent 26%),
            linear-gradient(180deg,#f8faff 0%,#f4f7fc 100%);
    }
    .block-container { max-width: 1460px; padding: 2rem 2.4rem 3rem; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg,#0B1020 0%,#111a32 58%,#211b4a 100%);
        border-right: 1px solid rgba(255,255,255,.07);
    }
    [data-testid="stSidebar"] > div:first-child { padding: 1.35rem 1rem; }
    [data-testid="stSidebarHeader"] { min-height:3rem; position:relative; z-index:5; }
    [data-testid="stSidebarCollapseButton"],
    button[data-testid="stExpandSidebarButton"] {
        display:flex !important; visibility:visible !important; opacity:1 !important;
        pointer-events:auto !important; position:relative; z-index:1001;
        width:40px !important; height:40px !important; min-width:40px !important;
        align-items:center !important; justify-content:center !important;
        border-radius:12px !important; cursor:pointer !important;
    }
    [data-testid="stSidebarCollapseButton"] button {
        color:#ffffff !important; -webkit-text-fill-color:#ffffff !important;
        background:rgba(255,255,255,.10) !important;
    }
    [data-testid="stSidebarCollapseButton"] button:hover {
        background:rgba(255,255,255,.20) !important;
    }
    button[data-testid="stExpandSidebarButton"] {
        color:#172033 !important; -webkit-text-fill-color:#172033 !important;
        background:#ffffff !important; box-shadow:0 3px 12px rgba(15,23,42,.12) !important;
    }
    button[data-testid="stExpandSidebarButton"]:hover {
        background:#eef2ff !important; box-shadow:0 0 0 3px rgba(37,99,235,.16) !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { color: #dce2ff; }
    .finora-brand { display:flex; align-items:center; gap:12px; padding:8px 8px 4px; }
    .finora-mark {
        width:43px; height:43px; display:grid; place-items:center; border-radius:15px;
        color:white; font-size:24px; font-weight:800;
        background:linear-gradient(140deg,#a48aff,#624be0 65%,#4386f5);
        box-shadow:0 9px 25px rgba(111,83,226,.38);
    }
    .finora-name { color:#fff; font-size:21px; font-weight:750; letter-spacing:-.6px; }
    .finora-tagline { color:#9ca8d0; font-size:10px; letter-spacing:1.8px; margin-top:2px; }
    .sidebar-caption { color:#8490b9; font-size:11px; line-height:1.6; padding:0 8px; }
    [data-testid="stSidebar"] [data-testid="stRadio"] > label { display:none; }
    [data-testid="stSidebar"] [role="radiogroup"] { gap:7px; }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        color:#c4cce8; border-radius:12px; padding:10px 12px;
        transition:background .18s ease, color .18s ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover { background:rgba(255,255,255,.08); color:#fff; }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        color:#fff; background:linear-gradient(100deg,rgba(127,101,239,.34),rgba(67,134,245,.15));
        box-shadow:inset 3px 0 #a792ff;
    }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#91a0ca; }
    .sidebar-local {
        margin:24px 4px 0; padding:13px 14px; border:1px solid rgba(189,199,239,.13);
        border-radius:14px; background:rgba(255,255,255,.045); color:#aeb9dc;
        font-size:12px; line-height:1.5;
    }
    .hero {
        position:relative; overflow:hidden; padding:35px 40px 37px; border-radius:25px;
        color:#fff; background:linear-gradient(112deg,#171d43 0%,#3f327c 54%,#6552c9 100%);
        box-shadow:0 20px 48px rgba(51,46,115,.20); margin:0 0 24px;
    }
    .hero:before, .hero:after { content:""; position:absolute; border-radius:50%; pointer-events:none; }
    .hero:before { width:320px; height:320px; right:6%; top:-205px; background:rgba(142,124,255,.23); }
    .hero:after { width:240px; height:240px; right:22%; bottom:-190px; background:rgba(63,160,240,.17); }
    .hero-content { position:relative; z-index:1; max-width:760px; }
    .hero-eyebrow {
        display:inline-flex; align-items:center; gap:8px; padding:7px 11px; border-radius:999px;
        color:#e0dcff; background:rgba(255,255,255,.11); border:1px solid rgba(255,255,255,.12);
        font-size:10px; font-weight:700; letter-spacing:1.5px; text-transform:uppercase;
    }
    .hero h1 { color:#fff; margin:17px 0 10px; font-size:clamp(30px,4vw,47px); line-height:1.08; letter-spacing:-1.7px; }
    .hero p { color:#e0e1f5; font-size:15px; line-height:1.7; margin:0; max-width:600px; }
    .hero-foot { display:flex; align-items:center; gap:9px; color:#cfdbff; margin-top:22px; font-size:12px; }
    .hero-dot { width:8px; height:8px; background:#54d5b4; border-radius:50%; box-shadow:0 0 0 4px rgba(84,213,180,.13); }
    .page-heading { display:flex; align-items:center; gap:13px; margin:2px 0 4px; }
    .page-heading-icon {
        width:42px; height:42px; display:grid; place-items:center; border-radius:14px;
        color:#6950d5; background:linear-gradient(145deg,#eee9ff,#e2edff); font-size:19px;
    }
    .page-heading h1 { font-size:28px; color:var(--ink); letter-spacing:-.8px; margin:0; }
    .page-subtitle { color:var(--muted); margin:0 0 20px 55px; font-size:14px; }
    .section-title { color:var(--ink); font-size:18px; font-weight:700; letter-spacing:-.3px; margin:4px 0 2px; }
    .section-hint { color:var(--muted); font-size:12px; margin:0 0 12px; }
    .metric-card { min-height:145px; padding:4px 2px 0; }
    .metric-card .metric-icon { display:inline-grid; place-items:center; width:34px; height:34px;
        border-radius:12px; margin-bottom:9px; color:#fff; font-size:16px; font-weight:700; }
    .goal-card-title { color:#172033; font-size:16px; font-weight:700; }
    .goal-meta { color:#596579; font-size:12px; margin:5px 0 10px; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border:1px solid rgba(224,228,240,.95) !important; border-radius:19px !important;
        background:rgba(255,255,255,.94); box-shadow:0 8px 26px rgba(39,48,89,.055);
    }
    [data-testid="stMetric"] { background:transparent; border:0; padding:3px 2px 6px; }
    [data-testid="stMetricLabel"] { color:#747d98; font-size:12px; font-weight:650; }
    [data-testid="stMetricValue"] { color:#202846; font-size:clamp(22px,2.5vw,29px); font-weight:750; letter-spacing:-.8px; }
    [data-testid="stMetricDelta"] { font-size:12px; }
    /* BaseWeb controls can inherit a theme text token with poor contrast.
       Set both CSS color and WebKit text fill so typed values stay dark. */
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stTimeInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] [data-baseweb="select"],
    [data-testid="stSelectbox"] [data-baseweb="select"] *,
    [data-testid="stMultiSelect"] [data-baseweb="select"],
    [data-testid="stMultiSelect"] [data-baseweb="select"] * {
        color:#172033 !important;
        -webkit-text-fill-color:#172033 !important;
        background-color:#ffffff !important;
        color-scheme:light;
    }
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stTimeInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
        border-radius:11px !important;
        border-color:#dfe4f0 !important;
        background-color:#ffffff !important;
    }
    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stNumberInput"] input::placeholder,
    [data-testid="stDateInput"] input::placeholder,
    [data-testid="stTimeInput"] input::placeholder,
    [data-testid="stTextArea"] textarea::placeholder {
        color:#6B7280 !important;
        -webkit-text-fill-color:#6B7280 !important;
        opacity:1 !important;
    }
    [data-baseweb="popover"],
    [data-baseweb="popover"] [role="option"],
    [data-baseweb="popover"] [role="option"] *,
    [data-baseweb="calendar"] [role="gridcell"],
    [data-baseweb="calendar"] [role="gridcell"] * {
        color:#172033 !important;
        -webkit-text-fill-color:#172033 !important;
    }
    [data-baseweb="popover"] [role="option"] { background-color:#ffffff !important; }
    [data-baseweb="popover"] [role="option"]:hover,
    [data-baseweb="popover"] [role="option"][aria-selected="true"] {
        background-color:#f0edff !important;
    }
    [data-testid="stTextInput"] input:focus, [data-testid="stNumberInput"] input:focus,
    [data-testid="stDateInput"] input:focus, [data-testid="stTextArea"] textarea:focus {
        border-color:#2563eb !important; box-shadow:0 0 0 3px rgba(37,99,235,.17) !important;
    }
    [data-testid="stButton"] button, [data-testid="stDownloadButton"] button,
    [data-testid="stFormSubmitButton"] button {
        border-radius:11px; font-weight:650; transition:transform .15s ease, box-shadow .15s ease;
    }
    [data-testid="stButton"] button:hover, [data-testid="stDownloadButton"] button:hover,
    [data-testid="stFormSubmitButton"] button:hover { transform:translateY(-1px); box-shadow:0 7px 18px rgba(91,72,190,.16); }
    [data-testid="stFormSubmitButton"] button[kind="primary"],
    [data-testid="stDownloadButton"] button[kind="primary"] {
        color:#ffffff !important;
        -webkit-text-fill-color:#ffffff !important;
        background:linear-gradient(105deg,#7154df,#4f72e9); border:0;
    }
    [data-testid="stButton"] button:not([kind="primary"]),
    [data-testid="stDownloadButton"] button:not([kind="primary"]),
    [data-testid="stFormSubmitButton"] button:not([kind="primary"]) {
        color:#172033 !important;
        -webkit-text-fill-color:#172033 !important;
    }
    [data-testid="stDataFrame"] { border:1px solid #e6eaf3; border-radius:14px; overflow:hidden; }
    [data-testid="stExpander"] { border:1px solid #e5e8f2; border-radius:15px; background:#fff; }
    [data-testid="stAlert"] { border-radius:14px; }
    [data-testid="stProgressBar"] > div > div { background:linear-gradient(90deg,#13aa9b,#56c9a3); }
    [data-testid="stWidgetLabel"] p { color:#344054 !important; font-weight:600; }
    [data-testid="stDataFrame"] { max-width:100%; }
    .budget-note { color:#73809b; font-size:12px; margin-top:8px; }
    .empty-state { text-align:center; padding:25px 15px; color:#75809c; }
    .empty-state-icon { font-size:26px; margin-bottom:6px; }
    @media (max-width: 800px) {
        .block-container { padding:1.2rem 1rem 2rem; }
        .hero { padding:27px 23px 29px; border-radius:20px; }
        .hero h1 { letter-spacing:-1px; }
        .page-heading h1 { font-size:24px; }
        [data-testid="stSidebar"] > div:first-child { padding:.8rem .6rem; }
    }
    @media (max-width: 560px) {
        .block-container { padding:.8rem .65rem 1.5rem; }
        .hero { padding:23px 18px; }
        .hero h1 { font-size:30px; }
        .page-subtitle { margin-left:0; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def money(paise: int) -> str:
    """Format a paise amount for people reading the screen."""
    return f"₹{paise / 100:,.2f}"


def page_heading(icon: str, title: str, subtitle: str) -> None:
    """Show a consistent title block on the non-dashboard pages."""
    st.markdown(
        f"""<div class="page-heading"><div class="page-heading-icon">{icon}</div>
        <h1>{title}</h1></div><p class="page-subtitle">{subtitle}</p>""",
        unsafe_allow_html=True,
    )


if "pending_delete" not in st.session_state:
    st.session_state.pending_delete = None
if "finora_sidebar_visible" not in st.session_state:
    st.session_state.finora_sidebar_visible = True

with st.sidebar:
    st.markdown(
        """<div class="finora-brand"><div class="finora-mark">F</div><div>
        <div class="finora-name">Finora</div><div class="finora-tagline">PERSONAL FINANCE</div>
        </div></div>""",
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    st.caption("YOUR WORKSPACE")
    nav_icons = {"Dashboard": "◈", "Transactions": "↗", "Add expense": "+", "Monthly budget": "◎",
                 "Analytics": "◒", "Savings Goals": "✦", "Reports": "▤", "Settings": "⚙"}
    page = st.radio(
        "Workspace",
        ["Dashboard", "Transactions", "Add expense", "Monthly budget", "Analytics", "Savings Goals", "Reports", "Settings"],
        format_func=lambda item: f"{nav_icons[item]}   {item}",
        label_visibility="collapsed",
    )
    st.markdown(
        "<div class='sidebar-local'>◉ &nbsp; Your finances stay on this device.<br><span style='color:#7f8db7'>Private local SQLite storage</span></div>",
        unsafe_allow_html=True,
    )

if not st.session_state.finora_sidebar_visible:
    st.markdown(
        "<style>[data-testid='stSidebar']{display:none!important}</style>",
        unsafe_allow_html=True,
    )
toggle_space, toggle_col = st.columns([7, 1.5], gap="small")
with toggle_col:
    toggle_label = "☰ Hide navigation" if st.session_state.finora_sidebar_visible else "☰ Show navigation"
    if st.button(toggle_label, key="finora_sidebar_toggle", width="stretch"):
        st.session_state.finora_sidebar_visible = not st.session_state.finora_sidebar_visible
        st.rerun()

expenses = database.list_expenses(DB_PATH)
today = date.today()

if page == "Dashboard":
    # The Dashboard doubles as the cover page and monthly overview.
    st.markdown(
        f"""<section class="hero"><div class="hero-content">
        <div class="hero-eyebrow">◈ &nbsp; FINORA PERSONAL FINANCE</div>
        <h1>Take Control of Your Money</h1>
        <p>Track expenses, manage budgets and understand your spending.</p>
        <div class="hero-foot"><span class="hero-dot"></span> Your money story, made clear &nbsp;·&nbsp; {today.strftime('%B %Y')}</div>
        </div></section>""",
        unsafe_allow_html=True,
    )

    selector_col, helper_col = st.columns([1, 2])
    with selector_col:
        month_pick = st.date_input(
            "Dashboard month",
            value=date(today.year, today.month, 1),
            help="Choose any date in the month you want to review.",
        )
    month = month_pick.strftime("%Y-%m")
    with helper_col:
        st.markdown(
            f"<div style='padding:30px 0 0;color:#737c98;font-size:13px'>Monthly overview <b style='color:#4f5b7c'>{month_pick.strftime('%B %Y')}</b></div>",
            unsafe_allow_html=True,
        )

    summary = summarize_month(expenses, month, database.get_budget(month, DB_PATH))
    metric_cols = st.columns(4, gap="medium")
    utilization = (summary["total_paise"] / summary["budget_paise"]
                   if summary["budget_paise"] else None)
    metrics = [
        ("Total Expenses", summary["total_paise"], "↗", "#7C3AED", "Spent this month"),
        ("Monthly Budget", summary["budget_paise"], "◉", "#2563EB", "Your spending limit"),
        ("Remaining Balance", summary["remaining_paise"], "◎", "#059669", "Available to spend"),
        ("Budget Utilization", utilization, "%", "#0891B2", "Share of budget used"),
    ]
    for column, (label, amount, icon, accent, hint) in zip(metric_cols, metrics):
        with column:
            with st.container(border=True):
                st.markdown(f"<div><span class='metric-icon' style='background:linear-gradient(135deg,{accent},#0B1020)'>{icon}</span></div>", unsafe_allow_html=True)
                st.markdown(
                    f"<div style='color:{accent};font-weight:700;font-size:12px;letter-spacing:.2px'>{label}</div>",
                    unsafe_allow_html=True,
                )
                value = ("Not set" if amount is None and label == "Monthly Budget" else
                         "—" if amount is None else f"{amount:.0%}" if label == "Budget Utilization" else money(amount))
                st.caption(hint)
                st.metric(label, value, label_visibility="collapsed")

    if summary["budget_paise"] is None:
        st.info("No budget is set for this month yet. Add one in Monthly budget to track your progress.", icon="ℹ️")
    elif summary["overspent"]:
        st.error(f"You are over budget by {money(abs(summary['remaining_paise']))}.", icon="⚠️")
    else:
        st.success(f"You have {money(summary['remaining_paise'])} left in your budget.", icon="✅")
        if summary["budget_paise"] > 0:
            progress = min(summary["total_paise"] / summary["budget_paise"], 1.0)
            st.progress(progress, text=f"{progress:.0%} of monthly budget used")

    current = [item for item in expenses if item["date"].startswith(month)]
    st.markdown("<div style='height:8px'></div><div class='section-title'>Spending insights</div><div class='section-hint'>A closer look at where your money went this month.</div>", unsafe_allow_html=True)
    if not current:
        with st.container(border=True):
            st.markdown(
                "<div class='empty-state'><div class='empty-state-icon'>◌</div><b>No expenses for this month yet</b><br>Add your first expense to see your charts and spending breakdown.</div>",
                unsafe_allow_html=True,
            )
    else:
        frame = expenses_frame(current)
        left, right = st.columns(2, gap="medium")
        category_colors = {
            "Food": "#7c5ce7", "Transport": "#4386f5", "Shopping": "#20b8a4",
            "Bills": "#f2a64a", "Entertainment": "#e66b9a", "Other": "#8290ad",
        }
        by_category = frame.groupby("category", as_index=False)["amount_inr"].sum()
        fig_category = px.pie(
            by_category,
            values="amount_inr",
            names="category",
            hole=0.68,
            color="category",
            color_discrete_map=category_colors,
        )
        fig_category.update_traces(
            textposition="outside",
            textinfo="label+percent",
            marker=dict(line=dict(color="#ffffff", width=4)),
            hovertemplate="%{label}<br>₹%{value:,.2f} (%{percent})<extra></extra>",
        )
        fig_category.add_annotation(
            text=f"<span style='font-size:11px;color:#7a829b'>TOTAL</span><br><b style='font-size:18px;color:#202846'>{money(summary['total_paise'])}</b>",
            x=0.5, y=0.5, showarrow=False,
        )
        fig_category.update_layout(
            title=dict(text="Spending by category", font=dict(size=16, color="#202846")),
            font=dict(family="Inter, Segoe UI, sans-serif", color="#57617c", size=12),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=55, b=20, l=18, r=18),
            legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"),
        )
        by_day = frame.groupby("date", as_index=False)["amount_inr"].sum().sort_values("date")
        fig_time = px.bar(
            by_day,
            x="date",
            y="amount_inr",
            color="amount_inr",
            color_continuous_scale=["#b8aaff", "#7759e8", "#4386f5"],
            labels={"date": "Date", "amount_inr": "Amount (₹)"},
        )
        fig_time.update_traces(
            marker_line_width=0,
            opacity=0.94,
            hovertemplate="%{x|%b %d}<br>₹%{y:,.2f}<extra></extra>",
        )
        fig_time.update_layout(
            title=dict(text="Spending over time", font=dict(size=16, color="#202846")),
            font=dict(family="Inter, Segoe UI, sans-serif", color="#57617c", size=12),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=55, b=35, l=15, r=15),
            showlegend=False,
            coloraxis_showscale=False,
            xaxis=dict(title=None, showgrid=False, tickformat="%b %d", linecolor="#e8ebf3"),
            yaxis=dict(title=None, gridcolor="#eef0f6", zeroline=False),
        )
        with left.container(border=True):
            st.plotly_chart(fig_category, width="stretch", config={"displayModeBar": False})
        with right.container(border=True):
            st.plotly_chart(fig_time, width="stretch", config={"displayModeBar": False})

        all_frame = expenses_frame(expenses)
        all_frame["month"] = all_frame["date"].str[:7]
        monthly = all_frame.groupby("month", as_index=False)["amount_inr"].sum().sort_values("month").tail(12)
        fig_trend = px.area(monthly, x="month", y="amount_inr", markers=True,
                            labels={"month": "Month", "amount_inr": "Expenses (₹)"})
        fig_trend.update_traces(line_color="#2563EB", fillcolor="rgba(37,99,235,.14)",
                                hovertemplate="%{x}<br>₹%{y:,.2f}<extra></extra>")
        fig_trend.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                font=dict(family="Inter, Segoe UI, sans-serif", color="#596579", size=12),
                                margin=dict(t=28, b=30, l=15, r=15), showlegend=False,
                                xaxis=dict(title=None, showgrid=False),
                                yaxis=dict(title=None, gridcolor="#eef0f6", zeroline=False))
        with st.container(border=True):
            st.markdown("<div class='section-title'>Monthly expense trend</div><div class='section-hint'>Recorded monthly totals across your latest 12 active months.</div>", unsafe_allow_html=True)
            st.plotly_chart(fig_trend, width="stretch", config={"displayModeBar": False})

elif page == "Add expense":
    page_heading("+", "Add an expense", "Capture a purchase or bill. You can edit the details later.")
    with st.container(border=True):
        st.markdown("<div class='section-title'>Expense details</div><div class='section-hint'>Amounts are recorded in Indian rupees.</div>", unsafe_allow_html=True)
        with st.form("add_expense", clear_on_submit=True):
            date_col, amount_col = st.columns(2, gap="medium")
            with date_col:
                expense_day = st.date_input("Date", value=today, max_value=date(9999, 12, 31))
            with amount_col:
                amount = st.number_input("Amount (₹)", min_value=0.01, step=50.0, format="%.2f", help="Enter an amount greater than zero.")
            category_col, description_col = st.columns(2, gap="medium")
            with category_col:
                category = st.selectbox("Category", CATEGORIES)
            with description_col:
                description = st.text_input("Description (optional)", max_chars=200, placeholder="e.g. Weekly groceries")
            submitted = st.form_submit_button("＋  Save expense", type="primary", width="stretch")
    if submitted:
        try:
            database.add_expense(validate_expense(expense_day, amount, category, description), DB_PATH)
            st.success("Expense saved.", icon="✅")
        except ValueError as error:
            st.error(str(error), icon="⚠️")

elif page == "Monthly budget":
    page_heading("◎", "Monthly budget", "Choose a comfortable monthly limit and keep your spending on track.")
    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        with st.container(border=True):
            st.markdown("<div class='section-title'>Set your monthly limit</div><div class='section-hint'>You can update a budget any time.</div>", unsafe_allow_html=True)
            with st.form("budget_form"):
                selected = st.date_input("Budget month", value=date(today.year, today.month, 1))
                month = selected.strftime("%Y-%m")
                existing = database.get_budget(month, DB_PATH)
                amount = st.number_input(
                    "Budget amount (₹)", min_value=0.0, step=500.0,
                    value=(existing or 0) / 100, format="%.2f",
                    help="Zero is allowed; negative budgets are not.",
                )
                saved = st.form_submit_button("Save monthly budget", type="primary", width="stretch")
            if saved:
                try:
                    validate_month(month)
                    existing = money_to_paise(amount, allow_zero=True)
                    database.set_budget(month, existing, DB_PATH)
                    st.success(f"Budget for {month} saved.", icon="✅")
                except ValueError as error:
                    st.error(str(error), icon="⚠️")
    with right:
        with st.container(border=True):
            st.markdown("<div class='section-title'>A helpful habit</div>", unsafe_allow_html=True)
            st.markdown(
                "Set a limit that feels realistic, then check your Dashboard during the month. Finora will show how much is left as your expenses add up.",
            )
            if existing is not None:
                st.markdown(f"<div class='budget-note'>CURRENT LIMIT · <b style='color:#4d58a0'>{money(existing)}</b></div>", unsafe_allow_html=True)
                budget_summary = summarize_month(expenses, month, existing)
                ratio = budget_summary["total_paise"] / existing if existing else 0
                st.progress(min(ratio, 1.0), text=f"{ratio:.0%} used · {money(budget_summary['total_paise'])} spent")
                if budget_summary["remaining_paise"] is not None:
                    st.metric("Remaining this month", money(budget_summary["remaining_paise"]))
            else:
                st.markdown("<div class='budget-note'>No budget is saved for this month yet.</div>", unsafe_allow_html=True)

elif page == "Transactions":
    page_heading("↗", "Transactions", "Review your activity, find a purchase, or export the rows you need.")
    with st.container(border=True):
        st.markdown("<div class='section-title'>Find transactions</div><div class='section-hint'>Narrow the list by date and category. Clear filters to see everything.</div>", unsafe_allow_html=True)
        f0, f1, f2, f3, f4 = st.columns([1.4, 1, 1, 1, 0.8], gap="small")
        if f4.button("Clear filters", width="stretch"):
            for key in ("transaction_start", "transaction_end", "transaction_category", "transaction_search"):
                st.session_state.pop(key, None)
            st.rerun()
        start = f1.date_input("From", value=None, key="transaction_start")
        end = f2.date_input("To", value=None, key="transaction_end")
        chosen = f3.selectbox("Category", ["All categories", *CATEGORIES], key="transaction_category")
        search = f0.text_input("Search", key="transaction_search", placeholder="Description or category")
        if start and end and start > end:
            st.error("The start date must be on or before the end date.", icon="⚠️")

    filtered = filter_expenses(expenses, start, end, chosen if chosen != "All categories" else None)
    if search.strip():
        query = search.strip().casefold()
        filtered = [item for item in filtered if query in item["description"].casefold()
                    or query in item["category"].casefold()
                    or query in str(item["amount_paise"] / 100)
                    or query in item["date"]]
    view = expenses_frame(filtered)
    shown = view.rename(columns={
        "id": "ID", "date": "Date", "category": "Category",
        "amount_inr": "Amount (₹)", "description": "Description",
    })
    table_col, export_col = st.columns([3, 1], vertical_alignment="bottom")
    with table_col:
        st.markdown(f"<div class='section-title'>{len(filtered)} transaction{'s' if len(filtered) != 1 else ''}</div>", unsafe_allow_html=True)
    with export_col:
        csv_data = shown.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "↓  Download filtered CSV", data=csv_data, file_name="expenses.csv",
            mime="text/csv", type="primary", width="stretch",
        )
    st.dataframe(
        shown,
        width="stretch",
        hide_index=True,
        height=min(440, 90 + 38 * max(len(shown), 1)),
        column_config={
            "ID": st.column_config.NumberColumn("ID", format="%d", width="small"),
            "Date": st.column_config.DateColumn("Date", format="MMM D, YYYY"),
            "Category": st.column_config.TextColumn("Category"),
            "Amount (₹)": st.column_config.NumberColumn("Amount (₹)", format="₹%.2f"),
            "Description": st.column_config.TextColumn("Description", width="large"),
        },
    )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    if filtered:
        st.markdown("<div class='section-title'>Manage a transaction</div><div class='section-hint'>Choose a row below to edit its details or remove it.</div>", unsafe_allow_html=True)
        ids = [item["id"] for item in filtered]
        labels = {
            item["id"]: f"#{item['id']}  ·  {item['date']}  ·  {money(item['amount_paise'])}  ·  {item['category']}"
            for item in filtered
        }
        selected_id = st.selectbox("Select transaction", ids, format_func=labels.get)
        selected = database.get_expense(selected_id, DB_PATH)
        tab_edit, tab_delete = st.tabs(["✎  Edit details", "⌫  Delete"])
        with tab_edit:
            with st.container(border=True):
                with st.form("edit_expense"):
                    date_col, amount_col = st.columns(2, gap="medium")
                    with date_col:
                        new_date = st.date_input("Date", value=date.fromisoformat(selected["date"]), key="edit_date")
                    with amount_col:
                        new_amount = st.number_input(
                            "Amount (₹)", min_value=0.01, value=selected["amount_paise"] / 100,
                            step=50.0, format="%.2f", key="edit_amount",
                        )
                    category_col, description_col = st.columns(2, gap="medium")
                    with category_col:
                        new_category = st.selectbox(
                            "Category", CATEGORIES,
                            index=CATEGORIES.index(selected["category"]), key="edit_category",
                        )
                    with description_col:
                        new_description = st.text_input(
                            "Description", value=selected["description"],
                            max_chars=200, key="edit_description",
                        )
                    if st.form_submit_button("Save changes", type="primary"):
                        try:
                            database.update_expense(
                                selected_id,
                                validate_expense(new_date, new_amount, new_category, new_description),
                                DB_PATH,
                            )
                            st.success("Expense updated.", icon="✅")
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error), icon="⚠️")
        with tab_delete:
            with st.container(border=True):
                st.warning(f"Delete transaction #{selected_id}? This cannot be undone.", icon="⚠️")
                if st.button("Delete transaction", type="secondary"):
                    st.session_state.pending_delete = selected_id
                if st.session_state.pending_delete == selected_id:
                    st.error("Please confirm that you want to delete this expense.")
                    yes, no = st.columns(2)
                    if yes.button("Confirm delete", type="primary"):
                        database.delete_expense(selected_id, DB_PATH)
                        st.session_state.pending_delete = None
                        st.success("Expense deleted.", icon="✅")
                        st.rerun()
                    if no.button("Cancel"):
                        st.session_state.pending_delete = None
                        st.rerun()
    else:
        with st.container(border=True):
            st.markdown(
                "<div class='empty-state'><div class='empty-state-icon'>◌</div><b>No matching transactions</b><br>Try changing your filters, or add an expense to get started.</div>",
                unsafe_allow_html=True,
            )

elif page == "Analytics":
    page_heading("◒", "Analytics", "Explore your recorded spending patterns across categories and months.")
    if not expenses:
        st.info("Add a few expenses to unlock your spending analytics.")
    else:
        frame = expenses_frame(expenses)
        category_totals = frame.groupby("category", as_index=False)["amount_inr"].sum().sort_values("amount_inr", ascending=False)
        frame["month"] = frame["date"].str[:7]
        month_totals = frame.groupby("month", as_index=False)["amount_inr"].sum().sort_values("month").tail(12)
        total = int(sum(item["amount_paise"] for item in expenses))
        top_category = category_totals.iloc[0]
        a, b, c = st.columns(3, gap="medium")
        a.metric("Recorded expenses", f"{len(expenses):,}")
        b.metric("All time spending", money(total))
        c.metric("Top category", str(top_category["category"]))
        category_colors = {"Food": "#7C3AED", "Transport": "#2563EB", "Shopping": "#10B981",
                           "Bills": "#F59E0B", "Entertainment": "#F472B6", "Other": "#64748B"}
        left, right = st.columns(2, gap="medium")
        fig_cat = px.bar(category_totals, x="amount_inr", y="category", orientation="h", color="category",
                         color_discrete_map=category_colors, labels={"amount_inr": "Recorded spend (₹)", "category": "Category"})
        fig_cat.update_layout(showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              margin=dict(t=25, b=30, l=10, r=15), font=dict(color="#596579"),
                              xaxis=dict(title=None, gridcolor="#eef0f6"), yaxis=dict(title=None, autorange="reversed"))
        fig_month = px.area(month_totals, x="month", y="amount_inr", markers=True,
                            labels={"month": "Month", "amount_inr": "Expenses (₹)"})
        fig_month.update_traces(line_color="#2563EB", fillcolor="rgba(37,99,235,.14)",
                                hovertemplate="%{x}<br>₹%{y:,.2f}<extra></extra>")
        fig_month.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                margin=dict(t=25, b=30, l=10, r=15), font=dict(color="#596579"),
                                xaxis=dict(title=None, showgrid=False), yaxis=dict(title=None, gridcolor="#eef0f6"))
        with left.container(border=True):
            st.markdown("<div class='section-title'>Spending by category</div>", unsafe_allow_html=True)
            st.plotly_chart(fig_cat, width="stretch", config={"displayModeBar": False})
        with right.container(border=True):
            st.markdown("<div class='section-title'>Monthly expense trend</div>", unsafe_allow_html=True)
            st.plotly_chart(fig_month, width="stretch", config={"displayModeBar": False})

elif page == "Savings Goals":
    page_heading("✦", "Savings goals", "Create a target, track progress, and celebrate each milestone.")
    with st.container(border=True):
        st.markdown("<div class='section-title'>Create a savings goal</div><div class='section-hint'>Goals are stored locally in your existing SQLite database.</div>", unsafe_allow_html=True)
        with st.form("savings_goal_form", clear_on_submit=True):
            g1, g2 = st.columns(2, gap="medium")
            name = g1.text_input("Goal name", max_chars=80, placeholder="e.g. New laptop")
            target = g2.number_input("Target amount (₹)", min_value=0.01, step=500.0, format="%.2f")
            g3, g4 = st.columns(2, gap="medium")
            initial_saved = g3.number_input("Already saved (₹)", min_value=0.0, step=250.0, format="%.2f")
            target_day = g4.date_input("Target date (optional)", value=None)
            create_goal = st.form_submit_button("Create savings goal", type="primary", width="stretch")
        if create_goal:
            try:
                goal = validate_savings_goal(name, target, initial_saved, target_day)
                database.add_savings_goal(goal, DB_PATH)
                st.success("Savings goal created.")
                st.rerun()
            except ValueError as error:
                st.error(str(error))

    goals = database.list_savings_goals(DB_PATH)
    if goals:
        st.markdown("<div class='section-title'>Your goals</div>", unsafe_allow_html=True)
        goal_cols = st.columns(min(2, len(goals)), gap="medium")
        for index, goal in enumerate(goals):
            with goal_cols[index % len(goal_cols)]:
                with st.container(border=True):
                    progress = min(goal["saved_paise"] / goal["target_paise"], 1.0)
                    remaining = max(goal["target_paise"] - goal["saved_paise"], 0)
                    st.markdown(f"<div class='goal-card-title'>✦ {goal['name']}</div><div class='goal-meta'>Target {money(goal['target_paise'])} · {progress:.0%} complete</div>", unsafe_allow_html=True)
                    st.progress(progress, text=f"{money(goal['saved_paise'])} saved · {money(remaining)} to go")
                    if goal["target_date"]:
                        st.caption(f"Target date: {goal['target_date']}")
                    with st.form(f"goal_progress_{goal['id']}"):
                        new_saved = st.number_input("Update saved total (₹)", min_value=0.0,
                                                    max_value=goal["target_paise"] / 100,
                                                    value=goal["saved_paise"] / 100, step=250.0,
                                                    format="%.2f", key=f"saved_{goal['id']}")
                        update_goal = st.form_submit_button("Update progress")
                    if update_goal:
                        database.update_savings_goal(goal["id"], money_to_paise(new_saved, allow_zero=True), DB_PATH)
                        st.rerun()
                    if st.button("Remove goal", key=f"remove_goal_{goal['id']}"):
                        database.delete_savings_goal(goal["id"], DB_PATH)
                        st.rerun()
    else:
        with st.container(border=True):
            st.markdown("<div class='empty-state'><div class='empty-state-icon'>✦</div><b>No savings goals yet</b><br>Create your first goal to keep a clear view of your progress.</div>", unsafe_allow_html=True)

elif page == "Reports":
    page_heading("▤", "Reports", "Review a month of activity and export a clean CSV report.")
    report_month = st.date_input("Report month", value=date(today.year, today.month, 1), key="report_month")
    report_key = report_month.strftime("%Y-%m")
    rows = [item for item in expenses if item["date"].startswith(report_key)]
    report_frame = expenses_frame(rows).rename(columns={"id": "ID", "date": "Date", "category": "Category",
                                                         "amount_inr": "Amount (₹)", "description": "Description"})
    report_summary = summarize_month(expenses, report_key, database.get_budget(report_key, DB_PATH))
    r1, r2, r3 = st.columns(3, gap="medium")
    r1.metric("Expenses", str(report_summary["expense_count"]))
    r2.metric("Total spent", money(report_summary["total_paise"]))
    r3.metric("Budget", "Not set" if report_summary["budget_paise"] is None else money(report_summary["budget_paise"]))
    report_left, report_right = st.columns([3, 1], vertical_alignment="bottom")
    with report_left:
        st.markdown(f"<div class='section-title'>{report_month.strftime('%B %Y')} activity</div>", unsafe_allow_html=True)
    with report_right:
        st.download_button("Download monthly CSV", report_frame.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"finora-report-{report_key}.csv", mime="text/csv", type="primary", width="stretch")
    st.dataframe(report_frame, width="stretch", hide_index=True,
                 column_config={"ID": st.column_config.NumberColumn("ID", format="%d", width="small"),
                                "Date": st.column_config.DateColumn("Date", format="MMM D, YYYY"),
                                "Amount (₹)": st.column_config.NumberColumn("Amount (₹)", format="₹%.2f")})

else:  # Settings
    page_heading("⚙", "Settings", "A quick overview of your local Finora workspace.")
    with st.container(border=True):
        st.markdown("<div class='section-title'>Workspace and privacy</div>", unsafe_allow_html=True)
        st.write("Finora stores your finance records locally in SQLite on this device.")
        st.code(str(DB_PATH), language=None)
        st.caption(f"{len(expenses)} expense records · INR currency · changes are saved immediately")
    with st.container(border=True):
        st.markdown("<div class='section-title'>Categories</div>", unsafe_allow_html=True)
        st.write(" · ".join(CATEGORIES))
        st.caption("Category editing and currency changes are not available in the current tracker.")
