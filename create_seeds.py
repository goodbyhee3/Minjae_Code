import json

kanji_seeds = [
    {
        "character": "水", "korean_hun": "물", "korean_eum": "수", "korean_full": "물 수",
        "japanese_meaning": "물, 수분, 액체", "onyomi": "スイ", "kunyomi": "みず", "strokes": 4, "jlpt": "N5",
        "examples": [
            ("水曜日", "すいようび", "수요일", "음독"),
            ("水着", "みずぎ", "수영복", "훈독"),
            ("水道", "すいどう", "수도", "음독"),
            ("水泳", "すいえい", "수영", "음독"),
            ("洪水", "こうずい", "홍수", "음독")
        ]
    },
    {
        "character": "生", "korean_hun": "날", "korean_eum": "생", "korean_full": "날 생",
        "japanese_meaning": "살다, 태어나다, 생명, 날것", "onyomi": "セイ, ショウ", "kunyomi": "いきる, うまれる, なま, はえる", "strokes": 5, "jlpt": "N5",
        "examples": [
            ("学生", "がくせい", "학생", "음독"),
            ("先生", "せんせい", "선생님", "음독"),
            ("生きる", "いきる", "살다", "훈독"),
            ("生まれる", "うまれる", "태어나다", "훈독"),
            ("生", "なま", "날것, 생", "훈독"),
            ("生活", "せいかつ", "생활", "음독")
        ]
    },
    {
        "character": "日", "korean_hun": "날", "korean_eum": "일", "korean_full": "날 일",
        "japanese_meaning": "해, 태양, 날, 일본", "onyomi": "ニチ, ジツ", "kunyomi": "ひ, か", "strokes": 4, "jlpt": "N5",
        "examples": [
            ("日本", "にほん", "일본", "음독"),
            ("毎日", "まいにち", "매일", "음독"),
            ("日曜日", "にちようび", "일요일", "음독"),
            ("日", "ひ", "날, 해", "훈독"),
            ("今日", "きょう", "오늘", "훈독")
        ]
    },
    {
        "character": "月", "korean_hun": "달", "korean_eum": "월", "korean_full": "달 월",
        "japanese_meaning": "달, 개월, 월요일", "onyomi": "ゲツ, ガツ", "kunyomi": "つき", "strokes": 4, "jlpt": "N5",
        "examples": [
            ("月曜日", "げつようび", "월요일", "음독"),
            ("一月", "いちがつ", "1월", "음독"),
            ("今月", "こんげつ", "이번 달", "음독"),
            ("月", "つき", "달", "훈독"),
            ("満月", "まんげつ", "보름달", "음독")
        ]
    },
    {
        "character": "火", "korean_hun": "불", "korean_eum": "화", "korean_full": "불 화",
        "japanese_meaning": "불, 화염, 화요일", "onyomi": "カ", "kunyomi": "ひ, ほ", "strokes": 4, "jlpt": "N5",
        "examples": [
            ("火曜日", "かようび", "화요일", "음독"),
            ("火山", "かざん", "화산", "음독"),
            ("火", "ひ", "불", "훈독"),
            ("花火", "はなび", "불꽃놀이", "훈독"),
            ("火事", "かじ", "화재, 불", "음독")
        ]
    },
    {
        "character": "木", "korean_hun": "나무", "korean_eum": "목", "korean_full": "나무 목",
        "japanese_meaning": "나무, 목재, 목요일", "onyomi": "モク, ボク", "kunyomi": "き, こ", "strokes": 4, "jlpt": "N5",
        "examples": [
            ("木曜日", "もくようび", "목요일", "음독"),
            ("木", "き", "나무", "훈독"),
            ("樹木", "じゅもく", "수목, 나무", "음독"),
            ("大木", "たいぼく", "거목", "음독")
        ]
    },
    {
        "character": "金", "korean_hun": "쇠", "korean_eum": "금", "korean_full": "쇠 금",
        "japanese_meaning": "금, 쇠, 돈, 금요일", "onyomi": "キン, コン", "kunyomi": "かね, かな", "strokes": 8, "jlpt": "N5",
        "examples": [
            ("金曜日", "きんようび", "금요일", "음독"),
            ("お金", "おかね", "돈", "훈독"),
            ("金額", "きんがく", "금액", "음독"),
            ("料金", "りょうきん", "요금", "음독")
        ]
    },
    {
        "character": "土", "korean_hun": "흙", "korean_eum": "토", "korean_full": "흙 토",
        "japanese_meaning": "흙, 대지, 토요일", "onyomi": "ド, ト", "kunyomi": "つち", "strokes": 3, "jlpt": "N5",
        "examples": [
            ("土曜日", "どようび", "토요일", "음독"),
            ("土地", "とち", "토지", "음독"),
            ("土", "つち", "흙", "훈독"),
            ("土産", "みやげ", "특산물, 선물", "훈독")
        ]
    },
    {
        "character": "山", "korean_hun": "뫼", "korean_eum": "산", "korean_full": "뫼 산",
        "japanese_meaning": "산, 높은 봉우리", "onyomi": "サン", "kunyomi": "やま", "strokes": 3, "jlpt": "N5",
        "examples": [
            ("山", "やま", "산", "훈독"),
            ("富士山", "ふじさん", "후지산", "음독"),
            ("山登り", "やまのぼり", "등산", "훈독"),
            ("火山", "かざん", "화산", "음독")
        ]
    },
    {
        "character": "川", "korean_hun": "내", "korean_eum": "천", "korean_full": "내 천",
        "japanese_meaning": "내, 강, 하천", "onyomi": "セン", "kunyomi": "かわ", "strokes": 3, "jlpt": "N5",
        "examples": [
            ("川", "かわ", "강, 시내", "훈독"),
            ("河川", "かせん", "하천", "음독"),
            ("小川", "おがわ", "시냇물", "훈독")
        ]
    },
    {
        "character": "学", "korean_hun": "배울", "korean_eum": "학", "korean_full": "배울 학",
        "japanese_meaning": "배우다, 학문, 학교", "onyomi": "ガク", "kunyomi": "まなぶ", "strokes": 8, "jlpt": "N5",
        "examples": [
            ("学校", "がっこう", "학교", "음독"),
            ("学生", "がくせい", "학생", "음독"),
            ("大学", "だいがく", "대학교", "음독"),
            ("学ぶ", "まなぶ", "배우다", "훈독")
        ]
    },
    {
        "character": "校", "korean_hun": "학교", "korean_eum": "교", "korean_full": "학교 교",
        "japanese_meaning": "학교, 교정", "onyomi": "コウ", "kunyomi": "", "strokes": 10, "jlpt": "N5",
        "examples": [
            ("学校", "がっこう", "학교", "음독"),
            ("高校", "こうこう", "고등학교", "음독"),
            ("校長", "こうちょう", "교장", "음독"),
            ("母校", "ぼこう", "모교", "음독")
        ]
    },
    {
        "character": "先", "korean_hun": "먼저", "korean_eum": "선", "korean_full": "먼저 선",
        "japanese_meaning": "먼저, 앞, 이전", "onyomi": "セン", "kunyomi": "さき, まず", "strokes": 6, "jlpt": "N5",
        "examples": [
            ("先生", "せんせい", "선생님", "음독"),
            ("先月", "せんげつ", "지난달", "음독"),
            ("先に", "さきに", "먼저, 앞에", "훈독"),
            ("先端", "せんたん", "첨단", "음독")
        ]
    },
    {
        "character": "年", "korean_hun": "해", "korean_eum": "년", "korean_full": "해 년",
        "japanese_meaning": "해, 년, 나이", "onyomi": "ネン", "kunyomi": "とし", "strokes": 6, "jlpt": "N5",
        "examples": [
            ("今年", "ことし", "올해", "훈독"),
            ("来年", "らいねん", "내년", "음독"),
            ("年寄り", "としより", "노인, 어르신", "훈독"),
            ("年齢", "ねんれい", "연령, 나이", "음독")
        ]
    },
    {
        "character": "人", "korean_hun": "사람", "korean_eum": "인", "korean_full": "사람 인",
        "japanese_meaning": "사람, 인류, 인간", "onyomi": "ジン, ニン", "kunyomi": "ひと", "strokes": 2, "jlpt": "N5",
        "examples": [
            ("日本人", "にほんじん", "일본인", "음독"),
            ("三人", "さんにん", "3명", "음독"),
            ("人", "ひと", "사람", "훈독"),
            ("大人", "おとな", "어른, 성인", "훈독")
        ]
    },
    {
        "character": "大", "korean_hun": "큰", "korean_eum": "대", "korean_full": "큰 대",
        "japanese_meaning": "크다, 매우, 거대함", "onyomi": "ダイ, タイ", "kunyomi": "おお, おおきい", "strokes": 3, "jlpt": "N5",
        "examples": [
            ("大きい", "おおきい", "크다", "훈독"),
            ("大学", "だいがく", "대학교", "음독"),
            ("大変", "たいへん", "힘듦, 몹시", "음독"),
            ("大切", "たいせつ", "소중함", "음독")
        ]
    },
    {
        "character": "中", "korean_hun": "가운데", "korean_eum": "중", "korean_full": "가운데 중",
        "japanese_meaning": "안, 가운데, 도중", "onyomi": "チュウ", "kunyomi": "なか", "strokes": 4, "jlpt": "N5",
        "examples": [
            ("中", "なか", "안, 내부", "훈독"),
            ("一日中", "いちにちじゅう", "하루 종일", "음독"),
            ("中国", "ちゅうごく", "중국", "음독"),
            ("中心", "ちゅうしん", "중심", "음독")
        ]
    },
    {
        "character": "小", "korean_hun": "작을", "korean_eum": "소", "korean_full": "작을 소",
        "japanese_meaning": "작다, 적다, 어리다", "onyomi": "ショウ", "kunyomi": "ちいさい, こ, お", "strokes": 3, "jlpt": "N5",
        "examples": [
            ("小さい", "ちいさい", "작다", "훈독"),
            ("小学校", "しょうがっこう", "초등학교", "음독"),
            ("小鳥", "ことり", "작은 새", "훈독"),
            ("小川", "おがわ", "시냇물", "훈독")
        ]
    },
    {
        "character": "本", "korean_hun": "근본", "korean_eum": "본", "korean_full": "근본 본",
        "japanese_meaning": "책, 근본, 바탕, 일본", "onyomi": "ホン", "kunyomi": "もと", "strokes": 5, "jlpt": "N5",
        "examples": [
            ("本", "ほん", "책", "음독"),
            ("日本", "にほん", "일본", "음독"),
            ("本当", "ほんとう", "진짜, 정말", "음독"),
            ("基本", "きほん", "기본", "음독")
        ]
    },
    {
        "character": "車", "korean_hun": "수레", "korean_eum": "차", "korean_full": "수레 차",
        "japanese_meaning": "수레, 바퀴, 자동차", "onyomi": "シャ", "kunyomi": "くるま", "strokes": 7, "jlpt": "N5",
        "examples": [
            ("車", "くるま", "자동차", "훈독"),
            ("電車", "でんしゃ", "전철", "음독"),
            ("自動車", "じどうしゃ", "자동차", "음독"),
            ("自転車", "じてんしゃ", "자전거", "음독")
        ]
    },
    {
        "character": "電", "korean_hun": "번개", "korean_eum": "전", "korean_full": "번개 전",
        "japanese_meaning": "전기, 전철, 번개", "onyomi": "デン", "kunyomi": "", "strokes": 13, "jlpt": "N5",
        "examples": [
            ("電車", "でんしゃ", "전철", "음독"),
            ("電気", "でんき", "전기", "음독"),
            ("電話", "でんわ", "전화", "음독"),
            ("電池", "でんち", "전지, 배터리", "음독")
        ]
    },
    {
        "character": "話", "korean_hun": "말씀", "korean_eum": "화", "korean_full": "말씀 화",
        "japanese_meaning": "말하다, 이야기", "onyomi": "ワ", "kunyomi": "はなす, はなし", "strokes": 13, "jlpt": "N5",
        "examples": [
            ("話す", "はなす", "이야기하다, 말하다", "훈독"),
            ("話", "はなし", "이야기", "훈독"),
            ("電話", "でんわ", "전화", "음독"),
            ("会話", "かいわ", "회화", "음독")
        ]
    },
    {
        "character": "語", "korean_hun": "말씀", "korean_eum": "어", "korean_full": "말씀 어",
        "japanese_meaning": "언어, 말, 이야기하다", "onyomi": "ゴ", "kunyomi": "かたる, かたらう", "strokes": 14, "jlpt": "N5",
        "examples": [
            ("日本語", "にほんご", "일본어", "음독"),
            ("単語", "たんご", "단어", "음독"),
            ("言語", "げんご", "언어", "음독"),
            ("語る", "かたる", "말하다, 이야기하다", "훈독")
        ]
    },
    {
        "character": "食", "korean_hun": "밥", "korean_eum": "식", "korean_full": "밥 식",
        "japanese_meaning": "먹다, 음식, 식사", "onyomi": "ショク, ジキ", "kunyomi": "たべる, くらう", "strokes": 9, "jlpt": "N5",
        "examples": [
            ("食べる", "たべる", "먹다", "훈독"),
            ("食堂", "しょくどう", "식당", "음독"),
            ("食事", "しょくじ", "식사", "음독"),
            ("朝食", "ちょうしょく", "아침식사", "음독")
        ]
    },
    {
        "character": "飲", "korean_hun": "마실", "korean_eum": "음", "korean_full": "마실 음",
        "japanese_meaning": "마시다, 마실 것", "onyomi": "イン", "kunyomi": "のむ", "strokes": 12, "jlpt": "N5",
        "examples": [
            ("飲む", "のむ", "마시다", "훈독"),
            ("飲み物", "のみもの", "음료수", "훈독"),
            ("飲食", "いんしょく", "음식", "음독"),
            ("飲酒", "いんしゅ", "음주", "음독")
        ]
    },
    {
        "character": "見", "korean_hun": "볼", "korean_eum": "견", "korean_full": "볼 견",
        "japanese_meaning": "보다, 보이다, 의견", "onyomi": "ケン", "kunyomi": "みる, みえる, みせる", "strokes": 7, "jlpt": "N5",
        "examples": [
            ("見る", "みる", "보다", "훈독"),
            ("見える", "みえる", "보이다", "훈독"),
            ("見せる", "みせる", "보여주다", "훈독"),
            ("意見", "いけん", "의견", "음독"),
            ("見学", "けんがく", "견학", "음독")
        ]
    },
    {
        "character": "聞", "korean_hun": "들을", "korean_eum": "문", "korean_full": "들을 문",
        "japanese_meaning": "듣다, 들리다, 신문", "onyomi": "ブン, モン", "kunyomi": "きく, きこえる", "strokes": 14, "jlpt": "N5",
        "examples": [
            ("聞く", "きく", "듣다", "훈독"),
            ("聞こえる", "きこえる", "들리다", "훈독"),
            ("新聞", "しんぶん", "신문", "음독"),
            ("前代未聞", "ぜんだいみもん", "전대미문", "음독")
        ]
    },
    {
        "character": "行", "korean_hun": "갈", "korean_eum": "행", "korean_full": "갈 행",
        "japanese_meaning": "가다, 행하다, 줄, 행위", "onyomi": "コウ, ギョウ", "kunyomi": "いく, ゆく, おこなう", "strokes": 6, "jlpt": "N5",
        "examples": [
            ("行く", "いく", "가다", "훈독"),
            ("行う", "おこなう", "행하다, 실행하다", "훈독"),
            ("旅行", "りょこう", "여행", "음독"),
            ("銀行", "ぎんこう", "은행", "음독")
        ]
    },
    {
        "character": "来", "korean_hun": "올", "korean_eum": "래", "korean_full": "올 래",
        "japanese_meaning": "오다, 다가오다, 미래", "onyomi": "ライ", "kunyomi": "くる, きたる", "strokes": 7, "jlpt": "N5",
        "examples": [
            ("来る", "くる", "오다", "훈독"),
            ("来年", "らいねん", "내년", "음독"),
            ("将来", "しょうらい", "장래", "음독"),
            ("未来", "みらい", "미래", "음독")
        ]
    },
    {
        "character": "書", "korean_hun": "글", "korean_eum": "서", "korean_full": "글 서",
        "japanese_meaning": "쓰다, 글자, 책, 서적", "onyomi": "ショ", "kunyomi": "かく", "strokes": 10, "jlpt": "N5",
        "examples": [
            ("書く", "かく", "쓰다", "훈독"),
            ("読書", "どくしょ", "독서", "음독"),
            ("辞書", "じしょ", "사전", "음독"),
            ("図書館", "としょかん", "도서관", "음독")
        ]
    },
    {
        "character": "読", "korean_hun": "읽을", "korean_eum": "독", "korean_full": "읽을 독",
        "japanese_meaning": "읽다, 독서", "onyomi": "ドク, トク", "kunyomi": "よむ", "strokes": 14, "jlpt": "N5",
        "examples": [
            ("読む", "よむ", "읽다", "훈독"),
            ("読書", "どくしょ", "독서", "음독"),
            ("音読", "おんどく", "음독", "음독"),
            ("読者", "どくしゃ", "독자", "음독")
        ]
    },
    {
        "character": "友", "korean_hun": "벗", "korean_eum": "우", "korean_full": "벗 우",
        "japanese_meaning": "친구, 벗", "onyomi": "ユウ", "kunyomi": "とも", "strokes": 4, "jlpt": "N5",
        "examples": [
            ("友達", "ともだち", "친구", "훈독"),
            ("友人", "ゆうじん", "친구, 벗", "음독"),
            ("友情", "ゆうじょう", "우정", "음독"),
            ("親友", "しんゆう", "절친, 친우", "음독")
        ]
    },
    {
        "character": "花", "korean_hun": "꽃", "korean_eum": "화", "korean_full": "꽃 화",
        "japanese_meaning": "꽃, 화초", "onyomi": "カ", "kunyomi": "はな", "strokes": 7, "jlpt": "N5",
        "examples": [
            ("花", "はな", "꽃", "훈독"),
            ("花火", "はなび", "불꽃놀이", "훈독"),
            ("花瓶", "かびん", "꽃병", "음독"),
            ("花屋", "はなや", "꽃집", "훈독")
        ]
    },
    {
        "character": "雨", "korean_hun": "비", "korean_eum": "우", "korean_full": "비 우",
        "japanese_meaning": "비, 강우", "onyomi": "ウ", "kunyomi": "あめ, あま", "strokes": 8, "jlpt": "N5",
        "examples": [
            ("雨", "あめ", "비", "훈독"),
            ("大雨", "おおあめ", "큰비, 호우", "훈독"),
            ("梅雨", "つゆ", "장마", "훈독"),
            ("雨天", "うてん", "우천, 비 오는 날씨", "음독")
        ]
    },
    {
        "character": "空", "korean_hun": "하늘", "korean_eum": "공", "korean_full": "하늘 공",
        "japanese_meaning": "하늘, 비다, 텅 빔", "onyomi": "クウ", "kunyomi": "そら, あく, から", "strokes": 8, "jlpt": "N4",
        "examples": [
            ("空", "そら", "하늘", "훈독"),
            ("空気", "くうき", "공기", "음독"),
            ("空港", "くうこう", "공항", "음독"),
            ("空手", "からて", "가라테", "훈독")
        ]
    },
    {
        "character": "白", "korean_hun": "흰", "korean_eum": "백", "korean_full": "흰 백",
        "japanese_meaning": "하얗다, 흰색, 결백", "onyomi": "ハク, ビャク", "kunyomi": "しろ, しろい", "strokes": 5, "jlpt": "N5",
        "examples": [
            ("白い", "しろい", "하얗다", "훈독"),
            ("白", "しろ", "흰색", "훈독"),
            ("明白", "めいはく", "명백", "음독"),
            ("告白", "こくはく", "고백", "음독")
        ]
    },
    {
        "character": "青", "korean_hun": "푸를", "korean_eum": "청", "korean_full": "푸를 청",
        "japanese_meaning": "파랗다, 푸르다, 청년", "onyomi": "セイ, ショウ", "kunyomi": "あお, あおい", "strokes": 8, "jlpt": "N5",
        "examples": [
            ("青い", "あおい", "파랗다, 푸르다", "훈독"),
            ("青年", "せいねん", "청년", "음독"),
            ("青春", "せいしゅん", "청춘", "음독"),
            ("青空", "あおぞら", "푸른 하늘", "훈독")
        ]
    },
    {
        "character": "赤", "korean_hun": "붉을", "korean_eum": "적", "korean_full": "붉을 적",
        "japanese_meaning": "빨갛다, 붉은색, 적자", "onyomi": "セキ, シャク", "kunyomi": "あか, あかい", "strokes": 7, "jlpt": "N5",
        "examples": [
            ("赤い", "あかい", "빨갛다", "훈독"),
            ("赤ちゃん", "あかちゃん", "아기", "훈독"),
            ("赤字", "あかじ", "적자", "음독"),
            ("真っ赤", "まっか", "새빨감", "훈독")
        ]
    },
    {
        "character": "黒", "korean_hun": "검을", "korean_eum": "흑", "korean_full": "검을 흑",
        "japanese_meaning": "검다, 검은색, 흑자", "onyomi": "コク", "kunyomi": "くろ, くろい", "strokes": 11, "jlpt": "N4",
        "examples": [
            ("黒い", "くろい", "검다", "훈독"),
            ("黒板", "こくばん", "칠판", "음독"),
            ("暗黒", "あんこく", "암흑", "음독"),
            ("黒字", "くろじ", "흑자", "음독")
        ]
    },
    {
        "character": "道", "korean_hun": "길", "korean_eum": "도", "korean_full": "길 도",
        "japanese_meaning": "길, 도로, 도리", "onyomi": "ドウ, トウ", "kunyomi": "みち", "strokes": 12, "jlpt": "N4",
        "examples": [
            ("道", "みち", "길", "훈독"),
            ("道路", "どうろ", "도로", "음독"),
            ("柔道", "じゅうどう", "유도", "음독"),
            ("鉄道", "てつどう", "철도", "음독")
        ]
    },
    {
        "character": "家", "korean_hun": "집", "korean_eum": "가", "korean_full": "집 가",
        "japanese_meaning": "집, 가문, 전문가", "onyomi": "カ, ケ", "kunyomi": "いえ, や, うち", "strokes": 10, "jlpt": "N4",
        "examples": [
            ("家", "いえ", "집", "훈독"),
            ("家族", "かぞく", "가족", "음독"),
            ("専門家", "せんもんか", "전문가", "음독"),
            ("家賃", "やちん", "집세", "훈독")
        ]
    },
    {
        "character": "名", "korean_hun": "이름", "korean_eum": "명", "korean_full": "이름 명",
        "japanese_meaning": "이름, 명성, 명승지", "onyomi": "メイ, ミョウ", "kunyomi": "な", "strokes": 6, "jlpt": "N5",
        "examples": [
            ("名前", "なまえ", "이름", "훈독"),
            ("有名", "ゆうめい", "유명", "음독"),
            ("苗字", "みょうじ", "성씨", "음독"),
            ("名所", "めいしょ", "명소", "음독")
        ]
    },
    {
        "character": "手", "korean_hun": "손", "korean_eum": "수", "korean_full": "손 수",
        "japanese_meaning": "손, 수단, 솜씨", "onyomi": "シュ", "kunyomi": "て, た", "strokes": 4, "jlpt": "N5",
        "examples": [
            ("手", "て", "손", "훈독"),
            ("手紙", "てがみ", "편지", "훈독"),
            ("歌手", "かしゅ", "가수", "음독"),
            ("上手", "じょうず", "능숙함", "음독")
        ]
    },
    {
        "character": "目", "korean_hun": "눈", "korean_eum": "목", "korean_full": "눈 목",
        "japanese_meaning": "눈, 안목, 목적", "onyomi": "モク, ボク", "kunyomi": "め, ま", "strokes": 5, "jlpt": "N5",
        "examples": [
            ("目", "め", "눈", "훈독"),
            ("目的", "もくてき", "목적", "음독"),
            ("注目", "ちゅうもく", "주목", "음독"),
            ("目次", "もくじ", "목차", "음독")
        ]
    },
    {
        "character": "耳", "korean_hun": "귀", "korean_eum": "이", "korean_full": "귀 이",
        "japanese_meaning": "귀, 청각", "onyomi": "ジ", "kunyomi": "みみ", "strokes": 6, "jlpt": "N5",
        "examples": [
            ("耳", "みみ", "귀", "훈독"),
            ("初耳", "はつみみ", "처음 듣는 이야기", "훈독"),
            ("耳鼻科", "じびか", "이비인후과", "음독"),
            ("早耳", "はやみみ", "소식통, 눈치 빠름", "훈독")
        ]
    },
    {
        "character": "口", "korean_hun": "입", "korean_eum": "구", "korean_full": "입 구",
        "japanese_meaning": "입, 출입구, 말문", "onyomi": "コウ, ク", "kunyomi": "くち", "strokes": 3, "jlpt": "N5",
        "examples": [
            ("口", "くち", "입", "훈독"),
            ("出口", "でぐち", "출구", "훈독"),
            ("人口", "じんこう", "인구", "음독"),
            ("窓口", "まどぐち", "창구", "훈독")
        ]
    },
    {
        "character": "心", "korean_hun": "마음", "korean_eum": "심", "korean_full": "마음 심",
        "japanese_meaning": "마음, 정신, 중심", "onyomi": "シン", "kunyomi": "こころ", "strokes": 4, "jlpt": "N4",
        "examples": [
            ("心", "こころ", "마음", "훈독"),
            ("安心", "あんしん", "안심", "음독"),
            ("心配", "しんぱい", "걱정", "음독"),
            ("感心", "かんしん", "감탄", "음독")
        ]
    },
    {
        "character": "愛", "korean_hun": "사랑", "korean_eum": "애", "korean_full": "사랑 애",
        "japanese_meaning": "사랑, 아끼다, 애정", "onyomi": "アイ", "kunyomi": "いとしい", "strokes": 13, "jlpt": "N3",
        "examples": [
            ("愛", "あい", "사랑", "음독"),
            ("愛情", "あいじょう", "애정", "음독"),
            ("恋愛", "れんあい", "연애", "음독"),
            ("愛しい", "いとしい", "사랑스럽다", "훈독")
        ]
    },
    {
        "character": "恋", "korean_hun": "그리워할", "korean_eum": "련", "korean_full": "그리워할 련",
        "japanese_meaning": "사랑, 그리움, 연애", "onyomi": "レン", "kunyomi": "こい, こいしい", "strokes": 10, "jlpt": "N3",
        "examples": [
            ("恋", "こい", "사랑, 연애", "훈독"),
            ("恋人", "こいびと", "연인", "훈독"),
            ("恋愛", "れんあい", "연애", "음독"),
            ("恋しい", "こいしい", "그립다", "훈독")
        ]
    },
    {
        "character": "夢", "korean_hun": "꿈", "korean_eum": "몽", "korean_full": "꿈 몽",
        "japanese_meaning": "꿈, 희망, 공상", "onyomi": "ム", "kunyomi": "ゆめ", "strokes": 13, "jlpt": "N3",
        "examples": [
            ("夢", "ゆめ", "꿈", "훈독"),
            ("悪夢", "あくむ", "악몽", "음독"),
            ("夢中", "むちゅう", "열중, 몰두", "음독"),
            ("夢見る", "ゆめみる", "꿈꾸다", "훈독")
        ]
    },
    {
        "character": "幸", "korean_hun": "다행", "korean_eum": "행", "korean_full": "다행 행",
        "japanese_meaning": "행복, 다행, 운", "onyomi": "コウ", "kunyomi": "さいわい, しあわせ", "strokes": 8, "jlpt": "N3",
        "examples": [
            ("幸せ", "しあわせ", "행복", "훈독"),
            ("幸運", "こううん", "행운", "음독"),
            ("不幸", "ふこう", "불행", "음독"),
            ("幸い", "さいわい", "다행히, 복됨", "훈독")
        ]
    },
    {
        "character": "和", "korean_hun": "화할", "korean_eum": "화", "korean_full": "화할 화",
        "japanese_meaning": "평화, 온화함, 일본식", "onyomi": "ワ, オ", "kunyomi": "やわらぐ, なごむ", "strokes": 8, "jlpt": "N3",
        "examples": [
            ("平和", "へいわ", "평화", "음독"),
            ("和食", "わしょく", "일식, 일본 음식", "음독"),
            ("和室", "わしつ", "일본식 방", "음독"),
            ("和やか", "なごやか", "화기애애함", "훈독")
        ]
    },
    {
        "character": "晴", "korean_hun": "갤", "korean_eum": "청", "korean_full": "갤 청",
        "japanese_meaning": "개다, 맑음, 날씨가 좋다", "onyomi": "セイ", "kunyomi": "はれる, はらす", "strokes": 12, "jlpt": "N3",
        "examples": [
            ("晴れ", "はれ", "맑음", "훈독"),
            ("晴れる", "はれる", "개다, 맑아지다", "훈독"),
            ("快晴", "かいせい", "쾌청, 아주 맑음", "음독"),
            ("素晴らしい", "すばらしい", "훌륭하다, 멋지다", "훈독")
        ]
    }
]

with open('kanji_seeds.json', 'w', encoding='utf-8') as f:
    json.dump(kanji_seeds, f, ensure_ascii=False, indent=2)

print(f"Total seeded kanji: {len(kanji_seeds)}")
