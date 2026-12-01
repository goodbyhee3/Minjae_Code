import sqlite3
import json
import os

DB_PATH = 'kanjinote.db'

def seed_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS kanji (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            character TEXT UNIQUE NOT NULL,
            korean_hun TEXT NOT NULL,
            korean_eum TEXT NOT NULL,
            korean_full TEXT NOT NULL,
            japanese_meaning TEXT NOT NULL,
            onyomi TEXT NOT NULL,
            kunyomi TEXT NOT NULL,
            strokes INTEGER NOT NULL,
            jlpt TEXT NOT NULL,
            stroke_paths TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS example_words (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kanji_id INTEGER NOT NULL,
            word TEXT NOT NULL,
            reading TEXT NOT NULL,
            meaning TEXT NOT NULL,
            reading_type TEXT,
            FOREIGN KEY (kanji_id) REFERENCES kanji(id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS favorites (
            kanji_id INTEGER PRIMARY KEY,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (kanji_id) REFERENCES kanji(id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Check if kanji exists
    cursor.execute('SELECT COUNT(*) FROM kanji')
    count = cursor.fetchone()[0]
    if count == 0:
        with open('kanji_seeds.json', 'r', encoding='utf-8') as f:
            seeds = json.load(f)
        with open('kanji_strokes.json', 'r', encoding='utf-8') as f:
            strokes = json.load(f)
            
        for item in seeds:
            char = item['character']
            sp = json.dumps(strokes.get(char, []), ensure_ascii=False)
            cursor.execute('''
                INSERT INTO kanji (character, korean_hun, korean_eum, korean_full, japanese_meaning, onyomi, kunyomi, strokes, jlpt, stroke_paths)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                char, item['korean_hun'], item['korean_eum'], item['korean_full'],
                item['japanese_meaning'], item['onyomi'], item['kunyomi'],
                item['strokes'], item['jlpt'], sp
            ))
            k_id = cursor.lastrowid
            for ex in item['examples']:
                cursor.execute('''
                    INSERT INTO example_words (kanji_id, word, reading, meaning, reading_type)
                    VALUES (?, ?, ?, ?, ?)
                ''', (k_id, ex[0], ex[1], ex[2], ex[3]))
        conn.commit()
        print(f"Seeded {len(seeds)} kanji into {DB_PATH}")
    else:
        print(f"Already seeded: {count} kanji in {DB_PATH}")
    conn.close()

if __name__ == '__main__':
    seed_db()
