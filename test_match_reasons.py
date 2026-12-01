import sqlite3

def hira_to_kata(text):
    return ''.join(chr(ord(c) + 0x60) if '\u3041' <= c <= '\u3096' else c for c in text)

def kata_to_hira(text):
    return ''.join(chr(ord(c) - 0x60) if '\u30a1' <= c <= '\u30f6' else c for c in text)

def search_kanji_with_reasons(query):
    query = query.strip()
    if not query:
        return []
    
    hira_variant = kata_to_hira(query)
    kata_variant = hira_to_kata(query)
    variants = list(set([query, hira_variant, kata_variant]))
    
    conn = sqlite3.connect('kanjinote.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    results = {} # id -> (score, dict(row))
    
    # Check if query has tokens (e.g. "날 일" -> "날", "일")
    tokens = [t for t in query.split() if len(t) > 0]
    
    # 1. 한자 자체 일치
    cursor.execute('SELECT * FROM kanji WHERE character = ?', (query,))
    for row in cursor.fetchall():
        d = dict(row)
        d['match_reason'] = f"한자 일치: '{row['character']}'"
        d['match_type'] = "exact_char"
        results[row['id']] = (100, d)
        
    # 2. 한국어 훈음 및 의미 검색
    cursor.execute('''
        SELECT * FROM kanji 
        WHERE korean_full = ? OR korean_hun = ? OR korean_eum = ?
    ''', (query, query, query))
    for row in cursor.fetchall():
        score = 90
        d = dict(row)
        if row['korean_full'] == query:
            d['match_reason'] = f"훈음 일치: '{row['korean_full']}'"
        elif row['korean_hun'] == query:
            d['match_reason'] = f"훈(뜻) 일치: '{row['korean_hun']}'"
        else:
            d['match_reason'] = f"음 일치: '{row['korean_eum']}'"
        d['match_type'] = "exact_korean"
        if row['id'] not in results or results[row['id']][0] < score:
            results[row['id']] = (score, d)
            
    # 한국어 부분 일치
    cursor.execute('''
        SELECT * FROM kanji 
        WHERE korean_full LIKE ? OR korean_hun LIKE ? OR korean_eum LIKE ? OR japanese_meaning LIKE ?
    ''', (f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%'))
    for row in cursor.fetchall():
        score = 70
        d = dict(row)
        if query in row['korean_full']:
            d['match_reason'] = f"훈음 매칭: '{row['korean_full']}'"
        elif query in row['japanese_meaning']:
            d['match_reason'] = f"일본어 의미: '{query}'"
        else:
            d['match_reason'] = f"한국어 매칭: '{query}'"
        d['match_type'] = "partial_korean"
        if row['id'] not in results or results[row['id']][0] < score:
            results[row['id']] = (score, d)

    # 3. 일본어 음독 / 훈독 발음 검색
    for v in variants:
        cursor.execute('''
            SELECT * FROM kanji 
            WHERE onyomi LIKE ? OR kunyomi LIKE ?
        ''', (f'%{v}%', f'%{v}%'))
        for row in cursor.fetchall():
            score = 75 if (v in row['onyomi'].split(', ') or v in row['kunyomi'].split(', ')) else 55
            d = dict(row)
            if v in row['onyomi']:
                trans = f" (변환: {query} ➔ {v})" if v != query else ""
                d['match_reason'] = f"음독 매칭: '{row['onyomi']}'{trans}"
            else:
                trans = f" (변환: {query} ➔ {v})" if v != query else ""
                d['match_reason'] = f"훈독 매칭: '{row['kunyomi']}'{trans}"
            d['match_type'] = "reading"
            if row['id'] not in results or results[row['id']][0] < score:
                results[row['id']] = (score, d)

    # 4. 예시 단어 매칭 (e.g. query = '日' or '일본인' or '학생' etc.)
    # We check both full query and individual tokens (if query like "날 일" contains "일")
    search_terms = [query]
    if len(tokens) > 1:
        # Also include significant tokens like "일"
        search_terms.extend([t for t in tokens if len(t) > 0])
        
    for term in search_terms:
        cursor.execute('''
            SELECT k.*, e.word, e.reading, e.meaning 
            FROM example_words e
            JOIN kanji k ON e.kanji_id = k.id
            WHERE e.word LIKE ? OR e.reading LIKE ? OR e.meaning LIKE ?
        ''', (f'%{term}%', f'%{term}%', f'%{term}%'))
        for row in cursor.fetchall():
            score = 45 if term == query else 35
            d = dict(row)
            # Find which part matched
            if term in row['word']:
                matched_detail = f"단어 '{row['word']}' ({row['meaning']})"
            elif term in row['meaning']:
                matched_detail = f"뜻 '{row['meaning']}' ({row['word']})"
            else:
                matched_detail = f"발음 '{row['reading']}' ({row['word']})"
                
            d['match_reason'] = f"예시 단어 '{row['word']} ({row['meaning']})' 포함"
            d['match_type'] = "example_word"
            if row['id'] not in results or results[row['id']][0] < score:
                results[row['id']] = (score, d)

    conn.close()
    sorted_res = sorted(results.values(), key=lambda x: (-x[0], x[1]['strokes']))
    return [x[1] for x in sorted_res]

# Test queries
print("=== Search '日' ===")
for r in search_kanji_with_reasons('日')[:5]:
    print(f"{r['character']} ({r['korean_full']}) -> {r['match_reason']}")

print("\n=== Search '날 일' ===")
for r in search_kanji_with_reasons('날 일')[:5]:
    print(f"{r['character']} ({r['korean_full']}) -> {r['match_reason']}")

print("\n=== Search '학생' ===")
for r in search_kanji_with_reasons('학생')[:5]:
    print(f"{r['character']} ({r['korean_full']}) -> {r['match_reason']}")
