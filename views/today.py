from datetime import datetime
from html import escape

import streamlit as st

from par import db, news, styles

TOP_STORIES = 9
TOPIC_STORIES = 8


def _published(article):
    if not article.get("published"):
        return ""
    try:
        d = datetime.fromisoformat(article["published"].replace("Z", "+00:00"))
    except ValueError:
        return ""
    return f"{d:%b} {d.day}"


def _lesson_sticker(article):
    """Name the lesson up front when the study layer is already prepared (samples, cached stories)."""
    sample = news.get_sample(article["id"])
    study = sample["study"] if sample else db.get_study(article["id"])
    lesson = (study or {}).get("lesson")
    if not lesson or not lesson.get("concept"):
        return ""
    return f'<span class="sticker pink">Lesson: {escape(lesson["concept"])}</span>'


def _lead(article, read_ids, go):
    stickers = '<span class="sticker">Lead story</span>' + _lesson_sticker(article)
    if article["id"] in read_ids:
        stickers += '<span class="sticker green">Read ✓</span>'
    styles.html(
        f'<div class="panel lead pop">{styles.image_tag(article.get("thumbnail"), "Lead story")}'
        f'<div class="body">{stickers}<h1>{escape(article["title"])}</h1>'
        f'<p class="trail">{styles.text(article.get("trail"))}</p></div></div>'
    )
    if st.button("Read + learn →", key=f"lead_{article['id']}", type="primary", width="stretch"):
        go("reader", article_id=article["id"])


def _story(article, read_ids, key_prefix, go):
    meta = [m for m in (styles.kicker_for(article), _published(article)) if m]
    stickers = f'<span class="sticker white flat">{escape(" · ".join(meta))}</span>' + _lesson_sticker(article)
    if article["id"] in read_ids:
        stickers += '<span class="sticker green flat">Read ✓</span>'
    styles.html(
        f'<div class="panel story">{styles.image_tag(article.get("thumbnail"), "Finance")}'
        f'<div>{stickers}<h3>{escape(article["title"])}</h3>'
        f'<p class="trail">{styles.text(article.get("trail"))}</p></div></div>'
    )
    if st.button("Read the story →", key=f"{key_prefix}_{article['id']}", type="tertiary"):
        go("reader", article_id=article["id"])
    styles.html('<div style="height:.5rem"></div>')


def render(go):
    user = st.session_state.user
    read_ids = {r["article_id"] for r in db.get_reads(user["id"])}

    articles, notice = news.get_feed()
    if notice:
        st.info(notice)
    if not articles:
        st.warning("No stories available right now.")
        return

    _lead(articles[0], read_ids, go)

    styles.html('<div class="section-label">On the tape</div>')
    tabs = st.tabs(["Top stories", *user["topics"]])
    with tabs[0]:
        for a in articles[1:TOP_STORIES + 1]:
            _story(a, read_ids, "top", go)

    for tab, topic in zip(tabs[1:], user["topics"]):
        with tab:
            topic_articles, topic_notice = news.get_feed(topic)
            if topic_notice and topic_notice != notice:
                st.info(topic_notice)
            for a in topic_articles[:TOPIC_STORIES]:
                _story(a, read_ids, f"t{topic}", go)
