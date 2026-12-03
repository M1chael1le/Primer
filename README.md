# Primer: recruiting prep from the finance news

Primer preps college students who are recruiting for finance (IB, S&T, PE/VC, ER, asset management, corporate finance). Each day you read a real business story from the Guardian with the key phrases highlighted. Tap a highlight to see what it means, answer interview-style questions between sections, learn the one technical concept the story shows best, then pitch the story back as if an interviewer asked "tell me about a deal you've been following" and get AI feedback.

Built with Python, Streamlit, SQLite, the Guardian Open Platform API and the Anthropic API (Claude).

## Features

- **No sign-in.** Every visitor gets a guest account and goes straight to picking a track. The guest id sits in the URL (`?u=guest-…`), so a refresh keeps your progress. **Restart** in the nav starts a fresh guest, which is handy for demos.
- **Track + topics.** Pick your recruiting track (it marks which concept groups are core for you) and up to 3 news topics.
- **Today.** A lead story and a tab for each topic. Stories whose study layer is already prepared show their lesson up front.
- **Reader.** The **original article text, never rewritten or summarized**, in 3 parts. AI highlights mark terms (yellow), concepts at work (pink) and context (blue). Tapping one opens a card explaining that phrase. Each part ends with 1–2 interview-style questions that unlock the next part.
- **The Lesson.** One concept from the curriculum (e.g. debt vs equity financing), explained in general, then shown in this story, with trade-off cards and an interview question whose model answer stays hidden until you reveal it.
- **Pitch it.** Your 30-second pitch of the story gets mock-interview feedback from Claude.
- **Technicals.** About 22 interview concepts in 5 groups (Accounting, Valuation, Capital Raising, M&A & LBOs, Markets & Macro). Each correct first-try answer adds 10 mastery to the story's concepts. XP moves you up the ladder: Intern → Analyst → Associate → VP → MD.
- **Ticker tape.** Delayed quotes from Yahoo Finance (via `yfinance`, cached 5 minutes): major indices, the 10-year yield, banks, buyout firms and big tech. If Yahoo can't be reached, it shows your concept mastery instead.
- **The bull.** A mascot in the corner whose eyes follow the highlight you're reading (or your cursor). It reacts to right and wrong answers, and clicking it shows your stats.
- **Always runs.** Without API keys, or if an API call fails, the app falls back to 4 bundled sample articles with complete highlights, lessons and quizzes.

### How highlights stay faithful to the article

Claude gets the article as numbered paragraphs. It returns section break positions, plus highlights as **exact quotes** with explanatory notes. The app keeps a highlight only if its quote appears word for word in the article, and records where it appears. It then wraps highlight spans around the untouched original text, so the body you read never passes through the model's output. The study layer is cached in SQLite, so each article is processed once and shared by all users.

### How the bull works in Streamlit

Streamlit doesn't run scripts placed in markdown. So a hidden same-origin iframe (`par/bull.py`) adds the bull to the parent page once, and on each rerun it sends updated stats and a reaction. Highlight cards are pure CSS (`:focus` on a `tabindex` span), so they don't depend on the bull.

## Project structure

```
app.py                 entry point: page config, CSS, guest user, router, nav, bull
par/config.py          constants, topics, tracks, concept curriculum, levels, secret lookup
par/db.py              SQLite schema and queries
par/news.py            Guardian client, HTML → paragraphs, feed cache, fallbacks
par/ai.py              Claude calls (study layer + pitch feedback), highlight validation
par/processing.py      cache → sample → Claude → plain-reading fallback
par/progress.py        streaks, XP and level, answers, mastery
par/styles.py          comic trading-floor CSS and HTML helpers
par/bull.py            the corner mascot
par/markets.py         Yahoo Finance quotes for the ticker tape
par/sample_data.py     4 bundled demo articles (fictional companies)
views/                 onboarding, today, reader, concepts
```

## Run locally

You need **Python 3.10 or newer**. The Anthropic SDK and recent Streamlit releases don't support 3.9, which is what macOS ships with.

```bash
# macOS: install a newer Python if you need one
brew install python@3.12

cd Par
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env        # then paste in your keys (optional)
streamlit run app.py
```

The app opens at http://localhost:8501 and goes straight to picking your track.

### API keys (both optional)

| Key | Where to get it | Without it |
|---|---|---|
| `GUARDIAN_API_KEY` | Free developer key at https://open-platform.theguardian.com/access/ | Sample articles only |
| `ANTHROPIC_API_KEY` | https://console.anthropic.com/ | Guardian articles are readable but have no highlights, lesson, quiz or feedback. Sample articles still work fully. |

You can provide keys in `.env` or in `.streamlit/secrets.toml` (see `.streamlit/secrets.toml.example`). If a key is in both, `st.secrets` wins.

## Deploy to Streamlit Community Cloud

1. Push this folder to a GitHub repository. `.gitignore` already keeps `.env`, `secrets.toml` and the database out of it.
2. Go to https://share.streamlit.io, sign in with GitHub, and click **Create app**.
3. Choose your repo and branch, and set **Main file path** to `app.py`.
4. Open **Advanced settings**:
   - Set **Python version** to 3.12.
   - Paste your keys into **Secrets**:
     ```toml
     GUARDIAN_API_KEY = "..."
     ANTHROPIC_API_KEY = "sk-ant-..."
     ```
5. Click **Deploy**. Later changes to the secrets take effect within a minute, without redeploying.

> **Note on storage:** Community Cloud's filesystem is temporary. The SQLite database (`par.db`) resets whenever the app restarts or sleeps, which wipes guest progress and the article cache. That's fine for a class demo. To keep data, point `db.py` at a hosted database. You can also set `PAR_DB_PATH` to change where the SQLite file is stored.

## Notes

- Claude model: `claude-opus-5-5` at `low` effort for fast, inexpensive analysis (set in `par/config.py`).
- Guardian results come from the `business` and `money` sections only, filtered to standard articles, and refresh at most every 30 minutes per feed.
- Companies in the sample articles are fictional.
