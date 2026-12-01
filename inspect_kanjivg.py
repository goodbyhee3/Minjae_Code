import urllib.request
import re

for char in ['水', '生', '日', '月', '火', '木']:
    code = f'{ord(char):05x}'
    url = f'https://raw.githubusercontent.com/KanjiVG/kanjivg/master/kanji/{code}.svg'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            content = resp.read().decode('utf-8')
            all_paths = re.findall(r'<path[^>]*\bid="([^"]+)"[^>]*\bd="([^"]+)"', content)
            print(f'{char} ({code}): {[p[0] for p in all_paths]}')
    except Exception as e:
        print(f'{char}: {e}')
