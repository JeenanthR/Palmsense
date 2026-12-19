"""ui.py - PalmSense design system. Restrained, enterprise-grade UI (dark & light), IBM Plex typography."""
from __future__ import annotations

import html
import streamlit as st

LIGHT_VARS = """
  color-scheme: light;
  --ps-bg: #F5F6F8;
  --ps-sidebar: #FFFFFF;
  --ps-surface: #FFFFFF;
  --ps-surface-2: #F9FAFB;
  --ps-sunken: #F0F2F5;
  --ps-border: #E2E5EA;
  --ps-border-strong: #C8CED7;
  --ps-text: #0F1623;
  --ps-text-soft: #3A4455;
  --ps-muted: #667084;
  --ps-accent: #1F55C4;
  --ps-accent-solid: #1F55C4;
  --ps-accent-hover: #1A47A3;
  --ps-accent-fg: #FFFFFF;
  --ps-accent-soft: rgba(31, 85, 196, 0.08);
  --ps-ok: #1B7F54;
  --ps-warn: #9A5F0C;
  --ps-danger: #B4342E;
  --ps-ok-bg: rgba(27, 127, 84, 0.08);
  --ps-warn-bg: rgba(154, 95, 12, 0.09);
  --ps-danger-bg: rgba(180, 52, 46, 0.08);
  --ps-shadow: 0 1px 2px rgba(15, 22, 35, 0.04);
  --ps-scroll: #C9D0DA;
  --ps-bg-image:
    radial-gradient(circle at 82% 14%, rgba(31, 85, 196, 0.12), transparent 45%),
    radial-gradient(circle at 14% 84%, rgba(99, 102, 241, 0.10), transparent 48%),
    radial-gradient(circle at 50% 48%, rgba(14, 165, 233, 0.06), transparent 55%),
    var(--ps-bg);
  --ps-glass-bg: rgba(255, 255, 255, 0.78);
"""

DARK_VARS = """
  color-scheme: dark;
  --ps-bg: #070B14;
  --ps-sidebar: #0B101D;
  --ps-surface: #12151B;
  --ps-surface-2: #171B22;
  --ps-sunken: #0D1014;
  --ps-border: #242A35;
  --ps-border-strong: #36404F;
  --ps-text: #E9ECF1;
  --ps-text-soft: #B9C0CC;
  --ps-muted: #7F8999;
  --ps-accent: #7FA6F5;
  --ps-accent-solid: #3F72DE;
  --ps-accent-hover: #5A89EA;
  --ps-accent-fg: #FFFFFF;
  --ps-accent-soft: rgba(127, 166, 245, 0.14);
  --ps-ok: #3DC58B;
  --ps-warn: #E2A93B;
  --ps-danger: #EE6B64;
  --ps-ok-bg: rgba(61, 197, 139, 0.10);
  --ps-warn-bg: rgba(226, 169, 59, 0.10);
  --ps-danger-bg: rgba(238, 107, 100, 0.10);
  --ps-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
  --ps-scroll: #2A3240;
  --ps-bg-image:
    radial-gradient(circle at 82% 14%, rgba(59, 130, 246, 0.34), transparent 45%),
    radial-gradient(circle at 14% 84%, rgba(99, 102, 241, 0.28), transparent 48%),
    radial-gradient(circle at 50% 48%, rgba(14, 165, 233, 0.12), transparent 55%),
    linear-gradient(180deg, #070B14 0%, #0A0E1A 100%);
  --ps-glass-bg: rgba(15, 23, 42, 0.58);
"""

BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Noto+Sans+Sinhala:wght@400;500;600&family=Noto+Sans+Tamil:wght@400;500;600&display=swap');

:root {
  --ps-font-sans: 'IBM Plex Sans', 'Noto Sans Sinhala', 'Noto Sans Tamil', system-ui, -apple-system, 'Segoe UI', sans-serif;
  --ps-font-mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  --ps-radius: 8px;
  --ps-radius-sm: 6px;
  --ps-gutter: clamp(0.9rem, 2.4vw, 2.5rem);
}

/* ============ 1. TYPOGRAPHY & CANVAS ============ */
html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"],
.stMarkdown, .stText, p, label, a, li, td, th, button, input, textarea, select,
[data-testid="stCaptionContainer"], [data-baseweb="tab"], [data-baseweb="select"],
[data-baseweb="input"], [data-baseweb="textarea"], [data-testid="stDataFrame"],
h1, h2, h3, h4, h5, h6 {
  font-family: var(--ps-font-sans) !important;
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}
h1, h2, h3, h4 { letter-spacing: -0.012em !important; font-weight: 600 !important; }

[data-testid="stIconMaterial"], .material-icons, .material-symbols-rounded,
span[class*="material-symbols"] {
  font-family: 'Material Symbols Rounded', 'Material Icons' !important;
}
code, pre, kbd, samp, .ps-mono, .stCode, [data-testid="stCode"], [data-testid="stCode"] *,
[data-testid="stMetricValue"] {
  font-family: var(--ps-font-mono) !important;
}

[data-testid="stAppDeployButton"], .stAppDeployButton, #MainMenu, footer { display: none !important; }
[data-testid="stHeader"] { background: transparent !important; height: 2.75rem !important; }
[data-testid="stHeader"] button, [data-testid="stSidebarCollapseButton"] button, [data-testid="stExpandSidebarButton"] {
  color: var(--ps-text-soft) !important;
}

[data-testid="stAppViewContainer"] {
  background: var(--ps-bg-image) !important;
  background-attachment: fixed !important;
  color: var(--ps-text) !important;
}
html { scroll-behavior: smooth; }
::selection { background: var(--ps-accent-soft); }
*:focus-visible { outline: 2px solid var(--ps-accent) !important; outline-offset: 2px !important; }
* { scrollbar-width: thin; scrollbar-color: var(--ps-scroll) transparent; }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-thumb { background: var(--ps-scroll); border-radius: 8px; }

/* ============ 2. GRID ============ */
.block-container {
  padding-top: 1.5rem !important;
  padding-bottom: 4rem !important;
  padding-left: var(--ps-gutter) !important;
  padding-right: var(--ps-gutter) !important;
  max-width: 1200px !important;
}
[data-testid="stHorizontalBlock"] { align-items: stretch !important; gap: clamp(0.75rem, 1.4vw, 1.25rem) !important; }
[data-testid="stColumn"], [data-testid="column"] { display: flex !important; flex-direction: column !important; min-width: 0 !important; }
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] { flex: 1 1 auto; }

[data-testid="stElementContainer"]:has(.ps-card),
[data-testid="stElementContainer"]:has(.ps-stat),
[data-testid="stElementContainer"]:has(.ps-card) [data-testid="stMarkdown"],
[data-testid="stElementContainer"]:has(.ps-stat) [data-testid="stMarkdown"],
[data-testid="stElementContainer"]:has(.ps-card) [data-testid="stMarkdownContainer"],
[data-testid="stElementContainer"]:has(.ps-stat) [data-testid="stMarkdownContainer"] {
  flex: 1 1 auto; height: 100%;
}

[data-testid="stAppViewContainer"] p, [data-testid="stAppViewContainer"] li {
  color: var(--ps-text-soft); line-height: 1.6; font-size: 0.925rem;
}
[data-testid="stAppViewContainer"] h1, [data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3, [data-testid="stAppViewContainer"] h4,
[data-testid="stAppViewContainer"] label, [data-testid="stWidgetLabel"] p { color: var(--ps-text) !important; }
[data-testid="stWidgetLabel"] p { font-size: 0.85rem !important; font-weight: 500 !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--ps-muted) !important; font-size: 0.82rem !important; }

/* ============ 3. SIDEBAR ============ */
[data-testid="stSidebar"] { background: var(--ps-sidebar) !important; border-right: 1px solid var(--ps-border) !important; }
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding-top: 1rem !important; }
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label { color: var(--ps-text-soft); }

.ps-brand { display: flex; align-items: center; gap: 12px; margin: 4px 0 16px 0; }
.ps-brand-logo { width: 36px; height: 36px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; color: var(--ps-accent); }
.ps-brand-logo svg { width: 36px; height: 36px; }
.ps-brand-name { font-weight: 600; font-size: 1.08rem; line-height: 1.1; color: var(--ps-text); letter-spacing: -0.015em; }
.ps-brand-tag { font-size: 0.72rem; color: var(--ps-muted); margin-top: 3px; }

.ps-user { background: var(--ps-surface-2); border: 1px solid var(--ps-border); border-radius: var(--ps-radius); padding: 12px 14px; margin-bottom: 10px; }
.ps-user .u-lbl { font-family: var(--ps-font-mono); font-size: 0.66rem; color: var(--ps-muted); text-transform: uppercase; letter-spacing: 0.08em; }
.ps-user .u-name { font-weight: 600; font-size: 0.95rem; margin: 5px 0 6px 0; color: var(--ps-text); word-break: break-word; }
.ps-user .u-meta { font-size: 0.76rem; color: var(--ps-muted); }

.ps-status { display: flex; align-items: center; gap: 8px; font-size: 0.78rem; color: var(--ps-muted); padding: 8px 12px; border-radius: var(--ps-radius-sm); background: var(--ps-sunken); border: 1px solid var(--ps-border); }
.ps-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--ps-ok); }
.ps-dot.off { background: var(--ps-warn); }

[data-testid="stSidebarNav"] span[data-testid="stSidebarNavSectionHeader"], [data-testid="stSidebarNav"] div[role="heading"] {
  font-family: var(--ps-font-mono) !important; font-size: 0.64rem !important; font-weight: 500 !important;
  text-transform: uppercase !important; letter-spacing: 0.12em !important; color: var(--ps-muted) !important; margin-top: 1rem !important;
}
[data-testid="stSidebarNav"] a {
  border-radius: var(--ps-radius-sm) !important; padding: 0.45rem 0.7rem !important; margin: 1px 0 !important;
  font-size: 0.875rem !important; font-weight: 500 !important; color: var(--ps-text-soft) !important;
  border-left: 2px solid transparent !important; transition: background 0.14s ease, color 0.14s ease !important;
}
[data-testid="stSidebarNav"] a:hover { background: var(--ps-surface-2) !important; color: var(--ps-text) !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] {
  background: var(--ps-accent-soft) !important; color: var(--ps-accent) !important; font-weight: 600 !important;
  border-left: 2px solid var(--ps-accent) !important;
}

/* ============ 4. PAGE HEADER ============ */
.ps-page { padding: 4px 0 22px 0; margin-bottom: 8px; border-bottom: 1px solid var(--ps-border); }
.ps-eyebrow { font-family: var(--ps-font-mono); font-size: 0.7rem; font-weight: 500; letter-spacing: 0.12em; text-transform: uppercase; color: var(--ps-accent); }
.ps-page h1 {
  font-size: clamp(1.65rem, 3.2vw, 2.2rem) !important; font-weight: 600 !important; line-height: 1.15 !important;
  margin: 10px 0 10px 0 !important; color: var(--ps-text) !important; letter-spacing: -0.022em !important;
}
.ps-page p { color: var(--ps-muted) !important; font-size: clamp(0.9rem, 1.3vw, 0.98rem) !important; line-height: 1.6 !important; max-width: 760px; margin: 0 !important; }

/* ============ 5. CARDS ============ */
.ps-card {
  background: var(--ps-glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid var(--ps-border); border-radius: var(--ps-radius);
  padding: 18px 20px; height: 100%; display: flex; flex-direction: column; justify-content: flex-start;
  box-shadow: var(--ps-shadow); transition: border-color 0.15s ease;
}
.ps-card:hover { border-color: var(--ps-border-strong); }
.ps-card-idx { font-family: var(--ps-font-mono); font-size: 0.72rem; font-weight: 500; color: var(--ps-accent); letter-spacing: 0.08em; }
.ps-card h4 { margin: 10px 0 6px 0 !important; font-size: 0.98rem !important; font-weight: 600 !important; color: var(--ps-text) !important; }
.ps-card p { color: var(--ps-muted) !important; font-size: 0.875rem !important; line-height: 1.55 !important; margin: 0 !important; }

/* ============ 6. CONTAINERS ============ */
[data-testid="stVerticalBlockBorderWrapper"], [class*="st-key-ps-box"], div[data-testid="stForm"], [data-testid="stExpander"] {
  background: var(--ps-glass-bg) !important;
  backdrop-filter: blur(12px) !important;
  -webkit-backdrop-filter: blur(12px) !important;
  border: 1px solid var(--ps-border) !important;
  border-radius: var(--ps-radius) !important;
  box-shadow: var(--ps-shadow) !important;
}
[data-testid="stVerticalBlockBorderWrapper"], [class*="st-key-ps-box"] { padding: 1.15rem 1.3rem !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary p { color: var(--ps-text) !important; font-weight: 500; }
[data-testid="stAlert"] { border-radius: var(--ps-radius) !important; border: 1px solid var(--ps-border) !important; }
[data-testid="stAlert"] p { color: var(--ps-text-soft) !important; }

/* ============ 7. KPI TILES ============ */
.ps-stat, [data-testid="stMetric"] {
  background: var(--ps-glass-bg) !important;
  backdrop-filter: blur(12px) !important;
  -webkit-backdrop-filter: blur(12px) !important;
  border: 1px solid var(--ps-border) !important;
  border-radius: var(--ps-radius) !important;
  padding: 14px 18px !important;
  box-shadow: var(--ps-shadow) !important;
  height: 100%;
}
.ps-stat .lbl, [data-testid="stMetricLabel"] {
  color: var(--ps-muted) !important; font-family: var(--ps-font-mono) !important; font-size: 0.66rem !important;
  font-weight: 500 !important; text-transform: uppercase !important; letter-spacing: 0.09em !important;
}
.ps-stat .val, [data-testid="stMetricValue"] {
  font-size: clamp(1.3rem, 2.3vw, 1.65rem) !important; font-weight: 600 !important; margin-top: 8px !important;
  color: var(--ps-text) !important; line-height: 1.15 !important; word-break: break-word; font-variant-numeric: tabular-nums; letter-spacing: -0.02em;
}
.ps-stat .sub { color: var(--ps-muted) !important; font-size: 0.78rem !important; margin-top: 6px !important; }

/* ============ 8. SECTIONS ============ */
.ps-section { margin: 34px 0 16px 0; padding-bottom: 10px; border-bottom: 1px solid var(--ps-border); }
.ps-section h3 { margin: 0 !important; font-size: clamp(1rem, 1.8vw, 1.12rem) !important; font-weight: 600 !important; color: var(--ps-text) !important; }
.ps-section p { margin: 4px 0 0 0 !important; color: var(--ps-muted) !important; font-size: 0.86rem !important; }
.ps-divider { height: 1px; margin: 26px 0; background: var(--ps-border); }

/* ============ 9. PIPELINE STEPS ============ */
.ps-steps {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  border: 1px solid var(--ps-border); border-radius: var(--ps-radius); overflow: hidden;
  background: var(--ps-glass-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
}
.ps-step { padding: 12px 16px; border-right: 1px solid var(--ps-border); display: flex; flex-direction: column; gap: 4px; }
.ps-step:last-child { border-right: none; }
.ps-step .n { font-family: var(--ps-font-mono); font-size: 0.7rem; color: var(--ps-accent); letter-spacing: 0.08em; }
.ps-step .t { font-size: 0.86rem; font-weight: 500; color: var(--ps-text); line-height: 1.35; }

/* ============ 10. RESULT BANNERS, PILLS, TAGS ============ */
.ps-result { border-radius: var(--ps-radius); padding: 16px 20px; display: flex; gap: 16px; align-items: flex-start; margin: 14px 0 18px 0; border: 1px solid var(--ps-border); }
.ps-result-tag { font-family: var(--ps-font-mono); font-size: 0.66rem; font-weight: 500; letter-spacing: 0.1em; text-transform: uppercase; padding-top: 4px; flex-shrink: 0; min-width: 64px; }
.ps-result h2 { margin: 0 !important; font-size: clamp(1rem, 1.8vw, 1.12rem) !important; font-weight: 600 !important; color: var(--ps-text) !important; }
.ps-result p { margin: 4px 0 0 0 !important; color: var(--ps-text-soft) !important; font-size: 0.88rem !important; }
.ps-ok { background: var(--ps-ok-bg); border-left: 3px solid var(--ps-ok); } .ps-ok .ps-result-tag { color: var(--ps-ok); }
.ps-fail { background: var(--ps-danger-bg); border-left: 3px solid var(--ps-danger); } .ps-fail .ps-result-tag { color: var(--ps-danger); }
.ps-warn { background: var(--ps-warn-bg); border-left: 3px solid var(--ps-warn); } .ps-warn .ps-result-tag { color: var(--ps-warn); }

.ps-pill { display: inline-block; padding: 2px 8px; border-radius: 4px; font-family: var(--ps-font-mono); font-size: 0.68rem; font-weight: 500; letter-spacing: 0.03em; border: 1px solid transparent; }
.ps-pill.ok  { background: var(--ps-ok-bg); color: var(--ps-ok); }
.ps-pill.mid { background: var(--ps-warn-bg); color: var(--ps-warn); }
.ps-pill.no  { background: var(--ps-sunken); color: var(--ps-muted); border-color: var(--ps-border); }
.ps-pill.cv  { background: var(--ps-accent-soft); color: var(--ps-accent); }
.ps-pill.ai  { background: var(--ps-sunken); color: var(--ps-text-soft); border-color: var(--ps-border-strong); }

.ps-kicker { font-family: var(--ps-font-mono); font-size: 0.68rem; font-weight: 500; letter-spacing: 0.12em; text-transform: uppercase; color: var(--ps-accent); }

/* ============ 11. BUTTONS, TABS, INPUTS ============ */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button, .stLinkButton > a,
[data-testid="stPageLink-NavLink"], [data-testid="stPageLink"] a {
  min-height: 38px !important; border-radius: var(--ps-radius-sm) !important; font-weight: 500 !important; font-size: 0.875rem !important;
  padding: 0.4rem 1rem !important; border: 1px solid var(--ps-border-strong) !important; background: var(--ps-surface) !important;
  color: var(--ps-text) !important; transition: border-color 0.14s ease, background 0.14s ease !important; box-shadow: none !important;
}
.stButton > button p, .stFormSubmitButton > button p, .stDownloadButton > button p, [data-testid="stPageLink-NavLink"] p { color: inherit !important; font-size: 0.875rem !important; }
.stButton > button:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover, .stLinkButton > a:hover,
[data-testid="stPageLink-NavLink"]:hover, [data-testid="stPageLink"] a:hover {
  border-color: var(--ps-accent) !important; background: var(--ps-accent-soft) !important; color: var(--ps-text) !important;
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background: var(--ps-accent-solid) !important; border: 1px solid var(--ps-accent-solid) !important; color: var(--ps-accent-fg) !important; font-weight: 600 !important;
}
.stButton > button[kind="primary"] p, .stFormSubmitButton > button[kind="primary"] p { color: var(--ps-accent-fg) !important; }
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {
  background: var(--ps-accent-hover) !important; border-color: var(--ps-accent-hover) !important; color: var(--ps-accent-fg) !important;
}
.stButton > button:disabled { opacity: 0.45 !important; }

/* Underline tabs */
.stTabs [data-baseweb="tab-list"] { gap: 26px !important; background: transparent !important; padding: 0 !important; border: none !important; border-bottom: 1px solid var(--ps-border) !important; overflow-x: auto; }
.stTabs [data-baseweb="tab"] {
  padding: 10px 2px !important; background: transparent !important; border: none !important; border-bottom: 2px solid transparent !important;
  border-radius: 0 !important; color: var(--ps-muted) !important; font-weight: 500 !important; font-size: 0.88rem !important; white-space: nowrap; margin-bottom: -1px;
}
.stTabs [data-baseweb="tab"]:hover { color: var(--ps-text) !important; }
.stTabs [aria-selected="true"] { color: var(--ps-text) !important; border-bottom: 2px solid var(--ps-accent) !important; font-weight: 600 !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }

/* Upload / camera */
[data-testid="stFileUploaderDropzone"], [data-testid="stCameraInput"] {
  border-radius: var(--ps-radius) !important; background: var(--ps-sunken) !important; border: 1px dashed var(--ps-border-strong) !important;
  padding: 1.15rem !important; transition: border-color 0.15s ease !important;
}
[data-testid="stFileUploaderDropzone"]:hover, [data-testid="stCameraInput"]:hover { border-color: var(--ps-accent) !important; }
[data-testid="stFileUploaderDropzone"] *, [data-testid="stFileUploaderDropzone"] small { color: var(--ps-text-soft) !important; }
[data-testid="stFileUploaderDropzone"] button { color: var(--ps-text) !important; background: var(--ps-surface) !important; border: 1px solid var(--ps-border-strong) !important; }

/* Fields */
div[data-baseweb="input"] > div, div[data-baseweb="textarea"] > div, div[data-baseweb="select"] > div {
  background-color: var(--ps-surface) !important; color: var(--ps-text) !important; border-color: var(--ps-border-strong) !important; border-radius: var(--ps-radius-sm) !important;
}
div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea, div[data-baseweb="select"] * { color: var(--ps-text) !important; }
div[data-baseweb="input"] > div:focus-within, div[data-baseweb="textarea"] > div:focus-within, div[data-baseweb="select"] > div:focus-within {
  border-color: var(--ps-accent) !important; box-shadow: 0 0 0 3px var(--ps-accent-soft) !important;
}
[data-baseweb="popover"] ul, [data-baseweb="menu"], [data-baseweb="popover"] [role="listbox"] { background: var(--ps-surface) !important; color: var(--ps-text) !important; }
[data-baseweb="popover"] li { color: var(--ps-text) !important; }
[data-testid="stRadio"] label p, [data-testid="stCheckbox"] label p, [data-testid="stToggle"] label p { color: var(--ps-text-soft) !important; }

/* Chat */
[data-testid="stChatMessage"] { background: var(--ps-glass-bg) !important; backdrop-filter: blur(12px) !important; -webkit-backdrop-filter: blur(12px) !important; border: 1px solid var(--ps-border) !important; border-radius: var(--ps-radius) !important; padding: 0.9rem 1.1rem !important; box-shadow: none !important; }
[data-testid="stChatInput"] { background: var(--ps-surface) !important; border: 1px solid var(--ps-border-strong) !important; border-radius: var(--ps-radius) !important; }
[data-testid="stChatInput"] textarea { color: var(--ps-text) !important; }
[data-testid="stBottom"], [data-testid="stBottomBlockContainer"] { background: transparent !important; }
[data-testid="stImage"] img { border-radius: var(--ps-radius) !important; border: 1px solid var(--ps-border) !important; }

.ps-empty { text-align: center; padding: 40px 24px; border-radius: var(--ps-radius); background: var(--ps-glass-bg); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); border: 1px dashed var(--ps-border-strong); margin: 12px 0; }
.ps-empty .em-icon { font-family: var(--ps-font-mono); font-size: 0.7rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--ps-accent); margin-bottom: 8px; }
.ps-empty h4 { margin: 0 0 4px 0 !important; font-size: 0.98rem !important; font-weight: 600 !important; color: var(--ps-text) !important; }
.ps-empty p { margin: 0 !important; font-size: 0.86rem !important; color: var(--ps-muted) !important; }

.ps-disclaimer { border: 1px solid var(--ps-border); border-left: 3px solid var(--ps-warn); background: var(--ps-warn-bg); padding: 12px 16px; border-radius: var(--ps-radius); color: var(--ps-text-soft) !important; font-size: 0.85rem; line-height: 1.55; }
.ps-disclaimer b { color: var(--ps-text); font-weight: 600; margin-right: 6px; }
.ps-mono { font-family: var(--ps-font-mono) !important; }

/* ============ 11b. PANELS, LISTS, TABLES ============ */
[class*="st-key-ps-box"] { height: 100%; }
[class*="st-key-ps-box"] > [data-testid="stVerticalBlock"] { gap: 0.65rem; }

.ps-plan-title { font-size: clamp(1.1rem, 2vw, 1.3rem); font-weight: 600; letter-spacing: -0.018em; color: var(--ps-text); margin: 8px 0 4px 0; }
.ps-list { list-style: none !important; margin: 10px 0 14px 0 !important; padding: 0 !important; }
.ps-list li { position: relative; padding: 8px 0 8px 20px !important; color: var(--ps-text-soft); font-size: 0.9rem; line-height: 1.5; border-bottom: 1px solid var(--ps-border); list-style: none !important; }
.ps-list li:last-child { border-bottom: none; }
.ps-list li::before { content: ""; position: absolute; left: 2px; top: 16px; width: 6px; height: 6px; border-radius: 1px; background: var(--ps-accent); }
.ps-list code { font-family: var(--ps-font-mono) !important; font-size: 0.8rem; }

.ps-table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
.ps-table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
.ps-table td { padding: 10px 8px; border-bottom: 1px solid var(--ps-border); vertical-align: middle; color: var(--ps-text-soft); }
.ps-table td:first-child { font-weight: 600; color: var(--ps-text); white-space: nowrap; padding-left: 0; }
.ps-table tr:last-child td { border-bottom: none; }
.ps-bar { background: var(--ps-sunken); border: 1px solid var(--ps-border); border-radius: 2px; height: 6px; margin-bottom: 3px; }
.ps-bar-fill { height: 100%; border-radius: 1px; background: var(--ps-accent); }

.ps-avatar { width: min(150px, 100%); aspect-ratio: 1; border-radius: var(--ps-radius); display: flex; align-items: center; justify-content: center; font-size: 3rem; font-weight: 600; background: var(--ps-accent-soft); color: var(--ps-accent); border: 1px solid var(--ps-border); }

/* ============ 12. RESPONSIVE ============ */
@media (max-width: 1024px) { .block-container { max-width: 100% !important; } }
@media (max-width: 900px) {
  [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; }
  [data-testid="stColumn"], [data-testid="column"] { flex: 1 1 calc(50% - 0.8rem) !important; min-width: calc(50% - 0.8rem) !important; width: auto !important; }
}
@media (max-width: 640px) {
  [data-testid="stColumn"], [data-testid="column"] { flex: 1 1 100% !important; min-width: 100% !important; }
  .block-container { padding-top: 0.75rem !important; padding-bottom: 2.5rem !important; }
  .ps-page { padding-bottom: 16px; }
  .ps-card { padding: 16px; }
  .ps-result { padding: 14px 16px; gap: 12px; flex-direction: column; }
  .ps-section { margin: 26px 0 14px 0; }
  .ps-step { border-right: none; border-bottom: 1px solid var(--ps-border); }
  .ps-step:last-child { border-bottom: none; }
  [data-testid="stVerticalBlockBorderWrapper"], [class*="st-key-ps-box"] { padding: 0.9rem !important; }
  [data-testid="stFileUploaderDropzone"], [data-testid="stCameraInput"] { padding: 0.9rem !important; }
  .stButton > button, .stFormSubmitButton > button, .stDownloadButton > button { min-height: 44px !important; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; scroll-behavior: auto !important; } }
"""

PALM_BIOMETRIC_SVG = """
<svg width="36" height="36" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect x="1" y="1" width="34" height="34" rx="8" stroke="currentColor" stroke-width="1.5"/>
  <path d="M8 13c2.4-3.4 5.9-5.2 10-5.2s7.6 1.8 10 5.2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
  <path d="M9.5 24c0-5 3.8-9 8.5-9s8.5 4 8.5 9" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
  <path d="M13.5 26c0-3.1 2-5.5 4.5-5.5s4.5 2.4 4.5 5.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
  <path d="M18 27.5V25" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
</svg>
"""


def render_theme_toggle() -> str:
    """Dark/Light switcher in the sidebar, synced to theme_pref."""
    current = st.session_state.get("theme_pref", "dark")
    if current not in ("dark", "light"):
        current = "dark"
        st.session_state["theme_pref"] = "dark"

    is_light = st.sidebar.toggle(
        "Switch to light mode" if current == "dark" else "Switch to dark mode",
        value=(current == "light"),
        key="palmsense_theme_toggle",
    )
    st.session_state["theme_pref"] = "light" if is_light else "dark"
    return st.session_state["theme_pref"]


def inject_css(theme: str = "dark"):
    theme_css = f":root {{ {LIGHT_VARS if theme == 'light' else DARK_VARS} }}"
    st.markdown(f"<style>\n{theme_css}\n{BASE_CSS}\n</style>", unsafe_allow_html=True)


def plotly_layout(**overrides) -> dict:
    """Theme-aware Plotly layout."""
    theme = st.session_state.get("theme_pref", "dark")
    font_color = "#0F1623" if theme == "light" else "#E9ECF1"
    grid_color = "rgba(15, 22, 35, 0.08)" if theme == "light" else "rgba(148, 163, 184, 0.14)"
    base = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": font_color, "family": "IBM Plex Sans, sans-serif", "size": 12},
        colorway=["#4F83F0", "#3DC58B", "#E2A93B", "#EE6B64", "#9B8CF0", "#5BC0DE"],
        xaxis=dict(gridcolor=grid_color, zerolinecolor=grid_color),
        yaxis=dict(gridcolor=grid_color, zerolinecolor=grid_color),
        margin=dict(l=14, r=14, t=42, b=14),
        autosize=True,
    )
    base.update(overrides)
    return base


def hero(badge: str, title: str, subtitle: str, show_art: bool = True):
    """Page header: eyebrow, title, one-line description. (show_art kept for compatibility.)"""
    st.markdown(
        f'<div class="ps-page"><div class="ps-eyebrow">{html.escape(badge)}</div>'
        f'<h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def section(title: str, subtitle: str = ""):
    sub = f"<p>{html.escape(subtitle)}</p>" if subtitle else ""
    st.markdown(f'<div class="ps-section"><h3>{html.escape(title)}</h3>{sub}</div>', unsafe_allow_html=True)


def divider():
    st.markdown('<div class="ps-divider"></div>', unsafe_allow_html=True)


def card(icon: str, title: str, text: str):
    """Info card. `icon` is shown as a small index label (e.g. '01')."""
    idx = f'<div class="ps-card-idx">{html.escape(icon)}</div>' if icon else ""
    st.markdown(
        f'<div class="ps-card">{idx}<h4>{html.escape(title)}</h4><p>{html.escape(text)}</p></div>',
        unsafe_allow_html=True,
    )


def empty_state(icon: str, title: str, subtitle: str):
    tag = f'<div class="em-icon">{html.escape(icon)}</div>' if icon else ""
    st.markdown(
        f'<div class="ps-empty">{tag}<h4>{html.escape(title)}</h4><p>{html.escape(subtitle)}</p></div>',
        unsafe_allow_html=True,
    )


def flow(steps: list[str]):
    cells = "".join(
        f'<div class="ps-step"><span class="n">{i + 1:02d}</span><span class="t">{html.escape(s)}</span></div>'
        for i, s in enumerate(steps)
    )
    st.markdown(f'<div class="ps-steps">{cells}</div>', unsafe_allow_html=True)


def result_banner(kind: str, title: str, detail: str):
    tag = {"ok": "Success", "fail": "Failed", "warn": "Notice"}[kind]
    st.markdown(
        f'<div class="ps-result ps-{kind}"><div class="ps-result-tag">{tag}</div><div>'
        f'<h2>{html.escape(title)}</h2><p>{html.escape(detail)}</p></div></div>',
        unsafe_allow_html=True,
    )


def stat(label: str, value: str, sub: str = ""):
    st.markdown(
        f'<div class="ps-stat"><div class="lbl">{html.escape(label)}</div>'
        f'<div class="val">{html.escape(value)}</div>'
        f'<div class="sub">{html.escape(sub)}</div></div>',
        unsafe_allow_html=True,
    )


def pill(text: str, kind: str = "no") -> str:
    return f'<span class="ps-pill {kind}">{html.escape(text)}</span>'


def disclaimer(text: str):
    st.markdown(f'<div class="ps-disclaimer"><b>Note</b>{html.escape(text)}</div>', unsafe_allow_html=True)


def stage_gallery(stages: dict, cols: int = 4):
    items = list(stages.items())
    for i in range(0, len(items), cols):
        row = st.columns(cols)
        for col, (name, img) in zip(row, items[i:i + cols]):
            with col:
                st.image(img, caption=name, width="stretch")


PHOTO_TIPS = (
    "**Capture guidelines:** open palm facing the lens · fingers upward and slightly separated · "
    "plain contrasting background · even lighting without flash · entire hand inside the frame."
)


def image_input(label: str, key: str, help_text: str = ""):
    """Upload OR webcam capture with a Remove button. Returns raw bytes or None."""
    ver_key = f"{key}_ver"
    ver = st.session_state.get(ver_key, 0)
    mode = st.radio(label, ["Upload", "Camera"], horizontal=True, key=f"{key}_mode", help=help_text)
    if mode == "Upload":
        f = st.file_uploader(
            "JPG / JPEG / PNG",
            type=["jpg", "jpeg", "png"],
            key=f"{key}_file_{ver}",
            label_visibility="collapsed",
        )
    else:
        f = st.camera_input("Capture palm", key=f"{key}_cam_{ver}", label_visibility="collapsed")
    if f is not None:
        if st.button("Remove image", key=f"{key}_remove_{ver}"):
            st.session_state[ver_key] = ver + 1
            st.rerun()
        return f.getvalue()
    return None


def multi_palm_input(key_prefix: str, min_photos: int = 3) -> list[tuple[str, bytes]]:
    """Multi-photo Upload + Camera capture with per-image and bulk Remove controls."""
    up_ver_key = f"{key_prefix}_up_ver"
    cam_ver_key = f"{key_prefix}_cam_ver"
    caps_key = f"{key_prefix}_caps"
    up_ver = st.session_state.get(up_ver_key, 0)
    cam_ver = st.session_state.get(cam_ver_key, 0)
    caps: list[bytes] = st.session_state.setdefault(caps_key, [])

    tab_up, tab_cam = st.tabs(["Upload photos", "Use camera"])
    with tab_up:
        files = st.file_uploader(
            f"Upload {min_photos}-5 photos",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=True,
            label_visibility="collapsed",
            key=f"{key_prefix}_files_{up_ver}",
        )
        if files:
            if st.button("Remove uploaded photos", key=f"{key_prefix}_clr_up_{up_ver}"):
                st.session_state[up_ver_key] = up_ver + 1
                st.rerun()
    with tab_cam:
        shot = st.camera_input("Capture", label_visibility="collapsed", key=f"{key_prefix}_cam_{cam_ver}")
        c1, c2 = st.columns(2)
        if c1.button("Add this capture", disabled=shot is None, width="stretch", key=f"{key_prefix}_add_cap"):
            caps.append(shot.getvalue())
            st.session_state[cam_ver_key] = cam_ver + 1
            st.rerun()
        if c2.button("Clear all captures", disabled=not caps, width="stretch", key=f"{key_prefix}_clr_cap"):
            st.session_state[caps_key] = []
            st.session_state[cam_ver_key] = cam_ver + 1
            st.rerun()

        if caps:
            st.caption(f"Captured photos: {len(caps)}")
            cols = st.columns(min(len(caps), 4))
            for idx, img_bytes in enumerate(caps):
                with cols[idx % len(cols)]:
                    st.image(img_bytes, caption=f"Capture {idx + 1}", width="stretch")
                    if st.button("Remove", key=f"{key_prefix}_rm_cap_{idx}", width="stretch"):
                        caps.pop(idx)
                        st.rerun()
        else:
            st.caption("Captured photos: 0")

    images = [(f.name, f.getvalue()) for f in (files or [])]
    images += [(f"camera_{i + 1}.png", b) for i, b in enumerate(st.session_state.get(caps_key, []))]
    return images


def page_link_to(page_key: str, label: str, width: str = "stretch"):
    """Render a st.page_link to a named st.Page registered in app.py."""
    page = st.session_state.get("_pages", {}).get(page_key)
    if page is not None:
        st.page_link(page, label=label, width=width)
