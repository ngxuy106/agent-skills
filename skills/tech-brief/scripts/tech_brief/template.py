"""Self-contained modern editorial HTML/CSS/JS template for Tech Brief (/uidesign)."""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tech Brief — Công nghệ &amp; Edge AI</title>
<link rel="stylesheet" href="./assets/lora/font.css">
<link rel="stylesheet" href="./assets/manrope/font.css">
<style>
:root {
  --bg: #f5f7f6;
  --bg-glow: radial-gradient(56rem 24rem at 15% -4%, rgba(15, 76, 129, 0.08), transparent 65%);
  --surface: #ffffff;
  --surface-2: #e8eeeb;
  --surface-tint: #edf4f1;
  --glass: rgba(247, 250, 249, 0.84);
  --dock-bg: rgba(22, 25, 34, 0.88);
  --dock-ink: #f4f6fb;
  --text: #15181e;
  --text-2: #363e4b;
  --muted: #656e7e;
  --border: #dce5e1;
  --border-strong: #b9ccc6;
  --rim: rgba(255, 255, 255, 0.65);
  --accent: #086655;
  --accent-soft: #dbf2ec;
  --edge: #b45309;
  --edge-soft: #fef3c7;
  --ok: #15803d;
  --ok-soft: #dcfce7;
  --warn: #a16207;
  --warn-soft: #fef9c3;
  --err: #b91c1c;
  --err-soft: #fee2e2;
  --serif: "Lora Variable", Georgia, "Times New Roman", serif;
  --sans: "Manrope Variable", "Segoe UI", system-ui, -apple-system, sans-serif;
  --mono: "Cascadia Code", ui-monospace, Consolas, monospace;
  --fs-body: 15.5px;
  --radius: 12px;
  --shadow-sm: 0 1px 2px rgba(15, 20, 30, 0.04);
  --shadow-lg: 0 22px 54px rgba(12, 16, 26, 0.16);
}
html[data-theme="dark"] {
  --bg: #090b10;
  --bg-glow:
    radial-gradient(54rem 24rem at 14% -5%, rgba(92, 152, 255, 0.13), transparent 64%),
    radial-gradient(46rem 22rem at 88% 4%, rgba(245, 185, 66, 0.08), transparent 62%);
  --surface: #11151f;
  --surface-2: #191f2d;
  --surface-tint: #171a24;
  --glass: rgba(13, 16, 24, 0.80);
  --dock-bg: rgba(22, 26, 38, 0.84);
  --dock-ink: #f4f6fb;
  --text: #eef1f7;
  --text-2: #c9d1df;
  --muted: #8e99ad;
  --border: rgba(255, 255, 255, 0.09);
  --border-strong: rgba(255, 255, 255, 0.17);
  --rim: rgba(255, 255, 255, 0.08);
  --accent: #6cb4ff;
  --accent-soft: rgba(108, 180, 255, 0.14);
  --edge: #f4b740;
  --edge-soft: rgba(244, 183, 64, 0.15);
  --ok: #4ade80;
  --ok-soft: rgba(74, 222, 128, 0.14);
  --warn: #facc15;
  --warn-soft: rgba(250, 204, 21, 0.14);
  --err: #f87171;
  --err-soft: rgba(248, 113, 113, 0.14);
  --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.28);
  --shadow-lg: 0 28px 68px rgba(0, 0, 0, 0.62);
}

*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; overflow-x: clip; }
body {
  margin: 0;
  font-family: var(--sans);
  font-size: var(--fs-body);
  background: var(--bg-glow), var(--bg);
  color: var(--text);
  line-height: 1.64;
  -webkit-font-smoothing: antialiased;
  overflow-x: clip;
}
body[data-scale="sm"] { --fs-body: 14.5px; }
body[data-scale="lg"] { --fs-body: 17px; }
button, select, input { font: inherit; color: inherit; }
button { background: none; border: none; padding: 0; cursor: pointer; touch-action: manipulation; }
a { color: inherit; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.ic { width: 15px; height: 15px; flex-shrink: 0; display: inline-block; vertical-align: -0.15em; }
kbd {
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 22px; padding: 2px 6px; border-radius: 5px;
  font: 600 11px/1.3 var(--mono);
  background: var(--surface-2); border: 1px solid var(--border); color: var(--muted);
}

.scroll-bar {
  position: fixed; top: 0; left: 0; height: 2px; width: 0%;
  background: linear-gradient(90deg, var(--accent), var(--edge));
  z-index: 60;
}

/* =========================================================
   STICKY GLASS TOPBAR & PRECISION TOOLBAR
   ========================================================= */
.topbar {
  position: sticky; top: 0; z-index: 40;
  background: var(--glass);
  backdrop-filter: blur(18px) saturate(1.5);
  border-bottom: 1px solid var(--border);
}
.topbar-in {
  max-width: 1220px; margin: 0 auto; padding: 8px 24px; min-height: 58px;
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 14px;
}
.top-left { display: flex; align-items: center; gap: 10px; min-width: 0; }
.wordmark {
  font-family: var(--serif); font-weight: 700; font-size: 1.12rem;
  letter-spacing: -0.02em; white-space: nowrap;
}
.status-pill {
  display: inline-flex; align-items: center; gap: 6px;
  min-height: 30px; padding: 0 10px; border-radius: 999px;
  font-size: 0.76rem; font-weight: 600; font-variant-numeric: tabular-nums;
  background: var(--surface); border: 1px solid var(--border); color: var(--text-2);
  white-space: nowrap;
}
.status-pill:hover { border-color: var(--border-strong); background: var(--surface-2); }
.dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
.dot-ok { background: var(--ok); }
.dot-warn { background: var(--warn); }
.dot-err { background: var(--err); }
.dot-edge { background: var(--edge); }
.dot-ai { background: var(--accent); }
.dot-mcu { background: var(--ok); }
.dot-pcb { background: #0d9488; }
.dot-si { background: #818cf8; }

.top-right {
  display: flex; align-items: center; gap: 6px; min-width: 0;
}
.cmd-trigger {
  display: inline-flex; align-items: center; gap: 8px;
  min-height: 34px; padding: 0 11px; border-radius: 999px;
  background: var(--surface); border: 1px solid var(--border);
  font-size: 0.81rem; font-weight: 600; color: var(--muted);
  white-space: nowrap;
}
.cmd-trigger:hover { border-color: var(--accent); color: var(--text); }
.date-switch {
  position: relative; display: inline-flex; align-items: center; gap: 2px;
  padding: 3px; border-radius: 10px;
  background: var(--surface); border: 1px solid var(--border); flex-shrink: 0;
}
.date-step {
  min-width: 28px; min-height: 28px; padding: 0; border-radius: 7px;
}
.date-step:disabled { opacity: 0.32; cursor: not-allowed; pointer-events: none; }
.date-trigger {
  display: inline-flex; align-items: center; gap: 5px;
  min-height: 28px; padding: 0 8px; border-radius: 7px;
  font-size: 0.8rem; font-weight: 700; font-variant-numeric: tabular-nums;
  color: var(--text); white-space: nowrap;
}
.date-trigger:hover { background: var(--surface-2); }
.date-menu { left: 0; right: auto; min-width: 210px; max-height: 260px; overflow-y: auto; }
.date-opt-meta { display: inline-flex; align-items: center; gap: 6px; }
.date-badge {
  padding: 1px 6px; border-radius: 999px; font-size: 0.68rem; font-weight: 700;
  background: var(--accent-soft); color: var(--accent);
}
.popover-item[aria-selected="true"] { background: var(--accent-soft); color: var(--accent); }
.tb-bar {
  display: inline-flex; align-items: center; gap: 3px;
  padding: 3px; border-radius: 10px;
  background: var(--surface); border: 1px solid var(--border);
}
.tb-seg {
  display: inline-flex; align-items: center; gap: 2px;
}
.tb-btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 5px;
  min-height: 28px; min-width: 30px; padding: 0 9px; border-radius: 7px;
  font-size: 0.78rem; font-weight: 600; color: var(--muted); white-space: nowrap;
}
.tb-btn:hover { background: var(--surface-2); color: var(--text); }
.tb-btn[aria-pressed="true"] {
  background: var(--text); color: var(--bg);
}
.tb-sep { width: 1px; height: 18px; background: var(--border); margin: 0 2px; }
.overflow-wrap { position: relative; }
.popover-menu {
  position: absolute; top: calc(100% + 8px); right: 0; min-width: 224px; padding: 6px;
  border-radius: 12px; background: var(--surface); border: 1px solid var(--border-strong);
  box-shadow: var(--shadow-lg); z-index: 50;
  display: flex; flex-direction: column; gap: 2px;
}
.popover-menu[hidden] { display: none; }
.popover-item {
  width: 100%; min-height: 36px; padding: 0 10px; border-radius: 8px;
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  font-size: 0.82rem; font-weight: 600; color: var(--text); text-align: left;
}
.popover-item:hover { background: var(--surface-2); }
.popover-item span { display: inline-flex; align-items: center; gap: 8px; }

/* =========================================================
   PAGE CONTAINER & MASTHEAD
   ========================================================= */
.page { max-width: 1220px; width: 100%; margin: 0 auto; padding: 20px 24px 104px; }
.masthead {
  padding-bottom: 16px; border-bottom: 1px solid var(--border);
  margin-bottom: 20px;
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 10px 18px;
}
.masthead h1 {
  margin: 0; font-family: var(--serif); font-size: clamp(1.55rem, 2.7vw, 2.1rem);
  font-weight: 700; letter-spacing: -0.025em; line-height: 1.15;
}
.masthead-sub {
  margin-top: 6px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px;
  font-size: 0.82rem; color: var(--muted); font-variant-numeric: tabular-nums;
}
.mode-tag {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 4px 11px; border-radius: 999px; font-size: 0.76rem; font-weight: 700;
  border: 1px solid var(--border); background: var(--surface);
}
.mode-tag.mode-ai { color: var(--ok); }
.mode-tag.mode-raw { color: var(--warn); }

.banner {
  margin-bottom: 20px; padding: 12px 16px; border-radius: var(--radius);
  border: 1px solid var(--border); border-left: 3px solid var(--warn);
  background: var(--warn-soft); font-size: 0.87rem;
}

/* =========================================================
   META TRENDS — ASYMMETRIC EDITORIAL LEAD + LIST
   ========================================================= */
.trends-head {
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  margin-bottom: 12px;
}
.section-label {
  font-size: 0.88rem; font-weight: 700; letter-spacing: 0.01em;
  display: flex; align-items: center; gap: 8px;
}
.count-sub { font-size: 0.79rem; font-weight: 500; color: var(--muted); font-variant-numeric: tabular-nums; }
.trends-toggle {
  display: none; min-height: 30px; padding: 0 10px; border-radius: 999px;
  font-size: 0.76rem; font-weight: 600; color: var(--muted);
  border: 1px solid var(--border); background: var(--surface);
}
.wordmark::before {content:"";display:inline-block;width:16px;height:16px;margin-right:9px;background:repeating-linear-gradient(90deg,var(--accent) 0 4px,transparent 4px 6px);transform:skew(-17deg)}
.masthead h1 {font:800 clamp(1.7rem,3.6vw,3rem)/1.18 var(--sans);letter-spacing:-.055em}
.masthead {align-items:center;padding:10px 0 22px}
.trends-toggle {display:inline-flex;align-items:center;min-height:36px}
.trends-layout {display:grid;grid-template-columns:minmax(0,1.52fr) minmax(0,1fr);gap:20px}
.trends-layout.is-collapsed {display:none}
.trend-lead {position:relative;isolation:isolate;overflow:hidden;background:radial-gradient(ellipse at top right,#12594f,transparent 68%),#09262f;color:white;border-radius:18px;padding:clamp(22px,2.5vw,38px);display:flex;flex-direction:column;gap:18px;overflow-wrap:anywhere}
.trend-lead:only-child {grid-column:1/-1}
.signal-art {position:absolute;right:-35px;top:-18px;width:52%;height:105px;z-index:-1;opacity:.38;pointer-events:none}
.trend-kicker {color:#8af2cf;font:700 .83rem var(--mono)}
.trend-title {margin:0;font:600 clamp(1.45rem,2.15vw,2.1rem)/1.29 var(--serif);letter-spacing:-.027em;text-wrap:balance}
.trend-desc {margin:0;color:#d8e9e7;font-size:.96rem;line-height:1.67;max-width:72ch}
.trend-pills {display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}
.trend-lead .pill-btn {background:#ffffff12;color:#eafff9;border-color:#ffffff47;min-height:38px;text-align:left}
.trend-lead .pill-btn:hover {background:#a1f8db;color:#082923}
.trend-stack {display:flex;flex-direction:column;gap:5px}
.trend-choice {display:grid;grid-template-columns:28px 1fr;gap:10px;align-items:baseline;flex:1;text-align:left;line-height:1.45;font-size:.94rem;font-weight:700;overflow-wrap:anywhere;border-bottom:1px solid var(--border);padding:14px;color:var(--text)}
.trend-num {font:600 .86rem var(--mono);color:var(--accent)}
.trend-choice:hover {background:var(--surface-2)}
.trend-choice[aria-pressed=true] {background:var(--accent-soft);border-radius:12px;color:var(--accent);border-color:transparent}
.feed-heading {font-size:1.55rem;letter-spacing:-.04em;margin:32px 0 14px;scroll-margin-top:0}
@media(min-width:981px){.story-title{font-size:1.32rem}}
@media(max-width:980px){
 .trend-stack {grid-row:1;flex-direction:row;flex-wrap:wrap}
 .trend-choice {display:block;flex:1 1 44px;padding:0;min-height:44px;text-align:center;border:1px solid var(--border);border-radius:12px}
 .choice-title {display:none}
 .trend-lead {gap:14px}
 .trend-lead .pill-btn {min-height:44px}
}
@media(max-width:640px){
 .trends-head .count-sub,.cmd-trigger kbd {display:none}
 .masthead-sub {font-size:.75rem}
 .top-right .cmd-trigger {min-width:40px;justify-content:center}
 .top-right .tb-bar {flex:auto;justify-content:space-around}
 .top-right .tb-btn {min-height:38px}
 .trend-lead {padding:20px}
 .trend-title {font-size:1.32rem}
 .signal-art {width:42%;height:72px}
 .page .story-grid {grid-template-columns:minmax(0,1fr)}
 .page .story-media {width:100%;height:150px}
}
@media(prefers-reduced-motion:no-preference){.trend-choice{transition:background .18s}}
.pill-btn {
  font-size: 0.73rem; font-weight: 600; padding: 2px 9px; min-height: 24px;
  border-radius: 999px; background: var(--surface-2); color: var(--text-2);
  border: 1px solid transparent;
}
.pill-btn:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }
.pill-btn.edge { background: var(--edge-soft); color: var(--edge); }

/* =========================================================
   READING WORKSPACE: SLIDING PILL FILTER + FEED + SIDEBAR RAIL
   ========================================================= */
.reading-grid {
  display: grid; grid-template-columns: minmax(0, 1fr) 286px;
  gap: 34px; align-items: start;
}
.feed-col { min-width: 0; }
.rail-col { position: sticky; top: 74px; display: flex; flex-direction: column; gap: 14px; }

.controls {
  display: flex; flex-direction: column; gap: 10px;
  padding-bottom: 14px; border-bottom: 1px solid var(--border); margin-bottom: 4px;
}
.pill-scroll {
  overflow-x: auto; scrollbar-width: none; -webkit-overflow-scrolling: touch;
  max-width: 100%; padding-bottom: 2px;
}
.pill-scroll::-webkit-scrollbar { display: none; }
.pill-track {
  position: relative; display: inline-flex; align-items: center; gap: 3px;
  padding: 4px; border-radius: 999px;
  background: var(--surface); border: 1px solid var(--border);
}
.pill-indicator {
  position: absolute; top: 4px; left: 0; height: 32px; border-radius: 999px;
  background: var(--text); pointer-events: none; z-index: 0;
  transition: transform 240ms cubic-bezier(0.22, 1.15, 0.36, 1), width 240ms cubic-bezier(0.22, 1.15, 0.36, 1);
}
.tab {
  position: relative; z-index: 1; min-height: 32px; padding: 0 12px; border-radius: 999px;
  font-size: 0.81rem; font-weight: 600; font-variant-numeric: tabular-nums;
  color: var(--muted); white-space: nowrap;
}
.tab:hover { color: var(--text); }
.tab.active { color: var(--bg); }

.filter-row {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
}
.filter-group { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; flex: 1; min-width: 0; }
.search-wrap {
  position: relative; flex: 1 1 220px; max-width: 340px; min-width: 0;
  display: flex; align-items: center;
}
.search-wrap .ic { position: absolute; left: 12px; color: var(--muted); pointer-events: none; }
#search-box {
  width: 100%; min-height: 36px; padding: 0 14px 0 34px; border-radius: 999px;
  background: var(--surface); border: 1px solid var(--border); font-size: 0.84rem;
}
#search-box:focus { border-color: var(--accent); outline: none; }
.filter-chip {
  min-height: 34px; padding: 0 11px; border-radius: 999px;
  font-size: 0.8rem; font-weight: 600;
  background: var(--surface); border: 1px solid var(--border); color: var(--text-2);
  display: inline-flex; align-items: center; gap: 5px; white-space: nowrap;
}
.filter-chip:hover { border-color: var(--border-strong); background: var(--surface-2); }
.filter-chip.active-pill { background: var(--text); color: var(--bg); border-color: var(--text); }
.tag-chip {
  display: inline-flex; align-items: center; gap: 5px; padding: 3px 10px;
  border-radius: 999px; background: var(--accent-soft); color: var(--accent);
  font-size: 0.78rem; font-weight: 700;
}
.count-label { font-size: 0.8rem; color: var(--muted); font-variant-numeric: tabular-nums; white-space: nowrap; }

/* =========================================================
   STORIES LIST — 3 DENSITY MODES (DEEP / COMPACT / SCAN)
   ========================================================= */
.stories { display: flex; flex-direction: column; }
.story {
  padding: 20px 0; border-bottom: 1px solid var(--border);
}
.story.focused {
  background: var(--surface-tint); margin: 0 -14px; padding-left: 14px; padding-right: 14px;
  border-radius: var(--radius);
}
.story.is-read { opacity: 0.62; }
.story.is-read:hover { opacity: 1; }
.story-grid { display: grid; grid-template-columns: minmax(0, 1fr) 172px; gap: 20px; align-items: start; }
.story-body { min-width: 0; }
.story-eyebrow {
  display: flex; flex-wrap: wrap; align-items: center; gap: 6px 8px;
  font-size: 0.77rem; color: var(--muted); font-variant-numeric: tabular-nums; margin-bottom: 6px;
}
.story-idx { font-family: var(--mono); font-weight: 700; color: var(--muted); }
.story-domain { font-weight: 700; color: var(--text-2); display: inline-flex; align-items: center; gap: 5px; }
.story-domain.edge { color: var(--edge); }
.story-eyebrow a { color: var(--accent); text-decoration: none; font-weight: 600; }
.story-eyebrow a:hover { text-decoration: underline; }
.story-title {
  display: block; font-family: var(--serif); font-size: 1.15rem; font-weight: 700;
  line-height: 1.32; letter-spacing: -0.015em; text-decoration: none; margin-bottom: 8px;
}
.story-title:hover { color: var(--accent); text-decoration: underline; text-underline-offset: 3px; }
.story-summary { margin: 0 0 8px; color: var(--text-2); max-width: 72ch; }
.story-why {
  margin: 0; font-size: 0.91rem; color: var(--text-2); max-width: 72ch;
  padding: 5px 0 5px 11px; border-left: 2px solid var(--border-strong);
}
.story-why strong { color: var(--text-2); font-weight: 700; }
.story-foot {
  margin-top: 11px; display: flex; flex-wrap: wrap; align-items: center;
  justify-content: space-between; gap: 8px;
}
.story-tags { display: flex; flex-wrap: wrap; gap: 5px; }
.tag-btn {
  font-family: var(--mono); font-size: 0.72rem; padding: 2px 7px; min-height: 22px;
  border-radius: 5px; background: var(--surface-2); color: var(--muted);
}
.tag-btn:hover { color: var(--accent); background: var(--accent-soft); }
.story-acts { display: flex; flex-wrap: wrap; gap: 3px; }
.act-btn {
  display: inline-flex; align-items: center; gap: 4px;
  min-height: 28px; padding: 0 8px; border-radius: 7px;
  font-size: 0.77rem; font-weight: 600; color: var(--muted);
}
.act-btn:hover { background: var(--surface-2); color: var(--text); }
.act-btn.is-on { color: var(--edge); background: var(--edge-soft); }

.story-media {
  width: 172px; height: 112px; border-radius: var(--radius);
  border: 1px solid var(--border); background: var(--surface-tint);
  overflow: hidden; flex-shrink: 0; display: flex; align-items: center; justify-content: center;
}
.story-media img {
  width: 100%; height: 100%; object-fit: cover; display: block;
  transition: transform 220ms ease;
}
html[data-theme="dark"] .story-media img { filter: brightness(0.9) contrast(1.03); }
.story:hover .story-media img { transform: scale(1.035); filter: none; }
.story-media svg { width: 100%; height: 100%; display: block; }

/* Density: Compact */
body[data-density="compact"] .story { padding: 13px 0; }
body[data-density="compact"] .story-grid { grid-template-columns: minmax(0, 1fr); }
body[data-density="compact"] .story-media,
body[data-density="compact"] .story-why,
body[data-density="compact"] .story-tags { display: none; }
body[data-density="compact"] .story-title { font-size: 1.02rem; margin-bottom: 4px; }
body[data-density="compact"] .story-summary { font-size: 0.88rem; margin-bottom: 4px; }

/* Density: Scan (Headline-only HN/Lobsters style) */
body[data-density="scan"] .story { padding: 9px 0; }
body[data-density="scan"] .story-grid { grid-template-columns: minmax(0, 1fr); }
body[data-density="scan"] .story-media,
body[data-density="scan"] .story-summary,
body[data-density="scan"] .story-why,
body[data-density="scan"] .story-tags { display: none; }
body[data-density="scan"] .story-eyebrow { margin-bottom: 2px; font-size: 0.74rem; }
body[data-density="scan"] .story-title { font-family: var(--sans); font-size: 0.96rem; margin-bottom: 0; }
body[data-density="scan"] .story-foot { margin-top: 4px; justify-content: flex-end; }

/* =========================================================
   RIGHT SIDEBAR RAIL
   ========================================================= */
.rail-card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 14px; padding: 16px;
  box-shadow: var(--shadow-sm), inset 0 1px 0 var(--rim);
}
.rail-head {
  display: flex; justify-content: space-between; align-items: center;
  font-size: 0.84rem; font-weight: 700; margin-bottom: 10px;
}
.prog-track { height: 6px; border-radius: 999px; background: var(--surface-2); overflow: hidden; margin-bottom: 9px; }
.prog-fill { height: 100%; background: linear-gradient(90deg, var(--accent), var(--edge)); width: 0%; transition: width 220ms ease; }
.rail-meta {
  display: flex; justify-content: space-between; font-size: 0.8rem; color: var(--muted);
  font-variant-numeric: tabular-nums;
}
.rail-actions { display: flex; gap: 6px; margin-top: 12px; align-items: center; }
.btn-primary-soft {
  flex: 1; min-height: 32px; padding: 0 12px; border-radius: 8px;
  background: var(--accent-soft); color: var(--accent); font-size: 0.79rem; font-weight: 700;
  display: inline-flex; align-items: center; justify-content: center; gap: 5px;
}
.btn-primary-soft:hover { filter: brightness(0.96); }
.btn-ghost-icon {
  min-width: 32px; min-height: 32px; border-radius: 8px;
  border: 1px solid var(--border); color: var(--muted);
  display: inline-flex; align-items: center; justify-content: center;
}
.btn-ghost-icon:hover { background: var(--surface-2); color: var(--text); }
.source-chips { display: flex; flex-direction: column; gap: 4px; }
.src-filter-btn {
  width: 100%; min-height: 30px; padding: 0 9px; border-radius: 8px;
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
  font-size: 0.8rem; font-weight: 600; color: var(--text-2); text-align: left;
}
.src-filter-btn:hover { background: var(--surface-2); }
.src-filter-btn[aria-pressed="true"] { background: var(--accent-soft); color: var(--accent); }
.saved-list { display: flex; flex-direction: column; gap: 8px; max-height: 240px; overflow-y: auto; }
.saved-item {
  display: flex; justify-content: space-between; align-items: flex-start; gap: 8px;
  padding-bottom: 8px; border-bottom: 1px solid var(--border); font-size: 0.81rem;
}
.saved-item:last-child { border-bottom: none; padding-bottom: 0; }
.saved-item a { text-decoration: none; line-height: 1.38; font-weight: 600; }
.saved-item a:hover { color: var(--accent); text-decoration: underline; }
.empty-box {
  padding: 36px 20px; text-align: center; color: var(--muted);
  border: 1px dashed var(--border-strong); border-radius: var(--radius); margin-top: 12px; font-size: 0.9rem;
}

/* Reading controls stay at the edge of the reading column. */
html {scroll-padding-top:calc(var(--header-height, 64px) + 68px)}
.floating-dock {
  position:sticky; top:var(--header-height,64px); z-index:25;
  display:flex;align-items:center;justify-content:center;gap:4px;
  background:var(--dock-bg);color:var(--dock-ink);border-radius:12px;
  padding:5px;margin:10px 0 0;backdrop-filter:blur(16px);
}
@media(max-width:980px){
  .topbar {position:relative}
  .floating-dock {top:0}
  html {scroll-padding-top:64px}
  .floating-dock .dock-btn {min-height:40px}
}
.dock-stat {
  padding: 0 10px; font-size: 0.76rem; font-weight: 700; font-variant-numeric: tabular-nums;
  color: #b7c2d6; white-space: nowrap;
}
.dock-btn {
  min-height: 34px; padding: 0 11px; border-radius: 999px;
  display: inline-flex; align-items: center; gap: 6px;
  font-size: 0.78rem; font-weight: 700; color: var(--dock-ink); white-space: nowrap;
}
.dock-btn:hover { background: rgba(255, 255, 255, 0.13); }
.dock-btn[aria-pressed="true"] { background: #ffffff; color: #12151f; }
.dock-sep { width: 1px; height: 18px; background: rgba(255, 255, 255, 0.16); }

/* =========================================================
   MODALS / DIALOGS (COMMAND PALETTE, READER, HEALTH, KBD)
   ========================================================= */
dialog {
  padding: 0; border: 1px solid var(--border-strong); border-radius: 16px;
  background: var(--surface); color: var(--text); box-shadow: var(--shadow-lg);
  width: min(94vw, 680px); max-height: 86dvh; overflow: hidden;
}
dialog::backdrop { background: rgba(6, 8, 14, 0.65); backdrop-filter: blur(6px); }
dialog.cmd-dialog {
  margin: min(13vh, 100px) auto auto; width: min(92vw, 560px);
}
.dlg-head {
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  padding: 13px 16px; border-bottom: 1px solid var(--border); font-weight: 700; font-size: 0.92rem;
}
.dlg-body { padding: 16px 18px; overflow-y: auto; max-height: calc(86dvh - 58px); }
.cmd-head {
  display: flex; align-items: center; gap: 10px; padding: 12px 14px;
  border-bottom: 1px solid var(--border);
}
.cmd-head input {
  flex: 1; min-width: 0; border: 0; background: transparent; outline: none; font-size: 0.92rem;
}
.cmd-list { max-height: 320px; overflow-y: auto; padding: 8px; }
.cmd-group-label {
  font: 700 11px/1.4 var(--mono); letter-spacing: 0.05em; text-transform: uppercase;
  color: var(--muted); padding: 8px 10px 4px;
}
.cmd-item {
  width: 100%; min-height: 38px; padding: 6px 10px; border-radius: 9px;
  display: flex; align-items: center; justify-content: space-between; gap: 10px;
  font-size: 0.84rem; font-weight: 600; text-align: left;
}
.cmd-item[aria-selected="true"], .cmd-item:hover { background: var(--accent-soft); color: var(--accent); }
.cmd-item-left { display: inline-flex; align-items: center; gap: 9px; min-width: 0; overflow: hidden; }
.cmd-item-title { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cmd-empty { padding: 26px 12px; text-align: center; font-size: 0.86rem; color: var(--muted); }
.cmd-foot {
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;
  padding: 9px 14px; border-top: 1px solid var(--border); font-size: 0.75rem; color: var(--muted);
}

/* Reader Preview Dialog */
dialog.reader-dialog { width: min(94vw, 720px); }
.reader-title {
  margin: 8px 0 12px; font-family: var(--serif); font-size: clamp(1.25rem, 2.2vw, 1.6rem);
  line-height: 1.28; letter-spacing: -0.02em;
}
.reader-media {
  width: 100%; max-height: 240px; border-radius: 12px; overflow: hidden;
  border: 1px solid var(--border); background: var(--surface-tint); margin-bottom: 14px;
  display: flex; align-items: center; justify-content: center;
}
.reader-media img { width: 100%; max-height: 240px; object-fit: cover; display: block; }
.reader-media svg { width: 100%; height: 170px; display: block; }
.reader-why {
  padding: 12px 14px; border-radius: 10px; background: var(--surface-tint);
  border-left: 3px solid var(--edge); font-size: 0.9rem; margin: 12px 0;
}
.reader-foot {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
  padding: 12px 16px; border-top: 1px solid var(--border); background: var(--surface-tint);
}
.reader-nav { display: inline-flex; gap: 6px; }
.btn-solid {
  display: inline-flex; align-items: center; gap: 6px;
  min-height: 36px; padding: 0 14px; border-radius: 9px;
  background: var(--text); color: var(--bg); font-size: 0.82rem; font-weight: 700;
  text-decoration: none;
}

table { width: 100%; border-collapse: collapse; font-size: 0.81rem; font-variant-numeric: tabular-nums; }
th, td { text-align: left; padding: 7px 8px; border-bottom: 1px solid var(--border); }
th { color: var(--muted); font-weight: 600; font-size: 0.76rem; }
.st-ok { color: var(--ok); font-weight: 700; }
.st-warn { color: var(--warn); font-weight: 700; }
.st-err { color: var(--err); font-weight: 700; }
.kbd-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 10px 16px; font-size: 0.84rem; }
.kbd-item { display: flex; align-items: center; gap: 8px; }

.toast {
  position: fixed; bottom: 72px; left: 50%; transform: translate(-50%, 8px); z-index: 70;
  background: var(--text); color: var(--bg); padding: 8px 15px; border-radius: 999px;
  font-size: 0.82rem; font-weight: 600; opacity: 0; pointer-events: none;
  transition: opacity 150ms ease, transform 150ms ease;
}
.toast.show { opacity: 1; transform: translate(-50%, 0); }

@media (max-width: 980px) {
  .trends-layout, .reading-grid { grid-template-columns: minmax(0, 1fr); gap: 20px; }
  .rail-col { position: static; }
}
@media (max-width: 640px) {
  .topbar-in, .page { padding-left: 14px; padding-right: 14px; }
  .topbar-in { padding-top: 8px; padding-bottom: 8px; gap: 8px; }
  .top-left { width: 100%; justify-content: space-between; }
  .top-right { width: 100%; justify-content: space-between; flex-wrap: wrap; gap: 6px; }
  .cmd-trigger .cmd-text { display: none; }
  .cmd-trigger { padding: 0 9px; }
  .tb-seg .tb-label { display: none; }
  .trends-toggle { display: inline-flex; align-items: center; gap: 4px; }
  .trends-layout {
    display: grid; grid-template-columns: minmax(0, 1fr); gap: 10px;
  }
  .trends-layout.is-collapsed { display: none; }
  .search-wrap { flex: 1 1 100%; max-width: none; }
  .story-grid { grid-template-columns: minmax(0, 1fr) 82px; gap: 12px; }
  .story-media { width: 82px; height: 82px; border-radius: 10px; }
  .floating-dock .dock-label { display: none; }
  .dock-stat { padding: 0 8px; font-size: 0.72rem; }
  .dock-btn { padding: 0 9px; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition: none !important; animation: none !important; scroll-behavior: auto !important; }
}
</style>
</head>
<body>
__ICON_SPRITE__
<div class="scroll-bar" id="scroll-bar"></div>

<header class="topbar">
  <div class="topbar-in">
    <div class="top-left">
      <span class="wordmark">Tech Brief</span>
      <button type="button" class="status-pill" id="btn-health" title="Xem chi tiết nguồn tin (phím h)">
        <svg class="ic" aria-hidden="true"><use href="#ic-activity"></use></svg>
        <span class="dot" id="health-dot"></span>
        <span id="health-label">Nguồn tin</span>
      </button>
    </div>

    <div class="top-right">
      <button type="button" class="cmd-trigger" id="btn-cmd" title="Tìm bài viết hoặc lệnh nhanh (Ctrl+K)">
        <svg class="ic" aria-hidden="true"><use href="#ic-search"></use></svg>
        <span class="cmd-text">Tìm nhanh…</span>
        <kbd>⌘K</kbd>
      </button>

      <div class="date-switch" id="date-switch">
        <button type="button" class="tb-btn date-step" id="date-prev" title="Bản tin ngày cũ hơn" aria-label="Bản tin ngày cũ hơn">
          <svg class="ic" aria-hidden="true"><use href="#ic-chevron-left"></use></svg>
        </button>
        <button type="button" class="date-trigger" id="date-btn" aria-expanded="false" aria-haspopup="listbox" aria-label="Chọn ngày bản tin">
          <span id="date-current">-</span>
          <svg class="ic" aria-hidden="true"><use href="#ic-chevron-down"></use></svg>
        </button>
        <button type="button" class="tb-btn date-step" id="date-next" title="Bản tin ngày mới hơn" aria-label="Bản tin ngày mới hơn">
          <svg class="ic" aria-hidden="true"><use href="#ic-chevron-right"></use></svg>
        </button>
        <div class="popover-menu date-menu" id="date-menu" role="listbox" aria-label="Danh sách kỳ bản tin" hidden></div>
      </div>

      <div class="tb-bar" id="top-toolbar" role="toolbar" aria-label="Thanh công cụ đọc tin">
        <div class="tb-seg" aria-label="Mật độ hiển thị">
          <button type="button" class="tb-btn" data-density-opt="deep" aria-pressed="true" title="Đọc đầy đủ">
            <svg class="ic" aria-hidden="true"><use href="#ic-eye"></use></svg>
            <span class="tb-label">Đầy đủ</span>
          </button>
          <button type="button" class="tb-btn" data-density-opt="compact" aria-pressed="false" title="Đọc gọn">
            <svg class="ic" aria-hidden="true"><use href="#ic-rows-3"></use></svg>
            <span class="tb-label">Gọn</span>
          </button>
          <button type="button" class="tb-btn" data-density-opt="scan" aria-pressed="false" title="Quét tiêu đề">
            <svg class="ic" aria-hidden="true"><use href="#ic-list-filter"></use></svg>
            <span class="tb-label">Lướt</span>
          </button>
        </div>
        <span class="tb-sep" aria-hidden="true"></span>
        <button type="button" class="tb-btn" id="btn-theme" title="Đổi giao diện Sáng / Tối (phím d)" aria-label="Đổi giao diện Sáng / Tối">
          <svg class="ic" aria-hidden="true"><use id="theme-ic" href="#ic-moon"></use></svg>
        </button>
        <div class="overflow-wrap">
          <button type="button" class="tb-btn" id="btn-more" aria-expanded="false" aria-haspopup="menu" title="Thêm tùy chọn">
            <svg class="ic" aria-hidden="true"><use href="#ic-ellipsis"></use></svg>
          </button>
          <div class="popover-menu" id="more-menu" role="menu" hidden>
            <button type="button" class="popover-item" role="menuitem" id="btn-font">
              <span><svg class="ic" aria-hidden="true"><use href="#ic-sliders-horizontal"></use></svg> Cỡ chữ (<em id="font-label" style="font-style:normal">Chuẩn</em>)</span>
              <kbd>A±</kbd>
            </button>
            <button type="button" class="popover-item" role="menuitem" id="btn-copy">
              <span><svg class="ic" aria-hidden="true"><use href="#ic-copy"></use></svg> Chép Markdown kỳ này</span>
              <kbd>MD</kbd>
            </button>
            <button type="button" class="popover-item" role="menuitem" id="btn-kbd">
              <span><svg class="ic" aria-hidden="true"><use href="#ic-keyboard"></use></svg> Danh sách phím tắt</span>
              <kbd>?</kbd>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</header>

<div class="page">
  <div class="masthead">
    <div>
      <h1>Công nghệ &amp; Edge AI</h1>
      <div class="masthead-sub" id="masthead-sub"></div>
    </div>
    <span id="mode-badge"></span>
  </div>

  <div id="mode-banner" class="banner" hidden></div>

  <section id="trends-section"></section>

  <h2 class="feed-heading" tabindex="-1">Dòng tin</h2>
  <div class="reading-grid">
    <div class="feed-col">
      <div class="controls">
        <div class="pill-scroll">
          <div class="pill-track" id="domain-tabs" role="tablist" aria-label="Lọc theo chuyên mục">
            <div class="pill-indicator" id="domain-indicator" aria-hidden="true"></div>
          </div>
        </div>
        <div class="filter-row">
          <div class="filter-group">
            <div class="search-wrap">
              <svg class="ic" aria-hidden="true"><use href="#ic-search"></use></svg>
              <input type="search" id="search-box" placeholder="Tìm bài, nguồn, tag… (/)" aria-label="Tìm kiếm">
            </div>
            <button type="button" class="filter-chip" id="btn-unread-only">Chưa đọc</button>
            <button type="button" class="filter-chip" id="btn-saved-only">
              <svg class="ic" aria-hidden="true"><use href="#ic-bookmark"></use></svg>
              <span>Đã lưu</span>
            </button>
            <span id="active-filter-wrap"></span>
          </div>
          <span class="count-label" id="visible-count"></span>
        </div>
      </div>
      <!-- Sticky Reading Dock -->
<nav class="floating-dock" aria-label="Thanh điều khiển đọc nhanh">
  <span class="dock-stat" id="dock-prog">0/0</span>
  <span class="dock-sep" aria-hidden="true"></span>
  <button type="button" class="dock-btn" id="dock-unread" aria-pressed="false" title="Lọc bài chưa đọc">
    <svg class="ic" aria-hidden="true"><use href="#ic-check"></use></svg>
    <span class="dock-label">Chưa đọc</span>
  </button>
  <button type="button" class="dock-btn" id="dock-saved" aria-pressed="false" title="Lọc bài đã lưu">
    <svg class="ic" aria-hidden="true"><use href="#ic-bookmark"></use></svg>
    <span class="dock-label">Đã lưu</span>
  </button>
  <button type="button" class="dock-btn" id="dock-cmd" title="Mở bảng lệnh nhanh (Ctrl+K)">
    <svg class="ic" aria-hidden="true"><use href="#ic-command"></use></svg>
    <span class="dock-label">Lệnh</span>
  </button>
  <button type="button" class="dock-btn" id="dock-top" title="Lên đầu trang" aria-label="Lên đầu trang">
    <svg class="ic" aria-hidden="true" style="transform:rotate(90deg)"><use href="#ic-chevron-left"></use></svg>
  </button>
</nav>
      <main id="stories-list" class="stories"></main>
    </div>

    <aside class="rail-col">
      <div class="rail-card">
        <div class="rail-head"><span>Tiến độ hôm nay</span><span id="read-pct" class="count-label">0%</span></div>
        <div class="prog-track"><div class="prog-fill" id="read-bar"></div></div>
        <div class="rail-meta"><span id="read-stats">0 / 0 bài</span><span id="read-eta">~0 phút</span></div>
        <div class="rail-actions">
          <button type="button" class="btn-primary-soft" id="btn-mark-all"><svg class="ic" aria-hidden="true"><use href="#ic-check"></use></svg> Đọc hết</button>
          <button type="button" class="btn-ghost-icon" id="btn-reset-read" title="Đặt lại tiến độ đọc" aria-label="Đặt lại tiến độ đọc"><svg class="ic" aria-hidden="true"><use href="#ic-rotate-ccw"></use></svg></button>
        </div>
      </div>

      <div class="rail-card" id="sources-card">
        <div class="rail-head"><span>Nguồn tin trong kỳ</span><span id="src-count" class="count-label">0</span></div>
        <div class="source-chips" id="source-chips"></div>
      </div>

      <div class="rail-card">
        <div class="rail-head"><span>Đã lưu đọc sau</span><span id="saved-count" class="count-label">0</span></div>
        <div id="saved-list" class="saved-list"></div>
        <div class="rail-actions">
          <button type="button" class="btn-primary-soft" id="btn-copy-saved"><svg class="ic" aria-hidden="true"><use href="#ic-copy"></use></svg> Copy bài đã lưu</button>
        </div>
      </div>
    </aside>
  </div>
</div>



<!-- Command Palette Dialog -->
<dialog class="cmd-dialog" id="cmd-dialog" aria-labelledby="cmd-title">
  <div class="cmd-head">
    <svg class="ic" aria-hidden="true"><use href="#ic-search"></use></svg>
    <input id="cmd-input" type="text" autocomplete="off" placeholder="Tìm bài viết, chuyên mục hoặc gõ lệnh…" aria-label="Tìm nhanh">
    <button type="button" class="tb-btn" id="cmd-close" aria-label="Đóng"><svg class="ic" aria-hidden="true"><use href="#ic-x"></use></svg></button>
  </div>
  <h2 id="cmd-title" style="position:absolute;left:-9999px">Bảng lệnh nhanh Tech Brief</h2>
  <div class="cmd-list" id="cmd-list" role="listbox"></div>
  <div class="cmd-foot">
    <span>↑↓ Di chuyển · Enter Mở/Chạy · Esc Đóng</span>
    <span>Hỗ trợ tìm tiếng Việt không dấu</span>
  </div>
</dialog>

<!-- Quick Reader Preview Dialog -->
<dialog class="reader-dialog" id="reader-dialog" aria-labelledby="reader-title">
  <div class="dlg-head">
    <span id="reader-eyebrow" class="count-label"></span>
    <button type="button" class="tb-btn" id="reader-close" aria-label="Đóng khung đọc"><svg class="ic" aria-hidden="true"><use href="#ic-x"></use></svg></button>
  </div>
  <div class="dlg-body" id="reader-body"></div>
  <div class="reader-foot">
    <div class="reader-nav">
      <button type="button" class="filter-chip" id="reader-prev"><svg class="ic" aria-hidden="true"><use href="#ic-arrow-left"></use></svg> Trước</button>
      <button type="button" class="filter-chip" id="reader-next">Tiếp <svg class="ic" aria-hidden="true"><use href="#ic-arrow-right"></use></svg></button>
    </div>
    <div class="reader-nav">
      <button type="button" class="filter-chip" id="reader-save"></button>
      <a class="btn-solid" id="reader-open" target="_blank" rel="noopener noreferrer">Đọc bài gốc <svg class="ic" aria-hidden="true"><use href="#ic-arrow-up-right"></use></svg></a>
    </div>
  </div>
</dialog>

<!-- Source Health Dialog -->
<dialog id="health-dialog" aria-labelledby="health-title">
  <div class="dlg-head">
    <span id="health-title">Tình trạng nguồn tin</span>
    <button type="button" class="tb-btn" id="health-close" aria-label="Đóng"><svg class="ic" aria-hidden="true"><use href="#ic-x"></use></svg></button>
  </div>
  <div class="dlg-body" id="health-body"></div>
</dialog>

<!-- Keyboard Shortcuts Dialog -->
<dialog id="kbd-dialog" aria-labelledby="kbd-title">
  <div class="dlg-head">
    <span id="kbd-title">Phím tắt đọc nhanh</span>
    <button type="button" class="tb-btn" id="kbd-close" aria-label="Đóng"><svg class="ic" aria-hidden="true"><use href="#ic-x"></use></svg></button>
  </div>
  <div class="dlg-body">
    <div class="kbd-grid">
      <div class="kbd-item"><kbd>Ctrl K</kbd><span>Bảng lệnh nhanh</span></div>
      <div class="kbd-item"><kbd>/</kbd><span>Tìm kiếm trong danh sách</span></div>
      <div class="kbd-item"><kbd>j</kbd> / <kbd>k</kbd><span>Bài kế / phía trên</span></div>
      <div class="kbd-item"><kbd>Enter</kbd><span>Mở khung đọc nhanh</span></div>
      <div class="kbd-item"><kbd>m</kbd><span>Đánh dấu đã đọc</span></div>
      <div class="kbd-item"><kbd>b</kbd><span>Lưu đọc sau</span></div>
      <div class="kbd-item"><kbd>d</kbd><span>Đổi Sáng / Tối</span></div>
      <div class="kbd-item"><kbd>h</kbd><span>Bảng tình trạng nguồn</span></div>
      <div class="kbd-item"><kbd>?</kbd><span>Bật/tắt trợ giúp</span></div>
    </div>
  </div>
</dialog>

<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script id="brief-payload" type="application/json">__PAYLOAD_JSON__</script>
<script>
(function() {
  const payload = JSON.parse(document.getElementById("brief-payload").textContent);
  const domains = payload.domains || {};
  const brief = payload.brief || {};
  const health = payload.health || { summary: {}, sources: [] };
  const historyFiles = payload.history || [];
  const allItems = Array.isArray(brief.items) ? brief.items : [];
  const trends = Array.isArray(brief.meta_trends) ? brief.meta_trends : [];

  const STORE_READ = "tb_read_v1";
  const STORE_SAVED = "tb_saved_v1";
  const STORE_THEME = "tb_theme_v1";
  const STORE_DENSITY = "tb_density_v2";
  const STORE_SCALE = "tb_scale_v1";

  const loadSet = (k) => { try { return new Set(JSON.parse(localStorage.getItem(k) || "[]")); } catch (_) { return new Set(); } };
  const saveSet = (k, s) => { try { localStorage.setItem(k, JSON.stringify(Array.from(s))); } catch (_) {} };
  const loadMap = (k) => { try { return JSON.parse(localStorage.getItem(k) || "{}"); } catch (_) { return {}; } };
  const saveMap = (k, m) => { try { localStorage.setItem(k, JSON.stringify(m)); } catch (_) {} };

  const readIds = loadSet(STORE_READ);
  const savedMap = loadMap(STORE_SAVED);

  let activeDomain = "all";
  let activeSource = "";
  let activeTag = "";
  let unreadOnly = false;
  let savedOnly = false;
  let query = "";
  let focusedIndex = -1;
  let readerIdx = -1;
  let visibleItems = [];

  const el = (tag, cls, txt) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt !== undefined && txt !== null) n.textContent = String(txt);
    return n;
  };
  const ic = (name) => {
    const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    s.setAttribute("class", "ic");
    s.setAttribute("aria-hidden", "true");
    const u = document.createElementNS("http://www.w3.org/2000/svg", "use");
    u.setAttribute("href", `#ic-${name}`);
    s.appendChild(u);
    return s;
  };
  const safeUrl = (u) => (/^https?:\\/\\//i.test(String(u || "").trim()) ? String(u).trim() : "#");
  const stripVi = (s) => String(s || "").normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D").toLowerCase();
  const dotClass = (d) => ({ edge_ai: "dot-edge", ai_core: "dot-ai", embedded_mcu: "dot-mcu", pcb_hw: "dot-pcb", silicon_tech: "dot-si" }[d] || "dot-ai");

  const SVG_MAP = {
    edge_ai: '<svg viewBox="0 0 280 140" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><defs><pattern id="g1" width="16" height="16" patternUnits="userSpaceOnUse"><path d="M 16 0 L 0 0 0 16" fill="none" stroke="currentColor" stroke-opacity="0.06" stroke-width="1"/></pattern></defs><rect width="280" height="140" fill="url(#g1)"/><g stroke="currentColor" stroke-opacity="0.24" stroke-width="1.2"><line x1="24" y1="70" x2="88" y2="70"/><line x1="192" y1="70" x2="256" y2="70"/><line x1="140" y1="12" x2="140" y2="30"/><line x1="140" y1="110" x2="140" y2="128"/></g><rect x="88" y="30" width="104" height="80" rx="8" fill="none" stroke="var(--edge)" stroke-width="1.8"/><g fill="var(--edge)" fill-opacity="0.18" stroke="var(--edge)" stroke-width="1.1"><rect x="100" y="42" width="22" height="22" rx="3"/><rect x="129" y="42" width="22" height="22" rx="3"/><rect x="158" y="42" width="22" height="22" rx="3"/><rect x="100" y="72" width="22" height="22" rx="3"/><rect x="129" y="72" width="22" height="22" rx="3"/><rect x="158" y="72" width="22" height="22" rx="3"/></g><text x="140" y="132" text-anchor="middle" font-family="monospace" font-size="9" fill="currentColor" fill-opacity="0.5">EDGE AI · NPU INT4</text></svg>',
    ai_core: '<svg viewBox="0 0 280 140" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><g stroke="var(--accent)" stroke-opacity="0.32" stroke-width="1.3"><line x1="64" y1="40" x2="140" y2="32"/><line x1="64" y1="40" x2="140" y2="70"/><line x1="64" y1="100" x2="140" y2="70"/><line x1="64" y1="100" x2="140" y2="108"/><line x1="140" y1="32" x2="216" y2="54"/><line x1="140" y1="70" x2="216" y2="54"/><line x1="140" y1="70" x2="216" y2="88"/><line x1="140" y1="108" x2="216" y2="88"/></g><g fill="var(--surface)" stroke="var(--accent)" stroke-width="1.8"><circle cx="64" cy="40" r="7"/><circle cx="64" cy="100" r="7"/><circle cx="140" cy="32" r="7"/><circle cx="140" cy="70" r="9"/><circle cx="140" cy="108" r="7"/><circle cx="216" cy="54" r="7"/><circle cx="216" cy="88" r="7"/></g><text x="140" y="132" text-anchor="middle" font-family="monospace" font-size="9" fill="currentColor" fill-opacity="0.5">AI · MODEL GRAPH</text></svg>',
    embedded_mcu: '<svg viewBox="0 0 280 140" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><g stroke="currentColor" stroke-opacity="0.4" stroke-width="1.8"><line x1="82" y1="46" x2="96" y2="46"/><line x1="82" y1="62" x2="96" y2="62"/><line x1="82" y1="78" x2="96" y2="78"/><line x1="82" y1="94" x2="96" y2="94"/><line x1="184" y1="46" x2="198" y2="46"/><line x1="184" y1="62" x2="198" y2="62"/><line x1="184" y1="78" x2="198" y2="78"/><line x1="184" y1="94" x2="198" y2="94"/></g><rect x="96" y="34" width="88" height="72" rx="6" fill="none" stroke="var(--ok)" stroke-width="1.8"/><polyline points="110,76 120,76 120,56 134,56 134,76 148,76 148,56 162,56 162,76 172,76" fill="none" stroke="var(--ok)" stroke-width="1.8"/><text x="140" y="132" text-anchor="middle" font-family="monospace" font-size="9" fill="currentColor" fill-opacity="0.5">MCU · RTOS · TRACE</text></svg>',
    pcb_hw: '<svg viewBox="0 0 280 140" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><g fill="none" stroke="#0d9488" stroke-width="1.8"><polyline points="26,42 86,42 112,68 182,68 206,42 254,42"/><polyline points="26,54 80,54 106,80 188,80 212,54 254,54"/><polyline points="26,98 130,98 150,78"/></g><g fill="var(--surface)" stroke="var(--edge)" stroke-width="1.8"><circle cx="86" cy="42" r="4"/><circle cx="182" cy="68" r="4"/><circle cx="130" cy="98" r="4"/><circle cx="206" cy="42" r="4"/></g><text x="140" y="132" text-anchor="middle" font-family="monospace" font-size="9" fill="currentColor" fill-opacity="0.5">PCB · DIFF PAIR</text></svg>',
    silicon_tech: '<svg viewBox="0 0 280 140" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><rect x="54" y="24" width="172" height="88" rx="6" fill="none" stroke="currentColor" stroke-opacity="0.35" stroke-width="1.5"/><g fill="#818cf8" fill-opacity="0.14" stroke="#818cf8" stroke-width="1.3"><rect x="66" y="36" width="44" height="28" rx="2"/><rect x="118" y="36" width="44" height="28" rx="2"/><rect x="170" y="36" width="44" height="28" rx="2"/><rect x="66" y="72" width="70" height="28" rx="2"/><rect x="144" y="72" width="70" height="28" rx="2"/></g><text x="140" y="132" text-anchor="middle" font-family="monospace" font-size="9" fill="currentColor" fill-opacity="0.5">SILICON · RISC-V DIE</text></svg>'
  };

  const makeSvgNode = (domain) => {
    const doc = new DOMParser().parseFromString(SVG_MAP[domain] || SVG_MAP.ai_core, "image/svg+xml");
    return document.importNode(doc.documentElement, true);
  };

  let toastTimer = null;
  const showToast = (msg) => {
    const t = document.getElementById("toast");
    t.textContent = msg;
    t.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => t.classList.remove("show"), 1900);
  };

  const copyText = async (txt, msg) => {
    try { await navigator.clipboard.writeText(txt); showToast(msg); }
    catch (_) { showToast("Trình duyệt chặn clipboard"); }
  };

  window.addEventListener("scroll", () => {
    const h = document.documentElement;
    const max = Math.max(1, h.scrollHeight - h.clientHeight);
    document.getElementById("scroll-bar").style.width = `${Math.min(100, (h.scrollTop / max) * 100)}%`;

  }, { passive: true });

  // Theme, Scale, Density, Overflow Menu, Roving Toolbar
  const applyTheme = (t) => {
    document.documentElement.setAttribute("data-theme", t);
    const ti = document.getElementById("theme-ic");
    if (ti) ti.setAttribute("href", t === "dark" ? "#ic-sun" : "#ic-moon");
  };
  const defaultTheme = (new URLSearchParams(window.location.search).get("theme")) || localStorage.getItem(STORE_THEME) || (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  applyTheme(defaultTheme);
  const toggleTheme = () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    localStorage.setItem(STORE_THEME, next);
    applyTheme(next);
  };
  document.getElementById("btn-theme").onclick = toggleTheme;

  const scales = ["md", "lg", "sm"];
  const scaleNames = { md: "Chuẩn", lg: "Lớn", sm: "Nhỏ" };
  const applyScale = (s) => {
    document.body.setAttribute("data-scale", s);
    const fl = document.getElementById("font-label");
    if (fl) fl.textContent = scaleNames[s] || "Chuẩn";
  };
  applyScale(localStorage.getItem(STORE_SCALE) || "md");
  document.getElementById("btn-font").onclick = () => {
    const cur = document.body.getAttribute("data-scale") || "md";
    const next = scales[(scales.indexOf(cur) + 1) % scales.length];
    localStorage.setItem(STORE_SCALE, next);
    applyScale(next);
    showToast(`Cỡ chữ: ${scaleNames[next]}`);
  };

  const densityBtns = Array.from(document.querySelectorAll("[data-density-opt]"));
  const applyDensity = (mode) => {
    const valid = ["deep", "compact", "scan"].includes(mode) ? mode : "deep";
    document.body.setAttribute("data-density", valid);
    densityBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.densityOpt === valid)));
  };
  applyDensity(localStorage.getItem(STORE_DENSITY) || "deep");
  densityBtns.forEach((b) => {
    b.onclick = () => {
      const m = b.dataset.densityOpt;
      localStorage.setItem(STORE_DENSITY, m);
      applyDensity(m);
    };
  });

  // Top Toolbar Roving Tabindex & Overflow
  const toolbar = document.getElementById("top-toolbar");
  const tbFocusables = Array.from(toolbar.querySelectorAll(":scope > .tb-seg > button, :scope > button, :scope > .overflow-wrap > button"));
  const setTbFocus = (idx) => tbFocusables.forEach((b, i) => { b.tabIndex = i === idx ? 0 : -1; });
  setTbFocus(0);
  tbFocusables.forEach((b, i) => {
    b.addEventListener("focus", () => setTbFocus(i));
    b.addEventListener("keydown", (e) => {
      const next = { ArrowRight: (i + 1) % tbFocusables.length, ArrowLeft: (i - 1 + tbFocusables.length) % tbFocusables.length, Home: 0, End: tbFocusables.length - 1 }[e.key];
      if (next !== undefined) { e.preventDefault(); setTbFocus(next); tbFocusables[next].focus(); }
    });
  });

  const btnMore = document.getElementById("btn-more");
  const moreMenu = document.getElementById("more-menu");
  const closeMore = (retFocus) => {
    moreMenu.hidden = true;
    btnMore.setAttribute("aria-expanded", "false");
    if (retFocus) btnMore.focus();
  };
  btnMore.onclick = (e) => {
    e.stopPropagation();
    if (typeof closeDateMenu === "function") closeDateMenu(false);
    const open = moreMenu.hidden;
    moreMenu.hidden = !open;
    btnMore.setAttribute("aria-expanded", String(open));
    if (open) moreMenu.querySelector("button").focus();
  };
  moreMenu.addEventListener("keydown", (e) => { if (e.key === "Escape") { e.preventDefault(); closeMore(true); } });
  document.addEventListener("click", (e) => { if (!moreMenu.hidden && !e.target.closest(".overflow-wrap")) closeMore(false); });

  // Masthead & Date Switcher
  const modeHost = document.getElementById("mode-badge");
  modeHost.className = payload.is_raw_fallback ? "mode-tag mode-raw" : "mode-tag mode-ai";
  const mDot = el("span", `dot ${payload.is_raw_fallback ? "dot-warn" : "dot-ok"}`);
  modeHost.appendChild(mDot);
  modeHost.appendChild(document.createTextNode(payload.is_raw_fallback ? "Tin gốc chưa tổng hợp (EN)" : "Bản tin AI tiếng Việt"));

  const mSub = document.getElementById("masthead-sub");
  const estMin = Math.max(1, Math.ceil(allItems.length * 0.45));
  mSub.appendChild(el("span", "", `Kỳ ${brief.date || "-"}`));
  mSub.appendChild(el("span", "", `· Bản #${brief.revision || 1}`));
  mSub.appendChild(el("span", "", `· ${(brief.generated_at || "").replace("T", " ").slice(0, 16)} UTC`));
  mSub.appendChild(el("span", "", `· ${allItems.length} bài (~${estMin} phút đọc)`));

  const dateBtn = document.getElementById("date-btn");
  const dateCurEl = document.getElementById("date-current");
  const dateMenu = document.getElementById("date-menu");
  const datePrev = document.getElementById("date-prev");
  const dateNext = document.getElementById("date-next");
  const historyList = historyFiles.length ? historyFiles : [{ date: brief.date || "Hôm nay", file: "" }];
  const targetForEntry = (entry, idx) => (idx === 0 ? "doc_tin.html" : entry.file);
  const curDateIdx = Math.max(0, historyList.findIndex((h) => h.date === brief.date));
  dateCurEl.textContent = brief.date || historyList[0].date;

  const goHistoryIdx = (idx) => {
    const item = historyList[idx];
    if (!item || item.date === brief.date) return;
    const href = targetForEntry(item, idx);
    if (href) window.location.href = href;
  };
  datePrev.disabled = curDateIdx >= historyList.length - 1;
  dateNext.disabled = curDateIdx <= 0;
  datePrev.onclick = () => goHistoryIdx(curDateIdx + 1);
  dateNext.onclick = () => goHistoryIdx(curDateIdx - 1);

  historyList.forEach((h, idx) => {
    const isCur = h.date === brief.date;
    const opt = el("button", "popover-item");
    opt.type = "button";
    opt.setAttribute("role", "option");
    opt.setAttribute("aria-selected", String(isCur));
    const left = el("span", "date-opt-meta");
    left.appendChild(document.createTextNode(h.date));
    if (idx === 0) left.appendChild(el("span", "date-badge", "Mới nhất"));
    opt.appendChild(left);
    if (isCur) opt.appendChild(ic("check"));
    opt.onclick = () => { closeDateMenu(false); goHistoryIdx(idx); };
    dateMenu.appendChild(opt);
  });

  const closeDateMenu = (retFocus) => {
    dateMenu.hidden = true;
    dateBtn.setAttribute("aria-expanded", "false");
    if (retFocus) dateBtn.focus();
  };
  dateBtn.onclick = (e) => {
    e.stopPropagation();
    closeMore(false);
    const open = dateMenu.hidden;
    dateMenu.hidden = !open;
    dateBtn.setAttribute("aria-expanded", String(open));
    if (open) {
      const selOpt = dateMenu.querySelector('[aria-selected="true"]') || dateMenu.querySelector("button");
      if (selOpt) selOpt.focus();
    }
  };
  dateMenu.addEventListener("keydown", (e) => {
    const opts = Array.from(dateMenu.querySelectorAll("button"));
    const idx = opts.indexOf(document.activeElement);
    if (e.key === "Escape") { e.preventDefault(); closeDateMenu(true); }
    else if (e.key === "ArrowDown") { e.preventDefault(); if (opts.length) opts[(idx + 1) % opts.length].focus(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); if (opts.length) opts[(idx - 1 + opts.length) % opts.length].focus(); }
  });
  document.addEventListener("click", (e) => { if (!dateMenu.hidden && !e.target.closest("#date-switch")) closeDateMenu(false); });

  if (payload.is_raw_fallback) {
    const banner = document.getElementById("mode-banner");
    banner.hidden = false;
    banner.textContent = "Đang hiển thị tin gốc tiếng Anh do chưa chạy tổng hợp AI hôm nay. Mở Antigravity và gõ /tech-brief để tạo bản tin phân tích tiếng Việt.";
  }

  // Health & Shortcuts Dialogs
  const healthDlg = document.getElementById("health-dialog");
  const kbdDlg = document.getElementById("kbd-dialog");
  const hSum = health.summary || {};
  const okTotal = (hSum.ok || 0) + (hSum.not_modified || 0);
  document.getElementById("health-dot").className = `dot ${okTotal === 0 ? "dot-err" : ((hSum.failed || 0) > 0 ? "dot-warn" : "dot-ok")}`;
  document.getElementById("health-label").textContent = `${okTotal}/${hSum.total || 0} nguồn`;
  document.getElementById("health-title").textContent = `Tình trạng nguồn tin · ${hSum.ok || 0} OK · ${hSum.not_modified || 0} 304 · ${hSum.failed || 0} Lỗi`;

  const hBody = document.getElementById("health-body");
  const tbl = el("table");
  const thead = el("thead");
  const hr = el("tr");
  ["Nguồn", "Chuyên mục", "Trạng thái", "HTTP", "Độ trễ", "Số tin"].forEach((c) => hr.appendChild(el("th", "", c)));
  thead.appendChild(hr); tbl.appendChild(thead);
  const tbody = el("tbody");
  (health.sources || []).forEach((s) => {
    const tr = el("tr");
    tr.appendChild(el("td", "", s.name));
    tr.appendChild(el("td", "", (domains[s.domain] || {}).label || s.domain));
    const stCls = s.status === "ok" ? "st-ok" : (s.status === "not_modified" ? "st-warn" : "st-err");
    tr.appendChild(el("td", stCls, s.status));
    tr.appendChild(el("td", "", s.http_status || "-"));
    tr.appendChild(el("td", "", `${s.latency_ms || 0} ms`));
    tr.appendChild(el("td", "", s.items_fetched || 0));
    tbody.appendChild(tr);
  });
  tbl.appendChild(tbody); hBody.appendChild(tbl);

  document.getElementById("btn-health").onclick = () => healthDlg.showModal();
  document.getElementById("health-close").onclick = () => healthDlg.close();
  healthDlg.addEventListener("click", (e) => { if (e.target === healthDlg) healthDlg.close(); });

  document.getElementById("btn-kbd").onclick = () => { closeMore(false); kbdDlg.showModal(); };
  document.getElementById("kbd-close").onclick = () => kbdDlg.close();
  kbdDlg.addEventListener("click", (e) => { if (e.target === kbdDlg) kbdDlg.close(); });

  // Linked trend index and reading panel
  const bar = document.querySelector(".topbar");
  if(window.ResizeObserver) new ResizeObserver(()=>{
    document.documentElement.style.setProperty("--header-height",bar.offsetHeight+"px");
  }).observe(bar);
  const trendsSec = document.getElementById("trends-section");
  if (trends.length) {
    const head = el("div", "trends-head");
    const lbl = el("div", "section-label");
    lbl.appendChild(el("span", "", "Xu thế nổi bật"));
    lbl.appendChild(el("span", "count-sub", `${trends.length} xu thế`));
    const tBtn = el("button", "trends-toggle", "Ẩn xu thế");
    tBtn.type = "button"; tBtn.setAttribute("aria-expanded", "true");
    head.appendChild(lbl); head.appendChild(tBtn);
    trendsSec.appendChild(head);

    const layout = el("div", "trends-layout");
    tBtn.onclick = () => {
      const col = layout.classList.toggle("is-collapsed");
      tBtn.textContent = col ? "Xem xu thế" : "Ẩn xu thế";
      tBtn.setAttribute("aria-expanded", String(!col));
    };

    const buildPills = (t) => {
      const pills = el("div", "trend-pills");
      (t.domains || []).forEach((d) => {
        const b = el("button", `pill-btn${d === "edge_ai" ? " edge" : ""}`, (domains[d] || {}).label || d);
        b.type = "button";
        b.appendChild(document.createTextNode(" ↘"));
        b.onclick = () => {
          activeDomain = d; focusedIndex = -1; renderAll();
          const heading = document.querySelector(".feed-heading");
          heading.focus({preventScroll:true});
          heading.scrollIntoView({block:"start"});
          const tab = document.querySelector(".tab.active");
          if(tab){
            const strip = tab.closest(".pill-scroll");
            if(tab.offsetLeft + tab.offsetWidth > strip.clientWidth) strip.scrollLeft = tab.offsetLeft - 10;
            else strip.scrollLeft = 0;
          }
        };
        pills.appendChild(b);
      });
      return pills;
    };

    const panel = el("article", "trend-lead");
    panel.id = "current-trend";
    panel.setAttribute("aria-live","polite");
    const index = el("div","trend-stack");
    index.setAttribute("role","group");
    index.setAttribute("aria-label","Chọn xu thế");
    const art = document.createElementNS("http://www.w3.org/2000/svg","svg");
    art.setAttribute("class","signal-art");
    art.setAttribute("aria-hidden","true");
    art.setAttribute("viewBox","0 0 320 100");
    for(let i=0;i<17;i++){
      const path = document.createElementNS(art.namespaceURI,"path");
      path.setAttribute("d",`M0 ${12+i*2} C110 ${-50+i*5} 120 ${155-i*4} 320 ${12+i*3}`);
      path.setAttribute("fill","none");
      path.setAttribute("stroke","#66ecbb");
      art.appendChild(path);
    }
    const showTrend = (i) => {
      const t = trends[i];
      const signal = t.signal_level === "high" ? "Tín hiệu mạnh" : t.signal_level === "emerging" ? "Mới nổi" : "Đáng chú ý";
      panel.replaceChildren(art,el("div","trend-kicker",`${String(i+1).padStart(2,"0")} / ${trends.length} · ${signal}`),
        el("h2","trend-title",t.title),el("p","trend-desc",t.summary),buildPills(t));
      Array.from(index.children).forEach((btn,k)=>btn.setAttribute("aria-pressed",String(k===i)));
    };
    trends.forEach((t,i)=>{
      const btn = el("button","trend-choice");
      btn.type = "button";
      btn.setAttribute("aria-controls",panel.id);
      btn.setAttribute("aria-label",`Xu thế ${i+1}: ${t.title}`);
      btn.append(el("span","trend-num",String(i+1).padStart(2,"0")),el("span","choice-title",t.title));
      btn.onclick = ()=>showTrend(i);
      index.appendChild(btn);
    });
    layout.appendChild(panel);
    if(trends.length>1) layout.appendChild(index);
    showTrend(0);
    trendsSec.appendChild(layout);
  }

  // Sliding Pill Indicator for Domain Tabs
  const tabsTrack = document.getElementById("domain-tabs");
  const domainInd = document.getElementById("domain-indicator");
  const moveDomainIndicator = () => {
    const activeTab = tabsTrack.querySelector(".tab.active");
    if (!activeTab) { domainInd.style.opacity = "0"; return; }
    domainInd.style.opacity = "1";
    domainInd.style.width = `${activeTab.offsetWidth}px`;
    domainInd.style.transform = `translateX(${activeTab.offsetLeft}px)`;
  };
  if (window.ResizeObserver) new ResizeObserver(moveDomainIndicator).observe(tabsTrack);

  const renderTabs = () => {
    Array.from(tabsTrack.querySelectorAll(".tab")).forEach((n) => n.remove());
    const counts = { all: allItems.length };
    allItems.forEach((it) => { counts[it.domain] = (counts[it.domain] || 0) + 1; });
    const list = [{ id: "all", label: "Tất cả" }].concat(
      Object.keys(domains)
        .filter((k) => (counts[k] || 0) > 0 || activeDomain === k)
        .map((k) => ({ id: k, label: domains[k].label }))
    );
    list.forEach((d) => {
      const btn = el("button", `tab${activeDomain === d.id ? " active" : ""}`, `${d.label} (${counts[d.id] || 0})`);
      btn.type = "button";
      btn.setAttribute("role", "tab");
      btn.setAttribute("aria-selected", String(activeDomain === d.id));
      btn.onclick = () => { activeDomain = d.id; focusedIndex = -1; renderAll(); };
      tabsTrack.appendChild(btn);
    });
    requestAnimationFrame(moveDomainIndicator);
  };

  const renderActiveFilters = () => {
    const wrap = document.getElementById("active-filter-wrap");
    wrap.textContent = "";
    if (activeTag) {
      const chip = el("span", "tag-chip", `#${activeTag}`);
      const x = el("button", "", "×");
      x.type = "button"; x.setAttribute("aria-label", "Bỏ lọc tag");
      x.onclick = () => { activeTag = ""; renderAll(); };
      chip.appendChild(x); wrap.appendChild(chip);
    }
    if (activeSource) {
      const chip = el("span", "tag-chip", activeSource);
      const x = el("button", "", "×");
      x.type = "button"; x.setAttribute("aria-label", "Bỏ lọc nguồn");
      x.onclick = () => { activeSource = ""; renderAll(); };
      chip.appendChild(x); wrap.appendChild(chip);
    }
  };

  const renderRail = () => {
    const total = allItems.length;
    const readCount = allItems.filter((it) => readIds.has(it.id)).length;
    const pct = total ? Math.round((readCount / total) * 100) : 0;
    const remMin = Math.max(0, Math.ceil((total - readCount) * 0.45));
    document.getElementById("read-pct").textContent = `${pct}%`;
    document.getElementById("read-bar").style.width = `${pct}%`;
    document.getElementById("read-stats").textContent = `${readCount} / ${total} bài`;
    document.getElementById("read-eta").textContent = remMin ? `Còn ~${remMin} phút` : "Hoàn tất";
    document.getElementById("dock-prog").textContent = `${readCount}/${total} · ${pct}%`;

    // Sources breakdown
    const srcCounts = {};
    allItems.forEach((it) => { if (it.source) srcCounts[it.source] = (srcCounts[it.source] || 0) + 1; });
    const srcEntries = Object.entries(srcCounts).sort((a, b) => b[1] - a[1]);
    document.getElementById("src-count").textContent = String(srcEntries.length);
    const srcHost = document.getElementById("source-chips");
    srcHost.textContent = "";
    srcEntries.forEach(([name, count]) => {
      const b = el("button", "src-filter-btn");
      b.type = "button";
      b.setAttribute("aria-pressed", String(activeSource === name));
      b.appendChild(el("span", "", name));
      b.appendChild(el("span", "count-label", String(count)));
      b.onclick = () => { activeSource = activeSource === name ? "" : name; focusedIndex = -1; renderAll(); };
      srcHost.appendChild(b);
    });

    // Saved list
    const savedEntries = Object.values(savedMap);
    document.getElementById("saved-count").textContent = String(savedEntries.length);
    const sList = document.getElementById("saved-list");
    sList.textContent = "";
    if (!savedEntries.length) {
      const emp = el("div", "", "Chưa lưu bài nào. Bấm 'Lưu' trên bài viết để giữ lại.");
      emp.style.cssText = "font-size:0.8rem;color:var(--muted);line-height:1.45";
      sList.appendChild(emp);
    } else {
      savedEntries.forEach((s) => {
        const row = el("div", "saved-item");
        const a = el("a", "", s.title);
        a.href = safeUrl(s.url); a.target = "_blank"; a.rel = "noopener noreferrer";
        const rm = el("button", "act-btn", "×");
        rm.type = "button"; rm.title = "Bỏ lưu"; rm.setAttribute("aria-label", "Bỏ lưu");
        rm.onclick = () => { delete savedMap[s.id]; saveMap(STORE_SAVED, savedMap); renderAll(); };
        row.appendChild(a); row.appendChild(rm);
        sList.appendChild(row);
      });
    }
  };

  const toggleRead = (id) => {
    if (readIds.has(id)) readIds.delete(id); else readIds.add(id);
    saveSet(STORE_READ, readIds);
    renderAll();
  };

  const toggleSave = (item) => {
    if (savedMap[item.id]) {
      delete savedMap[item.id];
      showToast("Đã bỏ lưu");
    } else {
      savedMap[item.id] = { id: item.id, title: item.title, url: safeUrl(item.url), source: item.source, summary_vi: item.summary_vi || "" };
      showToast("Đã lưu đọc sau");
    }
    saveMap(STORE_SAVED, savedMap);
    renderAll();
  };

  // Quick Reader Modal
  const readerDlg = document.getElementById("reader-dialog");
  const openReader = (idx) => {
    if (idx < 0 || idx >= visibleItems.length) return;
    readerIdx = idx;
    const it = visibleItems[idx];
    if (!readIds.has(it.id)) { readIds.add(it.id); saveSet(STORE_READ, readIds); renderAll(); }
    document.getElementById("reader-eyebrow").textContent = `${(domains[it.domain] || {}).label || it.domain} · ${it.source} · ${(it.published_at || "").slice(0, 10)}`;
    const body = document.getElementById("reader-body");
    body.textContent = "";
    const h2 = el("h2", "reader-title", it.title);
    h2.id = "reader-title";
    body.appendChild(h2);

    const rMedia = el("div", "reader-media");
    const imgUrl = safeUrl(it.image_url);
    if (imgUrl !== "#") {
      const img = document.createElement("img");
      img.src = imgUrl; img.alt = it.title || ""; img.referrerPolicy = "no-referrer";
      img.onerror = () => { rMedia.textContent = ""; rMedia.appendChild(makeSvgNode(it.domain)); };
      rMedia.appendChild(img);
    } else {
      rMedia.appendChild(makeSvgNode(it.domain));
    }
    body.appendChild(rMedia);

    if (it.summary_vi) body.appendChild(el("p", "", it.summary_vi));
    if (it.why_it_matters_vi) {
      const why = el("div", "reader-why");
      why.appendChild(el("strong", "", "Ý nghĩa kỹ thuật: "));
      why.appendChild(document.createTextNode(it.why_it_matters_vi));
      body.appendChild(why);
    }
    if (Array.isArray(it.tags) && it.tags.length) {
      const tg = el("div", "story-tags");
      it.tags.forEach((t) => tg.appendChild(el("span", "tag-btn", `#${t}`)));
      body.appendChild(tg);
    }

    const saveBtn = document.getElementById("reader-save");
    const isSaved = Boolean(savedMap[it.id]);
    saveBtn.textContent = isSaved ? "Đã lưu" : "Lưu đọc sau";
    saveBtn.classList.toggle("active-pill", isSaved);
    saveBtn.onclick = () => { toggleSave(it); openReader(readerIdx); };

    document.getElementById("reader-open").href = safeUrl(it.url);
    document.getElementById("reader-prev").disabled = idx <= 0;
    document.getElementById("reader-next").disabled = idx >= visibleItems.length - 1;
    if (!readerDlg.open) readerDlg.showModal();
  };
  document.getElementById("reader-close").onclick = () => readerDlg.close();
  document.getElementById("reader-prev").onclick = () => openReader(readerIdx - 1);
  document.getElementById("reader-next").onclick = () => openReader(readerIdx + 1);
  readerDlg.addEventListener("click", (e) => { if (e.target === readerDlg) readerDlg.close(); });

  const renderStories = () => {
    const container = document.getElementById("stories-list");
    container.textContent = "";
    const q = stripVi(query.trim());
    visibleItems = allItems.filter((it) => {
      if (activeDomain !== "all" && it.domain !== activeDomain) return false;
      if (activeSource && it.source !== activeSource) return false;
      if (unreadOnly && readIds.has(it.id)) return false;
      if (savedOnly && !savedMap[it.id]) return false;
      if (activeTag && !(Array.isArray(it.tags) && it.tags.includes(activeTag))) return false;
      if (!q) return true;
      return stripVi(`${it.title} ${it.summary_vi || ""} ${it.why_it_matters_vi || ""} ${it.source} ${(it.tags || []).join(" ")}`).includes(q);
    });
    document.getElementById("visible-count").textContent = `${visibleItems.length} / ${allItems.length} bài`;

    if (!visibleItems.length) {
      container.appendChild(el("div", "empty-box", "Không có bài viết phù hợp bộ lọc hiện tại. Thử xóa từ khóa hoặc chuyển về mục Tất cả."));
      return;
    }

    visibleItems.forEach((it, idx) => {
      const isRead = readIds.has(it.id);
      const isSaved = Boolean(savedMap[it.id]);
      const art = el("article", `story${isRead ? " is-read" : ""}${idx === focusedIndex ? " focused" : ""}`);
      art.dataset.idx = String(idx);

      const grid = el("div", "story-grid");
      const body = el("div", "story-body");

      const eye = el("div", "story-eyebrow");
      eye.appendChild(el("span", "story-idx", String(idx + 1).padStart(2, "0")));
      const domSpan = el("span", `story-domain${it.domain === "edge_ai" ? " edge" : ""}`);
      domSpan.appendChild(el("span", `dot ${dotClass(it.domain)}`));
      domSpan.appendChild(document.createTextNode((domains[it.domain] || {}).label || it.domain));
      eye.appendChild(domSpan);
      eye.appendChild(el("span", "", `· ${it.source} · ${(it.published_at || "").slice(0, 10)}`));
      if (it.discussion_url) {
        const dLink = el("a", "", "Thảo luận →");
        dLink.href = safeUrl(it.discussion_url); dLink.target = "_blank"; dLink.rel = "noopener noreferrer";
        eye.appendChild(dLink);
      }
      body.appendChild(eye);

      const title = el("a", "story-title", it.title);
      title.href = safeUrl(it.url); title.target = "_blank"; title.rel = "noopener noreferrer";
      title.onclick = () => { if (!readIds.has(it.id)) { readIds.add(it.id); saveSet(STORE_READ, readIds); renderRail(); art.classList.add("is-read"); } };
      body.appendChild(title);

      if (it.summary_vi) body.appendChild(el("p", "story-summary", it.summary_vi));
      if (it.why_it_matters_vi) {
        const why = el("p", "story-why");
        why.appendChild(el("strong", "", "Ý nghĩa: "));
        why.appendChild(document.createTextNode(it.why_it_matters_vi));
        body.appendChild(why);
      }

      const foot = el("div", "story-foot");
      const tg = el("div", "story-tags");
      (Array.isArray(it.tags) ? it.tags : []).forEach((t) => {
        const tb = el("button", "tag-btn", `#${t}`);
        tb.type = "button";
        tb.onclick = () => { activeTag = activeTag === t ? "" : t; renderAll(); };
        tg.appendChild(tb);
      });
      const acts = el("div", "story-acts");
      const bQuick = el("button", "act-btn");
      bQuick.type = "button"; bQuick.appendChild(ic("eye")); bQuick.appendChild(el("span", "", "Đọc nhanh"));
      bQuick.onclick = () => openReader(idx);
      const bSave = el("button", `act-btn${isSaved ? " is-on" : ""}`);
      bSave.type = "button"; bSave.appendChild(ic("bookmark")); bSave.appendChild(el("span", "", isSaved ? "Đã lưu" : "Lưu"));
      bSave.onclick = () => toggleSave(it);
      const bRead = el("button", "act-btn");
      bRead.type = "button"; bRead.appendChild(ic("check")); bRead.appendChild(el("span", "", isRead ? "Chưa đọc" : "Đã đọc"));
      bRead.onclick = () => toggleRead(it.id);
      const bCopy = el("button", "act-btn");
      bCopy.type = "button"; bCopy.appendChild(ic("copy")); bCopy.appendChild(el("span", "", "Copy"));
      bCopy.onclick = () => copyText(`- [${it.title}](${safeUrl(it.url)}) — ${it.summary_vi || ""}`, "Đã chép Markdown bài viết");
      acts.appendChild(bQuick); acts.appendChild(bSave); acts.appendChild(bRead); acts.appendChild(bCopy);
      foot.appendChild(tg); foot.appendChild(acts);
      body.appendChild(foot);

      const media = el("div", "story-media");
      const imgUrl = safeUrl(it.image_url);
      if (imgUrl !== "#") {
        const img = document.createElement("img");
        img.src = imgUrl; img.alt = it.title || ""; img.loading = "lazy"; img.referrerPolicy = "no-referrer";
        img.onerror = () => { media.textContent = ""; media.appendChild(makeSvgNode(it.domain)); };
        media.appendChild(img);
      } else {
        media.appendChild(makeSvgNode(it.domain));
      }

      grid.appendChild(body);
      grid.appendChild(media);
      art.appendChild(grid);
      container.appendChild(art);
    });
  };

  const renderAll = () => {
    document.getElementById("btn-unread-only").classList.toggle("active-pill", unreadOnly);
    document.getElementById("btn-saved-only").classList.toggle("active-pill", savedOnly);
    document.getElementById("dock-unread").setAttribute("aria-pressed", String(unreadOnly));
    document.getElementById("dock-saved").setAttribute("aria-pressed", String(savedOnly));
    renderTabs(); renderActiveFilters(); renderStories(); renderRail();
  };

  document.getElementById("search-box").oninput = (e) => { query = e.target.value || ""; focusedIndex = -1; renderStories(); };
  const toggleUnread = () => { unreadOnly = !unreadOnly; renderAll(); };
  const toggleSavedFilter = () => { savedOnly = !savedOnly; renderAll(); };
  document.getElementById("btn-unread-only").onclick = toggleUnread;
  document.getElementById("dock-unread").onclick = toggleUnread;
  document.getElementById("btn-saved-only").onclick = toggleSavedFilter;
  document.getElementById("dock-saved").onclick = toggleSavedFilter;
  document.getElementById("dock-top").onclick = () => window.scrollTo({ top: 0, behavior: "smooth" });
  document.getElementById("btn-mark-all").onclick = () => { allItems.forEach((it) => readIds.add(it.id)); saveSet(STORE_READ, readIds); renderAll(); showToast("Đã đánh dấu đọc hết"); };
  document.getElementById("btn-reset-read").onclick = () => { allItems.forEach((it) => readIds.delete(it.id)); saveSet(STORE_READ, readIds); renderAll(); showToast("Đã đặt lại trạng thái đọc"); };

  document.getElementById("btn-copy").onclick = () => {
    closeMore(false);
    const lines = [`# Tech Brief ${brief.date || ""}`, "", "## Xu thế Meta"];
    trends.forEach((t) => lines.push(`- **${t.title}**: ${t.summary}`));
    lines.push("", "## Tin chọn lọc");
    allItems.forEach((it) => lines.push(`- [${it.title}](${safeUrl(it.url)}) (${it.source}) — ${it.summary_vi || ""}`));
    copyText(lines.join("\\n"), "Đã chép toàn bộ bản tin Markdown");
  };

  document.getElementById("btn-copy-saved").onclick = () => {
    const entries = Object.values(savedMap);
    if (!entries.length) { showToast("Danh sách lưu đang trống"); return; }
    const lines = ["# Bài viết Tech Brief đã lưu", ""].concat(entries.map((s) => `- [${s.title}](${safeUrl(s.url)}) (${s.source}) — ${s.summary_vi || ""}`));
    copyText(lines.join("\\n"), `Đã chép ${entries.length} bài đã lưu`);
  };

  // Command Palette (Ctrl+K)
  const cmdDlg = document.getElementById("cmd-dialog");
  const cmdInput = document.getElementById("cmd-input");
  const cmdList = document.getElementById("cmd-list");
  let cmdFiltered = [];
  let cmdActive = 0;

  const buildCommands = () => {
    const cmds = [
      { group: "Lệnh nhanh", label: "Đổi giao diện Sáng / Tối", key: "D", icon: "sun", run: toggleTheme },
      { group: "Lệnh nhanh", label: "Xem tình trạng nguồn tin", key: "H", icon: "activity", run: () => healthDlg.showModal() },
      { group: "Lệnh nhanh", label: unreadOnly ? "Hiện lại tất cả bài (bỏ lọc chưa đọc)" : "Chỉ hiện bài chưa đọc", key: "U", icon: "check", run: toggleUnread },
      { group: "Lệnh nhanh", label: "Đánh dấu đọc hết toàn bộ", key: "A", icon: "check", run: () => document.getElementById("btn-mark-all").click() }
    ];
    Object.keys(domains).forEach((k) => {
      cmds.push({ group: "Chuyên mục", label: `Lọc: ${domains[k].label}`, key: "TAB", icon: "list-filter", run: () => { activeDomain = k; focusedIndex = -1; renderAll(); } });
    });
    historyList.forEach((h, idx) => {
      if (h.file) {
        cmds.push({
          group: "Kỳ bản tin",
          label: `Xem bản tin ngày ${h.date}${idx === 0 ? " (Mới nhất)" : ""}`,
          key: h.date === brief.date ? "Đang xem" : "Mở",
          icon: "activity",
          run: () => goHistoryIdx(idx)
        });
      }
    });
    allItems.forEach((it, idx) => {
      cmds.push({
        group: "Đọc nhanh bài viết",
        label: it.title,
        key: it.source.slice(0, 12),
        icon: "eye",
        run: () => {
          activeDomain = "all"; activeSource = ""; activeTag = ""; unreadOnly = false; savedOnly = false; query = "";
          document.getElementById("search-box").value = "";
          renderAll();
          const targetIdx = visibleItems.findIndex((v) => v.id === it.id);
          openReader(targetIdx >= 0 ? targetIdx : idx);
        }
      });
    });
    return cmds;
  };

  const renderCmdList = () => {
    const q = stripVi(cmdInput.value.trim());
    const allCmds = buildCommands();
    cmdFiltered = q ? allCmds.filter((c) => stripVi(`${c.label} ${c.group}`).includes(q)) : allCmds.slice(0, 14);
    cmdActive = Math.min(cmdActive, Math.max(0, cmdFiltered.length - 1));
    cmdList.textContent = "";
    if (!cmdFiltered.length) {
      cmdList.appendChild(el("div", "cmd-empty", `Không tìm thấy kết quả cho “${cmdInput.value}”.`));
      return;
    }
    let lastGroup = "";
    cmdFiltered.forEach((c, i) => {
      if (c.group !== lastGroup) {
        lastGroup = c.group;
        cmdList.appendChild(el("div", "cmd-group-label", c.group));
      }
      const btn = el("button", "cmd-item");
      btn.type = "button";
      btn.setAttribute("role", "option");
      btn.setAttribute("aria-selected", String(i === cmdActive));
      const left = el("span", "cmd-item-left");
      left.appendChild(ic(c.icon));
      left.appendChild(el("span", "cmd-item-title", c.label));
      btn.appendChild(left);
      btn.appendChild(el("kbd", "", c.key));
      btn.onclick = () => { cmdDlg.close(); c.run(); };
      cmdList.appendChild(btn);
    });
  };

  const openCmd = () => {
    cmdInput.value = ""; cmdActive = 0; renderCmdList();
    if (!cmdDlg.open) cmdDlg.showModal();
    cmdInput.focus();
  };
  document.getElementById("btn-cmd").onclick = openCmd;
  document.getElementById("dock-cmd").onclick = openCmd;
  document.getElementById("cmd-close").onclick = () => cmdDlg.close();
  cmdDlg.addEventListener("click", (e) => { if (e.target === cmdDlg) cmdDlg.close(); });
  cmdInput.addEventListener("input", () => { cmdActive = 0; renderCmdList(); });
  cmdInput.addEventListener("keydown", (e) => {
    if (!cmdFiltered.length) return;
    if (e.key === "ArrowDown") { e.preventDefault(); cmdActive = (cmdActive + 1) % cmdFiltered.length; renderCmdList(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); cmdActive = (cmdActive - 1 + cmdFiltered.length) % cmdFiltered.length; renderCmdList(); }
    else if (e.key === "Enter") { e.preventDefault(); const pick = cmdFiltered[cmdActive]; cmdDlg.close(); if (pick) pick.run(); }
  });

  // Global Shortcuts
  document.addEventListener("keydown", (e) => {
    if (e.isComposing) return;
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      cmdDlg.open ? cmdDlg.close() : openCmd();
      return;
    }
    const tag = (e.target && e.target.tagName || "").toLowerCase();
    if (tag === "input" || tag === "textarea" || tag === "select") {
      if (e.key === "Escape") e.target.blur();
      return;
    }
    if (cmdDlg.open || readerDlg.open || healthDlg.open || kbdDlg.open) return;
    if (e.key === "/") { e.preventDefault(); document.getElementById("search-box").focus(); return; }
    if (e.key === "d") { toggleTheme(); return; }
    if (e.key === "h") { healthDlg.showModal(); return; }
    if (e.key === "?") { kbdDlg.showModal(); return; }
    if (!visibleItems.length) return;
    if (e.key === "j") {
      focusedIndex = Math.min(visibleItems.length - 1, focusedIndex + 1);
      renderStories();
      const node = document.querySelector(`.story[data-idx="${focusedIndex}"]`);
      if (node) node.scrollIntoView({ behavior: "smooth", block: "nearest" });
    } else if (e.key === "k") {
      focusedIndex = Math.max(0, focusedIndex - 1);
      renderStories();
      const node = document.querySelector(`.story[data-idx="${focusedIndex}"]`);
      if (node) node.scrollIntoView({ behavior: "smooth", block: "nearest" });
    } else if (e.key === "Enter" && focusedIndex >= 0 && visibleItems[focusedIndex]) {
      e.preventDefault();
      openReader(focusedIndex);
    } else if (e.key === "m" && focusedIndex >= 0 && visibleItems[focusedIndex]) {
      toggleRead(visibleItems[focusedIndex].id);
    } else if (e.key === "b" && focusedIndex >= 0 && visibleItems[focusedIndex]) {
      toggleSave(visibleItems[focusedIndex]);
    }
  });

  renderAll();
})();
</script>
</body>
</html>
"""
