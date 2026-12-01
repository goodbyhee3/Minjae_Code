import urllib.request
import json
import re

chars = [
    '水', '生', '日', '月', '火', '木', '金', '土', '山', '川', 
    '学', '校', '先', '年', '人', '大', '中', '小', '本', '車', 
    '電', '話', '語', '食', '飲', '見', '聞', '行', '来', '書', 
    '読', '友', '花', '雨', '空', '白', '青', '赤', '黒', '道', 
    '家', '名', '手', '目', '耳', '口', '心', '愛', '恋', '夢', 
    '幸', '和', '晴'
]

strokes_dict = {}
headers = {'User-Agent': 'Mozilla/5.0'}

for c in chars:
    code = f'{ord(c):05x}'
    url = f'https://raw.githubusercontent.com/KanjiVG/kanjivg/master/kanji/{code}.svg'
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=5) as resp:
            svg_text = resp.read().decode('utf-8')
            paths = re.findall(r'<path[^>]*\bd="([^"]+)"', svg_text)
            strokes_dict[c] = paths
            print(f'Fetched {c} ({len(paths)} strokes)')
    except Exception as e:
        print(f'Failed for {c}: {e}')

with open('kanji_strokes.json', 'w', encoding='utf-8') as f:
    json.dump(strokes_dict, f, ensure_ascii=False)
print('Done. Total saved:', len(strokes_dict))
