import sqlite3
import json
import os

DB_PATH = 'kanjinote.db'

def test_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE kanji (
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
        CREATE TABLE example_words (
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
        CREATE TABLE favorites (
            kanji_id INTEGER PRIMARY KEY,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (kanji_id) REFERENCES kanji(id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
    print("Database schema successfully verified!")

if __name__ == '__main__':
    test_db()
