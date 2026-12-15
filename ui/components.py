import streamlit as st


def metric_card(label, value, delta=None, help_text=None, delta_color="normal"):
    """Display a numerical KPI metric card."""
    st.metric(
        label=label,
        value=value,
        delta=delta,
        help=help_text,
        delta_color=delta_color,
    )


def status_badge(label, status_type="success"):
    """Render a styled status pill badge for route/system health."""
    styles = {
        "success": ("#064e3b", "#34d399", "#10b981"),
        "warning": ("#451a03", "#fbbf24", "#f59e0b"),
        "error": ("#450a0a", "#f87171", "#ef4444"),
        "info": ("#082f49", "#38bdf8", "#0ea5e9"),
    }
    bg, text, border = styles.get(status_type, styles["info"])
    st.markdown(
        f"""
        <div style="padding: 6px 0;">
            <div style="font-size: 0.875rem; color: #9ca3af; margin-bottom: 4px;">Route Status</div>
            <span style="
                display: inline-block;
                padding: 4px 12px;
                border-radius: 999px;
                background-color: {bg};
                color: {text};
                border: 1px solid {border};
                font-weight: 600;
                font-size: 0.9rem;
            ">{label}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title, is_sidebar=False):
    """Render a consistent section header in either the sidebar or main canvas."""
    target = st.sidebar if is_sidebar else st
    target.markdown(f"#### {title}")
    target.markdown("---")


def info_panel(title, content):
    """Render a highlighted callout panel."""
    st.info(f"**{title}:** {content}")
