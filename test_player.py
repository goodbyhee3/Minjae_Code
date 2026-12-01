import json

# Test stroke component generation
def render_stroke_player(char, stroke_paths):
    if not stroke_paths or len(stroke_paths) == 0:
        return "<div style='padding:20px; text-align:center; color:#888;'>획순 데이터가 없습니다.</div>"
    
    total_strokes = len(stroke_paths)
    paths_json = json.dumps(stroke_paths)
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
        body {{ background: transparent; display: flex; flex-direction: column; align-items: center; padding: 10px; }}
        .player-container {{ background: #ffffff; border-radius: 16px; box-shadow: 0 4px 20px rgba(0,0,0,0.06); border: 1px solid #E2E8F0; padding: 20px; max-width: 480px; width: 100%; }}
        .stage-box {{ position: relative; width: 240px; height: 240px; margin: 0 auto; background: #FFFDF9; border: 2px solid #CBD5E1; border-radius: 12px; overflow: hidden; }}
        .grid-line {{ stroke: #E2E8F0; stroke-width: 1; stroke-dasharray: 4 4; }}
        svg {{ width: 100%; height: 100%; }}
        .ghost-path {{ fill: none; stroke: #E2E8F0; stroke-width: 4; stroke-linecap: round; stroke-linejoin: round; }}
        .done-path {{ fill: none; stroke: #1E293B; stroke-width: 4.5; stroke-linecap: round; stroke-linejoin: round; }}
        .active-path {{ fill: none; stroke: #E11D48; stroke-width: 5; stroke-linecap: round; stroke-linejoin: round; }}
        .num-badge {{ font-size: 8px; fill: #64748B; font-weight: bold; font-family: sans-serif; }}
        .status-badge {{ text-align: center; margin-top: 14px; font-size: 14px; font-weight: 600; color: #334155; }}
        .controls {{ display: flex; justify-content: center; gap: 8px; margin-top: 14px; flex-wrap: wrap; }}
        .btn {{ background: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 8px; padding: 7px 13px; font-size: 13px; font-weight: 600; color: #334155; cursor: pointer; transition: all 0.15s ease; }}
        .btn:hover {{ background: #E2E8F0; }}
        .btn-primary {{ background: #3B82F6; color: #fff; border-color: #2563EB; }}
        .btn-primary:hover {{ background: #2563EB; }}
        .speed-group {{ display: flex; justify-content: center; gap: 6px; margin-top: 10px; }}
        .btn-speed {{ padding: 3px 8px; font-size: 11px; border-radius: 6px; background: #F8FAFC; border: 1px solid #E2E8F0; cursor: pointer; color: #64748B; }}
        .btn-speed.active {{ background: #3B82F6; color: #fff; border-color: #2563EB; }}
        .step-thumbs {{ display: flex; gap: 8px; overflow-x: auto; padding: 12px 4px 4px 4px; margin-top: 14px; }}
        .step-thumb-card {{ flex: 0 0 60px; height: 75px; background: #FFFDF9; border: 1px solid #E2E8F0; border-radius: 8px; display: flex; flex-direction: column; align-items: center; justify-content: center; cursor: pointer; transition: all 0.2s; }}
        .step-thumb-card:hover, .step-thumb-card.selected {{ border-color: #3B82F6; background: #EFF6FF; transform: translateY(-2px); }}
        .step-thumb-card svg {{ width: 44px; height: 44px; }}
        .step-thumb-label {{ font-size: 10px; font-weight: 600; color: #64748B; margin-top: 2px; }}
    </style>
    </head>
    <body>
    <div class="player-container">
        <div class="stage-box">
            <svg id="kanjiSvg" viewBox="0 0 109 109">
                <!-- Practice cross grid -->
                <line x1="0" y1="54.5" x2="109" y2="54.5" class="grid-line" />
                <line x1="54.5" y1="0" x2="54.5" y2="109" class="grid-line" />
                <line x1="0" y1="0" x2="109" y2="109" class="grid-line" stroke="#F1F5F9" />
                <line x1="109" y1="0" x2="0" y2="109" class="grid-line" stroke="#F1F5F9" />
                
                <!-- Ghost outlines -->
                <g id="ghostGroup"></g>
                <!-- Rendered / Animated strokes -->
                <g id="drawnGroup"></g>
                <!-- Stroke numbers -->
                <g id="numGroup"></g>
            </svg>
        </div>

        <div class="status-badge" id="statusText">총 {total_strokes}획 중 0획</div>

        <div class="controls">
            <button class="btn" onclick="prevStroke()">◀ 이전</button>
            <button class="btn btn-primary" id="playBtn" onclick="togglePlay()">▶ 자동 재생</button>
            <button class="btn" onclick="nextStroke()">다음 ▶</button>
            <button class="btn" onclick="resetStrokes()">🔄 다시보기</button>
        </div>

        <div class="speed-group">
            <span style="font-size:11px; color:#94A3B8; align-self:center;">재생 속도:</span>
            <button class="btn-speed" id="sp05" onclick="setSpeed(0.5)">0.5x</button>
            <button class="btn-speed active" id="sp10" onclick="setSpeed(1.0)">1.0x</button>
            <button class="btn-speed" id="sp15" onclick="setSpeed(1.5)">1.5x</button>
        </div>

        <div style="margin-top:14px; font-size:12px; font-weight:600; color:#64748B; text-align:left;">획순 단계별 분해:</div>
        <div class="step-thumbs" id="stepThumbs"></div>
    </div>

    <script>
        const paths = {paths_json};
        const total = paths.length;
        let currentStroke = 0;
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
            card.className = 'step-thumb-card' + (i === 1 ? ' selected' : '');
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
                    const pt = p.getPointAtLength(Math.min(8, len));
                    const txt = document.createElementNS('http://www.w3.org/2000/svg', 'text');
                    txt.setAttribute('x', pt.x + 2);
                    txt.setAttribute('y', pt.y + 2);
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
            const interval = 800 / speed;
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
                playBtn.innerHTML = '⏸ 일시정지';
                playBtn.style.background = '#F59E0B';
                playBtn.style.borderColor = '#D97706';
                startLoop();
            }}
        }}

        function pause() {{
            isPlaying = false;
            clearInterval(timer);
            playBtn.innerHTML = '▶ 자동 재생';
            playBtn.style.background = '#3B82F6';
            playBtn.style.borderColor = '#2563EB';
        }}

        // Initial setup: show all completed or first stroke
        updateUI(total);
    </script>
    </body>
    </html>
    """
    return html

print("Stroke renderer code ready!")
