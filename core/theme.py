"""Inkomoko design system shared by every dashboard.

Restrained, report-style look: navy, white and Inkomoko light blue; thin borders instead of
shadows; sentence-case labels; no decorative shapes. Darker blue = needs attention.
"""
import base64
import html
import re
from functools import lru_cache
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---- palette -------------------------------------------------------------
INK = "#11225B"           # navy (brand)
INK_2 = "#1B3170"
INK_3 = "#24407F"
BRAND_BLUE = "#84C4E5"    # Inkomoko light blue
ACCENT = "#2F6FA3"        # readable blue for text/lines on white
BLUE_SOFT = "#EEF5FA"
BG = "#F6F7F9"
CARD = "#FFFFFF"
LINE = "#E1E5EB"
TEXT = "#1D2433"
TEXT_MUTE = "#4A5467"

OK = "#BFDDEE"            # fine            -> pale blue
WATCH = "#78B4D8"         # watch           -> mid blue
RISK = INK                # needs attention -> navy
GOLD = ACCENT             # kept for compatibility (was the coral accent)
GOLD_SOFT = BLUE_SOFT

FONT_BODY = "'Source Sans 3', 'Segoe UI', -apple-system, sans-serif"
FONT_DISPLAY = "'Source Serif 4', Georgia, serif"
FONT_MONO = FONT_BODY     # numbers use tabular Inter, not a code font

LOGO_FILE = Path(__file__).resolve().parent.parent / "assets" / "inkomoko_logo.png"


@lru_cache(maxsize=1)
def logo_b64() -> str:
    return base64.b64encode(LOGO_FILE.read_bytes()).decode() if LOGO_FILE.exists() else ""


def inject_theme():
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap');

        html, body, [class*="css"] {{ font-family: {FONT_BODY}; color: {TEXT}; font-feature-settings: "tnum"; font-size: 16px; -webkit-font-smoothing: antialiased; }}
        .stMarkdown p, .stMarkdown li {{ font-size: 1rem; }}
        .stApp {{ background: {BG}; }}
        #MainMenu, footer, header {{ visibility: hidden; }}
        [data-testid="stToolbar"] {{ display: none; }}
        .block-container {{ padding: 1.6rem 2.6rem 1.6rem 2.6rem; max-width: 100%; }}
        [data-testid="stVerticalBlock"] {{ gap: 0.9rem; }}

        /* ---------- sidebar ---------- */
        [data-testid="stSidebar"] {{ background: {INK}; border-right: 1px solid {INK_2}; }}
        [data-testid="stSidebar"] * {{ color: #F1F4F9 !important; }}
        [data-testid="stSidebar"] label p {{ font-size: 0.92rem !important; font-weight: 600; }}
        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ gap: 0.55rem; }}
        [data-testid="stSidebar"] hr {{ border-color: rgba(255,255,255,0.12); margin: 0.7rem 0; }}
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
            background: rgba(255,255,255,0.05); border: 1px dashed rgba(132,196,229,0.6); border-radius: 6px; padding: 0.7rem;
        }}
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small {{ opacity: 0.7; }}
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {{
            background: {BRAND_BLUE} !important; border: none !important; font-weight: 600; border-radius: 5px;
        }}
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button * {{ color: {INK} !important; }}
        [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] svg {{ fill: {BRAND_BLUE} !important; }}
        [data-testid="stSidebar"] [data-baseweb="select"] > div {{ background: #FFFFFF; border-radius: 5px; }}
        [data-testid="stSidebar"] [data-baseweb="select"] * {{ color: {TEXT} !important; }}
        [data-testid="stSidebar"] [data-baseweb="tag"] {{ background: {BRAND_BLUE} !important; border-radius: 4px; }}
        [data-testid="stSidebar"] [data-baseweb="tag"] * {{ color: {INK} !important; }}
        [data-testid="stSidebar"] .stButton > button,
        [data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
            width: 100%; justify-content: flex-start; background: transparent;
            border: 1px solid rgba(255,255,255,0.18); border-radius: 6px; padding: 0.4rem 0.75rem;
        }}
        [data-testid="stSidebar"] .stButton > button:hover,
        [data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
            background: rgba(255,255,255,0.07); border-color: rgba(255,255,255,0.35);
        }}
        .sb-eyebrow {{ font-size: 0.86rem; color: #C3D0E6 !important; margin-bottom: 1px; }}
        .sb-title {{
            font-family: {FONT_DISPLAY}; font-weight: 600; font-size: 1.25rem;
            line-height: 1.25; margin: 0 0 0.5rem 0; color: #FFFFFF !important;
        }}
        .sb-nav-label {{ margin-top: 0.3rem; margin-bottom: 0.25rem; }}
        .sb-file {{ font-size: 0.84rem; line-height: 1.4; color: #D9E1EE !important; word-break: break-all; }}
        .sb-foot {{ font-size: 0.82rem; color: #C3D0E6 !important; margin-top: 0.8rem; line-height: 1.45; }}

        [data-testid="stSidebar"] [data-testid="stRadio"] > div {{ gap: 0; }}
        [data-testid="stSidebar"] [data-testid="stRadio"] label {{
            background: transparent; border-radius: 0; border-left: 2px solid rgba(255,255,255,0.12);
            padding: 0.42rem 0.75rem; margin: 0; width: 100%; cursor: pointer;
        }}
        [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{ background: rgba(255,255,255,0.05); }}
        [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {{
            border-left: 2px solid {BRAND_BLUE}; background: rgba(255,255,255,0.06);
        }}
        [data-testid="stSidebar"] [data-testid="stRadio"] label p {{ font-size: 0.98rem !important; color: #DCE3EE !important; font-weight: 400; }}
        [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p {{ color: #FFFFFF !important; font-weight: 600 !important; }}
        [data-testid="stSidebar"] [data-testid="stRadio"] label > div:first-child {{ display: none; }}

        /* ---------- page headline (dashboard pages) ---------- */
        .hero {{ padding: 0 0 0.9rem 0; border-bottom: 1px solid {LINE}; }}
        .hero-eyebrow {{ font-size: 0.92rem; color: {TEXT_MUTE}; margin-bottom: 0.25rem; }}
        .hero-title {{ font-family: {FONT_DISPLAY}; font-weight: 600; font-size: 2.05rem; color: {INK}; line-height: 1.2; margin-bottom: 0.3rem; }}
        .hero-sub {{ font-size: 1.05rem; color: {TEXT_MUTE}; max-width: 980px; line-height: 1.55; }}

        /* ---------- home ---------- */
        .home-hero {{
            background: {INK}; border-bottom: none; border-radius: 8px; padding: 1.9rem 2.3rem;
            display: flex; align-items: flex-end; justify-content: space-between; gap: 2rem; flex-wrap: wrap;
        }}
        .home-hero .hero-eyebrow {{ color: #C3D0E6; }}
        .home-hero .hero-title {{ color: #FFFFFF; font-size: 2.3rem; }}
        .home-hero .hero-sub {{ color: #DCE3EE; }}
        .home-hero-text {{ flex: 1 1 520px; }}
        .home-glance {{ display: flex; gap: 0; flex: 0 0 auto; }}
        .glance {{ padding: 0 1.4rem; border-left: 1px solid rgba(255,255,255,0.18); }}
        .glance:first-child {{ border-left: none; padding-left: 0; }}
        .glance-v {{ font-weight: 600; font-size: 1.6rem; color: #FFFFFF; line-height: 1.1; }}
        .glance-l {{ font-size: 0.88rem; color: #C3D0E6; margin-top: 0.15rem; }}
        .dash-card {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 8px; padding: 1.4rem 1.5rem 1.2rem 1.5rem; }}
        .dash-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; }}
        .dash-title {{ font-family: {FONT_DISPLAY}; font-weight: 600; font-size: 1.4rem; color: {INK}; }}
        .dash-status {{ font-size: 0.86rem; color: {TEXT_MUTE}; white-space: nowrap; }}
        .dash-desc {{ font-size: 1rem; color: {TEXT_MUTE}; line-height: 1.55; margin-top: 0.35rem; }}
        .dash-stats {{ display: flex; margin: 1.1rem 0 0.2rem 0; border-top: 1px solid {LINE}; padding-top: 0.9rem; }}
        .dash-stat {{ flex: 1 1 0; padding: 0 1rem; border-left: 1px solid {LINE}; }}
        .dash-stat:first-child {{ border-left: none; padding-left: 0; }}
        .dash-stat-v {{ font-weight: 600; font-size: 1.45rem; color: {INK}; line-height: 1.15; }}
        .dash-stat-l {{ font-size: 0.88rem; color: {TEXT_MUTE}; margin-top: 0.1rem; }}
        .dash-empty {{ font-size: 0.95rem; color: {TEXT_MUTE}; }}
        .section-label {{ font-size: 0.95rem; font-weight: 600; color: {TEXT}; margin: 0.4rem 0 0 0; }}
        .note-card {{ font-size: 0.92rem; color: {TEXT_MUTE}; line-height: 1.55; border-top: 1px solid {LINE}; padding-top: 0.8rem; }}
        .note-card b {{ color: {TEXT}; }}
        ol.plain-list {{ margin: 0; padding-left: 1.2rem; font-size: 0.98rem; line-height: 1.55; color: {TEXT}; }}
        ol.plain-list li {{ margin-bottom: 0.45rem; padding-left: 0.2rem; }}

        /* ---------- buttons ---------- */
        .stButton > button[kind="primary"], [data-testid="stBaseButton-primary"] {{
            background: {INK}; color: #FFFFFF; border: 1px solid {INK}; border-radius: 6px; font-weight: 600; padding: 0.5rem 1rem;
        }}
        .stButton > button[kind="primary"] p {{ color: #FFFFFF; font-weight: 600; }}
        .stButton > button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover {{ background: {INK_3}; border-color: {INK_3}; color: #FFFFFF; }}
        .stButton > button[kind="secondary"] {{ border-radius: 6px; border: 1px solid {LINE}; background: {CARD}; color: {TEXT}; }}
        .stButton > button[kind="secondary"]:hover {{ border-color: {ACCENT}; color: {ACCENT}; background: {CARD}; }}
        .stDownloadButton > button {{ border-radius: 6px; border: 1px solid {LINE}; background: {CARD}; }}

        /* ---------- page header, KPIs, panels ---------- */
        .page-eyebrow {{ font-size: 0.92rem; color: {TEXT_MUTE}; margin-bottom: 0.15rem; }}
        .page-title {{ font-family: {FONT_DISPLAY}; font-weight: 600; font-size: 1.7rem; color: {INK}; padding-bottom: 0.6rem; border-bottom: 1px solid {LINE}; }}
        .kpi-card {{
            background: {CARD}; border: 1px solid {LINE}; border-top: 3px solid var(--kpi-top, {LINE});
            border-radius: 8px; padding: 0.95rem 1.15rem 0.9rem 1.15rem;
            height: 100%; min-height: 138px; display: flex; flex-direction: column; justify-content: space-between;
        }}
        .kpi-label {{ font-size: 0.95rem; font-weight: 600; color: {TEXT}; margin-bottom: 0.35rem; }}
        .kpi-value {{ font-weight: 700; font-size: clamp(1.5rem, 2.1vw, 2.15rem); color: {INK}; line-height: 1.05; white-space: nowrap; }}
        .kpi-unit {{ font-size: 0.95rem; font-weight: 600; color: {TEXT_MUTE}; margin-left: 0.3rem; }}
        .kpi-target {{ font-size: 0.88rem; color: {TEXT_MUTE}; margin-top: 0.35rem; line-height: 1.35; }}
        .kpi-flag-ok {{ color: {ACCENT}; font-weight: 700; }}
        .kpi-flag-risk {{ color: {INK}; font-weight: 700; }}
        .kpi-bar {{ position: relative; height: 8px; background: #E8EDF3; border-radius: 4px; margin-top: 0.7rem; }}
        .kpi-bar-fill {{ position: absolute; left: 0; top: 0; bottom: 0; border-radius: 4px; }}
        .kpi-bar-target {{ position: absolute; top: -4px; bottom: -4px; width: 2px; background: {TEXT}; }}

        [data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] .panel-title) {{
            background: {CARD}; border-color: {LINE} !important; border-radius: 8px !important;
        }}
        .chip {{ padding: 0.55rem 0 0.55rem 0.85rem; border-left: 3px solid; margin-bottom: 0.4rem; font-size: 0.97rem; line-height: 1.5; }}
        .chip-title {{ font-weight: 600; color: {TEXT}; }}
        .chip-risk {{ border-left-color: {INK}; }}
        .chip-watch {{ border-left-color: {WATCH}; }}
        .chip-ok {{ border-left-color: {OK}; }}
        .panel-title {{ font-family: {FONT_DISPLAY}; font-weight: 600; font-size: 1.18rem; color: {INK}; margin-bottom: 0.3rem; }}
        .panel-note {{ font-size: 0.92rem; color: {TEXT_MUTE}; margin-top: -0.2rem; margin-bottom: 0.3rem; }}
        .badge {{ font-size: 0.88rem; font-weight: 600; }}
        .badge-ok {{ color: {ACCENT}; }}
        .badge-low {{ color: {INK}; text-decoration: underline; text-decoration-color: {WATCH}; text-underline-offset: 3px; }}
        .plan-text {{ font-size: 1rem; line-height: 1.55; }}

        /* ---------- findings table ---------- */
        .fsummary {{ font-size: 1rem; color: {TEXT_MUTE}; margin: 0.1rem 0 0.2rem 0; }}
        .fsummary b {{ color: {TEXT}; }}
        table.ftable {{ width: 100%; border-collapse: collapse; background: {CARD}; border: 1px solid {LINE}; border-radius: 8px; overflow: hidden; }}
        table.ftable th {{
            text-align: left; font-size: 0.9rem; font-weight: 600; color: {TEXT}; padding: 0.7rem 1rem;
            border-bottom: 1px solid {LINE}; background: #FAFBFC;
        }}
        table.ftable td {{ padding: 0.95rem 1rem; border-bottom: 1px solid {LINE}; vertical-align: top; font-size: 1rem; line-height: 1.55; }}
        table.ftable tr:last-child td {{ border-bottom: none; }}
        table.ftable td.fno {{ width: 3rem; color: {TEXT_MUTE}; font-weight: 600; }}
        table.ftable td.ffind {{ width: 46%; color: {TEXT}; }}
        table.ftable td.frec {{ color: {TEXT}; }}
        table.ftable td.fpri {{ width: 9.5rem; white-space: nowrap; font-size: 0.95rem; font-weight: 600; color: {TEXT}; }}
        .fsq {{ display: inline-block; width: 9px; height: 9px; border-radius: 2px; margin-right: 0.45rem; vertical-align: 0; }}

        /* ---------- paginated tables ---------- */
        .ptable-wrap {{ border: 1px solid {LINE}; border-radius: 8px; overflow-x: auto; background: {CARD}; }}
        table.ptable {{ width: 100%; border-collapse: collapse; font-size: 0.95rem; }}
        table.ptable th {{
            background: #F4F6F9; color: {TEXT}; font-size: 0.88rem; text-align: left; padding: 0.6rem 0.8rem;
            border-bottom: 1px solid {LINE}; white-space: nowrap; font-weight: 600;
        }}
        table.ptable td {{ padding: 0.55rem 0.8rem; border-bottom: 1px solid #EDF0F4; vertical-align: top; line-height: 1.45; color: {TEXT}; }}
        table.ptable tr:last-child td {{ border-bottom: none; }}
        table.ptable tbody tr:hover td {{ background: {BLUE_SOFT}; }}
        table.ptable td.num {{ text-align: right; white-space: nowrap; }}
        table.ptable th.num {{ text-align: right; }}
        table.ptable td.long {{ min-width: 240px; max-width: 460px; }}
        table.ptable td.long .clamp {{ display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }}
        table.ptable td.name {{ font-weight: 600; white-space: nowrap; }}
        .pager-info {{ font-size: 0.92rem; color: {TEXT_MUTE}; padding-top: 0.45rem; }}
        .pager-page {{ font-size: 0.92rem; color: {TEXT}; text-align: center; padding-top: 0.45rem; }}

        .app-footer {{
            margin-top: 1.2rem; padding-top: 0.8rem; border-top: 1px solid {LINE};
            font-size: 0.86rem; color: {TEXT_MUTE}; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0.5rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------
def style_fig(fig, height=330, legend=False):
    fig.update_layout(
        height=height,
        font=dict(family=FONT_BODY, color=TEXT, size=14),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=30, t=14, b=8),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0) if legend else None,
        showlegend=legend,
        hoverlabel=dict(bgcolor="#FFFFFF", font=dict(color=TEXT, family=FONT_BODY), bordercolor=LINE),
        bargap=0.35,
    )
    fig.update_xaxes(showgrid=False, linecolor=LINE, color=TEXT_MUTE)
    fig.update_yaxes(showgrid=True, gridcolor="#EDF0F4", zeroline=False, color=TEXT_MUTE)
    return fig


def hbar(labels, values, color=INK_2, suffix="", height=None, colors=None, x_range=None, ref=None):
    """Horizontal bar chart, largest at the top."""
    s = pd.Series(list(values), index=list(labels)).sort_values()
    fig = go.Figure(go.Bar(
        y=s.index, x=s.values, orientation="h",
        marker=dict(color=[colors[k] for k in s.index] if colors else color),
        text=[f"{v:.0f}{suffix}" for v in s.values], textposition="outside", cliponaxis=False,
        hovertemplate="%{y}: %{x:.0f}" + suffix + "<extra></extra>",
    ))
    if ref is not None:
        fig.add_vline(x=ref, line_dash="dot", line_color=TEXT_MUTE)
    style_fig(fig, height=height or max(260, 27 * len(s) + 40))
    fig.update_xaxes(showgrid=True, gridcolor="#EDF0F4", range=x_range)
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


def progress_bars(labels, values, target=None, colors=None, suffix="%", height=None, scale=100, target_label=None):
    """Horizontal bars on a full-length grey track (0-scale), value printed at the end, optional target line.
    Reads like a row of progress bars: easy to compare against the target at a glance."""
    labels, values = list(labels), list(values)
    fig = go.Figure()
    fig.add_bar(y=labels, x=[scale] * len(labels), orientation="h", marker=dict(color="#EDF1F5"),
                hoverinfo="skip", showlegend=False)
    fig.add_bar(y=labels, x=values, orientation="h", showlegend=False,
                marker=dict(color=[colors[k] for k in labels] if colors else INK_2),
                text=[f"{v:.0f}{suffix}" for v in values], textposition="outside", cliponaxis=False,
                textfont=dict(size=14, color=TEXT), hovertemplate="%{y}: %{x:.0f}" + suffix + "<extra></extra>")
    if target is not None:
        fig.add_vline(x=target, line_color=TEXT, line_width=2,
                      annotation_text=target_label or f"Target {target:.0f}{suffix}", annotation_position="top",
                      annotation_font=dict(size=12, color=TEXT))
    style_fig(fig, height=height or max(200, 46 * len(labels) + 60))
    fig.update_layout(barmode="overlay", bargap=0.45, margin=dict(l=8, r=50, t=30, b=8))
    fig.update_xaxes(range=[0, scale * 1.08], showgrid=False, showticklabels=False)
    fig.update_yaxes(showgrid=False, automargin=True, autorange="reversed", tickfont=dict(size=14, color=TEXT))
    return fig


def vbar(labels, values, color=INK_2, suffix="", height=300, colors=None, y_range=None):
    fig = go.Figure(go.Bar(
        x=list(labels), y=list(values), marker=dict(color=colors or color),
        text=[f"{v:.0f}{suffix}" for v in values], textposition="outside", cliponaxis=False,
        hovertemplate="%{x}: %{y:.0f}" + suffix + "<extra></extra>",
    ))
    style_fig(fig, height=height)
    fig.update_yaxes(range=y_range)
    return fig


def plot(fig):
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


# ---------------------------------------------------------------------------
# Paginated table
# ---------------------------------------------------------------------------
def _cell(v):
    if v is None or (isinstance(v, float) and pd.isna(v)) or v is pd.NA or v is pd.NaT:
        return ""
    if isinstance(v, pd.Timestamp):
        return v.strftime("%d %b %Y")
    if isinstance(v, float):
        return f"{v:,.2f}".rstrip("0").rstrip(".") if v != int(v) else f"{int(v):,}"
    return str(v)


def paged_table(df: pd.DataFrame, key: str, page_size: int = 10, long_cols=(), name_col=None,
                download_name=None):
    """HTML table with wrapping text and previous / next pagination."""
    total = len(df)
    if total == 0:
        st.markdown('<div class="panel-note">No rows.</div>', unsafe_allow_html=True)
        return
    size_key, page_key, sig_key = f"{key}_size", f"{key}_page", f"{key}_sig"
    size = st.session_state.get(size_key, page_size)
    sig = (total, tuple(df.columns), size)
    if st.session_state.get(sig_key) != sig:          # data, filters or page size changed -> page 1
        st.session_state[sig_key] = sig
        st.session_state[page_key] = 0
    pages = max(1, -(-total // size))
    page = min(st.session_state.get(page_key, 0), pages - 1)
    chunk = df.iloc[page * size:(page + 1) * size]

    num_cols = {c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])}
    head = "".join(f'<th class="{"num" if c in num_cols else ""}">{html.escape(str(c))}</th>' for c in df.columns)
    rows = []
    for _, r in chunk.iterrows():
        tds = []
        for c in df.columns:
            cls = "num" if c in num_cols else ("long" if c in long_cols else ("name" if c == name_col else ""))
            text = html.escape(_cell(r[c]))
            if c in long_cols:  # show 3 lines, full text on hover
                text = f'<div class="clamp" title="{text}">{text}</div>'
            tds.append(f'<td class="{cls}">{text}</td>')
        rows.append("<tr>" + "".join(tds) + "</tr>")
    st.markdown(f'<div class="ptable-wrap"><table class="ptable"><thead><tr>{head}</tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table></div>', unsafe_allow_html=True)

    c_info, c_size, c_prev, c_page, c_next, c_dl = st.columns([3.2, 1.3, 1.0, 1.1, 1.0, 1.5])
    c_info.markdown(f'<div class="pager-info">{page * size + 1}–{min((page + 1) * size, total)} of {total}</div>',
                    unsafe_allow_html=True)
    c_size.selectbox("Rows", [10, 25, 50, 100], key=size_key, label_visibility="collapsed",
                     index=[10, 25, 50, 100].index(size) if size in (10, 25, 50, 100) else 0)
    if c_prev.button("Previous", key=f"{key}_prev", disabled=page == 0, use_container_width=True):
        st.session_state[page_key] = page - 1
        st.rerun()
    c_page.markdown(f'<div class="pager-page">Page {page + 1} of {pages}</div>', unsafe_allow_html=True)
    if c_next.button("Next", key=f"{key}_next", disabled=page >= pages - 1, use_container_width=True):
        st.session_state[page_key] = page + 1
        st.rerun()
    if download_name:
        c_dl.download_button("Download CSV", df.to_csv(index=False).encode("utf-8"), file_name=f"{download_name}.csv",
                             mime="text/csv", key=f"{key}_dl", use_container_width=True)


# ---------------------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------------------
def kpi_card(label, value, target=None, flag=None, note=None, progress=None, target_pct=None, unit=None,
             risk_text="Below target", ok_text="On target"):
    """KPI card: label, big value, optional progress bar (0-100) with a target marker, and a status line.

    target: shown as "Target: ..."; note: a plain context line; flag: "ok" / "risk" colours the top edge
    and adds the status text.
    """
    top = {"ok": BRAND_BLUE, "risk": INK}.get(flag, LINE)
    unit_html = f'<span class="kpi-unit">{unit}</span>' if unit else ""
    bar = ""
    if progress is not None:
        fill = INK if flag == "risk" else BRAND_BLUE
        marker = (f'<div class="kpi-bar-target" style="left:{max(0, min(100, target_pct))}%"></div>'
                  if target_pct is not None else "")
        bar = (f'<div class="kpi-bar"><div class="kpi-bar-fill" style="width:{max(0, min(100, progress)):.1f}%;'
               f'background:{fill}"></div>{marker}</div>')
    lines = []
    if note:
        lines.append(f"<div class='kpi-target'>{note}</div>")
    if target:
        status = ""
        if flag == "ok":
            status = f" · <span class='kpi-flag-ok'>{ok_text}</span>"
        elif flag == "risk":
            status = f" · <span class='kpi-flag-risk'>{risk_text}</span>"
        lines.append(f"<div class='kpi-target'>Target: {target}{status}</div>")
    elif flag == "risk":
        lines.append(f"<div class='kpi-target kpi-flag-risk'>{risk_text}</div>")
    st.markdown(
        f'<div class="kpi-card" style="--kpi-top:{top}"><div><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}{unit_html}</div>{bar}</div><div>{"".join(lines)}</div></div>',
        unsafe_allow_html=True,
    )


def page_header(eyebrow, title):
    st.markdown(f'<div class="page-eyebrow">{eyebrow}</div><div class="page-title">{title}</div>',
                unsafe_allow_html=True)


def panel_title(text, note=None):
    st.markdown(f'<div class="panel-title">{text}</div>', unsafe_allow_html=True)
    if note:
        st.markdown(f'<div class="panel-note">{note}</div>', unsafe_allow_html=True)


_SYMBOLS = re.compile(r"^[▲●✓◎▦⇄\s]+")


def chip(title, body, kind="watch"):
    title = _SYMBOLS.sub("", title)
    st.markdown(f'<div class="chip chip-{kind}"><span class="chip-title">{title}.</span> {body}</div>',
                unsafe_allow_html=True)


def logo_img(width=170):
    b64 = logo_b64()
    if not b64:
        return '<div class="sb-eyebrow">Inkomoko Rwanda</div>'
    return f'<img src="data:image/png;base64,{b64}" width="{width}" alt="Inkomoko" />'


def render_logo(width=130):
    st.markdown(f'<div style="margin: 0.1rem 0 0.4rem 0;">{logo_img(width)}</div>', unsafe_allow_html=True)


def footer(source=None):
    right = f"Source: {html.escape(source)}" if source else ""
    st.markdown(f'<div class="app-footer"><span>Inkomoko Rwanda, People &amp; Culture</span>'
                f'<span>{right}</span></div>', unsafe_allow_html=True)


FINDING_KIND = {  # label, colour square
    "risk": ("High", INK),
    "watch": ("Medium", WATCH),
    "ok": ("For information", OK),
}


def findings_grid(items):
    """Findings as a report table: number, finding, recommended action, priority."""
    counts = {k: sum(1 for *_, kind in items if kind == k) for k in FINDING_KIND}
    parts = [f"<b>{counts[k]}</b> {FINDING_KIND[k][0].lower()} priority" if k != "ok"
             else f"<b>{counts[k]}</b> for information" for k in FINDING_KIND if counts[k]]
    st.markdown(f'<div class="fsummary"><b>{len(items)}</b> findings: {", ".join(parts)}.</div>',
                unsafe_allow_html=True)
    rows = []
    for i, (finding, rec, kind) in enumerate(items, 1):
        label, color = FINDING_KIND.get(kind, FINDING_KIND["watch"])
        rows.append(f'<tr><td class="fno">{i}</td><td class="ffind">{html.escape(finding)}</td>'
                    f'<td class="frec">{html.escape(rec)}</td>'
                    f'<td class="fpri"><span class="fsq" style="background:{color}"></span>{label}</td></tr>')
    st.markdown('<table class="ftable"><thead><tr><th>No.</th><th>Finding</th><th>Recommended action</th>'
                f'<th>Priority</th></tr></thead><tbody>{"".join(rows)}</tbody></table>', unsafe_allow_html=True)
