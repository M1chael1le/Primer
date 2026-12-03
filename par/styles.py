"""Trading-floor comic styling: CSS injected over Streamlit's defaults, plus small HTML helpers.

Keep generated HTML on one line with no blank lines: Streamlit's markdown renderer then treats it
as a raw HTML block, so "$" in article text never turns into LaTeX.
"""
import random
from html import escape
from urllib.parse import quote

import streamlit as st

from par.config import CONCEPTS

PAPER = "#fff8e7"
INK = "#121212"
MUTED = "#55524a"
YELLOW = "#ffd60a"
YELLOW_SOFT = "#fff1a8"
GREEN = "#14c46a"
GREEN_SOFT = "#d6f8e4"
RED = "#ff4b4b"
RED_SOFT = "#ffe0de"
PINK = "#ffb0d6"
BLUE = "#b9e0ff"

HIGHLIGHT_LABELS = {"term": "Term", "concept": "Concept at work", "context": "Context"}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo+Black&family=Bangers&family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,700;1,9..40,400&display=swap');

:root {{
    --paper: {PAPER}; --ink: {INK}; --muted: {MUTED}; --yellow: {YELLOW}; --yellow-soft: {YELLOW_SOFT};
    --green: {GREEN}; --green-soft: {GREEN_SOFT}; --red: {RED}; --red-soft: {RED_SOFT};
    --pink: {PINK}; --blue: {BLUE};
    --hl-term: #ffe45c; --hl-concept: {PINK}; --hl-context: {BLUE};
}}

/* ---------- page ---------- */
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {{
    background-color: var(--paper);
    background-image: radial-gradient(rgba(18,18,18,.075) 1.1px, transparent 1.3px);
    background-size: 14px 14px;
    color: var(--ink);
}}
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
#MainMenu, footer, [data-testid="stStatusWidget"] {{ display: none !important; }}
.block-container, [data-testid="stMainBlockContainer"] {{
    max-width: 720px;
    padding: 1rem 1rem 9rem;
}}
html, body, p, li, label, input, textarea, button, [data-testid="stMarkdownContainer"] {{
    font-family: 'DM Sans', system-ui, sans-serif;
}}
p, li {{ color: var(--ink); }}
h1, h2, h3, h4 {{ font-family: 'Archivo Black', 'DM Sans', sans-serif !important; color: var(--ink) !important; letter-spacing: -.01em; }}
a {{ color: var(--ink); text-decoration: underline; text-decoration-color: var(--yellow); text-decoration-thickness: 3px; text-underline-offset: 2px; }}
.muted {{ color: var(--muted); font-size: .88rem; }}
.st-key-bullhost {{ position: absolute !important; width: 0 !important; height: 0 !important; overflow: hidden; }}

/* ---------- shared pieces ---------- */
.panel {{
    background: #fff; border: 3px solid var(--ink); border-radius: 16px;
    box-shadow: 6px 6px 0 var(--ink); padding: 1rem 1.1rem; margin: .4rem 0 1rem;
}}
.sticker {{
    display: inline-block; font-family: 'Archivo Black', sans-serif; font-size: .68rem; letter-spacing: .08em;
    text-transform: uppercase; background: var(--yellow); color: var(--ink); border: 2px solid var(--ink);
    border-radius: 8px; padding: .12rem .5rem; box-shadow: 2px 2px 0 var(--ink); transform: rotate(-2deg);
    margin: 0 .35rem .35rem 0; white-space: nowrap;
}}
.sticker.pink {{ background: var(--pink); }}
.sticker.blue {{ background: var(--blue); }}
.sticker.green {{ background: var(--green); color: #fff; }}
.sticker.white {{ background: #fff; }}
.sticker.flat {{ transform: none; }}
.section-label {{
    font-family: 'Archivo Black', sans-serif; font-size: 1.35rem; text-transform: uppercase; letter-spacing: .01em;
    margin: 1.6rem 0 .6rem; display: flex; align-items: center; gap: .6rem;
}}
.section-label::after {{ content: ""; flex: 1; height: 3px; background: var(--ink); border-radius: 2px; }}
.pop {{ animation: pop .45s cubic-bezier(.2, 1.6, .4, 1) both; }}
@keyframes pop {{ from {{ transform: scale(.85); opacity: 0; }} to {{ transform: scale(1); opacity: 1; }} }}

/* ---------- ticker + masthead ---------- */
.ticker {{
    background: var(--ink); color: var(--yellow); border-radius: 10px; overflow: hidden; white-space: nowrap;
    font-family: 'Archivo Black', sans-serif; font-size: .72rem; letter-spacing: .06em; padding: .4rem 0;
    margin-bottom: .8rem; border: 3px solid var(--ink);
}}
.ticker .track {{ display: inline-block; animation: ticker 60s linear infinite; }}
.ticker span {{ margin: 0 1.1rem; }}
.ticker .up {{ color: var(--green); }}
.ticker .new {{ color: #9a9789; }}
.ticker .down {{ color: var(--red); }}
.ticker .src {{ color: #9a9789; }}
@keyframes ticker {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-50%); }} }}
.masthead {{ display: flex; align-items: center; justify-content: space-between; gap: .8rem; flex-wrap: wrap; margin-bottom: .7rem; }}
.logo {{
    font-family: 'Bangers', 'Archivo Black', sans-serif; font-size: 3.6rem; line-height: .9; letter-spacing: .04em;
    color: var(--yellow); -webkit-text-stroke: 2.5px var(--ink); text-shadow: 4px 4px 0 var(--ink);
    transform: rotate(-3deg); display: inline-block;
}}
.tagline {{ font-weight: 700; font-size: .85rem; color: var(--muted); margin-top: .35rem; }}
.stats {{ display: flex; gap: .45rem; flex-wrap: wrap; }}
.stat {{
    background: #fff; border: 3px solid var(--ink); border-radius: 12px; box-shadow: 3px 3px 0 var(--ink);
    padding: .3rem .6rem; font-family: 'Archivo Black', sans-serif; font-size: .78rem; line-height: 1.15;
}}
.stat small {{ display: block; font-family: 'DM Sans', sans-serif; font-weight: 700; font-size: .62rem; color: var(--muted); text-transform: uppercase; letter-spacing: .06em; }}
.stat.streak {{ background: var(--yellow); }}
.xpbar {{ height: 7px; width: 86px; border: 2px solid var(--ink); border-radius: 6px; margin-top: .2rem; background: var(--paper); overflow: hidden; }}
.xpbar span {{ display: block; height: 100%; background: var(--green); }}

/* ---------- story cards ---------- */
.lead {{ padding: 0; overflow: hidden; }}
.lead img, .lead .ph {{ width: 100%; aspect-ratio: 16 / 9; object-fit: cover; display: block; border-bottom: 3px solid var(--ink); }}
.lead .body {{ padding: .9rem 1.1rem 1rem; }}
.lead h1 {{ font-size: 1.85rem !important; line-height: 1.12; margin: .35rem 0 .45rem; padding: 0; }}
.lead .trail, .story .trail {{ color: var(--muted); line-height: 1.55; margin: 0; }}
.story {{ display: flex; gap: .9rem; align-items: flex-start; padding: .8rem; margin-bottom: .35rem; box-shadow: 4px 4px 0 var(--ink); }}
.story img, .story .ph {{ width: 118px; min-width: 118px; aspect-ratio: 1 / 1; object-fit: cover; border: 3px solid var(--ink); border-radius: 10px; }}
.story h3 {{ font-size: 1.02rem !important; line-height: 1.22; margin: .2rem 0 .3rem; padding: 0; }}
.story .trail {{ font-size: .84rem; }}

/* ---------- reader ---------- */
.reader-head h1 {{ font-size: 2rem !important; line-height: 1.12; margin: .4rem 0 .5rem; padding: 0; }}
.reader-head img, .reader-head .ph {{ width: 100%; aspect-ratio: 16 / 9; object-fit: cover; display: block; border: 3px solid var(--ink); border-radius: 14px; box-shadow: 5px 5px 0 var(--ink); margin: .6rem 0 .4rem; }}
.byline {{ font-size: .78rem; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }}
.legend {{ display: flex; flex-wrap: wrap; align-items: center; gap: .5rem .9rem; font-size: .82rem; font-weight: 700; margin: .5rem 0 .2rem; }}
.legend i {{ display: inline-block; width: 1.4rem; height: .8rem; border-radius: 3px; border: 2px solid var(--ink); vertical-align: -1px; margin-right: .3rem; }}
.sec-head {{ display: flex; align-items: center; gap: .6rem; margin: 1.5rem 0 .6rem; }}
.sec-head .num {{
    font-family: 'Bangers', sans-serif; font-size: 1.5rem; letter-spacing: .05em; background: var(--ink); color: var(--yellow);
    padding: .05rem .6rem; border-radius: 10px; transform: rotate(-3deg);
}}
.sec-head .line {{ flex: 1; height: 3px; background: var(--ink); border-radius: 2px; }}
.sec-head .of {{ font-size: .72rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }}
.article-body {{ padding: 1.1rem 1.25rem .3rem; }}
.article-body p {{ font-size: 1.07rem; line-height: 1.78; margin: 0 0 1.05rem; }}

/* highlights: click (focus) to open the explainer card */
.hl {{
    --c: var(--hl-term);
    background-image: linear-gradient(var(--c), var(--c)); background-repeat: no-repeat; background-size: 100% 100%;
    border-radius: .25em; padding: .05em .12em; margin: 0 -.06em; cursor: pointer;
    box-decoration-break: clone; -webkit-box-decoration-break: clone;
    border-bottom: 2px solid rgba(18,18,18,.55); outline: none;
    animation: swipe .55s ease-out both; animation-delay: var(--d, 0s);
}}
.hl.concept {{ --c: var(--hl-concept); }}
.hl.context {{ --c: var(--hl-context); }}
/* no filter/transform on .hl: either would trap the position:fixed explainer card inside it */
.hl:hover {{ border-bottom-color: var(--ink); }}
.hl:focus {{ box-shadow: 0 0 0 2px var(--ink); }}
@keyframes swipe {{ from {{ background-size: 0% 100%; }} to {{ background-size: 100% 100%; }} }}
.hl .tip {{ display: none; }}
.hl:focus .tip, .hl:focus-within .tip {{
    display: block; position: fixed; z-index: 1000; left: 50%; bottom: 128px; transform: translateX(-50%);
    width: min(540px, calc(100vw - 32px)); background: #fff; color: var(--ink); cursor: default;
    border: 3px solid var(--ink); border-radius: 16px; box-shadow: 7px 7px 0 var(--ink);
    padding: .85rem 1rem .9rem; font-size: .96rem; line-height: 1.55; text-align: left;
    animation: tipin .28s cubic-bezier(.2, 1.5, .4, 1) both;
}}
@keyframes tipin {{ from {{ opacity: 0; transform: translate(-50%, 14px) scale(.96); }} to {{ opacity: 1; transform: translate(-50%, 0) scale(1); }} }}
.tip .kind {{ display: inline-block; font-family: 'Archivo Black', sans-serif; font-size: .64rem; letter-spacing: .08em; text-transform: uppercase; background: var(--hl-term); border: 2px solid var(--ink); border-radius: 7px; padding: .08rem .45rem; }}
.hl.concept .tip .kind {{ background: var(--hl-concept); }}
.hl.context .tip .kind {{ background: var(--hl-context); }}
.tip .q {{ display: block; font-weight: 700; margin: .45rem 0 .25rem; }}
.tip .n {{ display: block; }}
.tip .close {{ display: block; font-size: .72rem; color: var(--muted); margin-top: .45rem; }}

/* quiz */
[class*="st-key-quiz_"] {{
    background: var(--yellow-soft); border: 3px solid var(--ink); border-radius: 16px; box-shadow: 5px 5px 0 var(--ink);
    padding: .9rem 1rem 1rem; margin: .5rem 0 .9rem;
}}
.quiz-label {{ font-family: 'Archivo Black', sans-serif; font-size: .7rem; letter-spacing: .08em; text-transform: uppercase; }}
.quiz-q {{ font-family: 'Archivo Black', sans-serif; font-size: 1.12rem; line-height: 1.3; margin: .3rem 0 .2rem; }}
[data-testid="stRadio"] [role="radiogroup"] {{ gap: .45rem; width: 100%; }}
[data-testid="stRadioGroup"] > div {{ width: 100%; }}
[data-testid="stRadio"] [data-testid="stRadioOption"] {{
    background: #fff; border: 3px solid var(--ink); border-radius: 12px; padding: .55rem .75rem; margin: 0;
    box-shadow: 3px 3px 0 var(--ink); transition: transform .08s, box-shadow .08s, background .12s; width: 100%;
}}
[data-testid="stRadio"] [data-testid="stRadioOption"]:hover {{ background: var(--yellow-soft); transform: translate(-1px, -1px); box-shadow: 4px 4px 0 var(--ink); }}
[data-testid="stRadio"] [data-testid="stRadioOption"]:has(input:checked) {{ background: var(--yellow); }}
[data-testid="stRadio"] label p {{ font-size: .95rem; line-height: 1.4; font-weight: 500; }}
.verdict {{
    position: relative; border: 3px solid var(--ink); border-radius: 14px; box-shadow: 4px 4px 0 var(--ink);
    padding: .7rem .9rem .7rem 6.6rem; margin: .6rem 0 1rem; font-size: .93rem; line-height: 1.5;
    background: var(--green-soft); animation: pop .45s cubic-bezier(.2, 1.6, .4, 1) both; min-height: 3.2rem;
}}
.verdict .fx {{
    position: absolute; left: .7rem; top: 50%; transform: translateY(-50%) rotate(-8deg);
    font-family: 'Bangers', sans-serif; font-size: 1.7rem; letter-spacing: .05em; color: var(--green);
    -webkit-text-stroke: 1.5px var(--ink); text-shadow: 2px 2px 0 var(--ink);
}}
.verdict.wrong {{ background: var(--red-soft); animation: shake .45s ease both; }}
.verdict.wrong .fx {{ color: var(--red); }}
@keyframes shake {{ 0%, 100% {{ transform: translateX(0); }} 20%, 60% {{ transform: translateX(-6px); }} 40%, 80% {{ transform: translateX(6px); }} }}
.locked {{ text-align: center; font-weight: 700; color: var(--muted); margin: .6rem 0; }}

/* lesson */
.lesson {{ padding: 0; overflow: hidden; }}
.lesson .top {{ background: var(--yellow); border-bottom: 3px solid var(--ink); padding: .8rem 1.1rem .7rem; }}
.lesson .top .eyebrow {{ font-family: 'Bangers', sans-serif; font-size: 1.15rem; letter-spacing: .08em; }}
.lesson .top h2 {{ font-size: 1.4rem !important; line-height: 1.15; margin: .1rem 0 0; padding: 0; }}
.lesson .inner {{ padding: .9rem 1.1rem 1.1rem; }}
.lesson .inner p {{ line-height: 1.65; margin: .25rem 0 .8rem; }}
.lesson .label {{ font-family: 'Archivo Black', sans-serif; font-size: .7rem; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }}
.angles {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: .7rem; margin: .4rem 0 1rem; }}
.angle {{ background: var(--paper); border: 3px solid var(--ink); border-radius: 12px; padding: .6rem .7rem; box-shadow: 3px 3px 0 var(--ink); font-size: .9rem; line-height: 1.45; }}
.angle:nth-child(odd) {{ transform: rotate(-.6deg); }}
.angle:nth-child(even) {{ transform: rotate(.6deg); }}
.angle b {{ display: block; font-family: 'Archivo Black', sans-serif; font-weight: 400; font-size: .82rem; margin-bottom: .15rem; }}
.rep {{ background: var(--ink); color: #fff; border-radius: 12px; padding: .8rem .95rem; }}
.rep .label {{ color: var(--yellow); }}
.rep .question {{ display: block; font-family: 'Archivo Black', sans-serif; font-size: 1.02rem; line-height: 1.35; margin: .3rem 0 .5rem; color: #fff; }}
.rep details summary {{ cursor: pointer; font-weight: 700; color: var(--yellow); list-style: none; }}
.rep details summary::-webkit-details-marker {{ display: none; }}
.rep details summary::before {{ content: "▶ "; font-size: .75em; }}
.rep details[open] summary::before {{ content: "▼ "; }}
.rep details p {{ color: #fff; margin: .45rem 0 0; line-height: 1.6; }}

/* pitch + completion */
.feedback-box {{ border: 3px solid var(--ink); border-radius: 14px; background: #fff; padding: .85rem 1rem; margin: .4rem 0 .9rem; line-height: 1.65; box-shadow: 4px 4px 0 var(--ink); }}
.feedback-box.mine {{ background: var(--yellow-soft); font-style: italic; }}
.done {{ position: relative; overflow: hidden; text-align: center; background: var(--yellow); padding: 1.3rem 1rem 1.1rem; }}
.done .big {{ font-family: 'Bangers', sans-serif; font-size: 2.6rem; letter-spacing: .05em; color: #fff; -webkit-text-stroke: 2px var(--ink); text-shadow: 3px 3px 0 var(--ink); line-height: 1; }}
.done p {{ font-weight: 700; margin: .5rem 0 0; position: relative; }}
.done .xp {{ display: inline-block; font-family: 'Archivo Black', sans-serif; background: var(--green); color: #fff; border: 3px solid var(--ink); border-radius: 10px; padding: .15rem .6rem; margin-top: .6rem; box-shadow: 3px 3px 0 var(--ink); position: relative; }}
.confetti {{ position: absolute; top: -20px; width: 9px; height: 18px; border: 1.5px solid var(--ink); border-radius: 2px; animation: fall 2.2s ease-in both; }}
@keyframes fall {{ from {{ transform: translateY(0) rotate(0); opacity: 1; }} to {{ transform: translateY(260px) rotate(540deg); opacity: 0; }} }}

/* ---------- concepts ---------- */
.group {{ padding: .9rem 1.05rem .5rem; }}
.group .head {{ display: flex; justify-content: space-between; align-items: center; gap: .5rem; margin-bottom: .5rem; }}
.group .head h3 {{ font-size: 1.15rem !important; margin: 0; padding: 0; }}
.concept-row {{ padding: .45rem 0 .55rem; border-top: 2px dashed rgba(18,18,18,.18); }}
.concept-row .top {{ display: flex; justify-content: space-between; align-items: baseline; gap: .5rem; }}
.concept-row .name {{ font-weight: 700; font-size: 1rem; }}
.concept-row.locked-row .name {{ color: #9a9789; }}
.concept-row .level {{ font-family: 'Archivo Black', sans-serif; font-size: .66rem; letter-spacing: .06em; text-transform: uppercase; white-space: nowrap; }}
.bar {{ height: 12px; border: 2.5px solid var(--ink); border-radius: 8px; margin: .3rem 0 .2rem; background: var(--paper); overflow: hidden; }}
.bar span {{ display: block; height: 100%; background: repeating-linear-gradient(-45deg, var(--yellow), var(--yellow) 6px, #ffc400 6px, #ffc400 12px); border-right: 2.5px solid var(--ink); }}
.bar span.zero {{ border-right: none; }}
.concept-row .taught {{ font-size: .8rem; color: var(--muted); }}

/* ---------- widgets ---------- */
.stButton button, .stFormSubmitButton > button, .stLinkButton > a {{
    border-radius: 12px !important; border: 3px solid var(--ink) !important; background: #fff !important;
    color: var(--ink) !important; box-shadow: 4px 4px 0 var(--ink) !important;
    transition: transform .08s ease, box-shadow .08s ease, background .12s !important;
    min-height: 2.7rem;
}}
.stButton button p, .stFormSubmitButton > button p, .stLinkButton > a p {{
    font-family: 'Archivo Black', sans-serif !important; font-size: .82rem !important; letter-spacing: .03em; color: inherit;
}}
.stButton button:hover, .stFormSubmitButton > button:hover, .stLinkButton > a:hover {{
    transform: translate(-2px, -2px); box-shadow: 6px 6px 0 var(--ink) !important; background: var(--yellow-soft) !important;
}}
.stButton button:active, .stFormSubmitButton > button:active, .stLinkButton > a:active {{
    transform: translate(4px, 4px); box-shadow: 0 0 0 var(--ink) !important;
}}
.stButton button[kind="primary"], .stFormSubmitButton > button[kind="primaryFormSubmit"] {{ background: var(--yellow) !important; }}
.stButton button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primaryFormSubmit"]:hover {{ background: #ffe347 !important; }}
.stButton button:disabled, .stFormSubmitButton > button:disabled {{ opacity: .45; transform: none; box-shadow: 2px 2px 0 var(--ink) !important; }}
.stButton button[kind="tertiary"] {{
    border: none !important; box-shadow: none !important; background: transparent !important; padding: 0 !important;
    min-height: 0 !important; justify-content: flex-start; text-align: left;
}}
.stButton button[kind="tertiary"] p {{
    font-family: 'DM Sans', sans-serif !important; font-weight: 700; font-size: .88rem !important; text-align: left;
    text-decoration: underline; text-decoration-color: var(--yellow); text-decoration-thickness: 3px; text-underline-offset: 3px;
}}
.stButton button[kind="tertiary"]:hover {{ transform: none; box-shadow: none !important; background: transparent !important; }}
.stButton button[kind="tertiary"]:hover p {{ text-decoration-color: var(--ink); }}
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="base-input"] {{
    border-radius: 12px !important; background: #fff !important; border: 3px solid var(--ink) !important;
}}
textarea, input {{ color: var(--ink) !important; font-size: 1rem !important; }}
[data-testid="stForm"] {{ border: 3px solid var(--ink); border-radius: 16px; padding: 1rem 1.1rem; background: #fff; box-shadow: 6px 6px 0 var(--ink); }}
[data-baseweb="tab-list"] {{ gap: .45rem; flex-wrap: wrap; }}
[data-baseweb="tab"] {{
    background: #fff !important; border: 3px solid var(--ink) !important; border-radius: 10px !important;
    padding: .25rem .75rem !important; height: auto !important; box-shadow: 2px 2px 0 var(--ink);
}}
[data-baseweb="tab"][aria-selected="true"] {{ background: var(--yellow) !important; }}
[data-baseweb="tab"] p {{ font-family: 'Archivo Black', sans-serif; font-size: .78rem; }}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {{ display: none; }}
[data-testid="stAlert"], [data-testid="stAlertContainer"] {{ border-radius: 12px !important; background: #fff !important; }}
[data-testid="stAlert"] {{ border: 3px dashed var(--ink); }}
[data-testid="stAlert"] p {{ font-size: .85rem; color: var(--ink); font-weight: 500; }}
[data-testid="stButtonGroup"] button {{
    border-radius: 12px !important; border: 3px solid var(--ink) !important; background: #fff !important;
    box-shadow: 3px 3px 0 var(--ink); padding: .35rem .8rem !important; transition: transform .08s, box-shadow .08s;
}}
[data-testid="stButtonGroup"] button p {{ font-family: 'Archivo Black', sans-serif; font-size: .8rem; color: var(--ink); }}
[data-testid="stButtonGroup"] button:hover {{ transform: translate(-1px, -1px); box-shadow: 4px 4px 0 var(--ink); }}
[data-testid="stButtonGroup"] button:active {{ transform: translate(3px, 3px); box-shadow: none; }}
/* single-select pills set aria-checked, multi-select set aria-pressed; both set data-selected */
[data-testid="stButtonGroup"] button[data-selected="true"], [data-testid="stButtonGroup"] button[aria-checked="true"],
[data-testid="stButtonGroup"] button[aria-pressed="true"] {{
    background: var(--yellow) !important; transform: rotate(-1.5deg); box-shadow: 4px 4px 0 var(--ink);
    animation: pop .3s cubic-bezier(.2, 1.6, .4, 1);
}}
[data-testid="stButtonGroup"] button[data-selected="true"] p::before, [data-testid="stButtonGroup"] button[aria-checked="true"] p::before,
[data-testid="stButtonGroup"] button[aria-pressed="true"] p::before {{ content: "✓ "; }}

/* nav: keep the four buttons on one row, even on phones */
.st-key-nav [data-testid="stHorizontalBlock"] {{ flex-wrap: nowrap !important; gap: .45rem !important; }}
.st-key-nav [data-testid="stColumn"] {{ min-width: 0 !important; width: auto !important; flex: 1 1 0 !important; }}
.st-key-nav button {{ min-height: 2.3rem !important; padding: .2rem .3rem !important; box-shadow: 3px 3px 0 var(--ink) !important; }}
.st-key-nav button p {{ font-size: .72rem !important; white-space: nowrap; }}

/* Streamlit's skills-nudge close icon uses the ligature "clope" instead of "close". */
[data-testid="stSkillsNudge"] button[aria-label="Close"] [data-testid="stIconMaterial"] {{
    font-size: 0 !important;
    overflow: hidden;
}}
[data-testid="stSkillsNudge"] button[aria-label="Close"] [data-testid="stIconMaterial"]::after {{
    content: "close";
    font-family: "Material Symbols Rounded";
    font-size: 1rem;
    line-height: 1;
}}

@media (max-width: 520px) {{
    .logo {{ font-size: 2.9rem; }}
    .st-key-nav button p {{ font-size: .64rem !important; letter-spacing: 0; }}
    .lead h1, .reader-head h1 {{ font-size: 1.5rem !important; }}
    .story img, .story .ph {{ width: 84px; min-width: 84px; }}
    .story .trail {{ display: none; }}
    .article-body {{ padding: .9rem .95rem .2rem; }}
    .verdict {{ padding-left: .9rem; padding-top: 2.4rem; }}
    .verdict .fx {{ top: .55rem; transform: rotate(-6deg); }}
}}
@media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation: none !important; transition: none !important; }}
}}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def text(value):
    """Escaped, single-line text safe to drop into an HTML block."""
    return escape(" ".join(str(value or "").split()))


def placeholder_src(label):
    """A halftone comic panel for stories without a photo."""
    svg = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 225'>
<defs><pattern id='d' width='12' height='12' patternUnits='userSpaceOnUse'>
<circle cx='6' cy='6' r='2.6' fill='#121212' opacity='0.16'/></pattern></defs>
<rect width='400' height='225' fill='#ffd60a'/><rect width='400' height='225' fill='url(#d)'/>
<polygon points='200,40 222,88 275,72 245,115 290,148 235,150 240,200 200,168 160,200 165,150 110,148 155,115 125,72 178,88' fill='#fff' stroke='#121212' stroke-width='4' stroke-linejoin='round'/>
<text x='200' y='130' font-family='Arial Black, Impact, sans-serif' font-size='17' text-anchor='middle' fill='#121212'>{escape(label.upper())}</text>
</svg>"""
    return "data:image/svg+xml;utf8," + quote(svg)


def image_tag(url, label="Primer"):
    src = url or placeholder_src(label)
    return f'<img src="{escape(src, quote=True)}" alt="" loading="lazy">'


def _quote(q):
    up = q["change"] >= 0
    arrow = "▲" if up else "▼"
    if q["is_yield"]:
        value, move = f'{q["price"]:.2f}%', f'{q["change"] * 100:+.1f}bp'
    else:
        value, move = f'{q["price"]:,.2f}', f'{q["pct"]:+.2f}%'
    return f'<span>{escape(q["label"])} {value} <b class="{"up" if up else "down"}">{arrow} {move}</b></span>'


def ticker(quotes, mastery):
    """Scrolling tape of delayed market quotes; falls back to the user's concept mastery offline."""
    if quotes:
        items = ['<span class="src">YAHOO FINANCE · DELAYED</span>'] + [_quote(q) for q in quotes]
    else:
        items = []
        for c in CONCEPTS:
            score = mastery.get(c, 0)
            cls, mark = ("up", f"▲ {score}") if score else ("new", "NEW")
            items.append(f'<span>{escape(c.upper())} <b class="{cls}">{mark}</b></span>')
    tape = "".join(items)
    html(f'<div class="ticker" aria-hidden="true"><div class="track">{tape}{tape}</div></div>')


def masthead(stats, track=None):
    level, nxt = stats["level"], stats["next_xp"]
    pct = 100 if nxt is None else int(100 * stats["xp"] / nxt)
    streak = stats["streak"]
    html(
        '<div class="masthead"><div><div class="logo">PRIMER</div>'
        f'<div class="tagline">{text(track) + " · " if track else ""}Read the news. Learn the technicals.</div></div>'
        '<div class="stats">'
        f'<div class="stat streak"><small>Streak</small>🔥 {streak} day{"s" if streak != 1 else ""}</div>'
        f'<div class="stat"><small>Level</small>{escape(level)}'
        f'<div class="xpbar"><span style="width:{pct}%"></span></div></div>'
        f'<div class="stat"><small>XP</small>{stats["xp"]}</div>'
        '</div></div>'
    )


def kicker_for(article):
    return "Sample edition" if article["id"].startswith("sample/") else "Business"


def confetti(n=26, seed=None):
    rng = random.Random(seed)
    colors = [YELLOW, GREEN, PINK, BLUE, RED, "#fff"]
    return "".join(
        f'<span class="confetti" style="left:{rng.randint(2, 96)}%;background:{rng.choice(colors)};'
        f'animation-delay:{rng.random() * .7:.2f}s;animation-duration:{1.6 + rng.random() * 1.2:.2f}s"></span>'
        for _ in range(n)
    )
