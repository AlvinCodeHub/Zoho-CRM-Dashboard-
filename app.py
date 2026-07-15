import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from datetime import datetime
from zoho_api import get_projects

st.set_page_config(page_title="Zoho Projects Dashboard", layout="wide", page_icon="📊")

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0f1117;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #161b27 !important;
    border-right: 1px solid #1e2535;
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #a0aec0 !important;
}

/* Hide default streamlit header */
#MainMenu, footer, header { visibility: hidden; }

/* Top header bar */
.dashboard-header {
    background: linear-gradient(135deg, #1a237e 0%, #0d47a1 50%, #01579b 100%);
    border-radius: 16px;
    padding: 28px 32px;
    margin-bottom: 24px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 8px 32px rgba(13, 71, 161, 0.4);
}
.dashboard-header h1 {
    color: #ffffff;
    font-size: 26px;
    font-weight: 700;
    margin: 0;
    letter-spacing: -0.5px;
}
.dashboard-header p {
    color: #90caf9;
    font-size: 13px;
    margin: 4px 0 0 0;
}
.header-badge {
    background: rgba(255,255,255,0.15);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 24px;
    padding: 8px 18px;
    color: #ffffff;
    font-size: 13px;
    font-weight: 500;
}

/* Metric cards */
.metric-card {
    background: #161b27;
    border: 1px solid #1e2535;
    border-radius: 14px;
    padding: 22px 24px;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s, box-shadow 0.2s;
}
.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0,0,0,0.3);
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: 14px 14px 0 0;
}
.metric-card.blue::before   { background: linear-gradient(90deg, #2196f3, #42a5f5); }
.metric-card.green::before  { background: linear-gradient(90deg, #00c853, #69f0ae); }
.metric-card.orange::before { background: linear-gradient(90deg, #ff6d00, #ffab40); }
.metric-card.red::before    { background: linear-gradient(90deg, #d50000, #ff5252); }
.metric-card.purple::before { background: linear-gradient(90deg, #aa00ff, #e040fb); }
.metric-card.teal::before   { background: linear-gradient(90deg, #00bcd4, #80deea); }

.metric-label {
    color: #718096;
    font-size: 12px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 10px;
}
.metric-value {
    color: #f7fafc;
    font-size: 32px;
    font-weight: 700;
    line-height: 1;
    margin-bottom: 6px;
}
.metric-sub {
    color: #4a5568;
    font-size: 12px;
}
.metric-icon {
    position: absolute;
    top: 20px; right: 20px;
    font-size: 28px;
    opacity: 0.15;
}

/* Progress bar */
.progress-container {
    background: #161b27;
    border: 1px solid #1e2535;
    border-radius: 14px;
    padding: 22px 24px;
    margin-bottom: 16px;
}
.progress-title {
    color: #a0aec0;
    font-size: 12px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 14px;
}
.progress-label {
    display: flex;
    justify-content: space-between;
    color: #e2e8f0;
    font-size: 14px;
    font-weight: 500;
    margin-bottom: 8px;
}
.progress-bar-track {
    background: #1e2535;
    border-radius: 8px;
    height: 10px;
    overflow: hidden;
    margin-bottom: 16px;
}
.progress-bar-fill {
    height: 100%;
    border-radius: 8px;
    background: linear-gradient(90deg, #2196f3, #42a5f5);
    transition: width 0.5s ease;
}
.progress-bar-fill.green  { background: linear-gradient(90deg, #00c853, #69f0ae); }
.progress-bar-fill.orange { background: linear-gradient(90deg, #ff6d00, #ffab40); }
.progress-bar-fill.red    { background: linear-gradient(90deg, #d50000, #ff5252); }

/* Info card */
.info-card {
    background: #161b27;
    border: 1px solid #1e2535;
    border-radius: 14px;
    padding: 22px 24px;
}
.info-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0;
    border-bottom: 1px solid #1e2535;
}
.info-row:last-child { border-bottom: none; }
.info-key {
    color: #718096;
    font-size: 13px;
}
.info-val {
    color: #e2e8f0;
    font-size: 13px;
    font-weight: 500;
}

/* Status badge */
.badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
}
.badge-active   { background: rgba(0,200,83,0.15);  color: #00c853; border: 1px solid rgba(0,200,83,0.3); }
.badge-inactive { background: rgba(255,82,82,0.15); color: #ff5252; border: 1px solid rgba(255,82,82,0.3); }

/* Section title */
.section-title {
    color: #718096;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin: 28px 0 14px 0;
}

/* Planned vs Actual card */
.pva-card {
    background: #161b27;
    border: 1px solid #1e2535;
    border-radius: 14px;
    padding: 22px 24px;
}
.pva-row {
    margin-bottom: 18px;
}
.pva-labels {
    display: flex;
    justify-content: space-between;
    margin-bottom: 6px;
}
.pva-name  { color: #e2e8f0; font-size: 13px; font-weight: 500; }
.pva-vals  { color: #718096; font-size: 12px; }
.pva-track {
    background: #1e2535;
    border-radius: 6px;
    height: 8px;
    position: relative;
    margin-bottom: 4px;
}
.pva-planned {
    height: 100%;
    border-radius: 6px;
    background: rgba(100,149,237,0.35);
    border: 1px dashed #6495ed;
    position: absolute; top: 0; left: 0;
}
.pva-actual {
    height: 100%;
    border-radius: 6px;
    position: absolute; top: 0; left: 0;
}
.pva-actual.green  { background: linear-gradient(90deg,#00c853,#69f0ae); }
.pva-actual.blue   { background: linear-gradient(90deg,#2196f3,#42a5f5); }
.pva-actual.orange { background: linear-gradient(90deg,#ff6d00,#ffab40); }
.pva-actual.red    { background: linear-gradient(90deg,#d50000,#ff5252); }

.variance-pill {
    display:inline-block; padding:3px 10px;
    border-radius:20px; font-size:11px; font-weight:600;
}
.v-ahead  { background:rgba(0,200,83,0.15);  color:#00c853; border:1px solid rgba(0,200,83,0.3); }
.v-behind { background:rgba(239,85,59,0.15); color:#EF553B; border:1px solid rgba(239,85,59,0.3); }
.v-on     { background:rgba(33,150,243,0.15);color:#2196f3; border:1px solid rgba(33,150,243,0.3); }

.timeline-card {
    background: #161b27;
    border: 1px solid #1e2535;
    border-radius: 14px;
    padding: 22px 24px;
}
.tl-row {
    display:flex; justify-content:space-between;
    align-items:center; padding:8px 0;
    border-bottom:1px solid #1e2535;
}
.tl-row:last-child { border-bottom:none; }
.tl-key { color:#718096; font-size:13px; }
.tl-val { color:#e2e8f0; font-size:13px; font-weight:600; }

/* All projects table */
.project-row {
    background: #161b27;
    border: 1px solid #1e2535;
    border-radius: 12px;
    padding: 16px 20px;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.project-row-name {
    color: #e2e8f0;
    font-size: 14px;
    font-weight: 600;
}
.project-row-meta {
    color: #718096;
    font-size: 12px;
    margin-top: 3px;
}
</style>
""", unsafe_allow_html=True)

# ── Data ──────────────────────────────────────────────────────────────────────
try:
    data = get_projects()
except Exception as e:
    st.error(f"Failed to fetch projects: {e}")
    st.stop()

projects = data.get("projects", [])
if not projects:
    st.warning("No projects found.")
    st.stop()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📊 Zoho Dashboard")
    st.markdown("---")
    project_names = [p["name"].strip() for p in projects]
    selected_name = st.selectbox("Select Project", project_names)
    st.markdown("---")
    st.markdown(f"**{len(projects)}** projects found")
    st.markdown("<br>", unsafe_allow_html=True)
    st.caption("Data refreshes every 60s")

project = next(p for p in projects if p["name"].strip() == selected_name)

# ── Extract fields ────────────────────────────────────────────────────────────
progress     = int(project["project_percent"])
open_tasks   = project["task_count"]["open"]
closed_tasks = project["task_count"]["closed"]
total_tasks  = open_tasks + closed_tasks
open_bugs    = project["bug_count"]["open"]
closed_bugs  = project["bug_count"]["closed"]
total_bugs   = open_bugs + closed_bugs
status       = project["custom_status_name"]
start_date   = project["start_date"]
end_date     = project["end_date"]
owner        = project["owner_name"]
billing      = project["billing_status"]
currency     = project["currency"]
key          = project["key"]
open_ms      = project["milestone_count"]["open"]
closed_ms    = project["milestone_count"]["closed"]

task_completion = round((closed_tasks / total_tasks * 100) if total_tasks > 0 else 0)
bug_rate        = round((open_bugs / total_bugs * 100) if total_bugs > 0 else 0)

# ── Planned vs Actual calculations ───────────────────────────────────────────
def parse_date(d): return datetime.strptime(d, "%m-%d-%Y")

start_dt   = parse_date(start_date)
end_dt     = parse_date(end_date)
today      = datetime.today()
total_days = max((end_dt - start_dt).days, 1)
elapsed    = max(min((today - start_dt).days, total_days), 0)
remaining  = max((end_dt - today).days, 0)

planned_progress  = round((elapsed / total_days) * 100)
actual_progress   = progress
schedule_variance = actual_progress - planned_progress  # +ve = ahead, -ve = behind

# Planned task/bug/milestone completions based on timeline ratio
plan_ratio          = elapsed / total_days
planned_tasks_done  = round(total_tasks * plan_ratio)
planned_bugs_closed = round(total_bugs  * plan_ratio)
total_ms            = int(open_ms) + int(closed_ms)
planned_ms_closed   = round(total_ms * plan_ratio)

if schedule_variance > 5:
    variance_label, variance_class = f"+{schedule_variance}% Ahead", "v-ahead"
elif schedule_variance < -5:
    variance_label, variance_class = f"{schedule_variance}% Behind", "v-behind"
else:
    variance_label, variance_class = "On Track", "v-on"

def progress_color(val):
    if val >= 70: return "green"
    if val >= 40: return "blue"
    if val >= 20: return "orange"
    return "red"

# ── Header ────────────────────────────────────────────────────────────────────
badge_class = "badge-active" if status.lower() == "active" else "badge-inactive"
st.markdown(f"""
<div class="dashboard-header">
    <div>
        <h1>📊 {selected_name}</h1>
        <p>🔑 {key} &nbsp;•&nbsp; 👤 {owner} &nbsp;•&nbsp; 📅 {start_date} → {end_date}</p>
    </div>
    <div class="header-badge"><span class="badge {badge_class}">{status}</span> &nbsp; {billing} · {currency}</div>
</div>
""", unsafe_allow_html=True)

# ── Metric Cards Row ──────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Overview</div>', unsafe_allow_html=True)
c1, c2, c3, c4, c5, c6 = st.columns(6)

cards = [
    (c1, "blue",   "⚙️", "Progress",       f"{progress}%",    "Overall completion"),
    (c2, "green",  "✅", "Tasks Done",      closed_tasks,      f"of {total_tasks} total"),
    (c3, "orange", "⏳", "Open Tasks",      open_tasks,        f"{task_completion}% done"),
    (c4, "red",    "🐛", "Open Bugs",       open_bugs,         f"{closed_bugs} resolved"),
    (c5, "purple", "🏁", "Milestones",      open_ms,           f"{closed_ms} closed"),
    (c6, "teal",   "📋", "Total Tasks",     total_tasks,       f"{closed_tasks} completed"),
]

for col, color, icon, label, value, sub in cards:
    with col:
        st.markdown(f"""
        <div class="metric-card {color}">
            <div class="metric-icon">{icon}</div>
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-sub">{sub}</div>
        </div>
        """, unsafe_allow_html=True)

# ── Planned vs Actual Section ─────────────────────────────────────────────────
st.markdown('<div class="section-title">Planned vs Actual</div>', unsafe_allow_html=True)

pva_col1, pva_col2, pva_col3, pva_col4 = st.columns(4)

def variance_card(col, color, icon, label, planned, actual, unit=""):
    diff = actual - planned
    sign = "+" if diff >= 0 else ""
    with col:
        st.markdown(f"""
        <div class="metric-card {color}">
            <div class="metric-icon">{icon}</div>
            <div class="metric-label">{label}</div>
            <div class="metric-value">{actual}{unit}</div>
            <div class="metric-sub">Planned: {planned}{unit} &nbsp;|&nbsp;
                <span style="color:{'#00c853' if diff>=0 else '#EF553B'}">{sign}{diff}{unit}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

variance_card(pva_col1, "blue",   "⚙️", "Progress",         planned_progress,  actual_progress,   "%")
variance_card(pva_col2, "green",  "✅", "Tasks Completed",  planned_tasks_done, closed_tasks,      "")
variance_card(pva_col3, "orange", "🐛", "Bugs Resolved",    planned_bugs_closed, closed_bugs,      "")
variance_card(pva_col4, "purple", "🏁", "Milestones Closed", planned_ms_closed,  int(closed_ms),   "")

st.markdown("<br>", unsafe_allow_html=True)

# Dual progress bars + timeline
pva_left, pva_right = st.columns([3, 2])

with pva_left:
    def pva_bar(label, planned_val, actual_val):
        ac = progress_color(actual_val)
        return f"""
        <div class="pva-row">
            <div class="pva-labels">
                <span class="pva-name">{label}</span>
                <span class="pva-vals">Planned: {planned_val}% &nbsp;·&nbsp; Actual: {actual_val}%
                    &nbsp;<span class="variance-pill {variance_class}">{variance_label}</span>
                </span>
            </div>
            <div class="pva-track">
                <div class="pva-planned" style="width:{planned_val}%"></div>
                <div class="pva-actual {ac}"  style="width:{actual_val}%"></div>
            </div>
        </div>"""

    task_plan_pct   = round((planned_tasks_done / total_tasks  * 100) if total_tasks  > 0 else 0)
    bug_plan_pct    = round((planned_bugs_closed / total_bugs  * 100) if total_bugs   > 0 else 0)
    ms_plan_pct     = round((planned_ms_closed   / total_ms    * 100) if total_ms     > 0 else 0)
    ms_actual_pct   = round((int(closed_ms)       / total_ms   * 100) if total_ms     > 0 else 0)

    html  = '<div class="pva-card">'
    html += '<div class="progress-title" style="margin-bottom:18px">📊 Planned <span style="color:#718096;font-weight:400">(dashed)</span> vs Actual <span style="color:#718096;font-weight:400">(solid)</span></div>'
    html += pva_bar("Project Progress",       planned_progress, actual_progress)
    html += pva_bar("Task Completion Rate",   task_plan_pct,    task_completion)
    html += pva_bar("Bug Resolution Rate",    bug_plan_pct,     round((closed_bugs/total_bugs*100) if total_bugs>0 else 0))
    html += pva_bar("Milestone Completion",   ms_plan_pct,      ms_actual_pct)
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

with pva_right:
    elapsed_pct   = round((elapsed / total_days) * 100)
    remaining_pct = 100 - elapsed_pct
    st.markdown(f"""
    <div class="timeline-card">
        <div class="progress-title" style="margin-bottom:14px">📅 Timeline Status</div>
        <div class="tl-row"><span class="tl-key">Start Date</span>     <span class="tl-val">{start_date}</span></div>
        <div class="tl-row"><span class="tl-key">End Date</span>       <span class="tl-val">{end_date}</span></div>
        <div class="tl-row"><span class="tl-key">Total Duration</span> <span class="tl-val">{total_days} days</span></div>
        <div class="tl-row"><span class="tl-key">Days Elapsed</span>   <span class="tl-val">{elapsed} days ({elapsed_pct}%)</span></div>
        <div class="tl-row"><span class="tl-key">Days Remaining</span> <span class="tl-val">{remaining} days ({remaining_pct}%)</span></div>
        <div class="tl-row"><span class="tl-key">Schedule Status</span><span class="tl-val"><span class="variance-pill {variance_class}">{variance_label}</span></span></div>
        <div class="tl-row"><span class="tl-key">Planned Progress</span><span class="tl-val">{planned_progress}%</span></div>
        <div class="tl-row"><span class="tl-key">Actual Progress</span> <span class="tl-val">{actual_progress}%</span></div>
    </div>
    """, unsafe_allow_html=True)

# ── Progress Bars + Project Info ──────────────────────────────────────────────
st.markdown('<div class="section-title">Progress & Details</div>', unsafe_allow_html=True)
left, right = st.columns([3, 2])

with left:
    pc = progress_color(progress)
    tc = progress_color(task_completion)
    bc = "green" if bug_rate < 30 else ("orange" if bug_rate < 60 else "red")

    bars = [
        ("Overall Project Progress", progress, pc),
        ("Task Completion Rate",     task_completion, tc),
        ("Bug Open Rate",            bug_rate, bc),
    ]
    html = '<div class="progress-container"><div class="progress-title">Key Indicators</div>'
    for label, val, color in bars:
        html += f"""
        <div class="progress-label"><span>{label}</span><span>{val}%</span></div>
        <div class="progress-bar-track">
            <div class="progress-bar-fill {color}" style="width:{val}%"></div>
        </div>"""
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

with right:
    st.markdown(f"""
    <div class="info-card">
        <div class="info-row"><span class="info-key">Project Key</span><span class="info-val">{key}</span></div>
        <div class="info-row"><span class="info-key">Owner</span><span class="info-val">{owner}</span></div>
        <div class="info-row"><span class="info-key">Status</span><span class="info-val"><span class="badge {badge_class}">{status}</span></span></div>
        <div class="info-row"><span class="info-key">Billing</span><span class="info-val">{billing}</span></div>
        <div class="info-row"><span class="info-key">Currency</span><span class="info-val">{currency}</span></div>
        <div class="info-row"><span class="info-key">Start Date</span><span class="info-val">{start_date}</span></div>
        <div class="info-row"><span class="info-key">End Date</span><span class="info-val">{end_date}</span></div>
    </div>
    """, unsafe_allow_html=True)

# ── Charts ────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Analytics</div>', unsafe_allow_html=True)
ch1, ch2, ch3 = st.columns(3)

chart_bg    = "#161b27"
chart_paper = "#161b27"
font_color  = "#a0aec0"
grid_color  = "#1e2535"

with ch1:
    fig = px.pie(
        pd.DataFrame({"Status": ["Open", "Closed"], "Count": [open_tasks, closed_tasks]}),
        names="Status", values="Count", title="Task Distribution", hole=0.55,
        color="Status", color_discrete_map={"Open": "#EF553B", "Closed": "#00CC96"}
    )
    fig.update_layout(
        paper_bgcolor=chart_paper, plot_bgcolor=chart_bg,
        font_color=font_color, margin=dict(t=40, b=10, l=10, r=10),
        legend=dict(font=dict(color=font_color)),
        title_font=dict(color="#e2e8f0", size=14)
    )
    st.plotly_chart(fig, use_container_width=True)

with ch2:
    fig2 = px.pie(
        pd.DataFrame({"Status": ["Open", "Closed"], "Count": [open_bugs, closed_bugs]}),
        names="Status", values="Count", title="Bug Distribution", hole=0.55,
        color="Status", color_discrete_map={"Open": "#ff6d00", "Closed": "#2196f3"}
    )
    fig2.update_layout(
        paper_bgcolor=chart_paper, plot_bgcolor=chart_bg,
        font_color=font_color, margin=dict(t=40, b=10, l=10, r=10),
        legend=dict(font=dict(color=font_color)),
        title_font=dict(color="#e2e8f0", size=14)
    )
    st.plotly_chart(fig2, use_container_width=True)

with ch3:
    categories   = ["Tasks", "Bugs", "Milestones"]
    planned_vals = [planned_tasks_done, planned_bugs_closed, planned_ms_closed]
    actual_vals  = [closed_tasks, closed_bugs, int(closed_ms)]

    fig3 = go.Figure([
        go.Bar(name="Planned", x=categories, y=planned_vals,
               marker_color="rgba(100,149,237,0.5)",
               marker_line=dict(color="#6495ed", width=1),
               marker_pattern=dict(shape="/", fgcolor="#6495ed"),
               text=planned_vals, textposition="outside", textfont=dict(color=font_color)),
        go.Bar(name="Actual",  x=categories, y=actual_vals,
               marker_color=["#00CC96", "#2196f3", "#e040fb"],
               text=actual_vals, textposition="outside", textfont=dict(color=font_color)),
    ])
    fig3.update_layout(
        title="Planned vs Actual", title_font=dict(color="#e2e8f0", size=14),
        barmode="group", paper_bgcolor=chart_paper, plot_bgcolor=chart_bg,
        font_color=font_color, margin=dict(t=40, b=10, l=10, r=10),
        xaxis=dict(showgrid=False, color=font_color),
        yaxis=dict(gridcolor=grid_color, color=font_color),
        legend=dict(font=dict(color=font_color))
    )
    st.plotly_chart(fig3, use_container_width=True)

# ── All Projects Summary Table ────────────────────────────────────────────────
st.markdown('<div class="section-title">All Projects</div>', unsafe_allow_html=True)

for p in projects:
    pname  = p["name"].strip()
    ppct   = int(p["project_percent"])
    ptasks = p["task_count"]["open"]
    pstat  = p["custom_status_name"]
    pend   = p["end_date"]
    pc     = progress_color(ppct)
    badge  = "badge-active" if pstat.lower() == "active" else "badge-inactive"
    bar_w  = ppct

    st.markdown(f"""
    <div class="project-row">
        <div style="flex:2">
            <div class="project-row-name">{pname}</div>
            <div class="project-row-meta">Due: {pend} &nbsp;·&nbsp; Open Tasks: {ptasks}</div>
        </div>
        <div style="flex:2; padding: 0 20px;">
            <div style="display:flex; justify-content:space-between; color:#718096; font-size:12px; margin-bottom:5px;">
                <span>Progress</span><span>{ppct}%</span>
            </div>
            <div class="progress-bar-track" style="margin-bottom:0">
                <div class="progress-bar-fill {pc}" style="width:{bar_w}%"></div>
            </div>
        </div>
        <div style="flex:1; text-align:right;">
            <span class="badge {badge}">{pstat}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
