"""Shared visual components."""
import base64
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).parent
IMAGES = ROOT / "assets" / "images"

PATHS = {
 "home": '<path d="m3 10 9-7 9 7v10H3z"/><path d="M9 20v-7h6v7"/>',
 "simulation": '<path d="M2 15h4l3-9 5 14 3-8h5"/>',
 "assistant": '<circle cx="12" cy="12" r="8"/><path d="m12 2 3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/>',
 "optimization": '<path d="M3 19V5m0 14h18M6 15l5-5 4 3 6-8"/>',
 "calibration": '<path d="M4 6h16M4 12h16M4 18h16"/><circle cx="9" cy="6" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="8" cy="18" r="2"/>',
 "science": '<path d="M9 3h6m-5 0v7l-6 9q-1 2 2 2h12q3 0 2-2l-6-9V3M7 15h10"/>',
 "about": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10v1"/>',
}

def icon(name, size=22):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.65" stroke-linecap="round" '
            f'stroke-linejoin="round">{PATHS.get(name, PATHS["about"])}</svg>')

def navigation_css():
    # Local SVG masks keep navigation independent of icon fonts and the network.
    rules = []
    for name in PATHS:
        svg = icon(name, 24).replace('currentColor', '#000')
        data = base64.b64encode(svg.encode()).decode()
        url = f'url("data:image/svg+xml;base64,{data}")'
        rules.append(f'.st-key-nav_{name} button::before{{mask-image:{url};-webkit-mask-image:{url}}}')
    return "<style>" + "".join(rules) + "</style>"

def image_uri(name):
    path = IMAGES / name
    mime = {".svg":"image/svg+xml", ".png":"image/png"}.get(path.suffix, "image/jpeg")
    return "data:" + mime + ";base64," + base64.b64encode(path.read_bytes()).decode()

def picture(name, alt, caption=None):
    st.markdown(f'<img class="gt-art" src="{image_uri(name)}" alt="{alt}">', unsafe_allow_html=True)
    if caption:
        st.caption(caption)

def workflow():
    steps = [
        ("01", "Simulation", "Produces the glucose curve", "simulation"),
        ("02", "Analysis", "Calculates the indicators", "optimization"),
        ("03", "Explanation", "Selects verified observations", "assistant"),
    ]
    rows = []
    for number, title, copy, symbol in steps:
        rows.append(f'<div class="flow-step"><span class="flow-icon">{icon(symbol)}</span>'
                    f'<div><small>{number}</small><strong>{title}</strong><span>{copy}</span></div></div>')
    st.markdown('<div class="flow-panel"><div class="flow-label">HOW THE ASSISTANT WORKS</div>'
                + '<div class="flow-arrow">↓</div>'.join(rows) + '</div>', unsafe_allow_html=True)

def heading(kicker, title, subtitle):
    st.markdown(f'<div class="eyebrow">{kicker}</div><div class="page-title">{title}</div>'
                f'<div class="page-sub">{subtitle}</div>', unsafe_allow_html=True)

def brand():
    st.markdown('''<div class="brand"><div class="brandmark">
    <svg width="34" height="34" viewBox="0 0 40 40" fill="none">
    <path d="M5 22h8l4-12 6 21 4-12h8" stroke="#a0f1e9" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
    </svg></div><div><strong>GlucoTwin</strong><small>METABOLIC LAB</small></div></div>''', unsafe_allow_html=True)

def hero():
    uri = image_uri("metabolic-hero.jpg")
    st.markdown(f'<style>.hero{{background-image:linear-gradient(90deg,#0b2142 0%,rgba(11,33,66,.94) 32%,rgba(11,33,66,.14) 75%),url("{uri}")}}</style>',
                unsafe_allow_html=True)
    st.markdown('<div class="hero"><div class="hero-inner">'
                '<span class="hero-tag">● &nbsp; EDUCATIONAL SIMULATION</span>'
                '<div class="hero-title">Your metabolic<br>digital twin</div>'
                '<div class="hero-copy">Explore how meals, movement and sleep shape a simulated glucose curve.</div>'
                '</div></div>', unsafe_allow_html=True)

CSS = """
<style>
:root{--ink:#172b47;--muted:#53667e;--line:#dce6ee;--accent:#126e82;--navy:#112c50}
html,body,.stApp{font-family:Inter,"Segoe UI",Arial,sans-serif}
.stApp{background:#f3f7fa;color:var(--ink)}
[data-testid="stHeader"]{background:rgba(243,247,250,.94)}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--line)}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{gap:.4rem}
[data-testid="stSidebar"] [data-testid="stButton"] button{display:flex;align-items:center;gap:.8rem;justify-content:flex-start;min-height:44px;text-align:left;border:1px solid transparent;background:transparent;color:#30445d;box-shadow:none;padding:.55rem .75rem;font-weight:600}
[data-testid="stSidebar"] [data-testid="stButton"] button::before{content:"";display:block;flex:0 0 21px;width:21px;height:21px;background:currentColor;mask-size:contain;mask-repeat:no-repeat;mask-position:center;-webkit-mask-size:contain;-webkit-mask-repeat:no-repeat;-webkit-mask-position:center}
[data-testid="stSidebar"] [data-testid="stButton"] button > div{flex:1;min-width:0;width:auto;text-align:left}
[data-testid="stSidebar"] [data-testid="stButton"] button > div,
[data-testid="stSidebar"] [data-testid="stButton"] button > div *{text-align:left!important}
[data-testid="stSidebar"] [data-testid="stButton"] button p{margin:0;white-space:normal;line-height:1.25;font-size:15px;color:inherit!important}
[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{background:#e2f2f3;color:#105d70;border-color:#d0e8eb}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{background:#edf5f7;color:#105d70}
.block-container{max-width:1450px;padding:2rem 2.5rem 3rem}
.brand{display:flex;align-items:center;gap:11px;margin:4px 0 26px}
.brandmark{background:linear-gradient(145deg,#17365b,#176e82);border-radius:14px;width:48px;height:48px;display:grid;place-items:center}
.brand strong{font-size:23px;letter-spacing:-1px;color:#142d4d;display:block;line-height:1.15}
.brand small{font-size:9px;letter-spacing:2px;color:#526b82;font-weight:700}
.nav-label,.eyebrow{color:#176c7c;font-size:11px;font-weight:750;letter-spacing:1.8px;text-transform:uppercase}
.nav-label{color:#62758b;margin:8px 0 8px}
.page-title{font-size:clamp(30px,4vw,46px);font-weight:750;letter-spacing:-2px;line-height:1.12;margin:7px 0}
.page-sub{font-size:16px;color:var(--muted);margin:0 0 23px;max-width:790px;line-height:1.55}
.hero{min-height:330px;background-color:#0b2142;background-size:cover;background-position:center;border:1px solid #234364;border-radius:24px;overflow:hidden;box-shadow:0 14px 34px #193a5626;margin:0 0 13px}
.hero-inner{padding:34px 38px;max-width:58%;color:#fff}
.hero-tag{font-size:10px;font-weight:700;letter-spacing:1.6px;color:#9de8e3;border:1px solid #5eaaa982;border-radius:30px;padding:6px 10px;display:inline-block}
.hero-title{font-size:clamp(34px,4.3vw,62px);font-weight:740;letter-spacing:-2.8px;line-height:1.03;margin:18px 0 11px;color:white}
.hero-copy{font-size:16px;color:#d6e7f4;line-height:1.5;max-width:440px}
.gt-art{display:block;width:100%;max-width:460px;border-radius:15px;margin:0 0 9px}
.gt-art[src^="data:image/svg+xml"]{background:#fff5ef;border:1px solid #eaded3;padding:16px;object-fit:contain}
.flow-panel{background:linear-gradient(145deg,#172f50,#175b69);color:#fff;border-radius:18px;padding:17px;box-shadow:0 8px 22px #16364e22}
.flow-label{color:#a9e3e1;font-size:10px;font-weight:700;letter-spacing:1.4px;margin-bottom:12px}
.flow-step{display:flex;align-items:center;gap:10px;background:#ffffff15;border:1px solid #ffffff2e;border-radius:12px;padding:10px}
.flow-icon{display:grid;place-items:center;flex:0 0 34px;height:34px;background:#ffffff20;color:#b0f1e8;border-radius:9px}
.flow-step small{display:block;color:#a9e3e1;font-size:10px;letter-spacing:1px}
.flow-step strong{display:block;color:#fff;font-size:15px;line-height:1.3}
.flow-step span:not(.flow-icon){display:block;color:#d6e8ed;font-size:12px;line-height:1.4}
.flow-arrow{text-align:center;color:#a9e3e1;line-height:1.3}
.section-label{font-size:12px;letter-spacing:1.6px;color:#176c7c;font-weight:750;text-transform:uppercase;margin:20px 0 4px}
.section-title{font-size:26px;font-weight:750;letter-spacing:-1px;color:#172b47;margin:2px 0 6px}
.dashboard-top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 16px}
.dashboard-top .eyebrow{font-size:11px}
.status-pill{font-size:11px;font-weight:650;color:#176c7c;background:#e0eff0;border:1px solid #c9e2e4;border-radius:30px;padding:5px 12px;white-space:nowrap}
.workspace-card{position:relative;min-height:128px;padding:15px 15px 12px;border-radius:13px;background:linear-gradient(120deg,#e6f4f4,#f4f8fd);overflow:hidden}
.workspace-card.assistant{background:linear-gradient(120deg,#eeeafa,#f6f6ff)}
.workspace-card.optimization{background:linear-gradient(120deg,#e5eefb,#f4f7fc)}
.workspace-card.calibration{background:linear-gradient(120deg,#e8f2ef,#f5f9f7)}
.workspace-card::after{content:"";position:absolute;width:94px;height:94px;right:-24px;top:-30px;border:1px solid #8fb5c54d;border-radius:50%;box-shadow:0 0 0 12px #8fb5c51c,0 0 0 24px #8fb5c512;pointer-events:none}
.workspace-card .card-icon{background:#fff;color:#176c7c;box-shadow:0 2px 8px #193a5610;padding:8px}
.workspace-card .card-copy{min-height:0}
.card-kicker{font-size:10px;font-weight:700;letter-spacing:1.4px;color:#526c86;text-transform:uppercase;margin:3px 0}
.st-key-home_start button{background:#126e82!important;color:white!important;border:0!important;padding:.65rem 1.2rem!important}
.st-key-home_start button:hover{background:#0d596c!important}
.card-icon{display:inline-flex;background:#e2f2f3;color:#176c7c;border-radius:12px;padding:10px;margin-bottom:6px}
.card-title{font-size:19px;font-weight:700;letter-spacing:-.6px;margin:4px 0;color:var(--ink)}
.card-copy{font-size:14px;line-height:1.5;color:var(--muted);min-height:44px}
[data-testid="stVerticalBlockBorderWrapper"]>div{border-color:var(--line)!important}
div[data-testid="stMetric"]{background:white;border:1px solid var(--line);border-radius:16px;padding:15px 17px;box-shadow:0 3px 10px #193a5608}
[data-testid="stMetricLabel"]{color:var(--muted)}
[data-testid="stButton"] button{border-radius:10px;border-color:#c9d9e4;font-weight:650;color:var(--ink);transition:background .15s,border .15s}
[data-testid="stButton"] button[kind="primary"],[data-testid="stFormSubmitButton"] button[kind="primary"]{background:#126e82;border:1px solid #126e82;color:white}
[data-testid="stButton"] button[kind="primary"]:hover{background:#0e5a70;color:white}
.trust{background:#e4f1f3;border:1px solid #c8e2e6;border-radius:12px;padding:12px 16px;color:#275267;font-size:14px;margin:15px 0}
.foot{font-size:12px;color:#586b82;margin:24px 0 0;border-top:1px solid var(--line);padding-top:14px}
@media(max-width:700px){.block-container{padding:1rem 1rem 2rem}.hero{min-height:250px;background-position:65% center}.hero-inner{padding:23px 18px;max-width:78%}.hero-title{font-size:34px;letter-spacing:-1.5px}.hero-copy{font-size:13px}.status-pill{display:none}.workspace-card{min-height:0}}
</style>
"""

def trust():
    st.markdown('<div class="trust">ⓘ &nbsp; Educational simulation · Synthetic model outputs are not clinical measurements or medical advice.</div>', unsafe_allow_html=True)
