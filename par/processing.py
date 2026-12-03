"""Get an article's study layer: cache -> sample data -> Claude -> plain fallback."""
from par import ai, db
from par.sample_data import SAMPLES_BY_ID


def get_study_layer(article):
    """Returns (study, notice).

    study = dict(breaks, highlights, lesson, questions, concepts). notice is a user-facing
    message when the AI layer is unavailable (study then has no highlights, lesson or quiz).
    """
    cached = db.get_study(article["id"])
    if cached:
        return cached, None

    if article["id"] in SAMPLES_BY_ID:
        sample = SAMPLES_BY_ID[article["id"]]["study"]
        study = {**sample, "highlights": ai.validate_highlights(sample["highlights"], article["paragraphs"])}
        db.save_article(article)  # so reading history can show its title
        db.save_study(article["id"], study)
        return study, None

    fallback = {
        "breaks": ai.even_breaks(len(article["paragraphs"])),
        "highlights": [],
        "lesson": None,
        "questions": [],
        "concepts": [],
    }
    if not ai.has_ai_key():
        return fallback, "Highlights, the lesson and quizzes need an ANTHROPIC_API_KEY. You can still read the article below."

    try:
        study = ai.analyze_article(article["title"], article["paragraphs"])
    except ai.AIError as e:
        return fallback, f"Couldn't prepare the study layer ({e}). You can still read the article below."

    db.save_study(article["id"], study)
    return study, None


def split_sections(paragraphs, breaks):
    """Returns three lists of (paragraph_index, text)."""
    a, b = breaks
    indexed = list(enumerate(paragraphs))
    return [indexed[:a], indexed[a:b], indexed[b:]]
