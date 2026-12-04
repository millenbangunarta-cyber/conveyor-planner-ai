import streamlit as st
import pandas as pd
import plotly.express as px
import sqlalchemy as sa
from sqlalchemy import text
from datetime import date, datetime, time, timedelta

# Shared chart palette: every Plotly visual follows the same green design system.
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = ["#176B45", "#279B63", "#72BD68", "#C9F36A", "#A8DAB5"]
px.defaults.color_continuous_scale = ["#E7F7EA", "#72BD68", "#176B45"]

# =========================================================
# CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="PT EQUALINDO MAKMUR ALAM SEJAHTERA",
    page_icon="logo.png",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# CUSTOM STYLE — BOTANICAL INDUSTRIAL / CREATIVE CONTROL ROOM
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');
:root {
  --forest:#123d2b; --forest2:#1d6242; --leaf:#2da66b; --lime:#c9f36a;
  --mint:#dff8e8; --paper:#f2fbf4; --ink:#173a2b; --muted:#71877a;
  --line:rgba(35,104,66,.13); --white:rgba(255,255,255,.88);
  --shadow:0 16px 42px rgba(24,82,49,.09);
}
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp {
  color:var(--ink); background-color:#f0faf2;
  background-image:
    radial-gradient(ellipse at 5% 0%,rgba(178,241,190,.72),transparent 31%),
    radial-gradient(ellipse at 96% 13%,rgba(209,250,139,.48),transparent 27%),
    radial-gradient(ellipse at 65% 92%,rgba(185,235,210,.48),transparent 34%),
    linear-gradient(132deg,#f5fcf5 0%,#e6f7e9 43%,#f7fcf4 100%);
  background-attachment:fixed;
}
/* subtle technical grid gives the background more depth */
[data-testid="stMain"] { background-image:linear-gradient(rgba(38,115,70,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(38,115,70,.025) 1px,transparent 1px); background-size:34px 34px; }
[data-testid="stMain"] .block-container { animation:riseIn .65s cubic-bezier(.2,.75,.25,1) both; }
@keyframes riseIn { from {opacity:0} to {opacity:1} }
@keyframes softGlow { 0%,100% {opacity:.55;transform:scale(1)} 50% {opacity:.9;transform:scale(1.04)} }
.block-container { max-width:1680px; padding-top:1.25rem; padding-bottom:3.2rem; }
[data-testid="stHeader"] { background:rgba(242,251,244,.68); backdrop-filter:blur(18px); }
[data-testid="stToolbar"] { right:1.3rem; }
/* SIDEBAR — deep botanical green with luminous active navigation */
[data-testid="stSidebar"] {
  background:radial-gradient(circle at 0% 0%,rgba(201,243,106,.2),transparent 31%),radial-gradient(circle at 100% 78%,rgba(45,166,107,.22),transparent 30%),linear-gradient(165deg,#102e22 0%,#174b32 52%,#0d2b20 100%);
  border-right:1px solid rgba(255,255,255,.12); box-shadow:8px 0 35px rgba(14,61,37,.08);
}
[data-testid="stSidebar"] > div:first-child { padding:1.15rem .85rem 1rem; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
[data-testid="stSidebar"] label { color:#e2f5e8 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] > label { color:#9bc8a9 !important;font-size:.65rem;font-weight:800;letter-spacing:.19em;text-transform:uppercase;margin:.8rem 0 .6rem; }
[data-testid="stSidebar"] [role="radiogroup"] { gap:.38rem; }
[data-testid="stSidebar"] [role="radiogroup"] > label { position:relative;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.055);border-radius:13px;padding:.62rem .75rem;transition:all .24s ease; }
[data-testid="stSidebar"] [role="radiogroup"] > label:hover { background:rgba(201,243,106,.12);border-color:rgba(201,243,106,.28);transform:translateX(4px); }
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) { background:linear-gradient(105deg,rgba(201,243,106,.24),rgba(45,166,107,.13));border-color:rgba(201,243,106,.48);box-shadow:inset 3px 0 0 var(--lime),0 8px 22px rgba(0,0,0,.16); }
[data-testid="stSidebar"] [role="radiogroup"] > label p { font-size:.86rem;font-weight:700; }
[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.13); }
/* HERO — cinematic forest gradient with graphic rings */
.header-banner {
  position:relative;isolation:isolate;overflow:hidden;min-height:236px;padding:32px 38px;border-radius:28px;
  display:flex;align-items:center;gap:28px;background-color:#174b32;
  background-image:linear-gradient(112deg,rgba(10,45,29,.94) 0%,rgba(24,100,61,.83) 57%,rgba(105,174,91,.55) 100%);
  background-size:cover;background-position:center;border:1px solid rgba(255,255,255,.4);
  box-shadow:0 24px 58px rgba(21,82,47,.2),inset 0 1px 0 rgba(255,255,255,.18);
}
.header-banner:before { content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,rgba(7,37,24,.55),transparent 78%); }
.header-banner:after { content:"";position:absolute;z-index:-1;width:420px;height:420px;right:-76px;top:-245px;border:1px solid rgba(222,255,191,.4);border-radius:50%;box-shadow:0 0 0 22px rgba(222,255,191,.07),0 0 0 52px rgba(222,255,191,.055),0 0 0 86px rgba(222,255,191,.035),0 0 70px rgba(201,243,106,.18);animation:softGlow 8s ease-in-out infinite; }
.header-banner img { width:122px;height:122px;object-fit:contain;flex:0 0 auto;filter:drop-shadow(0 12px 22px rgba(0,0,0,.3)); }
.header-text { position:relative;z-index:1; }
.header-kicker { display:inline-flex;align-items:center;gap:9px;color:#d7ff9c;font-size:.66rem;font-weight:800;letter-spacing:.21em;margin-bottom:.8rem; }
.header-kicker:before { content:"";width:25px;height:3px;border-radius:9px;background:var(--lime);box-shadow:0 0 14px rgba(201,243,106,.8); }
.header-text h1 { color:#fff;font-family:'Space Grotesk',sans-serif;font-size:clamp(1.9rem,3.7vw,3rem);font-weight:700;letter-spacing:-.06em;line-height:.99;margin:0;text-shadow:0 5px 24px rgba(0,0,0,.16); }
.header-text p { color:#d1e9d7;font-size:.72rem;letter-spacing:.17em;font-weight:700;margin:.85rem 0 0; }
/* headings and type */
h1,h2,h3 { font-family:'Space Grotesk',sans-serif;color:#17442e;letter-spacing:-.045em; }
h2 { font-size:1.62rem !important;font-weight:700 !important;margin-top:.8rem !important; }
h3 { font-size:1.12rem !important;font-weight:700 !important; }
p,.stCaption { color:#687f70; }
[data-testid="stMarkdownContainer"] h2 { padding-bottom:.42rem;border-bottom:1px solid rgba(39,132,78,.12); }
/* KPI — floating glass cards with vivid green edge */
[data-testid="stMetric"] { background:linear-gradient(145deg,rgba(255,255,255,.96),rgba(231,249,235,.9));padding:18px 20px;border:1px solid rgba(255,255,255,.95);border-radius:20px;box-shadow:var(--shadow),inset 0 1px 0 #fff;backdrop-filter:blur(14px);transition:transform .25s ease,box-shadow .25s ease; }
[data-testid="stMetricLabel"] { color:#718a78 !important;font-size:.75rem !important;font-weight:800 !important; }
[data-testid="stMetricValue"] { color:#16442d !important;font-family:'Space Grotesk',sans-serif;font-weight:700; }
.kpi { position:relative;overflow:hidden;min-height:112px;padding:20px 22px;background:linear-gradient(145deg,rgba(255,255,255,.97),rgba(232,249,235,.93));border:1px solid rgba(255,255,255,.95);border-left:5px solid #55bb78;border-radius:20px;box-shadow:var(--shadow),inset 0 1px 0 #fff;transition:transform .25s ease,box-shadow .25s ease; }
.kpi:before { content:"";position:absolute;width:120px;height:120px;right:-40px;top:-56px;border-radius:50%;background:radial-gradient(circle,rgba(201,243,106,.38),rgba(201,243,106,0) 70%); }
.kpi:after { content:"";position:absolute;width:78px;height:78px;right:-25px;bottom:-48px;border:1px solid rgba(45,166,107,.18);border-radius:50%;box-shadow:0 0 0 12px rgba(45,166,107,.035); }
[data-testid="stMetric"]:hover,.kpi:hover { transform:translateY(-5px);box-shadow:0 22px 45px rgba(24,82,49,.15); }
.kpi-label { color:#728779;font-size:10px;font-weight:850;letter-spacing:.14em;text-transform:uppercase; }
.kpi-value { position:relative;z-index:1;color:#17442e;font-family:'Space Grotesk',sans-serif;font-size:31px;line-height:1.2;font-weight:700;margin-top:9px; }
/* panels, tabs and tables */
[data-testid="stVerticalBlockBorderWrapper"] { border-radius:18px;border-color:rgba(48,133,78,.15);background:rgba(255,255,255,.48);box-shadow:0 8px 25px rgba(29,91,51,.035); }
[data-testid="stExpander"] { background:rgba(255,255,255,.78);border:1px solid rgba(48,133,78,.16);border-radius:15px; }
[data-testid="stTabs"] [data-baseweb="tab-list"] { gap:.42rem;border-bottom:1px solid rgba(48,133,78,.16); }
[data-testid="stTabs"] button[role="tab"] { border-radius:12px 12px 0 0;font-weight:800;color:#718779;padding:.7rem 1rem;transition:all .2s ease; }
[data-testid="stTabs"] button[role="tab"]:hover { color:#1d8c55;background:rgba(201,243,106,.13); }
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color:#197348;border-bottom:3px solid #59bc78; }
[data-testid="stDataFrame"],[data-testid="stTable"] { border:1px solid rgba(48,133,78,.16);border-radius:15px;overflow:hidden;background:rgba(255,255,255,.82); }
.stTextInput input,.stTextArea textarea,.stNumberInput input,.stDateInput input,.stTimeInput input { border-radius:12px !important;background:rgba(255,255,255,.92) !important;border-color:#d4ead9 !important; }
[data-baseweb="select"] > div { border-radius:12px !important;border-color:#d4ead9 !important;background:rgba(255,255,255,.94) !important; }
.stButton > button,.stFormSubmitButton > button,.stDownloadButton > button { border-radius:12px;border:1px solid #278a59;font-weight:800;background:linear-gradient(115deg,#19734a 0%,#35a96b 58%,#79c66b 100%);color:#fff;box-shadow:0 8px 20px rgba(39,139,91,.2);transition:all .24s cubic-bezier(.2,.8,.2,1); }
.stButton > button:hover,.stFormSubmitButton > button:hover,.stDownloadButton > button:hover { transform:translateY(-2px);border-color:#247d50;color:#fff;box-shadow:0 13px 27px rgba(39,139,91,.29); }
.stAlert { border-radius:14px; }
[data-testid="stPlotlyChart"] { background:rgba(255,255,255,.88);border:1px solid rgba(48,133,78,.15);border-radius:20px;padding:10px;box-shadow:0 12px 30px rgba(31,82,54,.06); }
hr { border-color:rgba(48,133,78,.14); }
footer { visibility:hidden; }

/* ======================================================
   GLOBAL DESIGN SYSTEM 4.4 — ONE CONSISTENT EXPERIENCE
   All Streamlit pages, dialogs, widgets and data surfaces
   ====================================================== */
:root {
  --bg-a:#e8f7e9; --bg-b:#d7f0dc; --bg-c:#f4fbf2;
  --surface:rgba(255,255,255,.76); --surface-strong:rgba(255,255,255,.94);
  --forest:#123d2b; --forest-2:#1d6242; --emerald:#279b63;
  --lime:#c9f36a; --mint:#dff8e8; --ink:#173a2b; --muted:#6c8575;
  --stroke:rgba(31,105,61,.15); --soft-shadow:0 14px 36px rgba(27,83,48,.085);
}
html, body, [data-testid="stAppViewContainer"], .stApp {
  background:linear-gradient(128deg,var(--bg-c) 0%,var(--bg-a) 38%,var(--bg-b) 72%,#eff9e9 100%) !important;
  color:var(--ink) !important;
}
[data-testid="stAppViewContainer"] { position:relative; }
[data-testid="stAppViewContainer"]:before {
  content:"";position:fixed;inset:0;z-index:0;pointer-events:none;
  background:radial-gradient(ellipse at 8% 7%,rgba(153,226,164,.30),transparent 29%),
             radial-gradient(ellipse at 92% 18%,rgba(201,243,106,.24),transparent 25%),
             radial-gradient(ellipse at 76% 88%,rgba(113,197,145,.19),transparent 32%),
             linear-gradient(rgba(26,105,59,.026) 1px,transparent 1px),
             linear-gradient(90deg,rgba(26,105,59,.026) 1px,transparent 1px);
  background-size:auto,auto,auto,36px 36px,36px 36px;
}
[data-testid="stHeader"] {background:rgba(239,249,239,.62)!important;backdrop-filter:blur(18px);}
[data-testid="stMain"], [data-testid="stMainBlockContainer"], section.main, .main {
  background:transparent !important;
}
[data-testid="stMain"] {position:relative;z-index:1;}
.block-container {position:relative;z-index:1;max-width:1680px;padding-top:1.35rem;}

/* Consistent forest navigation */
[data-testid="stSidebar"] {
  background:radial-gradient(circle at 10% 0%,rgba(201,243,106,.18),transparent 30%),
             radial-gradient(circle at 100% 82%,rgba(45,166,107,.20),transparent 34%),
             linear-gradient(160deg,#102f22 0%,#174b32 54%,#0d2a1e 100%) !important;
  border-right:1px solid rgba(255,255,255,.13)!important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
[data-testid="stSidebar"] label {color:#e5f4e8!important;}
[data-testid="stSidebar"] [role="radiogroup"] > label {background:rgba(255,255,255,.045)!important;border:1px solid rgba(255,255,255,.065)!important;border-radius:14px!important;}
[data-testid="stSidebar"] [role="radiogroup"] > label:hover {background:rgba(201,243,106,.13)!important;border-color:rgba(201,243,106,.35)!important;}
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) {background:linear-gradient(105deg,rgba(201,243,106,.24),rgba(45,166,107,.17))!important;border-color:rgba(201,243,106,.48)!important;box-shadow:inset 3px 0 0 var(--lime),0 8px 22px rgba(0,0,0,.16)!important;}
[data-testid="stSidebar"] [data-testid="stRadio"] > label {color:#a9d5b4!important;}

/* One shared panel language for every page */
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stExpander"],
[data-testid="stForm"],
[data-testid="stContainer"]:has(> [data-testid="stVerticalBlockBorderWrapper"]) {
  border-radius:20px!important;border-color:var(--stroke)!important;
  background:var(--surface)!important;box-shadow:var(--soft-shadow)!important;
  backdrop-filter:blur(12px);
}
[data-testid="stMetric"], .kpi {
  background:linear-gradient(145deg,rgba(255,255,255,.96),rgba(225,246,230,.91))!important;
  border:1px solid rgba(255,255,255,.95)!important;border-radius:20px!important;
  box-shadow:var(--soft-shadow),inset 0 1px 0 #fff!important;
}
[data-testid="stMetricValue"], .kpi-value {color:#17442e!important;}
[data-testid="stMetricLabel"], .kpi-label {color:#718779!important;}

/* Header uses the same forest-to-emerald palette as the rest of the app */
.header-banner {
  background-color:#174b32!important;
  background-image:linear-gradient(108deg,rgba(10,47,30,.94) 0%,rgba(22,92,55,.84) 58%,rgba(111,177,91,.58) 100%)!important;
  border:1px solid rgba(255,255,255,.55)!important;
  box-shadow:0 22px 52px rgba(21,82,47,.18),inset 0 1px 0 rgba(255,255,255,.2)!important;
}
.header-banner:before {background:linear-gradient(90deg,rgba(7,37,24,.45),transparent 82%)!important;}
.header-kicker {color:#d7ff9c!important;}
.header-text p {color:#d7eadb!important;}

/* Same typography and heading rhythm in every workspace */
h1,h2,h3,h4,[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,[data-testid="stMarkdownContainer"] h3 {
  color:#17442e!important;font-family:'Space Grotesk',sans-serif!important;
}
[data-testid="stMarkdownContainer"] h2 {border-bottom-color:rgba(39,132,78,.16)!important;}
[data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"] {color:#687f70;}

/* Unified inputs, dropdowns, date/time controls and buttons */
.stTextInput input,.stTextArea textarea,.stNumberInput input,
.stDateInput input,.stTimeInput input,.stMultiSelect [data-baseweb="select"] > div {
  background:rgba(255,255,255,.94)!important;border:1px solid #cfe6d4!important;
  border-radius:13px!important;color:#173a2b!important;
}
[data-baseweb="select"] > div {background:rgba(255,255,255,.94)!important;border-color:#cfe6d4!important;border-radius:13px!important;}
[data-baseweb="popover"], [data-testid="stPopover"] {border-radius:15px!important;box-shadow:0 18px 45px rgba(20,70,40,.16)!important;}
.stButton > button,.stFormSubmitButton > button,.stDownloadButton > button {
  border:1px solid #238353!important;border-radius:13px!important;
  background:linear-gradient(112deg,#176b45 0%,#279b63 62%,#72bd68 100%)!important;
  color:#fff!important;font-weight:800!important;box-shadow:0 8px 20px rgba(39,139,91,.20)!important;
  transition:transform .22s ease,box-shadow .22s ease,filter .22s ease!important;
}
.stButton > button:hover,.stFormSubmitButton > button:hover,.stDownloadButton > button:hover {
  transform:translateY(-2px)!important;filter:saturate(1.12)!important;
  box-shadow:0 14px 28px rgba(39,139,91,.28)!important;
}

/* Tabs, tables, dataframe, charts, alerts and dialogs share the same surfaces */
[data-testid="stTabs"] [data-baseweb="tab-list"] {background:rgba(255,255,255,.34);border-radius:14px 14px 0 0;padding:.25rem .35rem;}
[data-testid="stTabs"] button[role="tab"] {border-radius:11px 11px 0 0!important;color:#607b69!important;font-weight:750!important;}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {color:#176b45!important;border-bottom:3px solid #63b977!important;}
[data-testid="stDataFrame"], [data-testid="stTable"], [data-testid="stPlotlyChart"] {
  background:rgba(255,255,255,.84)!important;border:1px solid var(--stroke)!important;
  border-radius:18px!important;box-shadow:0 10px 28px rgba(31,82,54,.055)!important;overflow:hidden;
}
[data-testid="stAlert"] {border-radius:15px!important;border:1px solid var(--stroke)!important;}
[data-testid="stDialog"] > div, [role="dialog"] {border-radius:22px!important;}
[data-testid="stPopover"] > div {border-radius:16px!important;}
hr {border-color:rgba(48,133,78,.16)!important;}

@media (max-width:760px) {
 .block-container {padding-left:1rem;padding-right:1rem;}
 .header-banner {min-height:155px;padding:19px;gap:14px;border-radius:19px;}
 .header-banner img {width:70px;height:70px;}
 .header-text p {font-size:.58rem;letter-spacing:.09em;}
 .header-kicker {font-size:.53rem;letter-spacing:.1em;}
 .kpi-value {font-size:25px;}
}
/* SIDEBAR SIGNATURE 4.5 — premium navigation rail */
[data-testid="stSidebar"] {
  background:
    radial-gradient(ellipse at 16% 4%,rgba(201,243,106,.20),transparent 27%),
    radial-gradient(ellipse at 92% 38%,rgba(58,178,112,.17),transparent 30%),
    linear-gradient(158deg,#0b281c 0%,#123d2b 46%,#0a261b 100%)!important;
  border-right:1px solid rgba(215,255,220,.15)!important;
  box-shadow:12px 0 38px rgba(12,54,32,.12)!important;
}
[data-testid="stSidebar"] > div:first-child {padding:1.05rem .9rem 1.25rem!important;}
[data-testid="stSidebar"] [data-testid="stImage"] {
  display:flex;justify-content:center;align-items:center;
  margin:2px 0 5px;padding:15px 12px 10px;
  border-radius:23px;
  background:linear-gradient(145deg,rgba(255,255,255,.105),rgba(255,255,255,.025));
  border:1px solid rgba(220,255,224,.13);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.10),0 12px 28px rgba(0,0,0,.13);
}
[data-testid="stSidebar"] [data-testid="stImage"] img {
  max-height:104px!important;width:auto!important;max-width:100%!important;
  object-fit:contain;filter:drop-shadow(0 8px 15px rgba(0,0,0,.25));
}
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
  display:flex;align-items:center;color:#a9d5b4!important;
  font-size:.64rem!important;font-weight:900!important;letter-spacing:.2em!important;
  margin:1.35rem .35rem .7rem!important;text-transform:uppercase;
}
[data-testid="stSidebar"] [role="radiogroup"] {gap:.42rem!important;}
[data-testid="stSidebar"] [role="radiogroup"] > label {
  min-height:46px;display:flex;align-items:center;position:relative;
  padding:.58rem .75rem!important;margin:0!important;
  border-radius:13px!important;border:1px solid transparent!important;
  background:rgba(255,255,255,.035)!important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.025);
  transition:background .22s ease,border-color .22s ease,transform .22s ease,box-shadow .22s ease!important;
}
[data-testid="stSidebar"] [role="radiogroup"] > label > div:last-child {width:100%;}
[data-testid="stSidebar"] [role="radiogroup"] > label p {
  color:#dcefe1!important;font-size:.82rem!important;font-weight:650!important;
  letter-spacing:.005em;margin:0!important;line-height:1.35;
}
[data-testid="stSidebar"] [role="radiogroup"] > label:hover {
  transform:translateX(3px);background:rgba(201,243,106,.095)!important;
  border-color:rgba(201,243,106,.23)!important;
}
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) {
  background:linear-gradient(105deg,rgba(201,243,106,.22),rgba(48,165,102,.16))!important;
  border-color:rgba(201,243,106,.42)!important;
  box-shadow:inset 3px 0 0 #c9f36a,0 9px 22px rgba(0,0,0,.16)!important;
}
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) p {color:#efffdc!important;font-weight:850!important;}
/* icon-like markers for each navigation destination */
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(1) p:before {content:"▦";}
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(2) p:before {content:"⌘";}
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(3) p:before {content:"▣";}
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(4) p:before {content:"◷";}
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(5) p:before {content:"↗";}
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(6) p:before {content:"▤";}
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(7) p:before {content:"◉";}
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(8) p:before {content:"⌁";}
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(9) p:before {content:"▧";}
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(10) p:before {content:"✧";}
[data-testid="stSidebar"] [role="radiogroup"] > label:nth-child(11) p:before {content:"▥";}
[data-testid="stSidebar"] [role="radiogroup"] > label p:before {
  display:inline-flex;align-items:center;justify-content:center;
  width:25px;height:25px;margin-right:11px;border-radius:8px;
  color:#c9f36a;background:rgba(201,243,106,.10);
  font-size:14px;font-weight:900;vertical-align:middle;
}
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) p:before {
  color:#173b28;background:#c9f36a;box-shadow:0 3px 12px rgba(201,243,106,.2);
}
[data-testid="stSidebar"] hr {border-color:rgba(222,255,226,.13)!important;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {line-height:1.45;}
[data-testid="stSidebar"]::-webkit-scrollbar {width:6px;}
[data-testid="stSidebar"]::-webkit-scrollbar-thumb {background:rgba(201,243,106,.28);border-radius:8px;}

/* FIX: keep sidebar navigation vertically scrollable on desktop and mobile */
[data-testid="stSidebar"] {
  height:100vh!important; max-height:100vh!important; overflow:hidden!important;
}
[data-testid="stSidebar"] > div:first-child {
  height:100vh!important; max-height:100vh!important; min-height:0!important;
  overflow-y:auto!important; overflow-x:hidden!important;
  overscroll-behavior:contain; scrollbar-width:thin;
  scrollbar-color:rgba(201,243,106,.42) rgba(255,255,255,.05);
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"],
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
  min-height:0!important; overflow:visible!important;
}
[data-testid="stSidebar"] > div:first-child::-webkit-scrollbar {width:6px;}
[data-testid="stSidebar"] > div:first-child::-webkit-scrollbar-track {background:rgba(255,255,255,.04);border-radius:8px;}
[data-testid="stSidebar"] > div:first-child::-webkit-scrollbar-thumb {background:rgba(201,243,106,.42);border-radius:8px;}
@media (max-width:760px) {
}
@media (prefers-reduced-motion:reduce) {
 *,*::before,*::after {animation-duration:.01ms!important;transition-duration:.01ms!important;}
}

/* FULL-WIDTH MAIN CANVAS — do not override Streamlit's app-shell flex sizing.
   Streamlit must own the sidebar open/close width calculation. */
[data-testid="stMain"] .block-container,
section.main .block-container,
.block-container {
  width:100%!important;
  max-width:none!important;
  margin-left:0!important;
  margin-right:0!important;
  box-sizing:border-box!important;
}
@media (min-width:761px) {
  [data-testid="stMain"] .block-container,
  section.main .block-container,
  .block-container {
    padding-left:clamp(1.25rem,2.4vw,2.75rem)!important;
    padding-right:clamp(1.25rem,2.4vw,2.75rem)!important;
  }
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# DATABASE CONNECTION
@st.cache_resource
def get_engine():
    database_url = st.secrets.get("DATABASE_URL")

    if not database_url:
        st.error("DATABASE_URL belum diatur pada Streamlit Secrets.")
        st.stop()

    return sa.create_engine(
        database_url,
        pool_pre_ping=True,
        pool_recycle=300
    )


engine = get_engine()


def run_sql(query, params=None):
    with engine.begin() as conn:
        return conn.execute(text(query), params or {})


def read_sql(query, params=None):
    with engine.connect() as conn:
        return pd.read_sql_query(text(query), conn, params=params or {})


# =========================================================
# DATABASE INITIALIZATION
# Safe migration: no DROP TABLE / DELETE
# =========================================================

def initialize_database():

    statements = [

        # Use a dedicated sequence name to avoid collision with an orphaned
        # plant_master_id_seq left behind by an earlier/partial DB setup.
        """
        CREATE SEQUENCE IF NOT EXISTS plant_master_id_seq_fix
        """,

        """
        CREATE TABLE IF NOT EXISTS plant_master (
            id INTEGER PRIMARY KEY DEFAULT nextval('plant_master_id_seq_fix'),
            plant_name VARCHAR(100) UNIQUE NOT NULL,
            active BOOLEAN DEFAULT TRUE
        )
        """,

        """
        ALTER SEQUENCE plant_master_id_seq_fix OWNED BY plant_master.id
        """,

        """
        CREATE TABLE IF NOT EXISTS unit_master (
            id SERIAL PRIMARY KEY,
            plant_id INTEGER REFERENCES plant_master(id),
            unit_name VARCHAR(150) NOT NULL,
            active BOOLEAN DEFAULT TRUE,
            UNIQUE (plant_id, unit_name)
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS section_master (
            id SERIAL PRIMARY KEY,
            unit_id INTEGER REFERENCES unit_master(id),
            section_name VARCHAR(150) NOT NULL,
            active BOOLEAN DEFAULT TRUE,
            UNIQUE (unit_id, section_name)
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS equipment_master (
            id SERIAL PRIMARY KEY,
            unit_id INTEGER REFERENCES unit_master(id),
            section_id INTEGER REFERENCES section_master(id),
            equipment_code VARCHAR(100) UNIQUE NOT NULL,
            equipment_name VARCHAR(200) NOT NULL,
            active BOOLEAN DEFAULT TRUE
        )
        """,

        """
        ALTER TABLE equipment_master
        ADD COLUMN IF NOT EXISTS unit_id INTEGER REFERENCES unit_master(id)
        """,

        """
        UPDATE equipment_master e
        SET unit_id = s.unit_id
        FROM section_master s
        WHERE e.section_id = s.id AND e.unit_id IS NULL
        """,

        """
        CREATE TABLE IF NOT EXISTS assets (
            asset_code VARCHAR(100) PRIMARY KEY,
            asset_name VARCHAR(200),
            plant VARCHAR(100),
            location VARCHAR(200),
            criticality VARCHAR(50),
            manufacturer VARCHAR(150),
            model VARCHAR(150),
            installation_date DATE,
            status VARCHAR(50) DEFAULT 'Active'
        )
        """,

        """
        ALTER TABLE assets
        ADD COLUMN IF NOT EXISTS manufacturer VARCHAR(150)
        """,

        """
        ALTER TABLE assets
        ADD COLUMN IF NOT EXISTS model VARCHAR(150)
        """,

        """
        ALTER TABLE assets
        ADD COLUMN IF NOT EXISTS installation_date DATE
        """,

        """
        ALTER TABLE assets
        ADD COLUMN IF NOT EXISTS status VARCHAR(50) DEFAULT 'Active'
        """,

        """
        CREATE TABLE IF NOT EXISTS maintenance_activities (
            id SERIAL PRIMARY KEY,
            event_date DATE,
            asset_code VARCHAR(100),
            location VARCHAR(200),
            plant VARCHAR(100),
            action TEXT,
            issue VARCHAR(200),
            category VARCHAR(20),
            start_time TIME,
            finish_time TIME,
            duration_hours NUMERIC(12,2),
            remarks TEXT,
            failure_mode VARCHAR(200),
            downtime_hours NUMERIC(12,2),
            technician VARCHAR(150)
        )
        """,

        """
        ALTER TABLE maintenance_activities
        ADD COLUMN IF NOT EXISTS unit_name VARCHAR(150)
        """,

        """
        ALTER TABLE maintenance_activities
        ADD COLUMN IF NOT EXISTS section_name VARCHAR(150)
        """,

        """
        ALTER TABLE maintenance_activities
        ADD COLUMN IF NOT EXISTS failure_mode VARCHAR(200)
        """,

        """
        ALTER TABLE maintenance_activities
        ADD COLUMN IF NOT EXISTS downtime_hours NUMERIC(12,2)
        """,

        """
        ALTER TABLE maintenance_activities
        ADD COLUMN IF NOT EXISTS technician VARCHAR(150)
        """,

        """
        CREATE TABLE IF NOT EXISTS work_orders (
            id SERIAL PRIMARY KEY,
            wo_number VARCHAR(50) UNIQUE,
            created_date DATE,
            due_date DATE,
            asset_code VARCHAR(100),
            wo_type VARCHAR(50),
            priority VARCHAR(30),
            description TEXT,
            assigned_to VARCHAR(150),
            status VARCHAR(50) DEFAULT 'Open',
            completion_date DATE,
            remarks TEXT
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS pm_plans (
            id SERIAL PRIMARY KEY,
            pm_code VARCHAR(50) UNIQUE,
            asset_code VARCHAR(100),
            task TEXT,
            interval_days INTEGER,
            last_done DATE,
            next_due DATE,
            pic VARCHAR(150),
            checklist TEXT,
            status VARCHAR(50) DEFAULT 'Active'
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS spare_parts (
            id SERIAL PRIMARY KEY,
            part_code VARCHAR(100) UNIQUE,
            part_name VARCHAR(200),
            unit VARCHAR(30),
            stock NUMERIC(12,2) DEFAULT 0,
            min_stock NUMERIC(12,2) DEFAULT 0,
            storage_location VARCHAR(150)
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS stock_transactions (
            id SERIAL PRIMARY KEY,
            transaction_date DATE,
            part_code VARCHAR(100),
            transaction_type VARCHAR(10),
            quantity NUMERIC(12,2),
            reference VARCHAR(200),
            remarks TEXT
        )
        """
    ]

    with engine.begin() as conn:
        for statement in statements:
            conn.execute(text(statement))

        # Default master data: insert only when not already present.
        for plant_name in ["BLC", "CPP"]:
            conn.execute(text("""
                INSERT INTO plant_master (plant_name)
                VALUES (:name) ON CONFLICT (plant_name) DO NOTHING
            """), {"name": plant_name})

        defaults = {
            "BLC": ["BLC 01", "BLC 02"],
            "CPP": ["CPP BANGLADESH", "CPP JEPANG KECIL", "CPP JEPANG BESAR"]
        }
        for plant_name, units in defaults.items():
            plant_row = conn.execute(text(
                "SELECT id FROM plant_master WHERE plant_name=:name"
            ), {"name": plant_name}).first()
            if plant_row:
                for unit_name in units:
                    conn.execute(text("""
                        INSERT INTO unit_master (plant_id, unit_name)
                        VALUES (:plant_id, :unit_name)
                        ON CONFLICT (plant_id, unit_name) DO NOTHING
                    """), {"plant_id": plant_row[0], "unit_name": unit_name})


try:
    initialize_database()
except Exception as e:
    st.error(f"Gagal menyiapkan database: {e}")
    st.stop()


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_assets():
    return read_sql("""
        SELECT asset_code, asset_name, plant, location,
               criticality, manufacturer, model,
               installation_date, status
        FROM assets
        ORDER BY asset_code
    """)


def get_asset_codes():
    df = get_assets()
    if df.empty:
        return []
    return df["asset_code"].dropna().astype(str).tolist()


def calculate_duration(start, finish):
    start_dt = datetime.combine(date.today(), start)
    finish_dt = datetime.combine(date.today(), finish)

    if finish_dt < start_dt:
        finish_dt += timedelta(days=1)

    return round((finish_dt - start_dt).total_seconds() / 3600, 2)


def make_wo_number():
    return "WO-" + datetime.now().strftime("%Y%m%d%H%M%S")


def show_kpi(label, value, color="#1976d2"):
    st.markdown(f"""
    <div class="kpi" style="border-left-color:{color}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def asset_name(asset_code):
    if not asset_code:
        return "-"
    df = read_sql(
        "SELECT asset_name FROM assets WHERE asset_code=:code",
        {"code": asset_code}
    )
    if df.empty:
        return asset_code
    return df.iloc[0]["asset_name"] or asset_code


# =========================================================
# =========================================================
# TOP TOOLBAR NAVIGATION — reliable hover reveal / auto hide
# =========================================================

st.markdown("""
<style>
/* Wide invisible activation strip at the very top of the browser viewport. */
.top-hover-zone {
  position:fixed !important;
  top:0 !important; left:0 !important; right:0 !important;
  width:100vw !important; height:42px !important;
  z-index:2147483001 !important;
  background:transparent !important;
  pointer-events:auto !important;
}
/* Hidden above the viewport; the radio widget itself remains mounted so
   Streamlit keeps its native session-state and page-routing behavior. */
.st-key-top_workspace_navigation {
  position:fixed !important;
  top:0 !important; left:50% !important;
  transform:translate(-50%,-110%) !important;
  width:min(96vw,1480px) !important;
  max-width:calc(100vw - 24px) !important;
  z-index:2147483002 !important;
  opacity:0 !important; visibility:hidden !important;
  pointer-events:none !important;
  margin:0 !important; padding:0 !important;
  transition:transform .26s ease,opacity .2s ease,visibility .2s ease !important;
}
/* Reveal when the pointer reaches the top activation strip or Streamlit's
   own header. Keep visible while the pointer is over the toolbar itself. */
body:has(.top-hover-zone:hover) .st-key-top_workspace_navigation,
body:has([data-testid="stHeader"]:hover) .st-key-top_workspace_navigation,
.st-key-top_workspace_navigation:hover,
.st-key-top_workspace_navigation:focus-within {
  transform:translate(-50%,0) !important;
  opacity:1 !important; visibility:visible !important;
  pointer-events:auto !important;
}
.st-key-top_workspace_navigation [data-testid="stRadio"] > label {
  display:none !important;
}
.st-key-top_workspace_navigation [role="radiogroup"] {
  display:flex !important; flex-direction:row !important;
  flex-wrap:nowrap !important; align-items:center !important;
  justify-content:center !important; gap:7px !important;
  width:100% !important; overflow-x:auto !important;
  overflow-y:hidden !important; padding:10px 12px !important;
  border-radius:0 0 19px 19px !important;
  border:1px solid rgba(220,255,230,.30) !important;
  border-top:0 !important;
  background:rgba(12,43,29,.78) !important;
  box-shadow:0 15px 38px rgba(5,35,20,.25),inset 0 1px 0 rgba(255,255,255,.13) !important;
  -webkit-backdrop-filter:blur(22px) saturate(145%) !important;
  backdrop-filter:blur(22px) saturate(145%) !important;
  scrollbar-width:thin;
}
.st-key-top_workspace_navigation [role="radiogroup"] > label {
  flex:0 0 auto !important; display:flex !important;
  align-items:center !important; justify-content:center !important;
  white-space:nowrap !important; padding:10px 15px !important;
  margin:0 !important; min-height:38px !important;
  border-radius:12px !important;
  border:1px solid rgba(255,255,255,.13) !important;
  background:rgba(255,255,255,.085) !important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.07) !important;
  cursor:pointer !important; transition:all .2s ease !important;
}
.st-key-top_workspace_navigation [role="radiogroup"] > label p {
  color:rgba(245,255,247,.9) !important;
  font-size:12px !important; font-weight:750 !important;
  white-space:nowrap !important; margin:0 !important;
}
.st-key-top_workspace_navigation [role="radiogroup"] > label:hover {
  background:rgba(201,243,106,.18) !important;
  border-color:rgba(201,243,106,.42) !important;
  transform:translateY(-1px) !important;
}
.st-key-top_workspace_navigation [role="radiogroup"] > label:has(input:checked) {
  background:linear-gradient(115deg,#c9f36a 0%,#a9e879 48%,#78d18b 100%) !important;
  border-color:rgba(235,255,204,.9) !important;
  box-shadow:0 5px 17px rgba(167,232,121,.24),inset 0 1px 0 rgba(255,255,255,.48) !important;
}
.st-key-top_workspace_navigation [role="radiogroup"] > label:has(input:checked) p {
  color:#123d2b !important; font-weight:900 !important;
}
.st-key-top_workspace_navigation [role="radiogroup"] input {
  position:absolute !important; opacity:0 !important;
  width:1px !important; height:1px !important;
}
@media(max-width:900px) {
  .st-key-top_workspace_navigation {width:calc(100vw - 16px) !important;max-width:calc(100vw - 16px) !important;}
  .st-key-top_workspace_navigation [role="radiogroup"] {justify-content:flex-start !important;gap:6px !important;padding:8px !important;}
  .st-key-top_workspace_navigation [role="radiogroup"] > label {padding:9px 12px !important;}
  .st-key-top_workspace_navigation [role="radiogroup"] > label p {font-size:11px !important;}
}
@media(hover:none) {
  /* Touch devices cannot hover: keep the toolbar available and visible. */
  .st-key-top_workspace_navigation {
    position:relative !important; top:auto !important; left:auto !important;
    transform:none !important; width:100% !important; max-width:100% !important;
    opacity:1 !important; visibility:visible !important;
    pointer-events:auto !important; margin:0 0 12px !important;
  }
  .top-hover-zone {display:none !important;}
}
@media(prefers-reduced-motion:reduce) {
  .st-key-top_workspace_navigation {transition:none !important;}
}
</style>
<div class="top-hover-zone" aria-hidden="true"></div>
""", unsafe_allow_html=True)

menu = st.radio(
    "WORKSPACE",
    [
        "Executive Dashboard",
        "Plant Configuration",
        "Asset Register",
        "Maintenance Activity Log",
        "Maintenance Planner",
        "Work Order Management",
        "Preventive Maintenance",
        "Reliability Analysis",
        "Spare Parts & Inventory",
        "AI Maintenance Assistant",
        "Reports & Export"
    ],
    horizontal=True,
    label_visibility="collapsed",
    key="top_workspace_navigation"
)


# =========================================================
# ================= HERO HEADER =================
import base64

with open("logo.png", "rb") as f:
    logo_base64 = base64.b64encode(f.read()).decode()

with open("header_bg.jpg", "rb") as f:
    bg_base64 = base64.b64encode(f.read()).decode()

st.markdown(f"""
<style>
.header-banner {{
    /* Restore the uploaded header photo above the forest-green overlay.
       !important is required because the global design block sets a later
       background-image rule with !important. */
    background-image: linear-gradient(108deg, rgba(10,47,30,.78), rgba(22,92,55,.58), rgba(111,177,91,.34)),
                      url("data:image/jpeg;base64,{bg_base64}") !important;
    background-color: #174b32 !important;
    background-size: cover !important;
    background-position: center 48% !important;
    background-repeat: no-repeat !important;
}}
</style>
<div class="header-banner">
    <img src="data:image/png;base64,{logo_base64}" alt="EMAS logo">
    <div class="header-text">
        <div class="header-kicker">BOTANICAL INDUSTRIAL CONTROL ROOM · v4.5</div>
        <h1>FIXED PLANT<br>MONITORING</h1>
        <p>CRUSHING PLANT &nbsp; / &nbsp; BARGE LOADING CONVEYOR</p>
    </div>
</div>
""", unsafe_allow_html=True)

st.write("")

# =========================================================
# 1. EXECUTIVE DASHBOARD
# =========================================================

if menu == "Executive Dashboard":

    st.markdown("## 📊 Executive Dashboard")

    activities = read_sql("""
        SELECT * FROM maintenance_activities
        ORDER BY event_date DESC
    """)

    assets = get_assets()

    wo = read_sql("SELECT * FROM work_orders")
    pm = read_sql("SELECT * FROM pm_plans")
    parts = read_sql("SELECT * FROM spare_parts")

    total_assets = len(assets)
    total_bd = 0
    total_wt = 0
    total_wo_open = 0
    total_pm_due = 0
    low_stock = 0

    if not activities.empty:
        category = activities["category"].astype(str).str.upper()
        total_bd = int((category == "BD").sum())
        total_wt = int((category == "WT").sum())

    if not wo.empty:
        total_wo_open = int(
            wo["status"].astype(str).str.lower().isin(
                ["open", "in progress", "pending"]
            ).sum()
        )

    if not pm.empty:
        today = pd.Timestamp(date.today())
        pm["next_due"] = pd.to_datetime(pm["next_due"], errors="coerce")
        total_pm_due = int(
            ((pm["next_due"] <= today) &
             (pm["status"].astype(str).str.lower() == "active")).sum()
        )

    if not parts.empty:
        low_stock = int((parts["stock"] <= parts["min_stock"]).sum())

    c1, c2, c3 = st.columns(3)
    c1.markdown(
        f'<div class="kpi"><div class="kpi-label">TOTAL ASSETS</div>'
        f'<div class="kpi-value">{total_assets}</div></div>',
        unsafe_allow_html=True
    )
    c2.markdown(
        f'<div class="kpi"><div class="kpi-label">BREAKDOWN (BD)</div>'
        f'<div class="kpi-value">{total_bd}</div></div>',
        unsafe_allow_html=True
    )
    c3.markdown(
        f'<div class="kpi"><div class="kpi-label">WORK TIME (WT)</div>'
        f'<div class="kpi-value">{total_wt}</div></div>',
        unsafe_allow_html=True
    )

    c4, c5, c6 = st.columns(3)
    c4.markdown(
        f'<div class="kpi"><div class="kpi-label">OPEN WORK ORDERS</div>'
        f'<div class="kpi-value">{total_wo_open}</div></div>',
        unsafe_allow_html=True
    )
    c5.markdown(
        f'<div class="kpi"><div class="kpi-label">PM DUE</div>'
        f'<div class="kpi-value">{total_pm_due}</div></div>',
        unsafe_allow_html=True
    )
    c6.markdown(
        f'<div class="kpi"><div class="kpi-label">LOW STOCK ITEMS</div>'
        f'<div class="kpi-value">{low_stock}</div></div>',
        unsafe_allow_html=True
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.markdown("### BD vs WT")
        if not activities.empty and "category" in activities:
            chart_df = (
                activities["category"]
                .astype(str).str.upper()
                .value_counts()
                .rename_axis("Category")
                .reset_index(name="Total")
            )
            fig = px.pie(
                chart_df,
                names="Category",
                values="Total",
                hole=0.45,
                title="Maintenance Activity Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Belum ada data activity.")

    with right:
        st.markdown("### Breakdown per Plant")
        if not activities.empty:
            bd_df = activities[
                activities["category"].astype(str).str.upper() == "BD"
            ]
            if not bd_df.empty:
                plant_df = (
                    bd_df.groupby("plant")
                    .size()
                    .reset_index(name="Total BD")
                )
                fig = px.bar(
                    plant_df,
                    x="plant",
                    y="Total BD",
                    color="plant",
                    title="Breakdown berdasarkan Plant"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Belum ada data BD.")
        else:
            st.info("Belum ada data activity.")

    st.markdown("### Recent Maintenance Activities")
    if not activities.empty:
        st.dataframe(activities.head(10), use_container_width=True)
    else:
        st.info("Belum ada aktivitas maintenance.")


# =========================================================
# 2. PLANT / UNIT / EQUIPMENT CONFIGURATION
# =========================================================

elif menu == "Plant Configuration":

    st.markdown("## 🏭 Plant & Equipment Configuration")
    st.caption("Kelola master Plant, Unit, dan Equipment. Data ini menjadi pilihan dropdown Maintenance Activity Log.")

    tab_plant, tab_unit, tab_equipment, tab_database = st.tabs([
        "Plant", "Unit", "Equipment", "Database"
    ])

    with tab_plant:
        st.markdown("### Tambah Plant")
        with st.form("master_plant_form"):
            new_plant = st.text_input("Nama Plant", placeholder="Contoh: CPP atau BLC")
            save_plant = st.form_submit_button("Simpan Plant", use_container_width=True)
        if save_plant:
            if new_plant.strip():
                try:
                    run_sql("INSERT INTO plant_master (plant_name) VALUES (:name) ON CONFLICT (plant_name) DO NOTHING", {"name": new_plant.strip().upper()})
                    st.success("Plant berhasil disimpan / sudah terdaftar.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal menyimpan plant: {e}")
        plant_df = read_sql("SELECT id, plant_name, active FROM plant_master ORDER BY plant_name")
        st.dataframe(plant_df, use_container_width=True)

    with tab_unit:
        plants = read_sql("SELECT id, plant_name FROM plant_master WHERE active=TRUE ORDER BY plant_name")
        if plants.empty:
            st.info("Tambahkan plant terlebih dahulu.")
        else:
            plant_map = dict(zip(plants["plant_name"], plants["id"]))
            with st.form("master_unit_form"):
                chosen_plant = st.selectbox("Plant", list(plant_map.keys()))
                new_unit = st.text_input("Nama Unit", placeholder="Contoh: BLC 01 atau CPP BANGLADESH")
                save_unit = st.form_submit_button("Simpan Unit", use_container_width=True)
            if save_unit:
                if new_unit.strip():
                    try:
                        run_sql("INSERT INTO unit_master (plant_id, unit_name) VALUES (:pid, :name) ON CONFLICT (plant_id, unit_name) DO NOTHING", {"pid": plant_map[chosen_plant], "name": new_unit.strip().upper()})
                        st.success("Unit berhasil disimpan / sudah terdaftar.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menyimpan unit: {e}")
        unit_df = read_sql("SELECT p.plant_name, u.unit_name, u.active FROM unit_master u JOIN plant_master p ON p.id=u.plant_id ORDER BY p.plant_name, u.unit_name")
        st.dataframe(unit_df, use_container_width=True)

    with tab_equipment:
        units = read_sql("SELECT u.id, p.plant_name, u.unit_name FROM unit_master u JOIN plant_master p ON p.id=u.plant_id WHERE u.active=TRUE AND p.active=TRUE ORDER BY p.plant_name, u.unit_name")
        if units.empty:
            st.info("Tambahkan unit terlebih dahulu.")
        else:
            unit_labels = [f"{r.plant_name} | {r.unit_name}" for r in units.itertuples()]
            unit_map = dict(zip(unit_labels, units["id"]))
            with st.form("master_equipment_form"):
                chosen_unit = st.selectbox("Unit", unit_labels)
                equipment_code = st.text_input("Equipment Code", placeholder="Contoh: PC-001")
                equipment_name = st.text_input("Equipment Name", placeholder="Contoh: Primary Crusher 01")
                save_equipment = st.form_submit_button("Simpan Equipment", use_container_width=True)
            if save_equipment:
                if equipment_code.strip() and equipment_name.strip():
                    try:
                        run_sql("INSERT INTO equipment_master (unit_id, equipment_code, equipment_name) VALUES (:uid, :code, :name) ON CONFLICT (equipment_code) DO UPDATE SET unit_id=EXCLUDED.unit_id, equipment_name=EXCLUDED.equipment_name, active=TRUE", {"uid": unit_map[chosen_unit], "code": equipment_code.strip().upper(), "name": equipment_name.strip()})
                        st.success("Equipment berhasil disimpan.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menyimpan equipment: {e}")
                else:
                    st.error("Equipment Code dan Equipment Name wajib diisi.")
        equipment_df = read_sql("SELECT p.plant_name, u.unit_name, e.equipment_code, e.equipment_name, e.active FROM equipment_master e JOIN unit_master u ON u.id=e.unit_id JOIN plant_master p ON p.id=u.plant_id ORDER BY p.plant_name, u.unit_name, e.equipment_code")
        st.dataframe(equipment_df, use_container_width=True)

    with tab_database:
        st.markdown("### Ringkasan Master Data")
        for label, query in [
            ("Total Plant", "SELECT COUNT(*) AS n FROM plant_master WHERE active=TRUE"),
            ("Total Unit", "SELECT COUNT(*) AS n FROM unit_master WHERE active=TRUE"),
            ("Total Equipment", "SELECT COUNT(*) AS n FROM equipment_master WHERE active=TRUE AND unit_id IS NOT NULL")
        ]:
            st.metric(label, int(read_sql(query).iloc[0]["n"]))
        st.info("Struktur master data: Plant → Unit → Equipment. Equipment lama yang sebelumnya terdaftar melalui Section akan dipindahkan relasinya ke Unit secara otomatis saat aplikasi dijalankan. Data historis tidak dihapus.")


# =========================================================
# 3. ASSET REGISTER
# =========================================================

elif menu == "Asset Register":

    st.markdown("## 🏭 Asset Register")

    with st.expander("➕ Tambah Asset Baru", expanded=True):

        with st.form("asset_form"):

            c1, c2 = st.columns(2)

            asset_code = c1.text_input("Asset Code *")
            asset_name_input = c2.text_input("Asset Name *")

            c3, c4 = st.columns(2)

            plant = c3.selectbox(
                "Plant",
                ["CPP", "BLC", "Crushing Plant", "Conveyor Plant", "Other"]
            )

            location = c4.text_input("Location")

            c5, c6 = st.columns(2)

            criticality = c5.selectbox(
                "Criticality",
                ["Critical", "High", "Medium", "Low"]
            )

            status = c6.selectbox(
                "Status",
                ["Active", "Standby", "Under Repair", "Retired"]
            )

            c7, c8 = st.columns(2)

            manufacturer = c7.text_input("Manufacturer")
            model = c8.text_input("Model")

            installation_date = st.date_input(
                "Installation Date",
                value=None
            )

            save_asset = st.form_submit_button(
                "💾 Save Asset",
                use_container_width=True
            )

            if save_asset:
                if not asset_code.strip() or not asset_name_input.strip():
                    st.error("Asset Code dan Asset Name wajib diisi.")
                else:
                    try:
                        run_sql("""
                            INSERT INTO assets (
                                asset_code, asset_name, plant, location,
                                criticality, manufacturer, model,
                                installation_date, status
                            )
                            VALUES (
                                :code, :name, :plant, :location,
                                :criticality, :manufacturer, :model,
                                :installation_date, :status
                            )
                            ON CONFLICT (asset_code) DO UPDATE SET
                                asset_name = EXCLUDED.asset_name,
                                plant = EXCLUDED.plant,
                                location = EXCLUDED.location,
                                criticality = EXCLUDED.criticality,
                                manufacturer = EXCLUDED.manufacturer,
                                model = EXCLUDED.model,
                                installation_date = EXCLUDED.installation_date,
                                status = EXCLUDED.status
                        """, {
                            "code": asset_code.strip(),
                            "name": asset_name_input.strip(),
                            "plant": plant,
                            "location": location,
                            "criticality": criticality,
                            "manufacturer": manufacturer,
                            "model": model,
                            "installation_date": installation_date,
                            "status": status
                        })
                        st.success("Asset berhasil disimpan.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menyimpan asset: {e}")

    st.markdown("### Asset Database")
    assets = get_assets()

    if not assets.empty:
        st.dataframe(assets, use_container_width=True)

        st.download_button(
            "⬇️ Download Asset Register CSV",
            assets.to_csv(index=False).encode("utf-8-sig"),
            "asset_register.csv",
            "text/csv"
        )
    else:
        st.info("Belum ada asset. Tambahkan asset terlebih dahulu.")


# =========================================================
# 3. MAINTENANCE ACTIVITY LOG
# =========================================================

elif menu == "Maintenance Activity Log":

    st.markdown("## 🔧 Maintenance Activity Log")

    plants = read_sql("SELECT id, plant_name FROM plant_master WHERE active=TRUE ORDER BY plant_name")

    if plants.empty:
        st.warning("Belum ada master plant. Buka menu Plant Configuration untuk menyiapkan data.")
    else:
        plant_map = dict(zip(plants["plant_name"], plants["id"]))
        selected_plant = st.selectbox("Plant", list(plant_map.keys()), key="activity_plant")

        units = read_sql("SELECT id, unit_name FROM unit_master WHERE plant_id=:pid AND active=TRUE ORDER BY unit_name", {"pid": plant_map[selected_plant]})
        if units.empty:
            st.warning("Belum ada unit untuk plant ini. Tambahkan melalui Plant Configuration.")
        else:
            unit_map = dict(zip(units["unit_name"], units["id"]))
            selected_unit = st.selectbox("Unit", list(unit_map.keys()), key="activity_unit")

            equipment = read_sql("SELECT equipment_code, equipment_name FROM equipment_master WHERE unit_id=:uid AND active=TRUE ORDER BY equipment_code", {"uid": unit_map[selected_unit]})
            if equipment.empty:
                st.warning("Belum ada equipment pada unit ini. Tambahkan melalui Plant Configuration.")
            else:
                equipment_labels = [f"{r.equipment_code} | {r.equipment_name}" for r in equipment.itertuples()]
                equipment_map = dict(zip(equipment_labels, equipment["equipment_code"]))

                with st.form("activity_form"):
                    c1, c2 = st.columns(2)
                    event_date = c1.date_input("Tanggal Activity", date.today())
                    selected_equipment = c2.selectbox("Equipment", equipment_labels)

                    category = st.selectbox(
                        "Category", ["BD", "WT"],
                        help="BD = Breakdown. WT = pekerjaan dalam maintenance window."
                    )
                    issue = st.text_input("Issue / Problem")
                    failure_mode = st.text_input("Failure Mode")
                    action = st.text_area("Maintenance Action")

                    c3, c4 = st.columns(2)
                    start_time = c3.time_input("Start Time", time(7, 0))
                    finish_time = c4.time_input("Finish Time", time(8, 0))
                    duration = calculate_duration(start_time, finish_time)
                    st.info(f"Activity Duration: {duration:.2f} jam")

                    technician = st.text_input("Technician / PIC")
                    downtime_hours = st.number_input(
                        "Actual Downtime (Hours)", min_value=0.0, step=0.25,
                        help="Isi jika durasi downtime aktual diketahui. Jangan samakan otomatis dengan activity duration."
                    )
                    remarks = st.text_area("Remarks")

                    save_activity = st.form_submit_button("💾 Save Activity", use_container_width=True)

                    if save_activity:
                        if not issue.strip():
                            st.error("Issue wajib diisi.")
                        else:
                            try:
                                selected_code = equipment_map[selected_equipment]
                                run_sql("""
                                    INSERT INTO maintenance_activities (
                                        event_date, asset_code, location, plant, unit_name,
                                        action, issue, category, start_time, finish_time, duration_hours,
                                        remarks, failure_mode, downtime_hours, technician
                                    ) VALUES (
                                        :event_date, :asset_code, :location, :plant, :unit_name,
                                        :action, :issue, :category, :start_time, :finish_time, :duration_hours,
                                        :remarks, :failure_mode, :downtime_hours, :technician
                                    )
                                """, {
                                    "event_date": event_date,
                                    "asset_code": selected_code,
                                    "location": selected_unit,
                                    "plant": selected_plant,
                                    "unit_name": selected_unit,
                                    "action": action,
                                    "issue": issue,
                                    "category": category,
                                    "start_time": start_time,
                                    "finish_time": finish_time,
                                    "duration_hours": duration,
                                    "remarks": remarks,
                                    "failure_mode": failure_mode,
                                    "downtime_hours": downtime_hours,
                                    "technician": technician
                                })
                                st.success("Maintenance activity berhasil disimpan.")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Gagal menyimpan activity: {e}")

    st.divider()
    st.markdown("### Activity History")

    activities = read_sql("""
        SELECT * FROM maintenance_activities
        ORDER BY event_date DESC, id DESC
    """)

    if not activities.empty:
        st.dataframe(activities, use_container_width=True)

        st.download_button(
            "⬇️ Download Activity CSV",
            activities.to_csv(index=False).encode("utf-8-sig"),
            "maintenance_activity.csv",
            "text/csv"
        )
    else:
        st.info("Belum ada activity.")


# =========================================================
# 4. MAINTENANCE PLANNER
# =========================================================

elif menu == "Maintenance Planner":

    st.markdown("## 📅 Maintenance Planner")

    wo = read_sql("""
        SELECT * FROM work_orders
        ORDER BY due_date ASC
    """)

    if not wo.empty:
        wo["due_date"] = pd.to_datetime(wo["due_date"], errors="coerce")
        today = pd.Timestamp(date.today())

        overdue = wo[
            (wo["due_date"] < today) &
            (~wo["status"].astype(str).str.lower().isin(
                ["completed", "closed"]
            ))
        ]

        upcoming = wo[
            (wo["due_date"] >= today) &
            (~wo["status"].astype(str).str.lower().isin(
                ["completed", "closed"]
            ))
        ]

        c1, c2 = st.columns(2)
        c1.metric("Overdue Work Orders", len(overdue))
        c2.metric("Upcoming Work Orders", len(upcoming))

        if not wo.empty:
            fig = px.timeline(
                wo.dropna(subset=["due_date"]),
                x_start="created_date",
                x_end="due_date",
                y="wo_number",
                color="priority",
                hover_data=["asset_code", "status", "assigned_to"],
                title="Work Order Schedule"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("### Planning List")
        st.dataframe(wo, use_container_width=True)
    else:
        st.info("Belum ada jadwal. Buat jadwal melalui Work Order Management.")


# =========================================================
# 5. WORK ORDER MANAGEMENT
# =========================================================

elif menu == "Work Order Management":

    st.markdown("## 📝 Work Order Management")

    asset_codes = get_asset_codes()

    if not asset_codes:
        st.warning("Tambahkan asset terlebih dahulu.")
    else:

        with st.expander("➕ Create New Work Order", expanded=True):

            with st.form("wo_form"):

                c1, c2 = st.columns(2)

                wo_number = make_wo_number()
                st.text_input("WO Number", value=wo_number, disabled=True)

                asset_code = c1.selectbox("Asset", asset_codes)

                wo_type = c2.selectbox(
                    "WO Type",
                    ["Corrective", "Preventive", "Inspection", "Improvement"]
                )

                c3, c4 = st.columns(2)

                created_date = c3.date_input("Created Date", date.today())
                due_date = c4.date_input(
                    "Due Date",
                    date.today() + timedelta(days=1)
                )

                priority = st.selectbox(
                    "Priority",
                    ["Emergency", "High", "Medium", "Low"]
                )

                description = st.text_area("Work Description")
                assigned_to = st.text_input("Assigned To / PIC")
                remarks = st.text_area("Remarks")

                save_wo = st.form_submit_button(
                    "💾 Create Work Order",
                    use_container_width=True
                )

                if save_wo:
                    if not description.strip():
                        st.error("Work Description wajib diisi.")
                    else:
                        try:
                            run_sql("""
                                INSERT INTO work_orders (
                                    wo_number, created_date, due_date,
                                    asset_code, wo_type, priority,
                                    description, assigned_to, status, remarks
                                )
                                VALUES (
                                    :wo_number, :created_date, :due_date,
                                    :asset_code, :wo_type, :priority,
                                    :description, :assigned_to, 'Open', :remarks
                                )
                            """, {
                                "wo_number": wo_number,
                                "created_date": created_date,
                                "due_date": due_date,
                                "asset_code": asset_code,
                                "wo_type": wo_type,
                                "priority": priority,
                                "description": description,
                                "assigned_to": assigned_to,
                                "remarks": remarks
                            })
                            st.success(f"Work Order {wo_number} berhasil dibuat.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Gagal membuat WO: {e}")

    st.divider()
    st.markdown("### Work Order List")

    wo = read_sql("SELECT * FROM work_orders ORDER BY created_date DESC")

    if not wo.empty:

        st.dataframe(wo, use_container_width=True)

        wo_options = dict(zip(wo["wo_number"], wo["id"]))

        selected_wo = st.selectbox(
            "Pilih WO untuk Update Status",
            list(wo_options.keys())
        )

        new_status = st.selectbox(
            "Update Status",
            ["Open", "In Progress", "On Hold", "Completed", "Closed"]
        )

        if st.button("Update Work Order Status"):
            completion = date.today() if new_status in [
                "Completed", "Closed"
            ] else None

            run_sql("""
                UPDATE work_orders
                SET status=:status,
                    completion_date=:completion
                WHERE id=:id
            """, {
                "status": new_status,
                "completion": completion,
                "id": wo_options[selected_wo]
            })

            st.success("Status Work Order berhasil diperbarui.")
            st.rerun()

    else:
        st.info("Belum ada Work Order.")


# =========================================================
# 6. PREVENTIVE MAINTENANCE
# =========================================================

elif menu == "Preventive Maintenance":

    st.markdown("## 🛠️ Preventive Maintenance Management")

    asset_codes = get_asset_codes()

    if not asset_codes:
        st.warning("Tambahkan asset terlebih dahulu.")
    else:

        with st.expander("➕ Create PM Plan", expanded=True):

            with st.form("pm_form"):

                c1, c2 = st.columns(2)

                pm_code = "PM-" + datetime.now().strftime("%Y%m%d%H%M%S")
                st.text_input("PM Code", value=pm_code, disabled=True)

                asset_code = c1.selectbox("Asset", asset_codes)

                interval_days = c2.number_input(
                    "Interval (Days)",
                    min_value=1,
                    value=30
                )

                task = st.text_area("PM Task / Inspection Activity")
                last_done = st.date_input("Last Done Date", date.today())

                next_due = last_done + timedelta(days=int(interval_days))

                st.info(f"Next Due Date: {next_due}")

                pic = st.text_input("PIC / Responsible Person")
                checklist = st.text_area(
                    "Checklist",
                    placeholder="1. Check belt condition\n2. Check roller\n3. Check alignment"
                )

                save_pm = st.form_submit_button(
                    "💾 Save PM Plan",
                    use_container_width=True
                )

                if save_pm:
                    if not task.strip():
                        st.error("PM Task wajib diisi.")
                    else:
                        try:
                            run_sql("""
                                INSERT INTO pm_plans (
                                    pm_code, asset_code, task,
                                    interval_days, last_done, next_due,
                                    pic, checklist, status
                                )
                                VALUES (
                                    :pm_code, :asset_code, :task,
                                    :interval_days, :last_done, :next_due,
                                    :pic, :checklist, 'Active'
                                )
                            """, {
                                "pm_code": pm_code,
                                "asset_code": asset_code,
                                "task": task,
                                "interval_days": int(interval_days),
                                "last_done": last_done,
                                "next_due": next_due,
                                "pic": pic,
                                "checklist": checklist
                            })

                            st.success("PM Plan berhasil disimpan.")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Gagal menyimpan PM: {e}")

    st.divider()
    st.markdown("### PM Schedule")

    pm = read_sql("SELECT * FROM pm_plans ORDER BY next_due ASC")

    if not pm.empty:

        pm["next_due"] = pd.to_datetime(pm["next_due"], errors="coerce")
        today = pd.Timestamp(date.today())

        pm["PM Status"] = pm.apply(
            lambda row:
                "OVERDUE" if (
                    pd.notna(row["next_due"]) and
                    row["next_due"] < today and
                    str(row["status"]).lower() == "active"
                )
                else "DUE SOON" if (
                    pd.notna(row["next_due"]) and
                    row["next_due"].date() <= date.today() + timedelta(days=7) and
                    str(row["status"]).lower() == "active"
                )
                else "SCHEDULED",
            axis=1
        )

        st.dataframe(pm, use_container_width=True)

        pm_options = dict(zip(pm["pm_code"], pm["id"]))

        selected_pm = st.selectbox(
            "Pilih PM yang sudah selesai",
            list(pm_options.keys())
        )

        if st.button("✅ Complete PM & Calculate Next Due"):
            selected = pm[
                pm["pm_code"] == selected_pm
            ].iloc[0]

            completed_date = date.today()
            next_date = completed_date + timedelta(
                days=int(selected["interval_days"])
            )

            run_sql("""
                UPDATE pm_plans
                SET last_done=:last_done,
                    next_due=:next_due,
                    status='Active'
                WHERE id=:id
            """, {
                "last_done": completed_date,
                "next_due": next_date,
                "id": pm_options[selected_pm]
            })

            st.success(f"PM selesai. Jadwal berikutnya: {next_date}")
            st.rerun()

    else:
        st.info("Belum ada PM Plan.")


# =========================================================
# 7. RELIABILITY ANALYSIS
# =========================================================

elif menu == "Reliability Analysis":

    st.markdown("## 📈 Reliability Analysis")

    df = read_sql("""
        SELECT event_date, asset_code, plant, issue,
               failure_mode, category, duration_hours,
               downtime_hours
        FROM maintenance_activities
        ORDER BY event_date
    """)

    if df.empty:
        st.info("Belum ada data untuk reliability analysis.")

    else:

        bd = df[
            df["category"].astype(str).str.upper() == "BD"
        ].copy()

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Breakdown", len(bd))

        total_downtime = pd.to_numeric(
            bd["downtime_hours"], errors="coerce"
        ).fillna(0).sum()

        c2.metric("Recorded Downtime", f"{total_downtime:.2f} Hours")

        recorded = pd.to_numeric(
            bd["downtime_hours"], errors="coerce"
        ).dropna()

        recorded = recorded[recorded > 0]

        if len(recorded) > 0:
            mttr = recorded.mean()
            c3.metric("Average Recorded Downtime / BD", f"{mttr:.2f} Hours")
        else:
            mttr = None
            c3.metric("Average Recorded Downtime / BD", "N/A")

        st.divider()

        st.markdown("### Breakdown by Asset")

        if not bd.empty:
            asset_bd = (
                bd.groupby("asset_code")
                .size()
                .reset_index(name="Total BD")
                .sort_values("Total BD", ascending=False)
            )

            fig = px.bar(
                asset_bd,
                x="asset_code",
                y="Total BD",
                color="Total BD",
                title="Breakdown Frequency by Asset"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.markdown("### Repeated Failure / Issue")

        if not bd.empty:
            repeated = (
                bd.groupby(["asset_code", "issue"])
                .size()
                .reset_index(name="Frequency")
                .sort_values("Frequency", ascending=False)
            )

            st.dataframe(repeated, use_container_width=True)

        st.markdown("### Failure Mode Analysis")

        if not bd.empty and bd["failure_mode"].notna().any():
            failure_df = (
                bd.groupby("failure_mode")
                .size()
                .reset_index(name="Frequency")
                .sort_values("Frequency", ascending=False)
            )

            fig = px.pie(
                failure_df,
                names="failure_mode",
                values="Frequency",
                hole=0.4,
                title="Breakdown by Failure Mode"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.warning("""
        Catatan Reliability:
        - MTTR di atas menggunakan downtime_hours yang benar-benar dicatat.
        - Activity Duration bukan otomatis downtime produksi.
        - MTBF belum dihitung karena membutuhkan data operating hours / running hours.
        - Jangan menggunakan selang tanggal antar-BD sebagai MTBF tanpa data jam operasi.
        """)

# =========================================================
# 8. SPARE PARTS & INVENTORY
# =========================================================

elif menu == "Spare Parts & Inventory":

    st.markdown("## 📦 Spare Parts & Inventory")
    st.caption("Inventory Management - Barang Masuk, Barang Keluar, dan Monitoring Stok")

    # -----------------------------------------------------
    # DATABASE MIGRATION - TAMBAH KOLOM SPESIFIKASI
    # -----------------------------------------------------
    try:
        with engine.begin() as conn:
            conn.execute(text("""
                ALTER TABLE spare_parts
                ADD COLUMN IF NOT EXISTS specification TEXT
            """))
    except Exception as e:
        st.error(f"Gagal menyiapkan kolom spesifikasi: {e}")
        st.stop()

    # -----------------------------------------------------
    # HELPER: SIMPAN TRANSAKSI STOK
    # -----------------------------------------------------
    def save_inventory_transaction(
        part_code,
        transaction_type,
        quantity,
        transaction_date,
        reference,
        remarks
    ):
        with engine.begin() as conn:

            # Kunci data stok agar transaksi lebih aman
            result = conn.execute(text("""
                SELECT stock
                FROM spare_parts
                WHERE part_code = :code
                FOR UPDATE
            """), {"code": part_code})

            row = result.fetchone()

            if row is None:
                raise ValueError("Barang tidak ditemukan.")

            current_stock = float(row[0] or 0)

            if transaction_type == "OUT" and quantity > current_stock:
                raise ValueError(
                    f"Stok tidak mencukupi. Stok tersedia: {current_stock}"
                )

            if transaction_type == "IN":
                new_stock = current_stock + quantity
            else:
                new_stock = current_stock - quantity

            conn.execute(text("""
                UPDATE spare_parts
                SET stock = :stock
                WHERE part_code = :code
            """), {
                "stock": new_stock,
                "code": part_code
            })

            conn.execute(text("""
                INSERT INTO stock_transactions (
                    transaction_date,
                    part_code,
                    transaction_type,
                    quantity,
                    reference,
                    remarks
                )
                VALUES (
                    :date,
                    :code,
                    :type,
                    :quantity,
                    :reference,
                    :remarks
                )
            """), {
                "date": transaction_date,
                "code": part_code,
                "type": transaction_type,
                "quantity": quantity,
                "reference": reference,
                "remarks": remarks
            })

        return new_stock

    # -----------------------------------------------------
    # LOAD DATA INVENTORY
    # -----------------------------------------------------
    parts = read_sql("""
        SELECT
            part_code,
            part_name,
            specification,
            unit,
            stock,
            min_stock
        FROM spare_parts
        ORDER BY part_name
    """)

    # -----------------------------------------------------
    # KPI INVENTORY
    # -----------------------------------------------------
    total_items = len(parts)

    total_stock = (
        float(parts["stock"].fillna(0).sum())
        if not parts.empty else 0
    )

    low_stock = (
        int((parts["stock"] <= parts["min_stock"]).sum())
        if not parts.empty else 0
    )

    k1, k2, k3 = st.columns(3)

    with k1:
        show_kpi("TOTAL JENIS BARANG", total_items, "#1976d2")

    with k2:
        show_kpi("TOTAL STOK", f"{total_stock:,.2f}", "#159957")

    with k3:
        show_kpi("LOW STOCK", low_stock, "#e67e22")

    st.divider()

    # -----------------------------------------------------
    # TAB BARANG MASUK DAN BARANG KELUAR
    # -----------------------------------------------------
    tab_in, tab_out, tab_edit = st.tabs([
    "📥 BARANG MASUK",
    "📤 BARANG KELUAR",
    "✏️ EDIT DATA BARANG"
        ])

    # =====================================================
    # TAB 1 - BARANG MASUK
    # =====================================================
    with tab_in:

        st.markdown("### 📥 Penerimaan Barang")
        st.info(
            "Daftarkan barang baru atau pilih barang yang sudah terdaftar "
            "untuk menambahkan stok."
        )

        existing_codes = (
            parts["part_code"].dropna().astype(str).tolist()
            if not parts.empty else []
        )

        # Format pilihan agar pencarian dapat menggunakan nama atau kode
        part_options = ["➕ TAMBAH BARANG BARU"]

        if not parts.empty:
            for _, item in parts.iterrows():
                part_options.append(
                    f"{item['part_name']} | {item['part_code']}"
                )

        with st.form("inventory_in_form"):

            selected_item = st.selectbox(
                "Cari / Pilih Barang",
                part_options,
                help="Ketik nama barang atau kode barang untuk mencari."
            )

            st.divider()

            # -------------------------------------------------
            # FORM BARANG BARU
            # -------------------------------------------------
            if selected_item == "➕ TAMBAH BARANG BARU":

                st.markdown("#### 🆕 Registrasi Barang Baru")

                c1, c2 = st.columns(2)

                new_code = c1.text_input(
                    "Part Code / Kode Barang",
                    placeholder="Contoh: BRG-001"
                )

                new_name = c2.text_input(
                    "Nama Barang",
                    placeholder="Contoh: Bearing 22220 EK"
                )

                new_specification = st.text_area(
                    "Spesifikasi Barang",
                    placeholder=(
                        "Contoh: Spherical Roller Bearing, "
                        "Type 22220 EK, SKF"
                    ),
                    height=90
                )

                c3, c4 = st.columns(2)

                new_unit = c3.selectbox(
                    "Satuan",
                    [
                        "Pcs",
                        "Set",
                        "Unit",
                        "Meter",
                        "Roll",
                        "Liter",
                        "Kg",
                        "Box",
                        "Other"
                    ]
                )

                new_min_stock = c4.number_input(
                    "Minimum Stock",
                    min_value=0.0,
                    value=0.0,
                    step=1.0
                )

                st.markdown("#### 📦 Data Barang Masuk")

                c5, c6 = st.columns(2)

                new_quantity = c5.number_input(
                    "Jumlah Barang Masuk",
                    min_value=0.01,
                    value=1.0,
                    step=1.0
                )

                new_date = c6.date_input(
                    "Tanggal Barang Masuk",
                    value=date.today()
                )

                new_reference = st.text_input(
                    "Reference / Nomor PO"
                )

                new_remarks = st.text_area(
                    "Keterangan Barang Masuk"
                )

            # -------------------------------------------------
            # FORM BARANG YANG SUDAH TERDAFTAR
            # -------------------------------------------------
            else:

                selected_code = selected_item.split(" | ")[-1]

                selected_data = parts[
                    parts["part_code"].astype(str) == selected_code
                ].iloc[0]

                st.markdown("#### Informasi Barang")

                st.write(f"**Nama:** {selected_data['part_name']}")
                st.write(
                    f"**Spesifikasi:** "
                    f"{selected_data['specification'] or '-'}"
                )
                st.write(f"**Kode:** {selected_code}")
                st.write(f"**Stok Saat Ini:** {selected_data['stock']}")

                c1, c2 = st.columns(2)

                in_quantity = c1.number_input(
                    "Jumlah Barang Masuk",
                    min_value=0.01,
                    value=1.0,
                    step=1.0
                )

                in_date = c2.date_input(
                    "Tanggal Barang Masuk",
                    value=date.today()
                )

                in_reference = st.text_input(
                    "Reference / Nomor PO"
                )

                in_remarks = st.text_area(
                    "Keterangan Barang Masuk"
                )

            submit_in = st.form_submit_button(
                "💾 SIMPAN BARANG MASUK",
                use_container_width=True
            )

            if submit_in:

                try:

                    # Barang baru
                    if selected_item == "➕ TAMBAH BARANG BARU":

                        if not new_code.strip() or not new_name.strip():
                            st.error(
                                "Kode barang dan nama barang wajib diisi."
                            )

                        else:

                            with engine.begin() as conn:

                                # Daftarkan barang baru
                                conn.execute(text("""
                                    INSERT INTO spare_parts (
                                        part_code,
                                        part_name,
                                        specification,
                                        unit,
                                        stock,
                                        min_stock
                                    )
                                    VALUES (
                                        :code,
                                        :name,
                                        :specification,
                                        :unit,
                                        0,
                                        :min_stock
                                    )
                                """), {
                                    "code": new_code.strip(),
                                    "name": new_name.strip(),
                                    "specification": new_specification.strip(),
                                    "unit": new_unit,
                                    "min_stock": new_min_stock
                                })

                                # Catat transaksi barang masuk
                                conn.execute(text("""
                                    INSERT INTO stock_transactions (
                                        transaction_date,
                                        part_code,
                                        transaction_type,
                                        quantity,
                                        reference,
                                        remarks
                                    )
                                    VALUES (
                                        :date,
                                        :code,
                                        'IN',
                                        :quantity,
                                        :reference,
                                        :remarks
                                    )
                                """), {
                                    "date": new_date,
                                    "code": new_code.strip(),
                                    "quantity": new_quantity,
                                    "reference": new_reference,
                                    "remarks": new_remarks
                                })

                                # Update stok awal
                                conn.execute(text("""
                                    UPDATE spare_parts
                                    SET stock = :stock
                                    WHERE part_code = :code
                                """), {
                                    "stock": new_quantity,
                                    "code": new_code.strip()
                                })

                            st.success(
                                f"Barang {new_name} berhasil didaftarkan. "
                                f"Stok awal: {new_quantity} {new_unit}"
                            )

                            st.rerun()

                    # Barang yang sudah terdaftar
                    else:

                        latest_stock = save_inventory_transaction(
                            selected_code,
                            "IN",
                            in_quantity,
                            in_date,
                            in_reference,
                            in_remarks
                        )

                        st.success(
                            f"Barang masuk berhasil. "
                            f"Stok terbaru: {latest_stock}"
                        )

                        st.rerun()

                except Exception as e:
                    st.error(f"Gagal menyimpan barang masuk: {e}")

    # =====================================================
    # TAB 2 - BARANG KELUAR
    # =====================================================
    with tab_out:

        st.markdown("### 📤 Pengeluaran Barang")
        st.info(
            "Pilih barang yang sudah terdaftar. "
            "Stok akan berkurang otomatis setelah transaksi disimpan."
        )

        if not parts.empty:

            out_options = []

            for _, item in parts.iterrows():
                out_options.append(
                    f"{item['part_name']} | {item['part_code']}"
                )

            with st.form("inventory_out_form"):

                selected_out = st.selectbox(
                    "Cari / Pilih Barang",
                    out_options,
                    help="Ketik nama atau kode barang untuk mencari."
                )

                out_code = selected_out.split(" | ")[-1]

                out_data = parts[
                    parts["part_code"].astype(str) == out_code
                ].iloc[0]

                st.divider()

                st.write(f"**Nama Barang:** {out_data['part_name']}")
                st.write(
                    f"**Spesifikasi:** {out_data['specification'] or '-'}"
                )
                st.write(f"**Kode Barang:** {out_code}")
                st.write(f"**Stok Tersedia:** {out_data['stock']} {out_data['unit']}")

                c1, c2 = st.columns(2)

                out_quantity = c1.number_input(
                    "Jumlah Barang Keluar",
                    min_value=0.01,
                    value=1.0,
                    step=1.0
                )

                out_date = c2.date_input(
                    "Tanggal Barang Keluar",
                    value=date.today()
                )

                out_reference = st.text_input(
                    "Reference / Nomor WO"
                )

                out_remarks = st.text_area(
                    "Keperluan / Keterangan"
                )

                submit_out = st.form_submit_button(
                    "💾 SIMPAN BARANG KELUAR",
                    use_container_width=True
                )

                if submit_out:

                    try:

                        latest_stock = save_inventory_transaction(
                            out_code,
                            "OUT",
                            out_quantity,
                            out_date,
                            out_reference,
                            out_remarks
                        )

                        st.success(
                            f"Barang keluar berhasil. "
                            f"Sisa stok: {latest_stock}"
                        )

                        st.rerun()

                    except Exception as e:
                        st.error(f"Gagal menyimpan barang keluar: {e}")

        else:
            st.warning(
                "Belum ada barang terdaftar. "
                "Silakan daftarkan barang melalui menu Barang Masuk."
            )

    # =====================================================
    # INVENTORY LIST
    # =====================================================
    st.divider()

    st.markdown("### 📋 Inventory List")

    parts = read_sql("""
        SELECT
            part_code,
            part_name,
            specification,
            unit,
            stock,
            min_stock
        FROM spare_parts
        ORDER BY part_name
    """)

    if not parts.empty:

        search_inventory = st.text_input(
            "🔎 Cari Barang di Inventory",
            placeholder="Ketik nama barang, kode, atau spesifikasi..."
        )

        if search_inventory.strip():

            keyword = search_inventory.lower()

            filtered_parts = parts[
                parts.apply(
                    lambda row: keyword in " ".join([
                        str(row["part_code"] or ""),
                        str(row["part_name"] or ""),
                        str(row["specification"] or "")
                    ]).lower(),
                    axis=1
                )
            ]

        else:
            filtered_parts = parts.copy()

        filtered_parts["Status Stok"] = filtered_parts.apply(
            lambda row: (
                "LOW STOCK"
                if float(row["stock"] or 0) <= float(row["min_stock"] or 0)
                else "NORMAL"
            ),
            axis=1
        )

        st.dataframe(
            filtered_parts,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "📥 Download Inventory CSV",
            data=filtered_parts.to_csv(index=False).encode("utf-8-sig"),
            file_name="inventory_fixed_plant.csv",
            mime="text/csv"
        )

    else:
        st.info("Belum ada barang terdaftar.")

    # =====================================================
    # TRANSACTION HISTORY
    # =====================================================
    st.divider()

    st.markdown("### 📑 Transaction History")

    transactions = read_sql("""
        SELECT
            t.id,
            t.transaction_date,
            t.part_code,
            p.part_name,
            p.specification,
            t.transaction_type,
            t.quantity,
            p.unit,
            t.reference,
            t.remarks
        FROM stock_transactions t
        LEFT JOIN spare_parts p
            ON t.part_code = p.part_code
        ORDER BY t.transaction_date DESC, t.id DESC
    """)

    if not transactions.empty:

        transactions["Transaction Type"] = transactions[
            "transaction_type"
        ].map({
            "IN": "BARANG MASUK",
            "OUT": "BARANG KELUAR"
        }).fillna(transactions["transaction_type"])

        st.dataframe(
            transactions,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "📥 Download Transaction History",
            data=transactions.to_csv(index=False).encode("utf-8-sig"),
            file_name="inventory_transaction_history.csv",
            mime="text/csv"
        )

    else:
        st.info("Belum ada riwayat transaksi.")

# =========================================================
    # EDIT DATA BARANG
    # =========================================================
    
    with tab_edit:
        st.subheader("✏️ EDIT DATA BARANG")
        st.caption("Gunakan fitur ini untuk memperbaiki data barang yang salah input.")
    
        # Ambil daftar barang
        df_edit = pd.read_sql(
            text("""
                SELECT id, part_code, part_name, specification,
                       unit, stock, min_stock
                FROM spare_parts
                ORDER BY part_name
            """),
            engine
        )
    
        if df_edit.empty:
            st.info("Belum ada data barang.")
        else:
            df_edit["display"] = (
                df_edit["part_name"].fillna("") +
                " | " +
                df_edit["part_code"].fillna("")
            )
    
            selected_edit = st.selectbox(
                "Cari barang yang ingin diedit",
                options=df_edit["display"].tolist(),
                key="edit_inventory_select"
            )
    
            selected_row = df_edit[
                df_edit["display"] == selected_edit
            ].iloc[0]
    
            st.divider()
            st.markdown("#### INFORMASI BARANG")
    
            with st.form("edit_inventory_form"):
                col1, col2 = st.columns(2)
    
                with col1:
                    edit_code = st.text_input(
                        "Part Code",
                        value=str(selected_row["part_code"] or "")
                    )
    
                    edit_name = st.text_input(
                        "Nama Barang",
                        value=str(selected_row["part_name"] or "")
                    )
    
                    edit_spec = st.text_area(
                        "Spesifikasi Barang",
                        value=str(selected_row["specification"] or "")
                    )
    
                with col2:
                    edit_unit = st.text_input(
                        "Unit",
                        value=str(selected_row["unit"] or "")
                    )
    
                    edit_min_stock = st.number_input(
                        "Minimum Stock",
                        min_value=0.0,
                        value=float(selected_row["min_stock"] or 0),
                        step=1.0
                    )
    
                    st.number_input(
                        "Stok Saat Ini",
                        value=float(selected_row["stock"] or 0),
                        disabled=True
                    )
    
                save_edit = st.form_submit_button(
                    "💾 SIMPAN PERUBAHAN",
                    use_container_width=True
                )
    
                if save_edit:
                    if not edit_code.strip() or not edit_name.strip():
                        st.error("Part Code dan Nama Barang wajib diisi.")
                    else:
                        try:
                            with engine.begin() as conn:
                                duplicate = conn.execute(
                                    text("""
                                        SELECT COUNT(*)
                                        FROM spare_parts
                                        WHERE part_code = :code
                                        AND id != :id
                                    """),
                                    {
                                        "code": edit_code.strip(),
                                        "id": int(selected_row["id"])
                                    }
                                ).scalar()
    
                                if duplicate:
                                    raise ValueError(
                                        "Part Code sudah digunakan barang lain."
                                    )
    
                                conn.execute(
                                    text("""
                                        UPDATE spare_parts
                                        SET part_code = :code,
                                            part_name = :name,
                                            specification = :spec,
                                            unit = :unit,
                                            min_stock = :min_stock
                                        WHERE id = :id
                                    """),
                                    {
                                        "code": edit_code.strip(),
                                        "name": edit_name.strip(),
                                        "spec": edit_spec.strip(),
                                        "unit": edit_unit.strip(),
                                        "min_stock": edit_min_stock,
                                        "id": int(selected_row["id"])
                                    }
                                )
    
                            st.success("Data barang berhasil diperbarui.")
                            st.rerun()
    
                        except Exception as e:
                            st.error(f"Gagal memperbarui data: {e}")
    
    


# =========================================================
# 9. AI MAINTENANCE ASSISTANT
# =========================================================

elif menu == "AI Maintenance Assistant":

    st.markdown("## 🤖 AI Maintenance Assistant")

    st.info("""
    Assistant ini menganalisis histori BD yang tersimpan di database.
    Analisis bersifat rule-based, bukan model bahasa eksternal.
    """)

    df = read_sql("""
        SELECT event_date, asset_code, plant, issue,
               failure_mode, action, category, remarks
        FROM maintenance_activities
        WHERE UPPER(category)='BD'
        ORDER BY event_date DESC
    """)

    if df.empty:

        st.warning("Belum ada data BD untuk dianalisis.")

    else:

        st.markdown("### 1. Top Recurring Issues")

        issue_analysis = (
            df.groupby("issue")
            .size()
            .reset_index(name="Frequency")
            .sort_values("Frequency", ascending=False)
        )

        st.dataframe(issue_analysis, use_container_width=True)

        st.markdown("### 2. Asset Breakdown Watchlist")

        asset_analysis = (
            df.groupby("asset_code")
            .size()
            .reset_index(name="BD Frequency")
            .sort_values("BD Frequency", ascending=False)
        )

        asset_analysis["Recommendation"] = asset_analysis[
            "BD Frequency"
        ].apply(
            lambda x:
                "HIGH PRIORITY - Investigate recurring failure"
                if x >= 5
                else "MONITOR - Review maintenance history"
                if x >= 3
                else "NORMAL MONITORING"
        )

        st.dataframe(asset_analysis, use_container_width=True)

        st.markdown("### 3. Maintenance Recommendations")

        for _, row in issue_analysis.head(10).iterrows():

            issue_name = str(row["issue"])
            frequency = int(row["Frequency"])

            if frequency >= 5:
                st.error(
                    f"**{issue_name}** — muncul {frequency} kali. "
                    "Prioritaskan root cause analysis dan corrective action permanen."
                )

            elif frequency >= 3:
                st.warning(
                    f"**{issue_name}** — muncul {frequency} kali. "
                    "Periksa histori pekerjaan, kondisi komponen, dan interval inspeksi."
                )

            else:
                st.info(
                    f"**{issue_name}** — muncul {frequency} kali. "
                    "Lanjutkan monitoring dan dokumentasikan kondisi aktual."
                )

        st.markdown("### 4. Asset Detail")

        selected_asset = st.selectbox(
            "Pilih Asset untuk Analisis",
            asset_analysis["asset_code"].astype(str).tolist()
        )

        asset_history = df[
            df["asset_code"].astype(str) == selected_asset
        ]

        st.dataframe(asset_history, use_container_width=True)

        st.markdown("### 5. Suggested Planner Actions")

        st.markdown("""
        1. Identifikasi komponen dengan frekuensi kerusakan tertinggi.
        2. Periksa apakah kerusakan berulang pada lokasi dan komponen yang sama.
        3. Evaluasi kualitas pekerjaan maintenance sebelumnya.
        4. Periksa kesesuaian spare part dan metode perbaikan.
        5. Buat Work Order untuk inspeksi lanjutan.
        6. Pertimbangkan perubahan interval PM setelah evaluasi teknis.
        """)


# =========================================================
# 10. REPORTS & EXPORT
# =========================================================

elif menu == "Reports & Export":

    st.markdown("## 📑 Reports & Export Center")

    report_type = st.selectbox(
        "Pilih Jenis Report",
        [
            "Maintenance Activity",
            "Breakdown Only",
            "Work Order",
            "Preventive Maintenance",
            "Spare Parts",
            "Stock Transactions",
            "Asset Register"
        ]
    )

    if report_type == "Maintenance Activity":
        report = read_sql("""
            SELECT * FROM maintenance_activities
            ORDER BY event_date DESC
        """)
        filename = "maintenance_activity_report.csv"

    elif report_type == "Breakdown Only":
        report = read_sql("""
            SELECT * FROM maintenance_activities
            WHERE UPPER(category)='BD'
            ORDER BY event_date DESC
        """)
        filename = "breakdown_report.csv"

    elif report_type == "Work Order":
        report = read_sql("""
            SELECT * FROM work_orders
            ORDER BY created_date DESC
        """)
        filename = "work_order_report.csv"

    elif report_type == "Preventive Maintenance":
        report = read_sql("""
            SELECT * FROM pm_plans
            ORDER BY next_due ASC
        """)
        filename = "preventive_maintenance_report.csv"

    elif report_type == "Spare Parts":
        report = read_sql("""
            SELECT * FROM spare_parts
            ORDER BY part_name
        """)
        filename = "spare_parts_report.csv"

    elif report_type == "Stock Transactions":
        report = read_sql("""
            SELECT * FROM stock_transactions
            ORDER BY transaction_date DESC
        """)
        filename = "stock_transactions_report.csv"

    else:
        report = get_assets()
        filename = "asset_register_report.csv"

    st.markdown(f"### {report_type}")

    if not report.empty:

        st.dataframe(report, use_container_width=True)

        st.download_button(
            "⬇️ Download CSV Report",
            report.to_csv(index=False).encode("utf-8-sig"),
            filename,
            "text/csv",
            use_container_width=True
        )

    else:
        st.info("Tidak ada data untuk report ini.")


# =========================================================
# FOOTER
# =========================================================

st.markdown("""
<div style="margin-top:35px;padding:14px 2px;border-top:1px solid #dfe7ed;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;">
  <span style="color:#728496;font-size:11px;font-weight:700;letter-spacing:.06em;">EMAS · FIXED PLANT MONITORING</span>
  <span style="color:#91a0ad;font-size:11px;">ADVANCED CMMS · VERSION 4.0</span>
</div>
""", unsafe_allow_html=True)
