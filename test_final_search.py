from app import search_kanji

print("=== Search: '날 일' ===")
res = search_kanji('날 일')
for r in res[:6]:
    print(f"{r['character']} ({r['korean_full']}) -> {r.get('match_reason')}")

print("\n=== Search: '물' ===")
res2 = search_kanji('물')
for r in res2[:6]:
    print(f"{r['character']} ({r['korean_full']}) -> {r.get('match_reason')}")
