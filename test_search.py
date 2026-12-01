import sqlite3
import json

def hira_to_kata(text):
    return ''.join(chr(ord(c) + 0x60) if '\u3041' <= c <= '\u3096' else c for c in text)

def kata_to_hira(text):
    return ''.join(chr(ord(c) - 0x60) if '\u30a1' <= c <= '\u30f6' else c for c in text)

def search_kanji(query):
    query = query.strip()
    if not query:
        return []
    
    hira_variant = kata_to_hira(query)
    kata_variant = hira_to_kata(query)
    variants = list(set([query, hira_variant, kata_variant]))
    
    conn = sqlite3.connect('kanjinote.db')
    cursor = conn.cursor()
    
    # We want to match:
    # 1. exact character
    # 2. korean_hun, korean_eum, korean_full
    # 3. japanese_meaning
    # 4. onyomi, kunyomi (with variants)
    # 5. example words (word, reading, meaning)
    
    # Let's collect all matches with relevance score
    results = {}
    
    # Check exact character
    cursor.execute('SELECT id, character, korean_full, japanese_meaning, onyomi, kunyomi, strokes, jlpt FROM kanji WHERE character = ?', (query,))
    for row in cursor.fetchall():
        results[row[0]] = (100, row)
        
    # Check Korean meanings
    cursor.execute('''
        SELECT id, character, korean_full, japanese_meaning, onyomi, kunyomi, strokes, jlpt 
        FROM kanji 
        WHERE korean_hun LIKE ? OR korean_eum LIKE ? OR korean_full LIKE ? OR japanese_meaning LIKE ?
    ''', (f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%'))
    for row in cursor.fetchall():
        score = 80 if row[1] == query or row[2] == query else 60
        if row[0] not in results or results[row[0]][0] < score:
            results[row[0]] = (score, row)
            
    # Check readings with variants
    for v in variants:
        cursor.execute('''
            SELECT id, character, korean_full, japanese_meaning, onyomi, kunyomi, strokes, jlpt 
            FROM kanji 
            WHERE onyomi LIKE ? OR kunyomi LIKE ?
        ''', (f'%{v}%', f'%{v}%'))
        for row in cursor.fetchall():
            score = 75 if (v in row[4].split(', ') or v in row[5].split(', ')) else 50
            if row[0] not in results or results[row[0]][0] < score:
                results[row[0]] = (score, row)
                
    # Check example words
    cursor.execute('''
        SELECT k.id, k.character, k.korean_full, k.japanese_meaning, k.onyomi, k.kunyomi, k.strokes, k.jlpt 
        FROM example_words e
        JOIN kanji k ON e.kanji_id = k.id
        WHERE e.word LIKE ? OR e.reading LIKE ? OR e.meaning LIKE ?
    ''', (f'%{query}%', f'%{query}%', f'%{query}%'))
    for row in cursor.fetchall():
        score = 40
        if row[0] not in results or results[row[0]][0] < score:
            results[row[0]] = (score, row)
            
    conn.close()
    
    # Sort by score desc, strokes asc
    sorted_res = sorted(results.values(), key=lambda x: (-x[0], x[1][6]))
    return [x[1] for x in sorted_res]

# Test cases from PRD 10.1
test_cases = ['水', '물', 'みず', 'スイ', 'すい', '生', '없는글자']
for t in test_cases:
    res = search_kanji(t)
    print(f"Query: '{t}' -> Found: {[r[1] + '(' + r[2] + ')' for r in res[:3]]}")
