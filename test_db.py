from analyzer import analyze, calculate_xp
import db

db.init_db()
text = "studied graph algorithms 2 hrs, scrolled reels 1 hr, finished the lab report"
result = analyze(text)
xp, suspicious = calculate_xp(result)
awarded = db.save_log(text, xp, suspicious)

print("Awarded:", awarded)
print("Total XP:", db.total_xp())
print("Rank:", db.get_rank(db.total_xp()))
print("Modes:", db.unlocked_modes(db.total_xp()))