"""Primer: finance news that preps college students for recruiting."""
import secrets

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Primer · Recruiting Prep from the News", page_icon="🐂", layout="centered")

from par import bull, db, markets, progress, styles  # noqa: E402  (set_page_config must run first)
from views import concepts, onboarding, reader, today  # noqa: E402

styles.inject_css()

PAGES = {
    "onboarding": onboarding.render,
    "today": today.render,
    "reader": reader.render,
    "concepts": concepts.render,
}

BULL_TIPS = {
    "reader": "Tap any highlight in the article and I'll explain it.",
    "concepts": "Correct first-try answers level up each technical.",
    "onboarding": "Pick your track and I'll line up the technicals that matter.",
}


def go(page, **state):
    st.session_state.page = page
    st.session_state.update(state)
    st.session_state.scroll_top = True
    st.rerun()


def scroll_to_top():
    """Streamlit keeps the scroll position across reruns; reset it on page changes."""
    if st.session_state.pop("scroll_top", False):
        script = ("<script>const m = window.parent.document.querySelector('[data-testid=\"stMain\"]')"
                  " || window.parent.document.querySelector('section.main'); if (m) m.scrollTo(0, 0);"
                  " window.parent.scrollTo(0, 0);</script>")
        if hasattr(st, "iframe"):
            st.iframe(script, height=1)
        else:  # older Streamlit without st.iframe
            components.html(script, height=0)


def new_guest():
    """No sign-in: every visitor gets a guest account, remembered in the URL so a refresh keeps progress."""
    user = db.create_user(f"guest-{secrets.token_hex(8)}")
    st.query_params["u"] = user["username"]
    return user


def current_user():
    user = st.session_state.get("user")
    username = user["username"] if user else st.query_params.get("u", "")
    user = db.get_user(username) if username.startswith("guest-") else None
    return user or new_guest()


def nav():
    cols = st.container(key="nav").columns(4, gap="small")
    current = st.session_state.page
    items = [("today", "Today"), ("concepts", "Skills"), ("onboarding", "Track")]
    for col, (page, label) in zip(cols, items):
        if col.button(label, key=f"nav_{page}", type="primary" if current == page else "secondary",
                      width="stretch"):
            go(page)
    if cols[3].button("Restart", key="nav_reset", width="stretch",
                      help="Fresh demo: new guest, pick a track again"):
        st.session_state.clear()
        st.session_state.user = new_guest()
        go("onboarding")


def main():
    st.session_state.setdefault("page", "today")
    user = current_user()
    st.session_state.user = user
    if not user["track"] or not user["topics"]:
        st.session_state.page = "onboarding"

    stats = progress.stats(user["id"])
    if st.session_state.page != "reader":
        styles.ticker(markets.get_quotes(), db.get_mastery(user["id"]))
        styles.masthead(stats, user["track"])
        if user["track"]:
            nav()
    PAGES[st.session_state.page](go)
    bull.render(progress.stats(user["id"]), user["track"],
                BULL_TIPS.get(st.session_state.page, "Read a story, nail the questions, pitch it back."))
    scroll_to_top()


main()
