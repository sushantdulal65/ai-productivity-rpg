# LevelUp AI

A gamified productivity tracker. Describe your day in plain English, an LLM turns it into structured data, and you earn XP, rank up, and unlock game modes.

**Live demo:** [LevelUP AI](https://ai-appuctivity-rpg-so69xhrspyqyjlt5us9xix.streamlit.app/)
(The demo database can reset, and the free API quota can run out, so screenshots are below.)

![Analysis](screenshots/analysis.png)
![Rank and modes](screenshots/rank.png)
![Quests](screenshots/quests.png)

## How it works

User text → Gemini returns JSON matching a schema → Python validates and scores it → SQLite stores it → Streamlit displays rank, quests, and modes.

## Features

- **LLM activity analyzer:** classifies each activity (deep work, shallow work, wasted time, trivial), estimates difficulty and duration, and returns schema-validated JSON
- **XP and rank system:** Bronze to Heroic, with modes (Solo, Clash, Boss Battle) unlocked by rank
- **AI-generated daily quests** that are stored per day and award XP when completed
- **AI coach message** after each log
- **Simulated rival** in Clash mode, scored near your recent average

## Design decisions

- **Structured output:** the model must return JSON that matches a Pydantic schema, so the app never parses free text.
- **The model is not trusted for scoring rules.** The LLM only classifies. XP is calculated in plain Python, with diminishing returns after 4 hours of deep work, a cap on shallow work, a daily cap and floor, and a plausibility check that limits positive XP on unrealistic logs.
- **Prompt-injection handling:** the system prompt tells the model to ignore instructions inside user text, and the scoring caps limit the damage if it fails.
- **Failure handling:** AI features have fallbacks, so an API error or quota limit doesn't crash the app.

## Bugs found during testing

- A cap of 300 XP made a normal 3-hour day (246 XP) nearly equal to an impossible 20-hour day (300 XP). I added diminishing returns and a plausibility check.
- "Drank water for 6 hours" earned 108 XP. I added a "trivial" category, a prompt rule, and a code-level cap on shallow-work minutes, because prompt rules alone can't be trusted.

## Limitations

- On Streamlit Cloud the SQLite database resets when the app restarts, and there are no user accounts, so all visitors share one profile.
- Quests can be marked done without proof.
- LLM scoring can be inconsistent between runs.
- Clash uses a simulated opponent, not real players.

## Future improvements

- Hosted database (Supabase) and user login
- AI verification of quest completion
- Real multiplayer Clash and weekly Boss Battle progress tracking

## Run locally

    pip install -r requirements.txt
    # create a .env file containing: GEMINI_API_KEY=your-key
    streamlit run app.py

**Stack:** Python, Streamlit, Google Gemini API, SQLite, Pydantic
