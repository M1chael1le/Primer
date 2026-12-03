from html import escape

import streamlit as st

from par import progress, styles
from par.config import CONCEPT_GROUPS, TRACKS, mastery_level


def _row(concept, score, articles, met):
    if not met:
        return (f'<div class="concept-row locked-row"><div class="top"><span class="name">🔒 {escape(concept)}</span>'
                '<span class="level">Locked</span></div></div>')
    n = len(articles)
    taught = (f"Seen in {n} stor{'ies' if n != 1 else 'y'}" if n
              else "Practised in quizzes. Finish the story to log it here.")
    return (f'<div class="concept-row"><div class="top"><span class="name">{escape(concept)}</span>'
            f'<span class="level">{mastery_level(score)} · {score}/100</span></div>'
            f'<div class="bar"><span class="{"zero" if not score else ""}" style="width:{score}%"></span></div>'
            f'<div class="taught">{taught}</div></div>')


def render(go):
    user = st.session_state.user
    report = progress.concept_report(user["id"])
    core = TRACKS.get(user["track"], [])

    styles.html('<div class="section-label">Technicals</div>')
    styles.html('<p class="muted">The interview curriculum. Stories unlock concepts; correct first-try '
                'answers level them up to Interview-ready.</p>')

    if not report:
        styles.html('<div class="panel" style="text-align:center;background:var(--yellow-soft)">'
                    '<b>Nothing unlocked yet.</b> Read your first story to start leveling up.</div>')
        if st.button("Go to today's stories →", type="primary", width="stretch"):
            go("today")

    groups = sorted(CONCEPT_GROUPS.items(), key=lambda g: g[0] not in core)
    for group, concepts in groups:
        met = sum(1 for c in concepts if c in report)
        badge = (f'<span class="sticker">Core for {escape(user["track"])}</span>' if group in core
                 else f'<span class="sticker white flat">{met}/{len(concepts)} unlocked</span>')
        rows = "".join(_row(c, *report.get(c, (0, [])), met=c in report) for c in concepts)
        styles.html(f'<div class="panel group"><div class="head"><h3>{escape(group)}</h3>{badge}</div>{rows}</div>')
        for c in concepts:
            for a in report.get(c, (0, []))[1]:
                if st.button(f"↳ {a['title'] or 'Untitled article'}", key=f"c_{c}_{a['article_id']}",
                             type="tertiary"):
                    go("reader", article_id=a["article_id"])
