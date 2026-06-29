import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import io

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Academic Results Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── THEME & STYLES ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0f1117;
    border-right: 1px solid #1e2130;
}
section[data-testid="stSidebar"] * {
    color: #c9d1e0 !important;
}

/* Main background */
.stApp {
    background: #0a0d14;
    color: #e2e8f0;
}

/* Metric cards */
.metric-card {
    background: linear-gradient(135deg, #141824 0%, #1a2035 100%);
    border: 1px solid #252d42;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 12px;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    background: var(--accent);
    border-radius: 12px 0 0 12px;
}
.metric-card .label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6b7a99;
    margin-bottom: 6px;
}
.metric-card .value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 28px;
    font-weight: 600;
    color: #e2e8f0;
    line-height: 1;
}
.metric-card .sub {
    font-size: 12px;
    color: #4a5568;
    margin-top: 4px;
}

/* SGPA badge */
.sgpa-hero {
    background: linear-gradient(135deg, #1a1f35 0%, #0f1525 100%);
    border: 1px solid #2d3a5e;
    border-radius: 16px;
    padding: 32px;
    text-align: center;
    margin-bottom: 20px;
}
.sgpa-hero .sgpa-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 72px;
    font-weight: 700;
    color: #60a5fa;
    line-height: 1;
}
.sgpa-hero .sgpa-label {
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #4a5568;
    margin-top: 8px;
}
.sgpa-hero .sgpa-sub {
    font-size: 14px;
    color: #6b7a99;
    margin-top: 12px;
}

/* Grade pill */
.grade-pill {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 600;
}

/* Section headers */
.section-header {
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #4a5568;
    border-bottom: 1px solid #1e2130;
    padding-bottom: 8px;
    margin-bottom: 16px;
    margin-top: 24px;
}

/* Target card */
.target-card {
    background: linear-gradient(135deg, #1a2035, #141824);
    border: 1px solid #252d42;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
}
.target-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 48px;
    font-weight: 700;
    line-height: 1;
}
.target-label {
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #6b7a99;
    margin-top: 6px;
}

/* Dataframe overrides */
.dataframe-container {
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid #1e2130;
}

/* Upload zone */
.upload-hint {
    background: #141824;
    border: 1px dashed #2d3a5e;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
    color: #4a5568;
    font-size: 14px;
    margin-bottom: 16px;
}

/* Plotly chart background */
.js-plotly-plot .plotly .bg {
    fill: transparent !important;
}

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    background: #0f1117;
    border-bottom: 1px solid #1e2130;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #4a5568;
    border-radius: 6px 6px 0 0;
    padding: 8px 20px;
    font-size: 13px;
    font-weight: 500;
}
.stTabs [aria-selected="true"] {
    background: #141824 !important;
    color: #60a5fa !important;
    border-bottom: 2px solid #60a5fa !important;
}

button[kind="primary"] {
    background: #3b5bdb !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)

# ─── GRADE CONFIG ───────────────────────────────────────────────────────────────
GRADE_COLORS = {
    "O":   "#10b981",  # emerald
    "A+":  "#34d399",
    "A":   "#60a5fa",  # blue
    "B+":  "#a78bfa",  # violet
    "B":   "#f59e0b",  # amber
    "C":   "#f97316",  # orange
    "D":   "#ef4444",  # red
    "F":   "#dc2626",
    "AC":  "#4a5568",  # gray (audit)
}
GRADE_ORDER = ["O", "A+", "A", "B+", "B", "C", "D", "F", "AC"]

def grade_color(g):
    return GRADE_COLORS.get(str(g).strip(), "#6b7a99")

def sgpa_color(sgpa):
    if sgpa >= 9.0:   return "#10b981"
    elif sgpa >= 8.0: return "#60a5fa"
    elif sgpa >= 7.0: return "#f59e0b"
    elif sgpa >= 6.0: return "#f97316"
    else:             return "#ef4444"

# ─── DATA HELPERS ───────────────────────────────────────────────────────────────
def compute_sgpa(df):
    credit_df = df[df["Grade"] != "AC"]
    total_crd = credit_df["Tot. Crd"].sum()
    if total_crd == 0:
        return 0.0
    return round((credit_df["Credit Pts"].sum() / (total_crd * 10)) * 10, 2)

def enrich_df(df):
    df = df.copy()
    # Ensure Course Code is always string (mixed int/str causes Arrow errors)
    df["Course Code"] = df["Course Code"].astype(str)
    df["Missed Crd"] = df["Tot. Crd"] - df["Earn. Crd"]
    df["Tot. Pts"] = df["Tot. Crd"] * 10
    df["Grade Points"] = df.apply(
        lambda r: round(r["Credit Pts"] / r["Tot. Crd"], 1) if r["Tot. Crd"] > 0 else 0, axis=1
    )
    return df

def combine_sems(sem_data_dict, sem_list):
    frames = [sem_data_dict[s] for s in sem_list if s in sem_data_dict]
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)

def sem_label(s):
    year = (s - 1) // 2 + 1
    half = "Odd" if s % 2 == 1 else "Even"
    return f"Sem {s} (Y{year} {half})"

# ─── CHART HELPERS ──────────────────────────────────────────────────────────────
_BASE_AXIS = dict(gridcolor="#1e2130", linecolor="#252d42", tickfont=dict(color="#9aa5be"))

PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color="#9aa5be", size=12),
    margin=dict(l=10, r=10, t=36, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#9aa5be")),
    xaxis=_BASE_AXIS,
    yaxis=_BASE_AXIS,
)

def plot_layout(**overrides):
    """Return a PLOT_LAYOUT copy with safe per-key merging for xaxis/yaxis."""
    layout = dict(PLOT_LAYOUT)
    for key, val in overrides.items():
        if key in ("xaxis", "yaxis") and isinstance(val, dict):
            layout[key] = {**_BASE_AXIS, **val}
        else:
            layout[key] = val
    return layout

def sgpa_trend_chart(sgpa_list, labels):
    colors = [sgpa_color(s) for s in sgpa_list]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=labels, y=sgpa_list,
        mode="lines+markers+text",
        line=dict(color="#60a5fa", width=2.5, shape="spline"),
        marker=dict(size=10, color=colors, line=dict(color="#0a0d14", width=2)),
        text=[f"{s:.2f}" for s in sgpa_list],
        textposition="top center",
        textfont=dict(color="#e2e8f0", size=11, family="JetBrains Mono"),
        fill="tozeroy",
        fillcolor="rgba(96,165,250,0.07)",
        hovertemplate="<b>%{x}</b><br>SGPA: %{y:.2f}<extra></extra>"
    ))
    # 10-point reference
    fig.add_hline(y=10, line_dash="dot", line_color="#1e2130", annotation_text="Max 10.0", annotation_font_color="#4a5568")
    fig.update_layout(**plot_layout(
        title=dict(text="SGPA Trend Across Semesters", font=dict(color="#e2e8f0", size=14)),
        yaxis=dict(range=[0, 10.5], dtick=1),
        height=300,
    ))
    return fig

def grade_distribution_chart(df, title="Grade Distribution"):
    credit_df = df[df["Grade"] != "AC"]
    grade_counts = credit_df["Grade"].value_counts().reindex(
        [g for g in GRADE_ORDER if g != "AC"], fill_value=0
    ).reset_index()
    grade_counts.columns = ["Grade", "Count"]
    grade_counts = grade_counts[grade_counts["Count"] > 0]

    fig = go.Figure(go.Bar(
        x=grade_counts["Grade"],
        y=grade_counts["Count"],
        marker_color=[grade_color(g) for g in grade_counts["Grade"]],
        text=grade_counts["Count"],
        textposition="outside",
        textfont=dict(color="#e2e8f0", size=12),
        hovertemplate="<b>Grade %{x}</b><br>Subjects: %{y}<extra></extra>"
    ))
    fig.update_layout(**plot_layout(
        title=dict(text=title, font=dict(color="#e2e8f0", size=14)),
        yaxis=dict(title="Count"),
        height=280,
    ))
    return fig

def credit_pts_bar(df, title="Credit Points per Subject"):
    credit_df = df[df["Grade"] != "AC"].copy()
    short_name = credit_df["Course Name"].apply(lambda x: x[:28] + "…" if len(x) > 28 else x)
    fig = go.Figure(go.Bar(
        y=short_name,
        x=credit_df["Credit Pts"],
        orientation="h",
        marker_color=[grade_color(g) for g in credit_df["Grade"]],
        text=credit_df["Grade"],
        textposition="inside",
        textfont=dict(color="#0a0d14", size=10, family="JetBrains Mono"),
        customdata=credit_df[["Course Name", "Grade", "Tot. Crd"]],
        hovertemplate="<b>%{customdata[0]}</b><br>Grade: %{customdata[1]}<br>Credits: %{customdata[2]}<br>Pts: %{x}<extra></extra>"
    ))
    fig.update_layout(**plot_layout(
        title=dict(text=title, font=dict(color="#e2e8f0", size=14)),
        xaxis=dict(title="Credit Points"),
        height=max(240, len(credit_df) * 32),
    ))
    return fig

def radar_chart(sgpa_by_sem, labels):
    fig = go.Figure(go.Scatterpolar(
        r=sgpa_by_sem + [sgpa_by_sem[0]],
        theta=labels + [labels[0]],
        fill="toself",
        fillcolor="rgba(96,165,250,0.1)",
        line=dict(color="#60a5fa", width=2),
        marker=dict(size=6, color="#60a5fa"),
        hovertemplate="<b>%{theta}</b><br>SGPA: %{r:.2f}<extra></extra>"
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 10], gridcolor="#1e2130", tickfont=dict(color="#4a5568"), tickvals=[2,4,6,8,10]),
            angularaxis=dict(gridcolor="#1e2130", tickfont=dict(color="#9aa5be")),
        ),
        font=dict(family="Inter", color="#9aa5be"),
        margin=dict(l=40, r=40, t=40, b=40),
        height=320,
        title=dict(text="Performance Radar by Semester", font=dict(color="#e2e8f0", size=14)),
    )
    return fig

def cumulative_cgpa_chart(sgpa_list, labels):
    cgpa_running = []
    total_pts, total_crd = 0, 0
    # approximate: each sem contributes equally in SGPA
    for s in sgpa_list:
        total_pts += s
        total_crd += 1
        cgpa_running.append(round(total_pts / total_crd, 2))

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=labels, y=cgpa_running,
        mode="lines+markers",
        line=dict(color="#a78bfa", width=2.5, shape="spline"),
        marker=dict(size=8, color="#a78bfa", line=dict(color="#0a0d14", width=2)),
        fill="tozeroy",
        fillcolor="rgba(167,139,250,0.07)",
        hovertemplate="<b>%{x}</b><br>Cumulative GPA: %{y:.2f}<extra></extra>",
        name="Cumulative GPA"
    ))
    fig.add_trace(go.Scatter(
        x=labels, y=sgpa_list,
        mode="markers",
        marker=dict(size=6, color="#60a5fa", symbol="diamond"),
        hovertemplate="<b>%{x}</b><br>SGPA: %{y:.2f}<extra></extra>",
        name="Sem SGPA"
    ))
    fig.update_layout(**plot_layout(
        title=dict(text="Cumulative GPA Progression", font=dict(color="#e2e8f0", size=14)),
        yaxis=dict(range=[0, 10.5]),
        height=280,
    ))
    return fig

def course_type_pie(df, title="Course Type Breakdown"):
    credit_df = df[df["Grade"] != "AC"]
    type_map = {"TH": "Theory", "PR": "Practical", "TW": "Term Work", "TW+PR": "TW+PR", "TUT": "Tutorial", "TW+OR": "TW+OR"}
    types = credit_df["Co. Type"].map(lambda x: type_map.get(x, x))
    counts = types.value_counts()
    fig = go.Figure(go.Pie(
        labels=counts.index,
        values=counts.values,
        hole=0.55,
        marker_colors=["#60a5fa", "#a78bfa", "#10b981", "#f59e0b", "#f97316", "#ef4444"],
        textinfo="label+percent",
        textfont=dict(color="#e2e8f0", size=11),
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>"
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#9aa5be"),
        margin=dict(l=10, r=10, t=36, b=10),
        title=dict(text=title, font=dict(color="#e2e8f0", size=14)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#9aa5be")),
        height=280,
    )
    return fig

def sem_comparison_chart(sgpa_dict):
    labels = list(sgpa_dict.keys())
    values = list(sgpa_dict.values())
    colors = [sgpa_color(v) for v in values]
    fig = go.Figure(go.Bar(
        x=labels, y=values,
        marker_color=colors,
        text=[f"{v:.2f}" for v in values],
        textposition="outside",
        textfont=dict(color="#e2e8f0", size=12, family="JetBrains Mono"),
        hovertemplate="<b>%{x}</b><br>SGPA: %{y:.2f}<extra></extra>"
    ))
    fig.add_hline(y=np.mean(values), line_dash="dash", line_color="#4a5568",
                  annotation_text=f"Avg {np.mean(values):.2f}", annotation_font_color="#9aa5be")
    fig.update_layout(**plot_layout(
        title=dict(text="SGPA by Semester", font=dict(color="#e2e8f0", size=14)),
        yaxis=dict(range=[0, 10.5]),
        height=300,
    ))
    return fig

def target_gauge(current, target_sem_needed, target):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=target_sem_needed,
        number={"font": {"color": "#e2e8f0", "family": "JetBrains Mono", "size": 40}, "suffix": ""},
        gauge={
            "axis": {"range": [0, 10], "tickfont": {"color": "#9aa5be"}, "tickcolor": "#4a5568"},
            "bar": {"color": "#60a5fa", "thickness": 0.25},
            "bgcolor": "#141824",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 6], "color": "#1a0a0a"},
                {"range": [6, 7], "color": "#1a1200"},
                {"range": [7, 8], "color": "#0a1a0a"},
                {"range": [8, 9], "color": "#0a0f1a"},
                {"range": [9, 10], "color": "#100a1a"},
            ],
            "threshold": {
                "line": {"color": "#a78bfa", "width": 3},
                "thickness": 0.75,
                "value": target
            }
        },
        domain={"x": [0, 1], "y": [0, 1]},
        title={"text": "Required SGPA in Final Sem", "font": {"color": "#9aa5be", "size": 12}}
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter"),
        height=260,
        margin=dict(l=20, r=20, t=20, b=20),
    )
    return fig

# ─── STYLED TABLE ───────────────────────────────────────────────────────────────
def styled_table(df):
    display = df[df["Grade"] != "AC"].copy()
    def color_grade(val):
        c = grade_color(val)
        return f"background-color: {c}22; color: {c}; font-weight: 600; font-family: 'JetBrains Mono', monospace; border-radius: 4px; padding: 2px 6px;"
    def color_pts(val):
        if val >= 9: return "color: #10b981; font-weight: 600;"
        elif val >= 8: return "color: #60a5fa; font-weight: 600;"
        elif val >= 7: return "color: #a78bfa;"
        elif val >= 6: return "color: #f59e0b;"
        else: return "color: #ef4444;"
    return (display.style
            .map(color_grade, subset=["Grade"])
            .map(color_pts, subset=["Grade Points"])
            .set_properties(**{"background-color": "#141824", "color": "#c9d1e0"})
            .hide(axis="index"))

# ─── SESSION STATE ──────────────────────────────────────────────────────────────
if "sem_data" not in st.session_state:
    st.session_state.sem_data = {}

# ─── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎓 Dashboard")
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    st.markdown("**Upload Semester CSVs**")
    st.caption("Upload one CSV per semester. Files must follow the standard format.")

    uploaded = st.file_uploader(
        "Drop CSV files here",
        type="csv",
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    if uploaded:
        for f in uploaded:
            name = f.name.lower().replace(".csv", "")
            # parse sem number from filename like sem1, sem_1, semester1, s1
            import re
            m = re.search(r"(\d+)", name)
            if m:
                sem_num = int(m.group(1))
                try:
                    df = pd.read_csv(f)
                    df = enrich_df(df)
                    st.session_state.sem_data[sem_num] = df
                except Exception as e:
                    st.error(f"Error reading {f.name}: {e}")

    if st.session_state.sem_data:
        loaded = sorted(st.session_state.sem_data.keys())
        st.markdown(f"<div style='margin-top:12px;margin-bottom:4px;font-size:11px;color:#4a5568;text-transform:uppercase;letter-spacing:.08em;font-weight:600'>Loaded Semesters</div>", unsafe_allow_html=True)
        cols = st.columns(4)
        for i, s in enumerate(loaded):
            sgpa = compute_sgpa(st.session_state.sem_data[s])
            col = cols[i % 4]
            c = sgpa_color(sgpa)
            col.markdown(f"<div style='background:#141824;border:1px solid #1e2130;border-radius:8px;padding:8px 4px;text-align:center;margin-bottom:6px'><div style='font-family:JetBrains Mono;font-size:11px;color:{c};font-weight:700'>{sgpa}</div><div style='font-size:9px;color:#4a5568'>S{s}</div></div>", unsafe_allow_html=True)

        if st.button("🗑 Clear All Data", width='stretch'):
            st.session_state.sem_data = {}
            st.rerun()
    else:
        st.markdown("""
        <div style='margin-top:16px;padding:16px;background:#141824;border:1px dashed #252d42;border-radius:10px;text-align:center;color:#4a5568;font-size:13px'>
        Upload your <code style='color:#60a5fa'>sem1.csv</code>, <code style='color:#60a5fa'>sem2.csv</code> … files above to get started.
        </div>
        """, unsafe_allow_html=True)

# ─── MAIN ───────────────────────────────────────────────────────────────────────
if not st.session_state.sem_data:
    st.markdown("""
    <div style='text-align:center;padding:80px 20px'>
        <div style='font-size:64px;margin-bottom:16px'>🎓</div>
        <div style='font-size:28px;font-weight:700;color:#e2e8f0;margin-bottom:8px'>Academic Results Dashboard</div>
        <div style='font-size:15px;color:#4a5568;max-width:480px;margin:0 auto'>
            Upload your semester CSV files from the sidebar to view your SGPA, grade breakdowns, trends, and target calculator.
        </div>
        <div style='margin-top:32px;display:flex;justify-content:center;gap:24px;flex-wrap:wrap'>
            <div style='background:#141824;border:1px solid #1e2130;border-radius:10px;padding:16px 24px;text-align:center'>
                <div style='font-size:20px'>📊</div><div style='font-size:12px;color:#6b7a99;margin-top:4px'>SGPA Trends</div>
            </div>
            <div style='background:#141824;border:1px solid #1e2130;border-radius:10px;padding:16px 24px;text-align:center'>
                <div style='font-size:20px'>🎯</div><div style='font-size:12px;color:#6b7a99;margin-top:4px'>Target Calculator</div>
            </div>
            <div style='background:#141824;border:1px solid #1e2130;border-radius:10px;padding:16px 24px;text-align:center'>
                <div style='font-size:20px'>📈</div><div style='font-size:12px;color:#6b7a99;margin-top:4px'>Grade Analysis</div>
            </div>
            <div style='background:#141824;border:1px solid #1e2130;border-radius:10px;padding:16px 24px;text-align:center'>
                <div style='font-size:20px'>📋</div><div style='font-size:12px;color:#6b7a99;margin-top:4px'>Detailed Results</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

sem_data = st.session_state.sem_data
loaded_sems = sorted(sem_data.keys())
all_df = combine_sems(sem_data, loaded_sems)
sgpa_by_sem = {s: compute_sgpa(sem_data[s]) for s in loaded_sems}
sem_labels = [f"Sem {s}" for s in loaded_sems]
sgpa_values = [sgpa_by_sem[s] for s in loaded_sems]
overall_sgpa = compute_sgpa(all_df)

# ─── TABS ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview", "📅 Semester View", "📆 Year View", "🎯 Target Calculator", "📋 Full Results"
])

# ════════════════════════════════════════════════════════════════════════════════
# TAB 1 — OVERVIEW
# ════════════════════════════════════════════════════════════════════════════════
with tab1:
    # SGPA Hero
    c_sgpa = sgpa_color(overall_sgpa)
    total_crd = all_df[all_df["Grade"] != "AC"]["Tot. Crd"].sum()
    earned_crd = all_df[all_df["Grade"] != "AC"]["Earn. Crd"].sum()
    total_subj = len(all_df[all_df["Grade"] != "AC"])
    best_sem = max(sgpa_by_sem, key=sgpa_by_sem.get)
    worst_sem = min(sgpa_by_sem, key=sgpa_by_sem.get)

    st.markdown(f"""
    <div class="sgpa-hero">
        <div class="sgpa-num" style="color:{c_sgpa}">{overall_sgpa:.2f}</div>
        <div class="sgpa-label">Overall SGPA — {len(loaded_sems)} Semester{"s" if len(loaded_sems)>1 else ""} Loaded</div>
        <div class="sgpa-sub">{total_crd} total credits · {total_subj} courses · Best: Sem {best_sem} ({sgpa_by_sem[best_sem]:.2f})</div>
    </div>
    """, unsafe_allow_html=True)

    # Key metrics row
    col1, col2, col3, col4, col5 = st.columns(5)
    metrics = [
        (col1, "#60a5fa", "Total Credits", str(int(total_crd)), "earned"),
        (col2, "#10b981", "Credit Points", str(int(all_df[all_df["Grade"]!="AC"]["Credit Pts"].sum())), "accumulated"),
        (col3, "#a78bfa", "Best Semester", f"Sem {best_sem}", f"SGPA {sgpa_by_sem[best_sem]:.2f}"),
        (col4, "#f59e0b", "Courses Taken", str(total_subj), "excl. audit"),
        (col5, "#f97316", "Semesters", str(len(loaded_sems)), "loaded"),
    ]
    for col, accent, label, val, sub in metrics:
        with col:
            st.markdown(f"""
            <div class="metric-card" style="--accent:{accent}">
                <div class="label">{label}</div>
                <div class="value">{val}</div>
                <div class="sub">{sub}</div>
            </div>
            """, unsafe_allow_html=True)

    # Charts row 1
    c1, c2 = st.columns([3, 2])
    with c1:
        st.plotly_chart(sgpa_trend_chart(sgpa_values, sem_labels), width='stretch')
    with c2:
        if len(loaded_sems) >= 3:
            st.plotly_chart(radar_chart(sgpa_values, sem_labels), width='stretch')
        else:
            st.plotly_chart(grade_distribution_chart(all_df, "Overall Grade Distribution"), width='stretch')

    # Charts row 2
    c3, c4 = st.columns([2, 3])
    with c3:
        st.plotly_chart(course_type_pie(all_df, "Course Type Mix"), width='stretch')
    with c4:
        st.plotly_chart(sem_comparison_chart(sgpa_by_sem), width='stretch')

    # Cumulative
    if len(loaded_sems) >= 2:
        st.plotly_chart(cumulative_cgpa_chart(sgpa_values, sem_labels), width='stretch')

# ════════════════════════════════════════════════════════════════════════════════
# TAB 2 — SEMESTER VIEW
# ════════════════════════════════════════════════════════════════════════════════
with tab2:
    sem_choice = st.selectbox(
        "Select Semester",
        options=loaded_sems,
        format_func=lambda s: f"Semester {s}  —  SGPA {sgpa_by_sem[s]:.2f}",
    )

    df_sem = sem_data[sem_choice]
    sgpa = sgpa_by_sem[sem_choice]
    c = sgpa_color(sgpa)

    # Header stats
    credit_df = df_sem[df_sem["Grade"] != "AC"]
    s_total_crd = int(credit_df["Tot. Crd"].sum())
    s_credit_pts = int(credit_df["Credit Pts"].sum())
    s_max_pts = s_total_crd * 10
    s_missed = int(credit_df["Missed Crd"].sum()) if "Missed Crd" in credit_df else 0

    col_a, col_b = st.columns([1, 3])
    with col_a:
        st.markdown(f"""
        <div class="sgpa-hero" style="padding:24px">
            <div class="sgpa-num" style="font-size:52px;color:{c}">{sgpa:.2f}</div>
            <div class="sgpa-label">Semester {sem_choice} SGPA</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(f"""
        <div class="metric-card" style="--accent:#60a5fa"><div class="label">Credits</div><div class="value">{s_total_crd}</div></div>
        <div class="metric-card" style="--accent:#10b981"><div class="label">Credit Pts / Max</div><div class="value" style="font-size:20px">{s_credit_pts} / {s_max_pts}</div></div>
        """, unsafe_allow_html=True)
        # Efficiency bar
        pct = (s_credit_pts / s_max_pts * 100) if s_max_pts > 0 else 0
        st.markdown(f"""
        <div style="background:#141824;border:1px solid #1e2130;border-radius:10px;padding:16px;margin-top:4px">
            <div style="font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:#4a5568;margin-bottom:8px">Score Efficiency</div>
            <div style="background:#0a0d14;border-radius:20px;height:8px;overflow:hidden">
                <div style="background:linear-gradient(90deg,#60a5fa,#a78bfa);width:{pct:.1f}%;height:100%;border-radius:20px"></div>
            </div>
            <div style="font-family:'JetBrains Mono';font-size:18px;color:#e2e8f0;margin-top:8px">{pct:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)

    with col_b:
        st.plotly_chart(credit_pts_bar(df_sem, f"Semester {sem_choice} — Credit Points by Subject"), width='stretch')

    # Grade dist + course type
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(grade_distribution_chart(df_sem, f"Semester {sem_choice} — Grade Distribution"), width='stretch')
    with c2:
        st.plotly_chart(course_type_pie(df_sem, f"Semester {sem_choice} — Course Types"), width='stretch')

    # Table
    st.markdown('<div class="section-header">Course Details</div>', unsafe_allow_html=True)
    st.dataframe(
        styled_table(df_sem),
        width='stretch',
        hide_index=True,
    )

    # Audit courses
    audit = df_sem[df_sem["Grade"] == "AC"]
    if not audit.empty:
        with st.expander(f"🏷 Audit Courses ({len(audit)})"):
            st.dataframe(audit[["Course Code", "Course Name", "Co. Type", "Grade"]], width='stretch', hide_index=True)

# ════════════════════════════════════════════════════════════════════════════════
# TAB 3 — YEAR VIEW
# ════════════════════════════════════════════════════════════════════════════════
with tab3:
    # Determine available years from loaded sems
    available_years = sorted(set((s - 1) // 2 + 1 for s in loaded_sems))

    year_choice = st.selectbox(
        "Select Year",
        options=available_years,
        format_func=lambda y: f"Year {y}  (Sem {(y-1)*2+1} & {(y-1)*2+2})"
    )

    y_sems = [(year_choice - 1) * 2 + 1, (year_choice - 1) * 2 + 2]
    y_available = [s for s in y_sems if s in sem_data]
    df_year = combine_sems(sem_data, y_available)

    if df_year.empty:
        st.warning("No data available for this year.")
    else:
        year_sgpa = compute_sgpa(df_year)
        c = sgpa_color(year_sgpa)
        credit_df_y = df_year[df_year["Grade"] != "AC"]

        col_a, col_b, col_c = st.columns([1, 1, 2])
        with col_a:
            st.markdown(f"""
            <div class="sgpa-hero" style="padding:24px">
                <div class="sgpa-num" style="font-size:52px;color:{c}">{year_sgpa:.2f}</div>
                <div class="sgpa-label">Year {year_choice} SGPA</div>
            </div>
            """, unsafe_allow_html=True)

        with col_b:
            for s in y_available:
                s_sgpa = sgpa_by_sem[s]
                sc = sgpa_color(s_sgpa)
                st.markdown(f"""
                <div class="metric-card" style="--accent:{sc}">
                    <div class="label">Semester {s}</div>
                    <div class="value" style="font-size:22px">{s_sgpa:.2f}</div>
                    <div class="sub">{int(sem_data[s][sem_data[s]["Grade"]!="AC"]["Tot. Crd"].sum())} credits</div>
                </div>
                """, unsafe_allow_html=True)

        with col_c:
            st.plotly_chart(credit_pts_bar(df_year, f"Year {year_choice} — Credit Points by Subject"), width='stretch')

        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(grade_distribution_chart(df_year, f"Year {year_choice} — Grade Distribution"), width='stretch')
        with c2:
            st.plotly_chart(course_type_pie(df_year, f"Year {year_choice} — Course Types"), width='stretch')

        # Sem breakdown in year
        if len(y_available) == 2:
            st.markdown('<div class="section-header">Semester Comparison within Year</div>', unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            for i, s in enumerate(y_available):
                with [c1, c2][i]:
                    st.markdown(f"**Semester {s}**")
                    st.dataframe(styled_table(sem_data[s]), width='stretch', hide_index=True)

# ════════════════════════════════════════════════════════════════════════════════
# TAB 4 — TARGET CALCULATOR
# ════════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("### 🎯 Target SGPA Calculator")
    st.markdown("<div style='color:#6b7a99;font-size:14px;margin-bottom:24px'>Find out what SGPA you need in an upcoming semester to hit your overall target.</div>", unsafe_allow_html=True)

    max_sem = max(loaded_sems)
    next_sems = [s for s in range(1, 9) if s > max_sem]

    col1, col2 = st.columns(2)
    with col1:
        if next_sems:
            target_sem = st.selectbox(
                "I want to calculate target for…",
                options=next_sems,
                format_func=lambda s: f"Semester {s}"
            )
        else:
            st.info("All 8 semesters loaded — nothing to project!")
            target_sem = None

    with col2:
        target_overall = st.slider(
            "My desired overall SGPA is…",
            min_value=6.0, max_value=10.0, value=9.0, step=0.05,
            format="%.2f"
        )

    if target_sem:
        # Compute current performance up to loaded sems
        all_credit_pts = all_df[all_df["Grade"] != "AC"]["Credit Pts"].sum()
        all_total_crd = all_df[all_df["Grade"] != "AC"]["Tot. Crd"].sum()
        current_sgpa_val = round((all_credit_pts / (all_total_crd * 10)) * 10, 2) if all_total_crd > 0 else 0

        # Formula: target = target_overall - (sgpa_so_far - target_overall) but weighted by sems
        # More accurate: target = 2*target - current (mirrors the notebook logic)
        needed = round(2 * target_overall - current_sgpa_val, 2)

        col_a, col_b, col_c = st.columns(3)
        with col_a:
            cur_c = sgpa_color(current_sgpa_val)
            st.markdown(f"""
            <div class="target-card">
                <div class="target-value" style="color:{cur_c}">{current_sgpa_val:.2f}</div>
                <div class="target-label">Current Overall SGPA</div>
                <div style="font-size:12px;color:#4a5568;margin-top:4px">Over {len(loaded_sems)} sem(s)</div>
            </div>
            """, unsafe_allow_html=True)
        with col_b:
            tgt_c = sgpa_color(target_overall)
            st.markdown(f"""
            <div class="target-card">
                <div class="target-value" style="color:{tgt_c}">{target_overall:.2f}</div>
                <div class="target-label">Target Overall SGPA</div>
                <div style="font-size:12px;color:#4a5568;margin-top:4px">Your goal</div>
            </div>
            """, unsafe_allow_html=True)
        with col_c:
            if needed > 10:
                need_c, note = "#ef4444", "⚠ Not achievable"
            elif needed < 0:
                need_c, note = "#10b981", "✓ Already achieved!"
            else:
                need_c, note = sgpa_color(needed), f"in Sem {target_sem}"
            st.markdown(f"""
            <div class="target-card" style="border-color:#3b5bdb">
                <div class="target-value" style="color:{need_c}">{max(0, needed):.2f}</div>
                <div class="target-label">Required SGPA</div>
                <div style="font-size:12px;color:{need_c};margin-top:4px">{note}</div>
            </div>
            """, unsafe_allow_html=True)

        # Gauge
        st.plotly_chart(target_gauge(current_sgpa_val, max(0, min(10, needed)), target_overall), width='stretch')

        # Insight message
        if needed > 10:
            st.error(f"🚫 An SGPA of {needed:.2f} is not possible (max is 10.0). Consider adjusting your target or adding more semesters.")
        elif needed <= 0:
            st.success(f"🎉 You've already surpassed your target of {target_overall:.2f}! Your current SGPA is {current_sgpa_val:.2f}.")
        elif needed >= 9.5:
            st.warning(f"⚡ You need a very high SGPA of **{needed:.2f}** in Semester {target_sem}. Aim for all O/A+ grades.")
        elif needed >= 8.0:
            st.info(f"📘 You need an SGPA of **{needed:.2f}** in Semester {target_sem}. Solid performance needed — mostly A and above.")
        else:
            st.success(f"✅ You need an SGPA of **{needed:.2f}** in Semester {target_sem}. Well within reach with consistent effort.")

        # What-if: scan different targets
        st.markdown('<div class="section-header" style="margin-top:24px">What-If Analysis — Required SGPA for Different Targets</div>', unsafe_allow_html=True)
        targets = [7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0]
        neededs = [round(2 * t - current_sgpa_val, 2) for t in targets]
        colors_whatif = [sgpa_color(min(10, max(0, n))) if n <= 10 else "#ef4444" for n in neededs]

        fig_wi = go.Figure(go.Bar(
            x=[f"{t:.1f}" for t in targets],
            y=[min(10, max(0, n)) for n in neededs],
            marker_color=colors_whatif,
            text=[f"{n:.2f}" if n <= 10 else "N/A" for n in neededs],
            textposition="outside",
            textfont=dict(color="#e2e8f0", family="JetBrains Mono", size=11),
            hovertemplate="<b>Target: %{x}</b><br>Need: %{text}<extra></extra>"
        ))
        fig_wi.add_hline(y=10, line_dash="dot", line_color="#ef4444", annotation_text="Max 10", annotation_font_color="#ef4444")
        fig_wi.add_hline(y=current_sgpa_val, line_dash="dash", line_color="#a78bfa",
                         annotation_text=f"Current {current_sgpa_val:.2f}", annotation_font_color="#a78bfa")
        fig_wi.update_layout(**plot_layout(
            title=dict(text=f"Required Sem {target_sem} SGPA to Hit Each Overall Target", font=dict(color="#e2e8f0", size=14)),
            xaxis=dict(title="Overall Target SGPA"),
            yaxis=dict(range=[0, 11], title="Required SGPA"),
            height=300,
        ))
        st.plotly_chart(fig_wi, width='stretch')

# ════════════════════════════════════════════════════════════════════════════════
# TAB 5 — FULL RESULTS TABLE
# ════════════════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown("### 📋 Full Academic Record")

    view_mode = st.radio("View by", ["All Semesters", "Individual Semester"], horizontal=True)

    if view_mode == "All Semesters":
        # Add semester column
        frames = []
        for s in loaded_sems:
            d = sem_data[s].copy()
            d.insert(0, "Semester", f"Sem {s}")
            frames.append(d)
        full = pd.concat(frames, ignore_index=True)

        col_filter, col_type = st.columns(2)
        with col_filter:
            grade_filter = st.multiselect("Filter by Grade", options=sorted(full["Grade"].unique()), default=None)
        with col_type:
            type_filter = st.multiselect("Filter by Course Type", options=sorted(full["Co. Type"].unique()), default=None)

        display = full.copy()
        if grade_filter:
            display = display[display["Grade"].isin(grade_filter)]
        if type_filter:
            display = display[display["Co. Type"].isin(type_filter)]

        # Summary row
        credit_display = display[display["Grade"] != "AC"]
        st.markdown(f"""
        <div style="display:flex;gap:16px;margin-bottom:16px;flex-wrap:wrap">
            <div style="background:#141824;border:1px solid #1e2130;border-radius:8px;padding:12px 20px">
                <div style="font-size:11px;color:#4a5568;text-transform:uppercase;letter-spacing:.08em">Showing</div>
                <div style="font-family:'JetBrains Mono';color:#e2e8f0;font-size:16px">{len(display)} courses</div>
            </div>
            <div style="background:#141824;border:1px solid #1e2130;border-radius:8px;padding:12px 20px">
                <div style="font-size:11px;color:#4a5568;text-transform:uppercase;letter-spacing:.08em">Total Credits</div>
                <div style="font-family:'JetBrains Mono';color:#e2e8f0;font-size:16px">{int(credit_display["Tot. Crd"].sum())}</div>
            </div>
            <div style="background:#141824;border:1px solid #1e2130;border-radius:8px;padding:12px 20px">
                <div style="font-size:11px;color:#4a5568;text-transform:uppercase;letter-spacing:.08em">Credit Points</div>
                <div style="font-family:'JetBrains Mono';color:#60a5fa;font-size:16px">{int(credit_display["Credit Pts"].sum())}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.dataframe(
            display.style
                .map(lambda v: f"color:{grade_color(v)};font-weight:600;font-family:'JetBrains Mono',monospace", subset=["Grade"])
                .set_properties(**{"background-color": "#141824", "color": "#c9d1e0"}),
            width='stretch',
            hide_index=True,
            height=500,
        )

        # Download
        csv_buf = io.StringIO()
        display.to_csv(csv_buf, index=False)
        st.download_button(
            "⬇ Download Filtered Results as CSV",
            data=csv_buf.getvalue(),
            file_name="academic_results.csv",
            mime="text/csv",
        )

    else:
        sem_choice2 = st.selectbox(
            "Select Semester",
            options=loaded_sems,
            format_func=lambda s: f"Semester {s}  —  SGPA {sgpa_by_sem[s]:.2f}",
            key="full_sem_select"
        )
        st.dataframe(styled_table(sem_data[sem_choice2]), width='stretch', hide_index=True, height=400)

        audit2 = sem_data[sem_choice2][sem_data[sem_choice2]["Grade"] == "AC"]
        if not audit2.empty:
            with st.expander("Audit Courses"):
                st.dataframe(audit2[["Course Code", "Course Name", "Co. Type", "Grade"]], width='stretch', hide_index=True)