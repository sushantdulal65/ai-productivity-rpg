import sqlite3
from datetime import date
from analyzer import DAILY_CAP, DAILY_FLOOR

DB = "rpg.db"
QUEST_BONUS_XP = 40

RANKS = [   # (name, XP needed)
    ("Bronze", 0), ("Silver", 500), ("Gold", 1500),
    ("Platinum", 3500), ("Diamond", 7000), ("Heroic", 12000),
]

MODES = {  # mode: rank needed
    "Solo": "Bronze", "Clash": "Silver", "Boss Battle": "Gold",
}

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT, raw_text TEXT, xp INTEGER, suspicious INTEGER)""")
        con.execute("""CREATE TABLE IF NOT EXISTS quests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT, text TEXT, done INTEGER DEFAULT 0)""")

def xp_today():
    with sqlite3.connect(DB) as con:
        row = con.execute("SELECT COALESCE(SUM(xp),0) FROM logs WHERE day=?",
                          (str(date.today()),)).fetchone()
    return row[0]

def save_log(raw_text, xp, suspicious):
    """Applies the daily cap across all logs from today. Returns XP actually awarded."""
    if xp > 0:
        awarded = max(0, min(xp, DAILY_CAP - xp_today()))
    else:
        awarded = max(xp, DAILY_FLOOR - xp_today(), -total_xp())
    with sqlite3.connect(DB) as con:
        con.execute("INSERT INTO logs (day, raw_text, xp, suspicious) VALUES (?,?,?,?)",
                    (str(date.today()), raw_text, awarded, int(suspicious)))
    return awarded

def complete_quest(quest_id):
    with sqlite3.connect(DB) as con:
        row = con.execute("SELECT text, done, day FROM quests WHERE id=?", (quest_id,)).fetchone()
        if not row or row[1]:
            return 0              # missing or already completed, no double rewards
        con.execute("UPDATE quests SET done=1 WHERE id=?", (quest_id,))
        remaining = con.execute("SELECT COUNT(*) FROM quests WHERE day=? AND done=0",
                                (row[2],)).fetchone()[0]
    awarded = save_log(f"Quest: {row[0]}", QUEST_XP, False)
    if remaining == 0:
        awarded += save_log("Quest bonus: all quests done", QUEST_BONUS_XP, False)
    return awarded

def total_xp():
    with sqlite3.connect(DB) as con:
        return con.execute("SELECT COALESCE(SUM(xp),0) FROM logs").fetchone()[0]

def history():
    """Daily XP totals, oldest first."""
    with sqlite3.connect(DB) as con:
        return con.execute(
            "SELECT day, SUM(xp) FROM logs GROUP BY day ORDER BY day").fetchall()

def get_rank(xp):
    """Returns (current_rank, next_rank, xp_needed_for_next)."""
    current = RANKS[0][0]
    for i, (name, need) in enumerate(RANKS):
        if xp >= need:
            current = name
            nxt = RANKS[i + 1] if i + 1 < len(RANKS) else None
    return (current, nxt[0], nxt[1]) if nxt else (current, None, None)

def unlocked_modes(xp):
    rank_names = [r[0] for r in RANKS]
    current = get_rank(xp)[0]
    return [m for m, need in MODES.items()
            if rank_names.index(current) >= rank_names.index(need)]

QUEST_XP = 30
QUEST_BONUS_XP = 40


def get_quests(day):
    with sqlite3.connect(DB) as con:
        return con.execute("SELECT id, text, done FROM quests WHERE day=?", (day,)).fetchall()


def add_quests(day, texts):
    with sqlite3.connect(DB) as con:
        con.executemany("INSERT INTO quests (day, text) VALUES (?,?)",
                        [(day, t) for t in texts])


def complete_quest(quest_id):
    with sqlite3.connect(DB) as con:
        row = con.execute("SELECT text, done, day FROM quests WHERE id=?", (quest_id,)).fetchone()
        if not row or row[1]:
            return 0
        con.execute("UPDATE quests SET done=1 WHERE id=?", (quest_id,))
        remaining = con.execute("SELECT COUNT(*) FROM quests WHERE day=? AND done=0",
                                (row[2],)).fetchone()[0]
    awarded = save_log(f"Quest: {row[0]}", QUEST_XP, False)
    if remaining == 0:
        awarded += save_log("Quest bonus: all quests done", QUEST_BONUS_XP, False)
    return awarded
