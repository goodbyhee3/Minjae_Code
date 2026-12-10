"""
한자노트 (Kanji Note) - 일본어 한자 통합 사전 앱
Streamlit + SQLite3 기반 올인원 애플리케이션
"""

import streamlit as st
import sqlite3
import json
import os
import re
import uuid
from datetime import datetime

# ------------------------------------------------------------------------------
# 1. 환경 설정 및 DB 초기화
# ------------------------------------------------------------------------------
DB_PATH = os.path.join(os.path.dirname(__file__), "kanjinote.db")
STROKES_JSON_PATH = os.path.join(os.path.dirname(__file__), "kanji_strokes.json")
SEEDS_JSON_PATH = os.path.join(os.path.dirname(__file__), "kanji_seeds.json")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# 히라가나 <-> 가타카나 상호 변환 유틸리티
def hira_to_kata(text):
    return ''.join(chr(ord(c) + 0x60) if '\u3041' <= c <= '\u3096' else c for c in text)

def kata_to_hira(text):
    return ''.join(chr(ord(c) - 0x60) if '\u30a1' <= c <= '\u30f6' else c for c in text)

def init_db():
    conn = get_db()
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
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='favorites'")
    if cursor.fetchone():
        fav_cols = [r[1] for r in cursor.execute("PRAGMA table_info(favorites)").fetchall()]
        if "user_id" not in fav_cols:
            cursor.execute("DROP TABLE favorites")

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS favorites (
            user_id TEXT NOT NULL,
            kanji_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, kanji_id),
            FOREIGN KEY (kanji_id) REFERENCES kanji(id)
        )
    ''')

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='search_history'")
    if cursor.fetchone():
        hist_cols = [r[1] for r in cursor.execute("PRAGMA table_info(search_history)").fetchall()]
        if "user_id" not in hist_cols:
            cursor.execute("DROP TABLE search_history")

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            query TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Load seeds and strokes
    if os.path.exists(SEEDS_JSON_PATH):
        with open(SEEDS_JSON_PATH, 'r', encoding='utf-8') as f:
            seeds = json.load(f)
        
        strokes = {}
        if os.path.exists(STROKES_JSON_PATH):
            with open(STROKES_JSON_PATH, 'r', encoding='utf-8') as f:
                strokes = json.load(f)
                
        for item in seeds:
            char = item['character']
            cursor.execute('SELECT id FROM kanji WHERE character = ?', (char,))
            row = cursor.fetchone()
            if not row:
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
                for ex in item.get('examples', []):
                    cursor.execute('''
                        INSERT INTO example_words (kanji_id, word, reading, meaning, reading_type)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (k_id, ex[0], ex[1], ex[2], ex[3]))
        conn.commit()
    conn.close()

init_db()

# ------------------------------------------------------------------------------
# 2. 데이터 조회 및 검색 함수
# ------------------------------------------------------------------------------
def search_kanji(query):
    query = query.strip()
    if not query:
        return []
    
    hira_variant = kata_to_hira(query)
    kata_variant = hira_to_kata(query)
    variants = list(set([query, hira_variant, kata_variant]))
    
    conn = get_db()
    cursor = conn.cursor()
    
    results = {}
    tokens = [t for t in query.split() if len(t) > 0]
    
    # 1. 한자 자체 일치
    cursor.execute('SELECT * FROM kanji WHERE character = ?', (query,))
    for row in cursor.fetchall():
        d = dict(row)
        d['match_reason'] = f"한자 일치: '{row['character']}'"
        d['match_type'] = "exact_char"
        results[row['id']] = (100, d)
        
    # 2. 한국어 훈음 완전 일치
    cursor.execute('''
        SELECT * FROM kanji 
        WHERE korean_full = ? OR korean_hun = ? OR korean_eum = ?
    ''', (query, query, query))
    for row in cursor.fetchall():
        d = dict(row)
        if row['korean_full'] == query:
            d['match_reason'] = f"훈음 일치: '{row['korean_full']}'"
        elif row['korean_hun'] == query:
            d['match_reason'] = f"훈(뜻) 일치: '{row['korean_hun']}'"
        else:
            d['match_reason'] = f"음 일치: '{row['korean_eum']}'"
        d['match_type'] = "exact_korean"
        if row['id'] not in results or results[row['id']][0] < 90:
            results[row['id']] = (90, d)
            
    # 3. 한국어 훈음 및 의미 부분 일치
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
            
    # 4. 일본어 음독 / 훈독 발음 검색 (히라가나/가타카나 변환 포함)
    for v in variants:
        cursor.execute('''
            SELECT * FROM kanji 
            WHERE onyomi LIKE ? OR kunyomi LIKE ?
        ''', (f'%{v}%', f'%{v}%'))
        for row in cursor.fetchall():
            score = 75 if (v in row['onyomi'].split(', ') or v in row['kunyomi'].split(', ')) else 55
            d = dict(row)
            trans = f" (변환: {query} ➔ {v})" if v != query else ""
            if v in row['onyomi']:
                d['match_reason'] = f"음독 매칭: '{row['onyomi']}'{trans}"
            else:
                d['match_reason'] = f"훈독 매칭: '{row['kunyomi']}'{trans}"
            d['match_type'] = "reading"
            if row['id'] not in results or results[row['id']][0] < score:
                results[row['id']] = (score, d)
                
    # 5. 예시 단어 매칭 (전체 검색어 및 단어 토큰)
    search_terms = [query]
    if len(tokens) > 1:
        search_terms.extend([t for t in tokens if len(t) > 0])
        
    for term in search_terms:
        cursor.execute('''
            SELECT k.*, e.word, e.reading, e.meaning 
            FROM example_words e
            JOIN kanji k ON e.kanji_id = k.id
            WHERE e.word LIKE ? OR e.reading LIKE ? OR e.meaning LIKE ?
        ''', (f'%{term}%', f'%{term}%', f'%{term}%'))
        for row in cursor.fetchall():
            score = 50 if term == query else 40
            d = dict(row)
            d['match_reason'] = f"예시 단어 '{row['word']} ({row['meaning']})' 포함"
            d['match_type'] = "example_word"
            if row['id'] not in results or results[row['id']][0] < score:
                results[row['id']] = (score, d)
            
    conn.close()
    
    # 점수 높은 순, 획수 적은 순 정렬
    sorted_res = sorted(results.values(), key=lambda x: (-x[0], x[1]['strokes']))
    return [x[1] for x in sorted_res]

def get_kanji_by_id(kanji_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM kanji WHERE id = ?', (kanji_id,))
    k = cursor.fetchone()
    if not k:
        conn.close()
        return None
    kanji_data = dict(k)
    cursor.execute('SELECT * FROM example_words WHERE kanji_id = ? ORDER BY id ASC', (kanji_id,))
    kanji_data['examples'] = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return kanji_data

def get_all_kanji(jlpt_filter="전체"):
    conn = get_db()
    cursor = conn.cursor()
    if jlpt_filter and jlpt_filter != "전체":
        cursor.execute('SELECT * FROM kanji WHERE jlpt = ? ORDER BY strokes ASC, character ASC', (jlpt_filter,))
    else:
        cursor.execute('SELECT * FROM kanji ORDER BY strokes ASC, character ASC')
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def get_visitor_uid():
    try:
        if "visitor_uid" not in st.session_state:
            cookie_uid = ""
            try:
                cookie_uid = st.context.cookies.get("kanjinote_uid", "")
            except Exception:
                cookie_uid = ""
            if cookie_uid and re.fullmatch(r"[a-f0-9]{32}", cookie_uid):
                st.session_state.visitor_uid = cookie_uid
            else:
                st.session_state.visitor_uid = uuid.uuid4().hex
        return st.session_state.visitor_uid
    except Exception:
        return "default_cli_user"

def sync_visitor_cookie():
    uid = get_visitor_uid()
    try:
        existing_cookie = st.context.cookies.get("kanjinote_uid", "")
    except Exception:
        existing_cookie = ""
    if existing_cookie != uid:
        st.components.v1.html(
            f"""
            <script>
                (function() {{
                    var uid = "{uid}";
                    var maxAge = 60 * 60 * 24 * 365;
                    var isHttps = window.location.protocol === "https:";
                    var secure = isHttps ? "; SameSite=None; Secure" : "; SameSite=Lax";
                    try {{
                        window.parent.document.cookie = "kanjinote_uid=" + uid + "; path=/; max-age=" + maxAge + secure;
                    }} catch (e) {{}}
                    try {{
                        document.cookie = "kanjinote_uid=" + uid + "; path=/; max-age=" + maxAge + secure;
                    }} catch (e) {{}}
                }})();
            </script>
            """,
            height=0,
        )

def is_favorite(kanji_id):
    uid = get_visitor_uid()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM favorites WHERE user_id = ? AND kanji_id = ?', (uid, kanji_id))
    fav = cursor.fetchone() is not None
    conn.close()
    return fav

def toggle_favorite(kanji_id):
    uid = get_visitor_uid()
    conn = get_db()
    cursor = conn.cursor()
    if is_favorite(kanji_id):
        cursor.execute('DELETE FROM favorites WHERE user_id = ? AND kanji_id = ?', (uid, kanji_id))
        fav_status = False
    else:
        cursor.execute('INSERT OR IGNORE INTO favorites (user_id, kanji_id) VALUES (?, ?)', (uid, kanji_id))
        fav_status = True
    conn.commit()
    conn.close()
    return fav_status

def get_favorites():
    uid = get_visitor_uid()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT k.*, f.created_at as fav_created_at 
        FROM favorites f
        JOIN kanji k ON f.kanji_id = k.id
        WHERE f.user_id = ?
        ORDER BY f.created_at DESC
    ''', (uid,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def add_search_history(query):
    query = query.strip()
    if not query:
        return
    uid = get_visitor_uid()
    conn = get_db()
    cursor = conn.cursor()
    # Remove existing identical query for this user to keep only most recent
    cursor.execute('DELETE FROM search_history WHERE user_id = ? AND query = ?', (uid, query))
    cursor.execute('INSERT INTO search_history (user_id, query) VALUES (?, ?)', (uid, query))
    conn.commit()
    conn.close()

def get_search_history(limit=10):
    uid = get_visitor_uid()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM search_history WHERE user_id = ? ORDER BY id DESC LIMIT ?', (uid, limit))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows

def delete_search_history_item(history_id):
    uid = get_visitor_uid()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM search_history WHERE id = ? AND user_id = ?', (history_id, uid))
    conn.commit()
    conn.close()

def clear_all_search_history():
    uid = get_visitor_uid()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM search_history WHERE user_id = ?', (uid,))
    conn.commit()
    conn.close()

# ------------------------------------------------------------------------------
# 3. 획순 애니메이션 HTML/SVG 렌더러
# ------------------------------------------------------------------------------
def generate_stroke_player_html(char, stroke_paths_json):
    try:
        paths = json.loads(stroke_paths_json) if isinstance(stroke_paths_json, str) else stroke_paths_json
    except Exception:
        paths = []
        
    if not paths or len(paths) == 0:
        return """
        <div style="padding: 24px; text-align: center; background: #F8FAFC; border-radius: 12px; border: 1px dashed #CBD5E1; color: #64748B;">
            <p style="font-size: 15px; font-weight: 600;">⚠️ 획순 데이터 준비 중입니다.</p>
            <p style="font-size: 12px; margin-top: 6px;">해당 한자의 획순 벡터 데이터가 아직 등록되지 않았습니다.</p>
        </div>
        """
        
    total_strokes = len(paths)
    paths_js = json.dumps(paths)
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans KR", sans-serif; }}
        body {{ background: transparent; display: flex; flex-direction: column; align-items: center; padding: 4px; }}
        .player-card {{ background: #ffffff; border-radius: 16px; border: 1px solid #E2E8F0; box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05); padding: 18px; max-width: 460px; width: 100%; }}
        .stage-box {{ position: relative; width: 220px; height: 220px; margin: 0 auto; background: #FFFCF7; border: 2px solid #E2E8F0; border-radius: 14px; overflow: hidden; box-shadow: inset 0 2px 6px rgba(0,0,0,0.02); }}
        .grid-line {{ stroke: #E2E8F0; stroke-width: 1.2; stroke-dasharray: 4 4; }}
        .grid-subline {{ stroke: #F1F5F9; stroke-width: 1; }}
        svg {{ width: 100%; height: 100%; display: block; }}
        .ghost-path {{ fill: none; stroke: #E2E8F0; stroke-width: 4.5; stroke-linecap: round; stroke-linejoin: round; }}
        .done-path {{ fill: none; stroke: #1E293B; stroke-width: 4.5; stroke-linecap: round; stroke-linejoin: round; }}
        .active-path {{ fill: none; stroke: #E11D48; stroke-width: 5.5; stroke-linecap: round; stroke-linejoin: round; }}
        .num-badge {{ font-size: 7.5px; fill: #475569; font-weight: 700; font-family: sans-serif; }}
        .status-badge {{ text-align: center; margin-top: 14px; font-size: 14px; font-weight: 700; color: #1E293B; }}
        .controls {{ display: flex; justify-content: center; gap: 8px; margin-top: 14px; flex-wrap: wrap; }}
        .btn {{ background: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 8px; padding: 7px 12px; font-size: 13px; font-weight: 600; color: #334155; cursor: pointer; transition: all 0.15s ease; }}
        .btn:hover {{ background: #E2E8F0; }}
        .btn-primary {{ background: #3B82F6; color: #ffffff; border-color: #2563EB; }}
        .btn-primary:hover {{ background: #2563EB; }}
        .speed-bar {{ display: flex; justify-content: center; align-items: center; gap: 8px; margin-top: 10px; }}
        .btn-speed {{ padding: 3px 8px; font-size: 11px; font-weight: 600; border-radius: 6px; background: #F8FAFC; border: 1px solid #E2E8F0; cursor: pointer; color: #64748B; }}
        .btn-speed.active {{ background: #3B82F6; color: #ffffff; border-color: #2563EB; }}
        .step-thumbs {{ display: flex; gap: 8px; overflow-x: auto; padding: 10px 4px 4px 4px; margin-top: 12px; }}
        .step-thumb-card {{ flex: 0 0 54px; height: 68px; background: #FFFDF9; border: 1px solid #E2E8F0; border-radius: 8px; display: flex; flex-direction: column; align-items: center; justify-content: center; cursor: pointer; transition: all 0.18s; }}
        .step-thumb-card:hover, .step-thumb-card.selected {{ border-color: #3B82F6; background: #EFF6FF; transform: translateY(-2px); }}
        .step-thumb-card svg {{ width: 38px; height: 38px; }}
        .step-thumb-label {{ font-size: 10px; font-weight: 700; color: #64748B; margin-top: 2px; }}
    </style>
    </head>
    <body>
    <div class="player-card">
        <div class="stage-box">
            <svg id="kanjiSvg" viewBox="0 0 109 109">
                <!-- Grid lines -->
                <line x1="0" y1="54.5" x2="109" y2="54.5" class="grid-line" />
                <line x1="54.5" y1="0" x2="54.5" y2="109" class="grid-line" />
                <line x1="0" y1="0" x2="109" y2="109" class="grid-subline" />
                <line x1="109" y1="0" x2="0" y2="109" class="grid-subline" />
                
                <g id="ghostGroup"></g>
                <g id="drawnGroup"></g>
                <g id="numGroup"></g>
            </svg>
        </div>

        <div class="status-badge" id="statusText">총 {total_strokes}획 중 0획</div>

        <div class="controls">
            <button class="btn" onclick="prevStroke()">◀ 이전</button>
            <button class="btn btn-primary" id="playBtn" onclick="togglePlay()">▶ 재생</button>
            <button class="btn" onclick="nextStroke()">다음 ▶</button>
            <button class="btn" onclick="resetStrokes()">🔄 다시보기</button>
        </div>

        <div class="speed-bar">
            <span style="font-size:11px; color:#94A3B8;">재생 속도:</span>
            <button class="btn-speed" id="sp05" onclick="setSpeed(0.5)">0.5x</button>
            <button class="btn-speed active" id="sp10" onclick="setSpeed(1.0)">1.0x</button>
            <button class="btn-speed" id="sp15" onclick="setSpeed(1.5)">1.5x</button>
        </div>

        <div style="margin-top:14px; font-size:12px; font-weight:700; color:#64748B;">획순 단계별 분해:</div>
        <div class="step-thumbs" id="stepThumbs"></div>
    </div>

    <script>
        const paths = {paths_js};
        const total = paths.length;
        let currentStroke = total;
        let isPlaying = false;
        let timer = null;
        let speed = 1.0;

        const ghostGroup = document.getElementById('ghostGroup');
        const drawnGroup = document.getElementById('drawnGroup');
        const numGroup = document.getElementById('numGroup');
        const statusText = document.getElementById('statusText');
        const playBtn = document.getElementById('playBtn');
        const stepThumbs = document.getElementById('stepThumbs');

        // Render ghost paths
        paths.forEach(d => {{
            const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
            p.setAttribute('d', d);
            p.setAttribute('class', 'ghost-path');
            ghostGroup.appendChild(p);
        }});

        // Render step thumbnails
        for (let i = 1; i <= total; i++) {{
            const card = document.createElement('div');
            card.className = 'step-thumb-card' + (i === total ? ' selected' : '');
            card.id = 'thumb-' + i;
            card.onclick = () => jumpToStroke(i);
            
            let svgStr = `<svg viewBox="0 0 109 109">`;
            for (let j = 0; j < i; j++) {{
                const cls = (j === i - 1) ? 'active-path' : 'done-path';
                svgStr += `<path d="${{paths[j]}}" class="${{cls}}" />`;
            }}
            svgStr += `</svg><span class="step-thumb-label">${{i}}획</span>`;
            card.innerHTML = svgStr;
            stepThumbs.appendChild(card);
        }}

        function updateUI(step) {{
            currentStroke = step;
            drawnGroup.innerHTML = '';
            numGroup.innerHTML = '';
            
            for (let i = 0; i < step; i++) {{
                const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
                p.setAttribute('d', paths[i]);
                p.setAttribute('class', i === step - 1 ? 'active-path' : 'done-path');
                drawnGroup.appendChild(p);

                // Add number at stroke start
                const len = p.getTotalLength();
                if (len > 0) {{
                    const pt = p.getPointAtLength(Math.min(7, len));
                    const txt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
                    txt.setAttribute('x', pt.x + 1.5);
                    txt.setAttribute('y', pt.y + 1.5);
                    txt.setAttribute('class', 'num-badge');
                    txt.textContent = (i + 1);
                    numGroup.appendChild(txt);
                }}
            }}

            statusText.textContent = `총 ${{total}}획 중 ${{step}}획 (${{Math.round((step / total) * 100)}}%)`;

            document.querySelectorAll('.step-thumb-card').forEach((c, idx) => {{
                if (idx + 1 === step) c.classList.add('selected');
                else c.classList.remove('selected');
            }});
        }}

        function nextStroke() {{
            pause();
            if (currentStroke < total) {{
                updateUI(currentStroke + 1);
            }}
        }}

        function prevStroke() {{
            pause();
            if (currentStroke > 0) {{
                updateUI(currentStroke - 1);
            }}
        }}

        function jumpToStroke(s) {{
            pause();
            updateUI(s);
        }}

        function resetStrokes() {{
            pause();
            updateUI(0);
        }}

        function setSpeed(s) {{
            speed = s;
            ['sp05', 'sp10', 'sp15'].forEach(id => {{
                document.getElementById(id).classList.remove('active');
            }});
            if (s === 0.5) document.getElementById('sp05').classList.add('active');
            if (s === 1.0) document.getElementById('sp10').classList.add('active');
            if (s === 1.5) document.getElementById('sp15').classList.add('active');
            if (isPlaying) {{
                clearInterval(timer);
                startLoop();
            }}
        }}

        function startLoop() {{
            const interval = 850 / speed;
            timer = setInterval(() => {{
                if (currentStroke < total) {{
                    updateUI(currentStroke + 1);
                }} else {{
                    pause();
                }}
            }}, interval);
        }}

        function togglePlay() {{
            if (isPlaying) {{
                pause();
            }} else {{
                if (currentStroke >= total) {{
                    updateUI(0);
                }}
                isPlaying = true;
                playBtn.innerHTML = '⏸ 정지';
                playBtn.style.background = '#F59E0B';
                playBtn.style.borderColor = '#D97706';
                startLoop();
            }}
        }}

        function pause() {{
            isPlaying = false;
            clearInterval(timer);
            playBtn.innerHTML = '▶ 재생';
            playBtn.style.background = '#3B82F6';
            playBtn.style.borderColor = '#2563EB';
        }}

        // Initially show complete character
        updateUI(total);
    </script>
    </body>
    </html>
    """
    return html

# ------------------------------------------------------------------------------
# 4. Streamlit UI 페이지 레이아웃 및 스타일
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="한자노트 (Kanji Note) - 일본어 한자 통합 사전",
    page_icon="🎌",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern Mobile-Friendly Aesthetic
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700&family=Noto+Sans+JP:wght@400;500;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Noto Sans KR', 'Noto Sans JP', sans-serif;
    }
    
    /* Top Brand Header */
    .app-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 2px;
    }
    .brand-title {
        font-size: 26px;
        font-weight: 800;
        color: #1E293B;
        letter-spacing: -0.5px;
    }
    .brand-tagline {
        font-size: 13px;
        color: #64748B;
        margin-bottom: 16px;
    }
    
    /* Kanji Card Styling */
    .kanji-hero-card {
        background: linear-gradient(135deg, #F8FAFC 0%, #FFFFFF 100%);
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 24px 20px;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
        margin-bottom: 16px;
    }
    .kanji-glyph-large {
        font-size: 78px;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.1;
        font-family: 'Noto Sans JP', 'Noto Sans KR', serif;
        text-align: center;
    }
    .korean-full-badge {
        font-size: 22px;
        font-weight: 700;
        color: #2563EB;
        text-align: center;
        margin-top: 4px;
    }
    
    /* Badges */
    .badge-pill {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 9999px;
        font-size: 12px;
        font-weight: 600;
        margin: 2px 4px;
    }
    .badge-jlpt { background: #EEF2FF; color: #4F46E5; border: 1px solid #C7D2FE; }
    .badge-strokes { background: #FEF3C7; color: #B45309; border: 1px solid #FDE68A; }
    .badge-onyomi { background: #FCE7F3; color: #BE185D; border: 1px solid #FBCFE8; }
    .badge-kunyomi { background: #ECFDF5; color: #047857; border: 1px solid #A7F3D0; }
    
    /* Result Item Card */
    .result-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 10px;
        transition: all 0.2s ease;
        box-shadow: 0 2px 6px rgba(0,0,0,0.02);
    }
    .result-card:hover {
        border-color: #93C5FD;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.08);
    }
    .result-char {
        font-size: 32px;
        font-weight: 700;
        color: #1E293B;
        font-family: 'Noto Sans JP', serif;
    }
    
    /* Quick chip buttons */
    .quick-chip {
        display: inline-block;
        background: #F1F5F9;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 4px 10px;
        font-size: 12px;
        color: #334155;
        margin: 2px;
        text-decoration: none;
    }
</style>
""", unsafe_allow_html=True)

# Session State 초기화
if "current_view" not in st.session_state:
    st.session_state.current_view = "search"
if "selected_kanji_id" not in st.session_state:
    st.session_state.selected_kanji_id = None
if "previous_view" not in st.session_state:
    st.session_state.previous_view = "search"
if "search_query_input" not in st.session_state:
    st.session_state.search_query_input = ""
if "search_input_key" not in st.session_state:
    st.session_state.search_input_key = 0
if "browse_jlpt_choice" not in st.session_state:
    st.session_state.browse_jlpt_choice = "전체"
if "browse_stroke_sort" not in st.session_state:
    st.session_state.browse_stroke_sort = "획수 적은 순"
if "active_jlpt_level" not in st.session_state:
    st.session_state.active_jlpt_level = "N5"
if "detail_nav_list" not in st.session_state:
    st.session_state.detail_nav_list = []

QUICK_RECOMMENDATIONS = {
    "N5": [("水", "물 수"), ("生", "날 생"), ("日", "날 일"), ("月", "달 월")],
    "N4": [("春", "봄 춘"), ("海", "바다 해"), ("空", "빌 공"), ("心", "마음 심")],
    "N3": [("愛", "사랑 애"), ("夢", "꿈 몽"), ("感", "느낄 감"), ("晴", "갤 청")],
    "N2": [("経", "지날 경"), ("規", "법 규"), ("観", "볼 관"), ("術", "재주 술")],
    "N1": [("魅", "도깨비 매"), ("潔", "깨끗할 결"), ("鑑", "거울 감"), ("顕", "나타날 현")],
}

def set_active_jlpt_level(jlpt_level):
    if jlpt_level in ("N5", "N4", "N3", "N2", "N1"):
        st.session_state.active_jlpt_level = jlpt_level

def get_quick_recommendations(jlpt_level):
    level = jlpt_level if jlpt_level in QUICK_RECOMMENDATIONS else "N5"
    curated = QUICK_RECOMMENDATIONS[level]
    conn = get_db()
    cursor = conn.cursor()
    chars = [c for c, _ in curated]
    placeholders = ",".join("?" for _ in chars)
    cursor.execute(
        f"SELECT character, korean_full FROM kanji WHERE jlpt = ? AND character IN ({placeholders})",
        (level, *chars),
    )
    found = {row["character"]: row["korean_full"] for row in cursor.fetchall()}
    items = [(c, found[c]) for c, _ in curated if c in found]
    if len(items) < 4:
        cursor.execute(
            "SELECT character, korean_full FROM kanji WHERE jlpt = ? ORDER BY strokes ASC, id ASC LIMIT 4",
            (level,),
        )
        for row in cursor.fetchall():
            if all(existing[0] != row["character"] for existing in items):
                items.append((row["character"], row["korean_full"]))
            if len(items) == 4:
                break
    conn.close()
    return items[:4]

def view_kanji_detail(kanji_id, from_view=None, nav_items=None):
    st.session_state.selected_kanji_id = kanji_id
    kanji_meta = get_kanji_by_id(kanji_id)
    if kanji_meta:
        set_active_jlpt_level(kanji_meta.get("jlpt"))
    if nav_items is not None:
        st.session_state.detail_nav_list = [
            {
                "id": item["id"],
                "character": item["character"],
                "korean_full": item["korean_full"],
            }
            for item in nav_items
        ]
    elif st.session_state.current_view != "detail":
        st.session_state.detail_nav_list = []
    if from_view:
        st.session_state.previous_view = from_view
    elif st.session_state.current_view != "detail":
        st.session_state.previous_view = st.session_state.current_view
    st.session_state.current_view = "detail"

def go_back_to_previous():
    prev = st.session_state.get("previous_view", "search")
    if prev == "detail":
        prev = "search"
    st.session_state.current_view = prev
    st.session_state.selected_kanji_id = None
    st.session_state.detail_nav_list = []

# ------------------------------------------------------------------------------
# 5. 사이드바 (Navigation & Filters)
# ------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🎌 한자노트 (Kanji Note)")
    st.markdown("<p style='font-size:12px; color:#64748B;'>일본어 한자 통합 사전 & 획순 학습</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    menu_options = ["🔍 통합 검색", "⭐ 즐겨찾기", "🕒 최근 검색 기록", "📖 급수별 단어장"]
    view_to_menu = {
        "search": "🔍 통합 검색",
        "favorites": "⭐ 즐겨찾기",
        "history": "🕒 최근 검색 기록",
        "browse": "📖 급수별 단어장",
    }
    menu_to_view = {v: k for k, v in view_to_menu.items()}
    active_screen = st.session_state.current_view if st.session_state.current_view != "detail" else st.session_state.get("previous_view", "search")

    if "nav_radio" not in st.session_state or st.session_state.nav_radio not in menu_options:
        st.session_state.nav_radio = view_to_menu.get(active_screen, "🔍 통합 검색")

    def on_nav_change():
        selected_view = menu_to_view.get(st.session_state.nav_radio, "search")
        st.session_state.current_view = selected_view
        st.session_state.selected_kanji_id = None
        st.session_state.previous_view = selected_view

    menu = st.radio(
        "메뉴 선택",
        menu_options,
        key="nav_radio",
        on_change=on_nav_change,
    )

    selected_view = menu_to_view.get(menu, "search")
    if st.session_state.current_view != "detail" and selected_view != st.session_state.current_view:
        st.session_state.current_view = selected_view
        st.session_state.selected_kanji_id = None
        st.session_state.previous_view = selected_view
        st.rerun()

    st.markdown("---")
    
    # DB 통계
    visitor_uid = get_visitor_uid()
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM kanji")
    total_k = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM favorites WHERE user_id = ?", (visitor_uid,))
    total_fav = c.fetchone()[0]
    conn.close()
    
    st.markdown(f"""
    <div style="font-size: 12px; color: #64748B; background: #F8FAFC; padding: 12px; border-radius: 8px; border: 1px solid #E2E8F0;">
        <b>📊 학습 통계</b><br>
        • 수록 한자: <b>{total_k}자</b><br>
        • 즐겨찾기 보관: <b>{total_fav}자</b><br>
        • 획순 애니메이션 지원: <b>100%</b>
    </div>
    """, unsafe_allow_html=True)
    sync_visitor_cookie()

# ------------------------------------------------------------------------------
# 6. 화면별 렌더링 로직
# ------------------------------------------------------------------------------

# [상세 화면]
if st.session_state.current_view == "detail" and st.session_state.selected_kanji_id:
    k = get_kanji_by_id(st.session_state.selected_kanji_id)
    if not k:
        st.error("해당 한자 정보를 찾을 수 없습니다.")
        if st.button("← 검색 화면으로 돌아가기"):
            go_back_to_search()
            st.rerun()
    else:
        # Top Navigation
        col_back, col_fav = st.columns([4, 1])
        with col_back:
            back_label = "← 목록으로 돌아가기 (단어장)" if st.session_state.get("previous_view") == "browse" else (
                "← 목록으로 돌아가기 (즐겨찾기)" if st.session_state.get("previous_view") == "favorites" else "← 목록으로 돌아가기"
            )
            if st.button(back_label, key="btn_back_detail"):
                go_back_to_previous()
                st.rerun()
        with col_fav:
            fav_now = is_favorite(k['id'])
            fav_label = "🌟 보관됨" if fav_now else "⭐ 즐겨찾기"
            if st.button(fav_label, key="btn_toggle_fav", help="즐겨찾기에 저장하거나 해제합니다."):
                new_status = toggle_favorite(k['id'])
                if new_status:
                    st.toast(f"'{k['character']}' 한자를 즐겨찾기에 추가했습니다! ⭐")
                else:
                    st.toast(f"'{k['character']}' 한자를 즐겨찾기에서 해제했습니다.")
                st.rerun()

        # Previous / Next Kanji Navigation within the current list
        nav_list = st.session_state.get("detail_nav_list", [])
        nav_idx = next((i for i, item in enumerate(nav_list) if item["id"] == k["id"]), -1)
        if nav_idx != -1 and len(nav_list) > 1:
            prev_item = nav_list[nav_idx - 1] if nav_idx > 0 else None
            next_item = nav_list[nav_idx + 1] if nav_idx < len(nav_list) - 1 else None
            col_prev, col_pos, col_next = st.columns([2, 1, 2])
            with col_prev:
                prev_label = f"◀ 이전: {prev_item['character']} ({prev_item['korean_full']})" if prev_item else "◀ 이전 한자 없음"
                if st.button(prev_label, key=f"btn_prev_kanji_{k['id']}", disabled=prev_item is None, use_container_width=True):
                    view_kanji_detail(prev_item["id"], from_view=st.session_state.get("previous_view"), nav_items=nav_list)
                    st.rerun()
            with col_pos:
                st.markdown(
                    f"<div style='text-align: center; padding-top: 8px; font-size: 13px; font-weight: 600; color: #64748B;'>{nav_idx + 1} / {len(nav_list)}</div>",
                    unsafe_allow_html=True,
                )
            with col_next:
                next_label = f"다음: {next_item['character']} ({next_item['korean_full']}) ▶" if next_item else "다음 한자 없음 ▶"
                if st.button(next_label, key=f"btn_next_kanji_{k['id']}", disabled=next_item is None, use_container_width=True):
                    view_kanji_detail(next_item["id"], from_view=st.session_state.get("previous_view"), nav_items=nav_list)
                    st.rerun()

        # Kanji Hero Section
        st.markdown(f"""
        <div class="kanji-hero-card">
            <div class="kanji-glyph-large">{k['character']}</div>
            <div class="korean-full-badge">{k['korean_full']}</div>
            <div style="text-align: center; margin-top: 8px;">
                <span class="badge-pill badge-jlpt">JLPT {k['jlpt']}</span>
                <span class="badge-pill badge-strokes">총 {k['strokes']}획</span>
            </div>
            <div style="margin-top: 14px; text-align: center; font-size: 14px; color: #475569;">
                <b>일본어 주요 의미:</b> {k['japanese_meaning']}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Pronunciation Cards (音読み & 訓読み)
        c_on, c_kun = st.columns(2)
        with c_on:
            st.markdown(f"""
            <div style="background: #FFF5F7; border: 1px solid #FBCFE8; border-radius: 12px; padding: 14px; text-align: center; height: 100%;">
                <span class="badge-pill badge-onyomi">音読み (음독)</span>
                <div style="font-size: 20px; font-weight: 700; color: #9D174D; margin-top: 6px;">{k['onyomi']}</div>
            </div>
            """, unsafe_allow_html=True)
        with c_kun:
            st.markdown(f"""
            <div style="background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 12px; padding: 14px; text-align: center; height: 100%;">
                <span class="badge-pill badge-kunyomi">訓読み (훈독)</span>
                <div style="font-size: 20px; font-weight: 700; color: #065F46; margin-top: 6px;">{k['kunyomi'] if k['kunyomi'] else '-'}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # Tabs: 획순 학습 & 예시 단어
        tab_stroke, tab_words = st.tabs(["🖌️ 획순 학습 (Stroke Order)", "📖 일본어 예시 단어"])
        
        with tab_stroke:
            st.markdown(f"**'{k['character']}'의 획순 애니메이션 및 단계별 필기 순서** (총 {k['strokes']}획)")
            stroke_html = generate_stroke_player_html(k['character'], k['stroke_paths'])
            st.components.v1.html(stroke_html, height=520, scrolling=False)
            st.caption("💡 상단 '재생' 버튼을 눌러 순서대로 확인하거나, 하단 단계별 획을 직접 클릭해 볼 수 있습니다.")

        with tab_words:
            st.markdown(f"**'{k['character']}'이(가) 사용된 주요 일본어 단어 ({len(k.get('examples', []))}개)**")
            if k.get('examples'):
                for ex in k['examples']:
                    type_color = "#BE185D" if ex['reading_type'] == "음독" else "#047857"
                    type_bg = "#FCE7F3" if ex['reading_type'] == "음독" else "#ECFDF5"
                    st.markdown(f"""
                    <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px 16px; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <span style="font-size: 20px; font-weight: 700; color: #1E293B;">{ex['word']}</span>
                            <span style="font-size: 14px; color: #64748B; margin-left: 8px;">({ex['reading']})</span>
                            <div style="font-size: 14px; color: #334155; margin-top: 2px;">{ex['meaning']}</div>
                        </div>
                        <div>
                            <span style="font-size: 11px; font-weight: 600; padding: 3px 8px; border-radius: 6px; background: {type_bg}; color: {type_color};">
                                {ex['reading_type']}
                            </span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("등록된 예시 단어가 없습니다.")

# [통합 검색 화면]
elif st.session_state.current_view == "search":
    st.markdown("""
    <div class="app-brand">
        <span style="font-size: 32px;">🎌</span>
        <div>
            <div class="brand-title">한자노트 (Kanji Note)</div>
            <div class="brand-tagline">일본어 한자, 한국어 뜻, 음독·훈독 통합 검색 사전</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Search Bar & Input
    query = st.text_input(
        "한자, 한국어 뜻/훈음, 일본어 발음(히라가나/가타카나) 검색",
        value=st.session_state.search_query_input,
        placeholder="예: 水, 물, みず, スイ, すい, 날 생, 학생 등 입력",
        key=f"search_input_{st.session_state.search_input_key}"
    )

    stripped_query = query.strip()
    results = []
    if stripped_query:
        add_search_history(stripped_query)
        results = search_kanji(stripped_query)
        if results:
            set_active_jlpt_level(results[0].get("jlpt"))

    # Quick search suggestions (사용자 급수에 맞춘 추천 한자 4개 표시)
    active_level = st.session_state.get("active_jlpt_level", "N5")
    st.markdown(
        f"<span style='font-size: 13px; color: #475569; font-weight: 600;'>⚡ 빠른 검색 추천 (JLPT {active_level} 맞춤):</span>",
        unsafe_allow_html=True,
    )
    quick_items = get_quick_recommendations(active_level)
    chip_cols = st.columns(4)
    for idx, (char, hun) in enumerate(quick_items):
        with chip_cols[idx]:
            if st.button(f"{char} ({hun})", key=f"quick_chip_{active_level}_{idx}", use_container_width=True):
                st.session_state.search_query_input = char
                st.session_state.search_input_key += 1
                st.session_state.current_view = "search"
                st.session_state.selected_kanji_id = None
                st.rerun()

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # Search Execution
    if stripped_query:
        
        st.markdown(f"**'{query}'** 검색 결과: **총 {len(results)}건**")
        
        if not results:
            st.markdown(f"""
            <div style="background: #F8FAFC; border: 1px dashed #CBD5E1; border-radius: 14px; padding: 32px 20px; text-align: center; margin-top: 16px;">
                <div style="font-size: 36px; margin-bottom: 8px;">🔍</div>
                <div style="font-size: 16px; font-weight: 700; color: #334155;">검색 결과가 없습니다.</div>
                <div style="font-size: 13px; color: #64748B; margin-top: 6px; line-height: 1.6;">
                    • 한자 문자 (예: 水, 生, 日)<br>
                    • 한국어 훈음 또는 뜻 (예: 물, 날 생, 배우다)<br>
                    • 일본어 발음 (예: みず, スイ, すい)<br>
                    정확한 키워드로 다시 검색해 보세요.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            for item in results:
                c1, c2, c3 = st.columns([1.2, 4, 1.5])
                with c1:
                    st.markdown(
                        f'<div style="text-align: center; background: #F8FAFC; border-radius: 10px; border: 1px solid #E2E8F0; padding: 6px;">'
                        f'<span class="result-char">{item["character"]}</span>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                with c2:
                    reason_html = ""
                    if item.get('match_reason'):
                        m_type = item.get('match_type', '')
                        if m_type == 'exact_char':
                            bg, fg, ic = "#EFF6FF", "#1D4ED8", "🎯"
                        elif m_type in ['exact_korean', 'partial_korean']:
                            bg, fg, ic = "#F0FDF4", "#15803D", "🇰🇷"
                        elif m_type == 'reading':
                            bg, fg, ic = "#FDF2F8", "#BE185D", "🇯🇵"
                        else:  # example_word
                            bg, fg, ic = "#FEF3C7", "#92400E", "💡"
                        
                        reason_html = (
                            f'<div style="margin: 4px 0 3px 0;">'
                            f'<span style="display: inline-block; background: {bg}; border: 1px solid {fg}40; border-radius: 6px; padding: 2px 8px; font-size: 11px; font-weight: 600; color: {fg};">'
                            f'<span style="margin-right: 4px;">{ic}</span><span>{item["match_reason"]}</span>'
                            f'</span></div>'
                        )
                        
                    card_html = (
                        f'<div>'
                        f'<span style="font-size: 17px; font-weight: 700; color: #1E293B;">{item["korean_full"]}</span>'
                        f'<span class="badge-pill badge-jlpt">JLPT {item["jlpt"]}</span>'
                        f'<span class="badge-pill badge-strokes">{item["strokes"]}획</span>'
                        f'{reason_html}'
                        f'<div style="font-size: 12px; color: #64748B; margin-top: 3px;">'
                        f'<span style="color:#BE185D; font-weight:600;">음:</span> {item["onyomi"]} &nbsp;|&nbsp; '
                        f'<span style="color:#047857; font-weight:600;">훈:</span> {item["kunyomi"] if item["kunyomi"] else "-"}'
                        f'</div>'
                        f'<div style="font-size: 12px; color: #475569; margin-top: 2px;">'
                        f'<b>뜻:</b> {item["japanese_meaning"]}'
                        f'</div>'
                        f'</div>'
                    )
                    st.markdown(card_html, unsafe_allow_html=True)
                with c3:
                    if st.button("상세보기 ➔", key=f"btn_detail_{item['id']}"):
                        view_kanji_detail(item['id'], from_view="search", nav_items=results)
                        st.rerun()
                st.markdown("<hr style='margin: 8px 0; border: 0; border-top: 1px solid #F1F5F9;'>", unsafe_allow_html=True)

    else:
        # Initial Landing view
        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        
        # Today's Featured Kanji
        all_k = get_all_kanji()
        if all_k:
            # Deterministic daily or featured kanji (e.g. 水)
            feat = next((x for x in all_k if x['character'] == '水'), all_k[0])
            st.markdown("#### 🌟 오늘의 추천 한자")
            col_f1, col_f2 = st.columns([1, 2.5])
            with col_f1:
                st.markdown(f"""
                <div style="text-align: center; background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 14px; padding: 14px;">
                    <span style="font-size: 48px; font-weight: 700; color: #1D4ED8; font-family: 'Noto Sans JP', serif;">{feat['character']}</span>
                    <div style="font-size: 15px; font-weight: 700; color: #2563EB; margin-top: 2px;">{feat['korean_full']}</div>
                </div>
                """, unsafe_allow_html=True)
            with col_f2:
                st.markdown(f"""
                <div style="padding-left: 6px;">
                    <div style="font-size: 14px; color: #334155; margin-bottom: 4px;"><b>일본어 의미:</b> {feat['japanese_meaning']}</div>
                    <div style="font-size: 13px; color: #64748B;"><b>음독:</b> {feat['onyomi']} &nbsp;|&nbsp; <b>훈독:</b> {feat['kunyomi']}</div>
                    <div style="font-size: 12px; color: #64748B; margin-top: 4px;">총 {feat['strokes']}획 • JLPT {feat['jlpt']}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("추천 한자 자세히 보기", key="btn_feat_detail"):
                    view_kanji_detail(feat['id'])
                    st.rerun()
                    
        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
        
        # Frequently searched core Kanji Grid
        st.markdown("#### 📚 기초 필수 한자 모음 (N5)")
        n5_list = [k for k in all_k if k['jlpt'] == 'N5'][:12]
        cols = st.columns(4)
        for i, item in enumerate(n5_list):
            with cols[i % 4]:
                st.markdown(f"""
                <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 10px; text-align: center; margin-bottom: 8px;">
                    <div style="font-size: 26px; font-weight: 700; color: #1E293B;">{item['character']}</div>
                    <div style="font-size: 12px; font-weight: 600; color: #2563EB;">{item['korean_full']}</div>
                    <div style="font-size: 10px; color: #64748B;">{item['onyomi']} / {item['kunyomi']}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("보기", key=f"btn_grid_{item['id']}"):
                    view_kanji_detail(item['id'], from_view="search", nav_items=n5_list)
                    st.rerun()

# [즐겨찾기 화면]
elif st.session_state.current_view == "favorites":
    st.markdown("### ⭐ 나의 즐겨찾기 한자")
    st.markdown("<p style='font-size: 13px; color: #64748B;'>복습하고 싶은 저장된 한자들을 모아서 확인합니다.</p>", unsafe_allow_html=True)
    
    favs = get_favorites()
    if not favs:
        st.markdown("""
        <div style="background: #F8FAFC; border: 1px dashed #CBD5E1; border-radius: 14px; padding: 40px 20px; text-align: center; margin-top: 20px;">
            <div style="font-size: 40px; margin-bottom: 8px;">⭐</div>
            <div style="font-size: 16px; font-weight: 700; color: #334155;">즐겨찾기한 한자가 없습니다.</div>
            <div style="font-size: 13px; color: #64748B; margin-top: 6px;">
                한자 상세 화면에서 별표(⭐)를 눌러 즐겨찾기에 등록해 보세요.
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🔍 한자 검색하러 가기"):
            st.session_state.current_view = "search"
            st.session_state.nav_radio = "🔍 통합 검색"
            st.rerun()
    else:
        st.markdown(f"총 **{len(favs)}자**의 한자가 저장되어 있습니다.")
        for item in favs:
            c1, c2, c3, c4 = st.columns([1.2, 3.5, 1.2, 1.2])
            with c1:
                st.markdown(f"""
                <div style="text-align: center; background: #FFFBEB; border-radius: 10px; border: 1px solid #FDE68A; padding: 6px;">
                    <span style="font-size: 30px; font-weight: 700; color: #B45309;">{item['character']}</span>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                st.markdown(f"""
                <div>
                    <span style="font-size: 16px; font-weight: 700; color: #1E293B;">{item['korean_full']}</span>
                    <span class="badge-pill badge-jlpt">JLPT {item['jlpt']}</span>
                    <span class="badge-pill badge-strokes">{item['strokes']}획</span>
                    <div style="font-size: 12px; color: #64748B; margin-top: 2px;">
                        음: {item['onyomi']} | 훈: {item['kunyomi']}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with c3:
                if st.button("학습하기", key=f"fav_view_{item['id']}"):
                    view_kanji_detail(item['id'], from_view="favorites", nav_items=favs)
                    st.rerun()
            with c4:
                if st.button("삭제", key=f"fav_del_{item['id']}"):
                    toggle_favorite(item['id'])
                    st.toast(f"'{item['character']}' 한자를 즐겨찾기에서 제거했습니다.")
                    st.rerun()
            st.markdown("<hr style='margin: 6px 0; border: 0; border-top: 1px solid #F1F5F9;'>", unsafe_allow_html=True)

# [최근 검색 기록 화면]
elif st.session_state.current_view == "history":
    st.markdown("### 🕒 최근 검색 기록")
    st.markdown("<p style='font-size: 13px; color: #64748B;'>최근에 검색했던 키워드 목록입니다.</p>", unsafe_allow_html=True)
    
    history = get_search_history(20)
    
    if not history:
        st.markdown("""
        <div style="background: #F8FAFC; border: 1px dashed #CBD5E1; border-radius: 14px; padding: 40px 20px; text-align: center; margin-top: 20px;">
            <div style="font-size: 40px; margin-bottom: 8px;">🕒</div>
            <div style="font-size: 16px; font-weight: 700; color: #334155;">최근 검색 기록이 없습니다.</div>
            <div style="font-size: 13px; color: #64748B; margin-top: 6px;">
                검색창에서 원하는 한자나 뜻을 검색해 보세요.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        col_count, col_clear = st.columns([3, 1])
        with col_count:
            st.markdown(f"최근 검색어 **{len(history)}건**")
        with col_clear:
            if st.button("전체 기록 삭제", key="btn_clear_history"):
                clear_all_search_history()
                st.toast("모든 검색 기록을 삭제했습니다.")
                st.rerun()
                
        for h in history:
            ch1, ch2, ch3 = st.columns([4, 1.5, 1])
            with ch1:
                st.markdown(f"**{h['query']}** <span style='font-size:11px; color:#94A3B8;'>({h['created_at']})</span>", unsafe_allow_html=True)
            with ch2:
                if st.button("다시 검색", key=f"re_search_{h['id']}"):
                    st.session_state.search_query_input = h['query']
                    st.session_state.search_input_key += 1
                    st.session_state.current_view = "search"
                    st.session_state.nav_radio = "🔍 통합 검색"
                    st.rerun()
            with ch3:
                if st.button("✕", key=f"del_h_{h['id']}", help="기록 삭제"):
                    delete_search_history_item(h['id'])
                    st.rerun()
            st.markdown("<hr style='margin: 4px 0; border: 0; border-top: 1px solid #F1F5F9;'>", unsafe_allow_html=True)

# [급수별 단어장 화면]
elif st.session_state.current_view == "browse":
    st.markdown("### 📖 급수별 단어장")
    st.markdown("<p style='font-size: 13px; color: #64748B;'>JLPT 급수별 또는 획수별로 한자를 체계적으로 학습해 보세요.</p>", unsafe_allow_html=True)
    
    jlpt_options = ["전체", "N5", "N4", "N3", "N2", "N1"]
    sort_options = ["획수 적은 순", "획수 많은 순", "한자 가나다순"]

    if "browse_jlpt_selectbox" not in st.session_state or st.session_state.browse_jlpt_selectbox not in jlpt_options:
        saved_jlpt = st.session_state.get("browse_jlpt_choice", "전체")
        st.session_state.browse_jlpt_selectbox = saved_jlpt if saved_jlpt in jlpt_options else "전체"

    if "browse_sort_selectbox" not in st.session_state or st.session_state.browse_sort_selectbox not in sort_options:
        saved_sort = st.session_state.get("browse_stroke_sort", "획수 적은 순")
        st.session_state.browse_sort_selectbox = saved_sort if saved_sort in sort_options else "획수 적은 순"

    def on_browse_jlpt_change():
        choice = st.session_state.browse_jlpt_selectbox
        st.session_state.browse_jlpt_choice = choice
        set_active_jlpt_level(choice)

    def on_browse_sort_change():
        st.session_state.browse_stroke_sort = st.session_state.browse_sort_selectbox

    col_filter1, col_filter2 = st.columns(2)
    with col_filter1:
        jlpt_choice = st.selectbox(
            "JLPT 급수 필터",
            jlpt_options,
            key="browse_jlpt_selectbox",
            on_change=on_browse_jlpt_change,
        )
        st.session_state.browse_jlpt_choice = jlpt_choice
        set_active_jlpt_level(jlpt_choice)
    with col_filter2:
        stroke_sort = st.selectbox(
            "정렬 순서",
            sort_options,
            key="browse_sort_selectbox",
            on_change=on_browse_sort_change,
        )
        st.session_state.browse_stroke_sort = stroke_sort
        
    kanji_list = get_all_kanji(jlpt_choice)
    if stroke_sort == "획수 적은 순":
        kanji_list = sorted(kanji_list, key=lambda x: (x['strokes'], x['character']))
    elif stroke_sort == "획수 많은 순":
        kanji_list = sorted(kanji_list, key=lambda x: (-x['strokes'], x['character']))
    else:
        kanji_list = sorted(kanji_list, key=lambda x: x['korean_full'])
        
    st.markdown(f"목록: **총 {len(kanji_list)}자**")
    
    cols = st.columns(3)
    for idx, item in enumerate(kanji_list):
        with cols[idx % 3]:
            st.markdown(f"""
            <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 12px; text-align: center; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.02);">
                <div style="font-size: 32px; font-weight: 700; color: #1E293B; font-family: 'Noto Sans JP', serif;">{item['character']}</div>
                <div style="font-size: 14px; font-weight: 700; color: #2563EB; margin: 2px 0;">{item['korean_full']}</div>
                <div style="font-size: 11px; color: #64748B;">{item['onyomi']} / {item['kunyomi'] if item['kunyomi'] else '-'}</div>
                <div style="margin-top: 6px;">
                    <span class="badge-pill badge-jlpt">{item['jlpt']}</span>
                    <span class="badge-pill badge-strokes">{item['strokes']}획</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("상세보기", key=f"browse_btn_{item['id']}"):
                view_kanji_detail(item['id'], from_view="browse", nav_items=kanji_list)
                st.rerun()

