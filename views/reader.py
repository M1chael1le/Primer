from datetime import datetime
from html import escape

import streamlit as st

from par import ai, bull, db, news, processing, progress, styles
from par.config import XP_PER_ARTICLE, XP_PER_CORRECT

CORRECT_FX = ["BOOM!", "NAILED IT!", "CLEAN!"]
WRONG_FX = ["OOF.", "NOPE.", "CLOSE..."]


def _state(article_id):
    """Per-article reader state: how many sections are revealed."""
    readers = st.session_state.setdefault("reader_state", {})
    return readers.setdefault(article_id, {"step": 1})


def _byline(article):
    parts = ["Sample article" if article["id"].startswith("sample/") else "The Guardian"]
    if article.get("published"):
        try:
            d = datetime.fromisoformat(article["published"].replace("Z", "+00:00"))
            parts.append(f"{d:%B} {d.day}, {d.year}")
        except ValueError:
            pass
    return " · ".join(parts)


def _header(article, study):
    link = (f' · <a href="{escape(article["url"], quote=True)}" target="_blank">Full article ↗</a>'
            if article.get("url") else "")
    stickers = "".join(f'<span class="sticker {"pink" if i == 0 else "white"}">{escape(c)}</span>'
                       for i, c in enumerate(study.get("concepts", [])))
    styles.html(
        f'<div class="reader-head"><span class="sticker">{styles.kicker_for(article)}</span>'
        f'<h1>{escape(article["title"])}</h1><div class="byline">{escape(_byline(article))}{link}</div>'
        f'{styles.image_tag(article.get("thumbnail"), "Today")}<div style="margin-top:.6rem">{stickers}</div></div>'
    )
    if study.get("highlights"):
        styles.html(
            '<div class="legend"><span>Tap a highlight to unpack it:</span>'
            '<span><i style="background:var(--hl-term)"></i>Term</span>'
            '<span><i style="background:var(--hl-concept)"></i>Concept at work</span>'
            '<span><i style="background:var(--hl-context)"></i>Context</span></div>'
        )


def _highlight(h, delay):
    quote = escape(h["quote"])
    kind = h["kind"]
    return (
        f'<span class="hl {kind}" tabindex="0" role="button" aria-label="Explain: {quote}" style="--d:{delay:.2f}s">'
        f'{quote}<span class="tip" role="note"><span class="kind">{styles.HIGHLIGHT_LABELS[kind]}</span>'
        f'<span class="q">“{quote}”</span><span class="n">{styles.text(h["note"])}</span>'
        '<span class="close">Tap anywhere else to close</span></span></span>'
    )


def _paragraph(text, highlights, first_delay):
    """The original paragraph, untouched, with highlight spans wrapped around exact quotes."""
    pieces, pos = [], 0
    for n, h in enumerate(highlights):
        start, end = h["start"], h["start"] + len(h["quote"])
        if start < pos or text[start:end] != h["quote"]:
            continue  # defensive: offsets no longer match this text
        pieces += [escape(text[pos:start]), _highlight(h, first_delay + n * 0.15)]
        pos = end
    pieces.append(escape(text[pos:]))
    return "<p>" + "".join(pieces) + "</p>"


def _section(idx, paragraphs, highlights):
    styles.html(f'<div class="sec-head"><span class="num">PART {idx + 1}</span><span class="line"></span>'
                f'<span class="of">{idx + 1} of 3</span></div>')
    by_paragraph = {}
    for h in highlights:
        by_paragraph.setdefault(h["paragraph"], []).append(h)
    body, delay = [], 0.25
    for p_idx, text in paragraphs:
        hls = by_paragraph.get(p_idx, [])
        body.append(_paragraph(text, hls, delay))
        delay += 0.15 * len(hls)
    styles.html(f'<div class="panel article-body">{"".join(body)}</div>')


def _question(article_id, q_idx, q, answers, concepts, user_id, number, total):
    with st.container(key=f"quiz_{article_id}_{q_idx}"):
        styles.html(f'<div class="quiz-label">🎤 Interview check · {number} of {total}</div>'
                    f'<div class="quiz-q">{styles.text(q["question"])}</div>')
        prior = answers.get(q_idx)
        choice = st.radio(
            q["question"], list(range(len(q["options"]))),
            format_func=lambda i: q["options"][i],
            index=prior["chosen"] if prior else None,
            key=f"q_{article_id}_{q_idx}",
            disabled=prior is not None,
            label_visibility="collapsed",
        )
        if prior:
            if prior["correct"]:
                styles.html(f'<div class="verdict"><span class="fx">{CORRECT_FX[q_idx % 3]}</span>'
                            f'<b>Correct.</b> {styles.text(q["explanation"])}</div>')
            else:
                correct_text = styles.text(q["options"][q["answer_index"]])
                styles.html(f'<div class="verdict wrong"><span class="fx">{WRONG_FX[q_idx % 3]}</span>'
                            f'<b>Not quite.</b> The answer is <i>{correct_text}</i>. '
                            f'{styles.text(q["explanation"])}</div>')
        elif st.button("Lock it in", key=f"check_{article_id}_{q_idx}", type="primary",
                       disabled=choice is None, width="stretch"):
            correct = choice == q["answer_index"]
            progress.answer_question(user_id, article_id, q_idx, choice, correct, concepts)
            bull.react("correct" if correct else "wrong")
            st.rerun()


def _lesson(lesson):
    angles = "".join(f'<div class="angle"><b>{styles.text(a["label"])}</b>{styles.text(a["text"])}</div>'
                     for a in lesson.get("angles", []))
    concept = (f'<span class="sticker pink" style="margin-top:.45rem">{escape(lesson["concept"])}</span>'
               if lesson.get("concept") else "")
    story = (f'<div class="label">In this story</div><p>{styles.text(lesson["in_this_story"])}</p>'
             if lesson.get("in_this_story") else "")
    rep = ""
    if lesson.get("interview_question"):
        rep = (f'<div class="rep"><div class="label">🎤 Interview rep</div>'
               f'<span class="question">“{styles.text(lesson["interview_question"])}”</span>'
               f'<details><summary>Answer it out loud first, then reveal the model answer</summary>'
               f'<p>{styles.text(lesson["interview_answer"])}</p></details></div>')
    styles.html(
        f'<div class="panel lesson pop"><div class="top"><div class="eyebrow">THE LESSON</div>'
        f'<h2>{styles.text(lesson["title"])}</h2>{concept}</div><div class="inner">'
        f'<div class="label">The concept</div><p>{styles.text(lesson["explainer"])}</p>{story}'
        f'{f"<div class=angles>{angles}</div>" if angles else ""}{rep}</div></div>'
    )


def _pitch(article, study, user, answers, n_questions):
    styles.html('<div class="section-label">Pitch it</div>')
    read = db.get_read(user["id"], article["id"])

    if read and read.get("takeaway"):
        styles.html(f'<p class="muted">Your pitch</p><div class="feedback-box mine">{styles.text(read["takeaway"])}</div>')
        if read.get("feedback"):
            styles.html(f'<p class="muted">Mock-interview feedback</p>'
                        f'<div class="feedback-box">{styles.text(read["feedback"])}</div>')
    elif not read:
        styles.html('<p><b>Interviewer:</b> <i>"Tell me about a story you\'ve been following."</i><br>'
                    'Give your 30-second answer: what happened, why it matters, and the concept behind it.</p>')
        with st.form(f"pitch_{article['id']}"):
            text = st.text_area("Your pitch", height=130, label_visibility="collapsed",
                                placeholder="I've been following… What's interesting is… It shows how…")
            submitted = st.form_submit_button("Get feedback", type="primary", width="stretch")
        if submitted:
            if len(text.split()) < 12:
                st.error("Give it a couple of sentences (12+ words). Interviewers want the so-what.")
            else:
                feedback = None
                if ai.has_ai_key():
                    with st.spinner("Your interviewer is listening…"):
                        try:
                            feedback = ai.pitch_feedback(article["title"], article["paragraphs"], text,
                                                         user["track"])
                        except ai.AIError as e:
                            st.session_state["pitch_notice"] = f"Couldn't get feedback ({e}). Your pitch was saved."
                else:
                    st.session_state["pitch_notice"] = "Pitch saved. AI feedback needs an ANTHROPIC_API_KEY."
                progress.finish_article(user["id"], article["id"], text.strip(), feedback)
                bull.react("done")
                st.rerun()
        if st.button("Skip and mark as read", type="tertiary"):
            progress.finish_article(user["id"], article["id"])
            bull.react("done")
            st.rerun()
        return

    notice = st.session_state.pop("pitch_notice", None)
    if notice:
        st.info(notice)
    _completion(user["id"], article["id"], study, answers, n_questions)


def _completion(user_id, article_id, study, answers, n_questions):
    stats = progress.stats(user_id)
    score = sum(1 for a in answers.values() if a["correct"])
    earned = XP_PER_ARTICLE + XP_PER_CORRECT * score
    lines = [f"🔥 {stats['streak']}-day streak · {stats['level']} · {stats['xp']} XP"]
    if n_questions:
        lines.append(f"{score} of {n_questions} interview checks right on the first try.")
    if study.get("concepts"):
        mastery = db.get_mastery(user_id)
        lines.append(" · ".join(f"{escape(c)} {mastery.get(c, 0)}/100" for c in study["concepts"]))
    body = "".join(f"<p>{line}</p>" for line in lines)
    styles.html(f'<div class="panel done pop">{styles.confetti(seed=article_id)}'
                f'<div class="big">STORY CLOSED!</div>{body}<span class="xp">+{earned} XP</span></div>')


def render(go):
    user = st.session_state.user
    article_id = st.session_state.get("article_id")
    article = news.get_article(article_id) if article_id else None

    if st.button("← Back to Today", type="tertiary"):
        go("today")
    if not article:
        st.error("That article isn't available anymore. Head back to Today for fresh stories.")
        return

    with st.spinner("Grabbing the highlighter: marking up concepts and questions…"):
        study, notice = processing.get_study_layer(article)

    _header(article, study)
    if notice:
        st.info(notice)

    sections = processing.split_sections(article["paragraphs"], study["breaks"])
    questions = study["questions"]
    answers = db.get_answers(user["id"], article_id)
    state = _state(article_id)
    if not questions or db.get_read(user["id"], article_id):
        state["step"] = 3  # nothing to gate on, or a re-read

    for idx in range(state["step"]):
        if sections[idx]:
            _section(idx, sections[idx], study.get("highlights", []))
        sec_qs = [(i, q) for i, q in enumerate(questions) if q["section"] == idx]
        for n, (q_idx, q) in enumerate(sec_qs, start=1):
            _question(article_id, q_idx, q, answers, study["concepts"], user["id"], n, len(sec_qs))

        section_done = all(i in answers for i, _ in sec_qs)
        is_frontier = idx == state["step"] - 1
        if is_frontier and not section_done:
            styles.html(f'<p class="locked">🔒 Answer to unlock part {idx + 2 if idx < 2 else "the lesson"}</p>')
            return
        if is_frontier and idx < 2:
            if st.button(f"Unlock part {idx + 2} →", type="primary", width="stretch"):
                state["step"] += 1
                st.rerun()
            return

    if study.get("lesson"):
        _lesson(study["lesson"])
    _pitch(article, study, user, answers, len(questions))
    if article.get("url"):
        st.link_button("Read the full article at the Guardian ↗", article["url"], width="stretch")
    if st.button("Back to today's stories", width="stretch"):
        go("today")
