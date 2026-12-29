import streamlit as st
import pandas as pd
from analyzer import analyze, calculate_xp
import db
import ai_features as ai
from datetime import date

db.init_db()
st.set_page_config(page_title="LevelUp AI", page_icon="🎮")
st.title("🎮 LevelUp AI")

# ---- Log your day ----
text = st.text_area("What did you do today?",
                    placeholder="studied algorithms 2 hrs, gym 1 hr, scrolled reels 30 min")

if st.button("Analyze my day", type="primary"):
    if not text.strip():
        st.warning("Write something first.")
    else:
        try:
            with st.spinner("AI is judging your day..."):
                result = analyze(text)
            xp, suspicious = calculate_xp(result)
            awarded = db.save_log(text, xp, suspicious)

            st.dataframe(pd.DataFrame([a.model_dump() for a in result.activities]),
                         use_container_width=True)
            if suspicious:
                st.error(f"That log looks unrealistic, so positive XP is capped at 20. You got {awarded} XP.")
            elif awarded < 0:
                st.error(f"{awarded} XP. Too much wasted time today.")
            elif awarded < xp:
                st.warning(f"Daily cap reached. You earned {awarded} XP (of {xp}).")
            else:
                st.success(f"+{awarded} XP")
            summary = ", ".join(f"{a.activity} ({a.minutes} min, {a.category})" for a in result.activities)
            st.info("🧠 Coach: " + ai.coach_message(summary, awarded, db.get_rank(db.total_xp())[0]))
        except Exception as e:
            st.error(f"Something went wrong: {e}")

st.divider()

# ---- Rank and progress ----
total = db.total_xp()
rank, next_rank, needed = db.get_rank(total)
floor = dict(db.RANKS)[rank]

col1, col2 = st.columns(2)
col1.metric("Rank", rank)
col2.metric("Total XP", total)

if next_rank:
    progress = (total - floor) / (needed - floor)
    st.progress(min(progress, 1.0))
    st.caption(f"{needed - total} XP to {next_rank}")
else:
    st.caption("Max rank reached!")

# ---- Daily quests ----
today = str(date.today())
recent = [x[1] for x in db.history()][-7:]


def finish_quest(qid, qtext):
    note = st.session_state.get(f"note{qid}", "").strip()
    if len(note) < 10:
        st.session_state[f"msg{qid}"] = ("warning", "Describe what you did in a sentence or more.")
        return
    ok, reason = ai.verify_quest(qtext, note)
    if ok:
        gained = db.complete_quest(qid)
        st.session_state[f"msg{qid}"] = ("success", f"Quest complete! +{gained} XP")
    else:
        st.session_state[f"msg{qid}"] = ("error", f"Not accepted: {reason}")


st.subheader("🎯 Daily quests")
if not db.get_quests(today):
    db.add_quests(today, ai.generate_quests(rank, recent))

quests = db.get_quests(today)
done_count = sum(1 for _, _, d in quests if d)
st.progress(done_count / len(quests) if quests else 0)
st.caption(f"{done_count}/{len(quests)} complete · {db.QUEST_XP} XP each · "
           f"+{db.QUEST_BONUS_XP} bonus for finishing all")

for qid, qtext, done in quests:
    with st.container(border=True):
        if done:
            st.write(f"✅ ~~{qtext}~~")
        else:
            st.write(f"⬜ **{qtext}**")
            st.text_input("What did you do?", key=f"note{qid}",
                          placeholder="e.g. Studied graph algorithms for 90 minutes, phone off")
            st.button("Submit", key=f"q{qid}", on_click=finish_quest, args=(qid, qtext))
        msg = st.session_state.pop(f"msg{qid}", None)
        if msg:
            getattr(st, msg[0])(msg[1])

# ---- Modes ----
st.subheader("Modes")
unlocked = db.unlocked_modes(total)
for mode, need in db.MODES.items():
    if mode not in unlocked:
        st.info(f"🔒 {mode} (unlocks at {need})")
        continue
    st.success(f"✅ {mode}")
    if mode == "Clash":
        if st.session_state.get("rival_day") != today:
            st.session_state["rival"] = ai.rival_score(recent)
            st.session_state["rival_day"] = today
        mine, rival = db.xp_today(), st.session_state["rival"]
        st.write(f"You: **{mine} XP** vs Rival: **{rival} XP**")
        st.write("🏆 You're winning!" if mine >= rival else "⚔️ Rival is ahead, log more work!")
    if mode == "Boss Battle":
        if "boss" not in st.session_state:
            st.session_state["boss"] = ai.generate_boss(rank)
        st.write(st.session_state["boss"])

# ---- History ----
rows = db.history()
if rows:
    st.subheader("XP per day")
    df = pd.DataFrame(rows, columns=["day", "xp"]).set_index("day")
    st.bar_chart(df)