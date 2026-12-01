import sqlite3
import json

conn = sqlite3.connect('kanjinote.db')
c = conn.cursor()
c.execute('SELECT character, strokes, stroke_paths FROM kanji')
rows = c.fetchall()

print("Checking 53 kanji...")
for char, st_count, sp_json in rows:
    paths = json.loads(sp_json) if sp_json else []
    if len(paths) != st_count:
        print(f"COUNT MISMATCH: {char} expected {st_count}, got {len(paths)}")
print("Check completed.")
