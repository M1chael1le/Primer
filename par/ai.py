"""Claude calls: article study layer (section breaks, highlights, lesson, quiz, concepts) and pitch feedback."""
import json

import anthropic

from par.config import CLAUDE_MODEL, CONCEPTS, get_secret

HIGHLIGHT_KINDS = ("term", "concept", "context")
MAX_HIGHLIGHTS = 12


class AIError(Exception):
    """User-presentable failure from the AI service."""


def has_ai_key():
    return bool(get_secret("ANTHROPIC_API_KEY"))


def _client():
    return anthropic.Anthropic(api_key=get_secret("ANTHROPIC_API_KEY"), timeout=90, max_retries=2)


ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "section_starts": {"type": "array", "items": {"type": "integer"}},
        "highlights": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "paragraph": {"type": "integer"},
                    "quote": {"type": "string"},
                    "kind": {"type": "string", "enum": list(HIGHLIGHT_KINDS)},
                    "note": {"type": "string"},
                },
                "required": ["paragraph", "quote", "kind", "note"],
                "additionalProperties": False,
            },
        },
        "lesson": {
            "type": "object",
            "properties": {
                "concept": {"type": "string", "enum": CONCEPTS},
                "title": {"type": "string"},
                "explainer": {"type": "string"},
                "in_this_story": {"type": "string"},
                "angles": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {"label": {"type": "string"}, "text": {"type": "string"}},
                        "required": ["label", "text"],
                        "additionalProperties": False,
                    },
                },
                "interview_question": {"type": "string"},
                "interview_answer": {"type": "string"},
            },
            "required": ["concept", "title", "explainer", "in_this_story", "angles",
                         "interview_question", "interview_answer"],
            "additionalProperties": False,
        },
        "questions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "section": {"type": "integer"},
                    "question": {"type": "string"},
                    "options": {"type": "array", "items": {"type": "string"}},
                    "answer_index": {"type": "integer"},
                    "explanation": {"type": "string"},
                },
                "required": ["section", "question", "options", "answer_index", "explanation"],
                "additionalProperties": False,
            },
        },
        "concepts": {"type": "array", "items": {"type": "string", "enum": CONCEPTS}},
    },
    "required": ["section_starts", "highlights", "lesson", "questions", "concepts"],
    "additionalProperties": False,
}

ANALYSIS_SYSTEM = """You coach college students who are recruiting for finance jobs (investment banking,
sales & trading, private equity, equity research, asset management, corporate finance).
They learn interview technicals by reading real finance news.
The app always shows the original article text, unedited. You never rewrite, recap or summarize the
article. You add a study layer on top of it that explains finance concepts and shows them at work."""

ANALYSIS_PROMPT = """Below is a news article split into numbered paragraphs.

Produce:
1. section_starts: exactly two paragraph numbers where section 2 and section 3 begin, splitting the
   article into three coherent, roughly even sections. Each section must contain at least one paragraph.
2. highlights: 6-10 spans worth explaining, spread across the article. For each:
   - paragraph: the paragraph number.
   - quote: 2-12 words copied EXACTLY, character for character, from that paragraph (same
     punctuation and capitalisation). Highlights must not overlap.
   - kind: "term" (jargon or a metric, e.g. "consensus estimate", "3.5 times EBITDA"),
     "concept" (a place where an interview technical is at work, e.g. a debt raise, a premium paid),
     or "context" (a phrase a student might not get: who someone is, why a detail matters).
   - note: 1-2 plain-English sentences explaining what this part means, as a sharp older classmate
     would. Explain; do not restate the sentence.
3. lesson: one technical concept from the allowed list that this story teaches best, taught with the
   story as a live case study. title: a punchy name (e.g. "Debt vs equity: how companies raise cash").
   explainer: 2-3 sentences teaching the concept in general, as for a first-round interview.
   in_this_story: 2-3 sentences on how the concept plays out here (what the company chose and why),
   without recapping the article. angles: 2-4 short cards, each with a label (e.g. "Why debt",
   "Why equity", "The risk") and one or two sentences. interview_question: a realistic technical
   question this story sets up. interview_answer: a crisp model answer in 2-4 sentences.
4. questions: 1-2 multiple-choice questions per section ("section" is 0, 1 or 2), in the style of a
   finance interview technical tied to that section's text (cause and effect, what a number implies,
   how a move hits the statements or valuation), never trivia like dates. Exactly 4 options, one
   correct (answer_index 0-3), and a one-sentence explanation. Vary the position of the correct answer.
5. concepts: the 2-3 concepts from the allowed list this article best teaches (include the lesson's).

Title: {title}

{numbered}"""

FEEDBACK_PROMPT = """A college student recruiting for {track} just read this finance article and pitched it
as if an interviewer asked "Tell me about a story or deal you've been following."

Article title: {title}

Article:
{body}

Student's pitch:
\"\"\"{pitch}\"\"\"

Reply in 3-4 short sentences, speaking directly to the student ("you"), as a friendly analyst giving
mock-interview feedback:
- Say what landed and flag anything inaccurate.
- Point out the missing "so what" (why it matters for the company, investors or the deal), or the
  technical concept they could have used to sound sharper.
- End with one concrete line they could add next time.
Plain text, no headings or bullet points."""


def _call(**kwargs):
    try:
        response = _client().messages.create(model=CLAUDE_MODEL, **kwargs)
    except anthropic.AuthenticationError:
        raise AIError("the Anthropic API key was rejected")
    except anthropic.RateLimitError:
        raise AIError("the AI service is rate limited; try again in a minute")
    except anthropic.APIStatusError as e:
        raise AIError(f"the AI service returned an error ({e.status_code})")
    except anthropic.APIConnectionError:
        raise AIError("couldn't connect to the AI service")
    if response.stop_reason == "refusal":
        raise AIError("the AI declined to process this article")
    if response.stop_reason == "max_tokens":
        raise AIError("the AI response was cut off")
    text = next((b.text for b in response.content if b.type == "text"), "")
    if not text:
        raise AIError("the AI returned an empty response")
    return text


def analyze_article(title, paragraphs):
    """Returns dict(breaks, highlights, lesson, questions, concepts). Raises AIError."""
    numbered = "\n\n".join(f"[{i}] {p}" for i, p in enumerate(paragraphs))
    text = _call(
        max_tokens=16000,
        system=ANALYSIS_SYSTEM,
        output_config={
            "effort": "low",
            "format": {"type": "json_schema", "schema": ANALYSIS_SCHEMA},
        },
        messages=[{"role": "user", "content": ANALYSIS_PROMPT.format(title=title, numbered=numbered)}],
    )
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise AIError("the AI returned malformed data")
    return validate(data, paragraphs)


def _clean(text):
    return " ".join(str(text or "").split())


def validate_highlights(raw, paragraphs):
    """Keeps highlights whose quote appears verbatim in the article, without overlaps.

    The model's paragraph number is a hint; if the quote isn't there, every paragraph is searched.
    Each kept highlight gets its character offset so rendering never has to guess.
    """
    taken = {}  # paragraph -> [(start, end)]
    kept = []
    for h in raw:
        quote = _clean(h.get("quote"))
        note = _clean(h.get("note"))
        kind = h.get("kind") if h.get("kind") in HIGHLIGHT_KINDS else "term"
        if len(quote) < 3 or not note:
            continue
        hint = h.get("paragraph")
        order = ([hint] if isinstance(hint, int) and 0 <= hint < len(paragraphs) else [])
        order += [i for i in range(len(paragraphs)) if i != hint]
        for p in order:
            start = paragraphs[p].find(quote)
            if start == -1:
                continue
            end = start + len(quote)
            if any(start < e and s < end for s, e in taken.get(p, [])):
                break  # overlaps an earlier highlight
            taken.setdefault(p, []).append((start, end))
            kept.append({"paragraph": p, "start": start, "quote": quote, "kind": kind, "note": note})
            break
        if len(kept) >= MAX_HIGHLIGHTS:
            break
    return sorted(kept, key=lambda h: (h["paragraph"], h["start"]))


def _validate_lesson(raw, concepts):
    if not isinstance(raw, dict):
        return None
    lesson = {k: _clean(raw.get(k)) for k in
              ("title", "explainer", "in_this_story", "interview_question", "interview_answer")}
    if not lesson["title"] or not lesson["explainer"]:
        return None
    concept = raw.get("concept")
    lesson["concept"] = concept if concept in CONCEPTS else (concepts[0] if concepts else None)
    lesson["angles"] = [
        {"label": _clean(a.get("label")), "text": _clean(a.get("text"))}
        for a in raw.get("angles", []) if isinstance(a, dict) and _clean(a.get("label")) and _clean(a.get("text"))
    ][:4]
    return lesson


def validate(data, paragraphs):
    n_paragraphs = len(paragraphs)
    breaks = sorted(set(int(b) for b in data.get("section_starts", [])))
    breaks = [b for b in breaks if 0 < b < n_paragraphs][:2]
    if len(breaks) != 2:
        breaks = even_breaks(n_paragraphs)

    questions, per_section = [], {0: 0, 1: 0, 2: 0}
    for q in data.get("questions", []):
        section = q.get("section")
        options = [o for o in q.get("options", []) if str(o).strip()]
        if section not in per_section or per_section[section] >= 2:
            continue
        if len(options) < 2 or not 0 <= q.get("answer_index", -1) < len(options):
            continue
        per_section[section] += 1
        questions.append({
            "section": section,
            "question": q["question"],
            "options": options,
            "answer_index": q["answer_index"],
            "explanation": q.get("explanation", ""),
        })

    concepts = list(dict.fromkeys(c for c in data.get("concepts", []) if c in CONCEPTS))[:3]
    lesson = _validate_lesson(data.get("lesson"), concepts)
    if lesson and lesson["concept"] and lesson["concept"] not in concepts:
        concepts = [lesson["concept"], *concepts][:3]
    highlights = validate_highlights(data.get("highlights", []), paragraphs)
    if not highlights and not lesson:
        raise AIError("the AI returned no highlights or lesson")
    return {"breaks": breaks, "highlights": highlights, "lesson": lesson,
            "questions": questions, "concepts": concepts}


def even_breaks(n_paragraphs):
    """Fallback split into three roughly equal sections."""
    if n_paragraphs < 3:
        return [min(1, n_paragraphs), n_paragraphs]
    third = n_paragraphs / 3
    return [round(third), round(2 * third)]


def pitch_feedback(title, paragraphs, pitch, track):
    """Returns short mock-interview feedback. Raises AIError."""
    return _call(
        max_tokens=4000,
        output_config={"effort": "low"},
        messages=[{
            "role": "user",
            "content": FEEDBACK_PROMPT.format(title=title, body="\n\n".join(paragraphs), pitch=pitch,
                                              track=track or "finance"),
        }],
    ).strip()
