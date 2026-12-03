import streamlit as st

from par import db, styles
from par.config import CONCEPT_GROUPS, MAX_TOPICS, TOPICS, TRACKS


def render(go):
    user = st.session_state.user
    first_time = not user["track"]

    styles.html('<div class="section-label">1 · Your desk</div>')
    styles.html('<p class="muted">Which seat are you recruiting for? We lean your technicals toward it.</p>')
    track = st.pills("Track", list(TRACKS), selection_mode="single", default=user["track"],
                     label_visibility="collapsed", key="track_pills")
    if track:
        core = " · ".join(TRACKS[track])
        styles.html(f'<p class="muted" style="margin-top:.2rem"><b>Core for {styles.text(track)}:</b> '
                    f'{styles.text(core)} ({sum(len(CONCEPT_GROUPS[g]) for g in TRACKS[track])} concepts)</p>')

    styles.html('<div class="section-label">2 · Your feed</div>')
    styles.html(f'<p class="muted">Pick up to {MAX_TOPICS}. They become tabs on your front page.</p>')
    picked = st.pills("Topics", list(TOPICS), selection_mode="multi", default=user["topics"],
                      label_visibility="collapsed", key="topic_pills")

    if len(picked) > MAX_TOPICS:
        st.warning(f"Choose at most {MAX_TOPICS} topics. You've picked {len(picked)}.")
    label = "Let's go →" if first_time else "Save"
    if st.button(label, type="primary", width="stretch",
                 disabled=not track or not picked or len(picked) > MAX_TOPICS):
        db.set_profile(user["id"], track, picked)
        go("today")
