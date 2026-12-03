"""The corner bull: a clickable mascot whose eyes follow highlights as you read.

Streamlit doesn't run scripts in markdown, so a hidden same-origin iframe injects the bull into the
parent page once (it then lives there across reruns) and pushes fresh stats and reactions on every run.
Everything sent is app-generated (numbers, fixed labels), never article or user text.
"""
import json

import streamlit as st

MOODS = {"correct", "wrong", "done"}

BULL_SVG = """<svg viewBox="0 0 120 120" aria-hidden="true">
<g class="pb-head">
<path d="M33 46 C16 43 8 29 12 12 C20 26 31 32 44 36 Z" fill="#fff3c4" stroke="#121212" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M87 46 C104 43 112 29 108 12 C100 26 89 32 76 36 Z" fill="#fff3c4" stroke="#121212" stroke-width="3.5" stroke-linejoin="round"/>
<ellipse cx="23" cy="58" rx="12" ry="6.5" transform="rotate(-22 23 58)" fill="#3b3b3b" stroke="#121212" stroke-width="3"/>
<ellipse cx="97" cy="58" rx="12" ry="6.5" transform="rotate(22 97 58)" fill="#3b3b3b" stroke="#121212" stroke-width="3"/>
<path d="M35 38 Q60 27 85 38 L89 70 Q89 101 60 105 Q31 101 31 70 Z" fill="#2b2b2b" stroke="#121212" stroke-width="3.5" stroke-linejoin="round"/>
<path d="M52 31 L58 44 L61 36 L66 46 L68 30 Q60 28 52 31 Z" fill="#ffd60a" stroke="#121212" stroke-width="2.5" stroke-linejoin="round"/>
<ellipse cx="47" cy="63" rx="8.5" ry="7" fill="#fff" stroke="#121212" stroke-width="2.5"/>
<ellipse cx="73" cy="63" rx="8.5" ry="7" fill="#fff" stroke="#121212" stroke-width="2.5"/>
<g class="pb-pupil" data-cx="47" data-cy="63"><circle cx="47" cy="64.5" r="3.8" fill="#121212"/><circle cx="48.3" cy="63.2" r="1.1" fill="#fff"/></g>
<g class="pb-pupil" data-cx="73" data-cy="63"><circle cx="73" cy="64.5" r="3.8" fill="#121212"/><circle cx="74.3" cy="63.2" r="1.1" fill="#fff"/></g>
<g class="pb-blink"><ellipse cx="47" cy="63" rx="9.5" ry="8" fill="#2b2b2b"/><ellipse cx="73" cy="63" rx="9.5" ry="8" fill="#2b2b2b"/></g>
<polygon class="pb-brow" points="36,52 59,59.5 59,52 36,46.5" fill="#2b2b2b" stroke="#121212" stroke-width="2.5" stroke-linejoin="round"/>
<polygon class="pb-brow" points="84,52 61,59.5 61,52 84,46.5" fill="#2b2b2b" stroke="#121212" stroke-width="2.5" stroke-linejoin="round"/>
<ellipse cx="60" cy="88" rx="20" ry="13" fill="#c9a27e" stroke="#121212" stroke-width="3"/>
<ellipse cx="52.5" cy="88" rx="3" ry="4.2" fill="#121212"/>
<ellipse cx="67.5" cy="88" rx="3" ry="4.2" fill="#121212"/>
<path d="M54 97 Q60 107 66 97" fill="none" stroke="#ffd60a" stroke-width="3.5" stroke-linecap="round"/>
<path d="M54 97 Q60 107 66 97" fill="none" stroke="#121212" stroke-width="1" stroke-linecap="round" opacity=".5"/>
</g>
<g class="pb-steam"><circle cx="38" cy="94" r="5" fill="#fff" stroke="#121212" stroke-width="2"/><circle cx="32" cy="88" r="3.5" fill="#fff" stroke="#121212" stroke-width="2"/>
<circle cx="82" cy="94" r="5" fill="#fff" stroke="#121212" stroke-width="2"/><circle cx="88" cy="88" r="3.5" fill="#fff" stroke="#121212" stroke-width="2"/></g>
</svg>"""

BULL_CSS = """
#par-bull { position: fixed; right: 18px; bottom: 18px; z-index: 999; font-family: 'DM Sans', system-ui, sans-serif; }
#par-bull .pb-btn { width: 92px; height: 92px; border-radius: 50%; border: 3px solid #121212; background: #ffd60a;
  box-shadow: 4px 4px 0 #121212; padding: 4px; cursor: pointer; display: block;
  transition: transform .08s ease, box-shadow .08s ease; }
#par-bull .pb-btn:hover { transform: translate(-2px, -2px); box-shadow: 6px 6px 0 #121212; }
#par-bull .pb-btn:active { transform: translate(4px, 4px); box-shadow: 0 0 0 #121212; }
#par-bull .pb-btn:focus-visible { outline: 3px solid #121212; outline-offset: 3px; }
#par-bull svg { width: 100%; height: 100%; overflow: visible; display: block; }
#par-bull .pb-pupil { transition: transform .18s ease-out; }
#par-bull .pb-blink { transform-box: fill-box; transform-origin: center top; transform: scaleY(0); }
#par-bull.blink .pb-blink { animation: pb-blink .16s ease-in-out; }
@keyframes pb-blink { 50% { transform: scaleY(1); } }
#par-bull .pb-head { transform-box: fill-box; transform-origin: center bottom; }
#par-bull.correct .pb-head { animation: pb-nod .7s ease; }
#par-bull.wrong .pb-head { animation: pb-tilt .7s ease; }
#par-bull.wrong .pb-brow:first-of-type { transform: translateY(-3px); }
#par-bull .pb-steam { opacity: 0; }
#par-bull.done .pb-steam { animation: pb-steam 1.6s ease-out; }
@keyframes pb-nod { 25% { transform: translateY(5px) rotate(-3deg); } 55% { transform: translateY(-3px); } 80% { transform: translateY(3px); } }
@keyframes pb-tilt { 30% { transform: rotate(-9deg); } 65% { transform: rotate(6deg); } }
@keyframes pb-steam { 0% { opacity: 0; transform: translateY(0) scale(.6); } 30% { opacity: 1; } 100% { opacity: 0; transform: translateY(-14px) scale(1.25); } }
#par-bull .pb-bubble { position: absolute; right: 70px; bottom: 82px; white-space: nowrap; background: #fff;
  border: 3px solid #121212; border-radius: 14px; box-shadow: 3px 3px 0 #121212; padding: .2rem .65rem;
  font-family: 'Bangers', 'Archivo Black', sans-serif; font-size: 1.3rem; letter-spacing: .05em; color: #121212;
  opacity: 0; transform: scale(.6) rotate(-6deg); transform-origin: bottom right; pointer-events: none;
  transition: opacity .15s, transform .25s cubic-bezier(.2, 1.6, .4, 1); }
#par-bull .pb-bubble.show { opacity: 1; transform: scale(1) rotate(-6deg); }
#par-bull .pb-bubble.good { background: #14c46a; color: #fff; -webkit-text-stroke: 1px #121212; }
#par-bull .pb-bubble.bad { background: #ff4b4b; color: #fff; -webkit-text-stroke: 1px #121212; }
#par-bull .pb-card { position: absolute; right: 0; bottom: 108px; width: 250px; background: #fff; color: #121212;
  border: 3px solid #121212; border-radius: 16px; box-shadow: 6px 6px 0 #121212; padding: .8rem .9rem;
  font-size: .88rem; line-height: 1.45; animation: pb-pop .3s cubic-bezier(.2, 1.6, .4, 1); }
#par-bull .pb-card[hidden] { display: none; }
@keyframes pb-pop { from { opacity: 0; transform: translateY(10px) scale(.95); } to { opacity: 1; transform: none; } }
#par-bull .pb-card h4 { margin: 0 0 .1rem; font-family: 'Archivo Black', sans-serif; font-size: 1.05rem; }
#par-bull .pb-card .pb-sub { color: #55524a; font-size: .78rem; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; }
#par-bull .pb-row { display: flex; justify-content: space-between; margin-top: .45rem; font-weight: 700; }
#par-bull .pb-xp { height: 10px; border: 2.5px solid #121212; border-radius: 7px; margin: .3rem 0 .1rem; background: #fff8e7; overflow: hidden; }
#par-bull .pb-xp span { display: block; height: 100%; background: #14c46a; }
#par-bull .pb-tip { margin-top: .55rem; padding-top: .5rem; border-top: 2px dashed rgba(18,18,18,.2); color: #55524a; font-size: .8rem; }
@media (max-width: 520px) {
  #par-bull { right: 12px; bottom: 12px; }
  #par-bull .pb-btn { width: 72px; height: 72px; }
  #par-bull .pb-card { bottom: 88px; }
  #par-bull .pb-bubble { right: 56px; bottom: 64px; }
}
@media (prefers-reduced-motion: reduce) {
  #par-bull *, #par-bull { animation: none !important; transition: none !important; }
}
"""

# Runs in the parent page (not the iframe) so its listeners survive Streamlit reruns.
BULL_JS = """
(function () {
  const D = document, W = window;
  const style = D.createElement('style'); style.textContent = __CSS__; D.head.appendChild(style);
  const root = D.createElement('div'); root.id = 'par-bull';
  root.innerHTML = '<div class="pb-card" hidden></div><div class="pb-bubble"></div>' +
    '<button class="pb-btn" type="button" aria-label="Your stats">' + __SVG__ + '</button>';
  D.body.appendChild(root);
  const card = root.querySelector('.pb-card'), bubble = root.querySelector('.pb-bubble');
  const btn = root.querySelector('.pb-btn'), pupils = root.querySelectorAll('.pb-pupil');

  btn.addEventListener('click', function (e) { e.stopPropagation(); card.hidden = !card.hidden; });
  D.addEventListener('click', function (e) { if (!root.contains(e.target)) card.hidden = true; });

  // ---- eyes: focused highlight > recent cursor > highlight nearest the reading line > straight ahead
  let mouse = null, mouseAt = 0, frame = 0, idle = 0;
  function center(el) { const r = el.getBoundingClientRect(); return { x: (r.left + r.right) / 2, y: (r.top + r.bottom) / 2 }; }
  function target() {
    const f = D.activeElement;
    if (f && f.classList && f.classList.contains('hl')) return center(f);
    if (mouse && performance.now() - mouseAt < 1500) return mouse;
    const vh = W.innerHeight; let best = null, bestD = Infinity;
    D.querySelectorAll('.hl').forEach(function (el) {
      const r = el.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      const d = Math.abs((r.top + r.bottom) / 2 - vh * 0.42);
      if (d < bestD) { bestD = d; best = el; }
    });
    return best ? center(best) : mouse;
  }
  function look() {
    frame = 0;
    const t = target(), svg = btn.querySelector('svg').getBoundingClientRect(), k = svg.width / 120;
    pupils.forEach(function (p) {
      if (!t) { p.style.transform = ''; return; }
      const ex = svg.left + p.dataset.cx * k, ey = svg.top + p.dataset.cy * k;
      const dx = t.x - ex, dy = t.y - ey, dist = Math.hypot(dx, dy) || 1, reach = Math.min(1, dist / 160);
      p.style.transform = 'translate(' + (dx / dist * 3.6 * reach).toFixed(2) + 'px,' + (dy / dist * 2.2 * reach).toFixed(2) + 'px)';
    });
  }
  function schedule() { if (!frame) frame = W.requestAnimationFrame(look); }
  D.addEventListener('mousemove', function (e) {
    mouse = { x: e.clientX, y: e.clientY }; mouseAt = performance.now(); schedule();
    clearTimeout(idle); idle = setTimeout(schedule, 1600);
  }, { passive: true });
  D.addEventListener('scroll', schedule, { passive: true, capture: true });
  W.addEventListener('resize', schedule);
  D.addEventListener('focusin', schedule); D.addEventListener('focusout', function () { setTimeout(schedule, 0); });
  new MutationObserver(schedule).observe(D.body, { childList: true, subtree: true });

  (function blink() {
    setTimeout(function () { root.classList.add('blink'); setTimeout(function () { root.classList.remove('blink'); blink(); }, 170); },
      2600 + Math.random() * 3800);
  })();

  // ---- reactions + stats card
  const LINES = { correct: ['NICE.', 'CLEAN.', 'BULLISH.'], wrong: ['HMM.', 'NOT QUITE.', 'RETRY THAT.'], done: ['BULL RUN!', 'CLOSED IT!'] };
  let lastNonce = null, bubbleTimer = 0;
  function react(mood) {
    root.classList.remove('correct', 'wrong', 'done'); void root.offsetWidth; root.classList.add(mood);
    const opts = LINES[mood]; bubble.textContent = opts[Math.floor(Math.random() * opts.length)];
    bubble.className = 'pb-bubble show ' + (mood === 'wrong' ? 'bad' : 'good');
    clearTimeout(bubbleTimer);
    bubbleTimer = setTimeout(function () { bubble.className = 'pb-bubble'; root.classList.remove(mood); }, 1700);
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  W.parBull = {
    update: function (p) {
      const pct = p.next_xp ? Math.round(100 * p.xp / p.next_xp) : 100;
      card.innerHTML = '<h4>' + esc(p.level) + '</h4><div class="pb-sub">' + esc(p.track || 'Pick a track') + '</div>' +
        '<div class="pb-row"><span>XP</span><span>' + p.xp + (p.next_xp ? ' / ' + p.next_xp : '') + '</span></div>' +
        '<div class="pb-xp"><span style="width:' + pct + '%"></span></div>' +
        '<div class="pb-row"><span>Streak</span><span>🔥 ' + p.streak + '</span></div>' +
        '<div class="pb-row"><span>Stories read</span><span>' + p.articles_read + '</span></div>' +
        '<div class="pb-tip">' + esc(p.tip) + '</div>';
      if (p.mood && p.nonce !== lastNonce) { lastNonce = p.nonce; react(p.mood); }
      schedule();
    }
  };
})();
"""


def _js(value):
    """JSON literal that can't close the surrounding <script> tag."""
    return json.dumps(value).replace("</", "<\\/")


def react(mood):
    """Queue a one-off reaction (correct / wrong / done) for the next render."""
    if mood in MOODS:
        st.session_state["bull_mood"] = mood
        st.session_state["bull_nonce"] = st.session_state.get("bull_nonce", 0) + 1


def render(stats, track=None, tip=""):
    payload = {
        "level": stats["level"], "xp": stats["xp"], "next_xp": stats["next_xp"],
        "streak": stats["streak"], "articles_read": stats["articles_read"],
        "track": track, "tip": tip,
        "mood": st.session_state.pop("bull_mood", None), "nonce": st.session_state.get("bull_nonce", 0),
    }
    install = BULL_JS.replace("__CSS__", json.dumps(BULL_CSS)).replace("__SVG__", json.dumps(BULL_SVG))
    script = (
        "<script>(function(){const P = window.parent;"
        f"if (!P.parBull) {{ const s = P.document.createElement('script'); s.textContent = {_js(install)};"
        " P.document.head.appendChild(s); }"
        f"P.parBull.update({_js(payload)});}})();</script>"
    )
    with st.container(key="bullhost"):
        st.iframe(script, height=1)
