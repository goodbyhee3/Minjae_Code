# 🎌 한자노트 (Kanji Note)
> **일본어 한자 학습자를 위한 올인원 인터랙티브 사전 웹 애플리케이션**  
> *한자 문자, 한국어 훈음, 일본어 음독·훈독, 실시간 획순 애니메이션, JLPT N1~N5 단어장까지 한눈에!*

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.67.0-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![SQLite3](https://img.shields.io/badge/SQLite-3-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![JLPT](https://img.shields.io/badge/JLPT-N1~N5-4F46E5?style=flat-square)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

---

## 📖 1. 프로젝트 소개 (Project Overview)

**한자노트(Kanji Note)** 는 일본어 한자 학습자가 겪는 대표적인 어려움(발음 다의성, 획순 혼동, 예시 단어 부족)을 해결하기 위해 개발된 **반응형 인터랙티브 한자 사전**입니다.

사용자는 한자 원문뿐만 아니라 한국어 뜻/음, 일본어 히라가나·가타카나 발음, 실생활 예시 단어로도 직관적인 검색을 수행할 수 있으며, **KanjiVG 기반의 벡터 획순 플레이어**를 통해 올바른 필순을 시각적으로 학습할 수 있습니다.

복잡한 외부 데이터베이스 설치 없이 경량 내장형 **SQLite3**로 완결성 있는 단일 파일(`app.py`) 구조를 채택하여, 로컬 환경 및 클라우드 배포(Streamlit Community Cloud 등)가 매우 간편합니다.

---

## ✨ 2. 주요 핵심 기능 (Key Features)

### 🔍 1) 지능형 통합 검색 & 매칭 사유 배지
- **다원적 검색 지원**:
  - 한자 자체 검색 (예: `水`, `生`, `日`)
  - 한국어 훈음/뜻 검색 (예: `물`, `날 생`, `배우다`)
  - 일본어 발음 검색 (예: `みず`, `スイ`, `すい` - 히라가나/가타카나 자동 상호 변환)
  - 복합 단어 검색 (예: `학생`, `일본인`)
- **💡 검색 매칭 사유 실시간 표시**:
  - 검색어가 왜 특정 한자의 결과로 노출되었는지 사용자에게 명확한 근거 배지를 제공합니다.
  - *예시: `'날 일(日)'` 검색 시 `'人 (사람 인)'` 카드에 `💡 예시 단어 '日本人 (일본인)' 포함` 배지 자동 부착*
- **⚡ 급수 맞춤 빠른 검색 추천 칩**:
  - 사용자가 현재 탐색·조회 중인 JLPT 급수(`N5`~`N1`)에 맞춰 대표 한자 4개를 동적으로 추천하며, 원클릭 시 검색창에 즉시 입력되어 결과가 노출됩니다.

### 🖌️ 2) KanjiVG 벡터 기반 인터랙티브 획순 플레이어
- **표준 필순 애니메이션**:
  - 오픈소스 KanjiVG SVG 벡터 패스를 기반으로 각 획을 획순에 맞게 매끄럽게 드로잉합니다.
- **풍부한 제어 기능**:
  - `재생 / 일시정지 / 다시 재생` 컨트롤러
  - `0.5x ~ 2.0x` 배속 재생 조절
  - 획 시작 번호 마커(`①, ②, ③...`) 및 4분면 모눈 격자선 토글
- **단계별 분할 카드 (Step Breakdown)**:
  - 1획부터 완성까지 순서대로 누적되는 정적 획 카드를 제공하여 한눈에 필순 흐름 파악 가능

### 📖 3) JLPT 급수별(N1~N5) 체계적 단어장 & 연속 학습 네비게이션
- **총 250개 한자 & 1,006개 실용 어휘 탑재 (급수별 각 50자 균등 수록)**:
  - `N5` (기초 필수 한자 50자)
  - `N4` (초급 확장 한자 50자)
  - `N3` (중급 도약 한자 50자)
  - `N2` (상급 비즈니스 한자 50자)
  - `N1` (최고급 전문 한자 50자)
- **다양한 필터 & 정렬 옵션**:
  - `전체 / N5 / N4 / N3 / N2 / N1` 급수 필터 1클릭 즉시 전환
  - `획수 적은 순`, `획수 많은 순`, `한자 가나다순` 즉시 재정렬
- **상세 화면 이전/다음 한자 이동**:
  - 단어장·검색·즐겨찾기 목록에서 한자 상세 화면 진입 시, 현재 정렬 순서에 따라 `◀ 이전` / `다음 ▶` 버튼으로 목록을 오가지 않고 연속 학습 가능
- **상세 어휘 정보**:
  - 각 한자마다 실제 일본어 작문/회화에 자주 쓰이는 단어 3~5개 수록 (음독/훈독 태그, 후리가나 발음, 한국어 번역)

### ⭐ 4) 나만의 즐겨찾기 (북마크) & 검색 기록
- **원클릭 즐겨찾기**:
  - 한자 상세 화면에서 하트(`♥`) 클릭 시 로컬 SQLite DB에 영구 보관
  - 별도 '즐겨찾기' 탭에서 나만의 복습 단어장 구성
- **검색 기록 & 히스토리 관리**:
  - 최근 검색어 자동 기록 및 일시 표시
  - 과거 검색어 `다시 검색` 및 개별/전체 삭제 지원

---

## 🛠️ 3. 기술 스택 (Tech Stack)

| 분류 | 기술 / 라이브러리 | 설명 |
| :--- | :--- | :--- |
| **Frontend & Backend** | `Python 3.9+`, `Streamlit 1.67.0` | 고속 반응형 웹 UI 및 풀스택 애플리케이션 |
| **Database** | `SQLite3` (Python 내장 라이브러리) | 로컬 영구 파일 저장 (`kanjinote.db`), 무설치 경량 DB |
| **Vector Engine** | `KanjiVG (SVG Path Engine)` | 일본 문부과학성 표준 필순 기반 SVG 벡터 패스 애니메이션 |
| **UI Styling & Script** | `HTML5`, `CSS3`, `JavaScript (SVG DOM)` | 커스텀 모던 디자인 및 획순 애니메이션 인터랙션 |

---

## 🗄️ 4. 데이터베이스 구조 (Database Schema)

Python 내장 `sqlite3`를 사용하여 `kanjinote.db` 로컬 파일에 아래와 같은 관계형 테이블을 구성합니다.

```mermaid
erDiagram
    KANJI ||--o{ EXAMPLE_WORDS : "has"
    KANJI ||--o| FAVORITES : "saved_as"
    
    KANJI {
        INTEGER id PK
        TEXT character UK "한자 문자"
        TEXT korean_hun "한국어 뜻(훈)"
        TEXT korean_eum "한국어 음"
        TEXT korean_full "훈음 합칭 (예: 물 수)"
        TEXT japanese_meaning "일본어 의미 해설"
        TEXT onyomi "음독 (가타카나)"
        TEXT kunyomi "훈독 (히라가나)"
        INTEGER strokes "총 획수"
        TEXT jlpt "JLPT 급수 (N1~N5)"
        TEXT stroke_paths "KanjiVG SVG Path JSON"
    }

    EXAMPLE_WORDS {
        INTEGER id PK
        INTEGER kanji_id FK
        TEXT word "단어 원문"
        TEXT reading "후리가나 발음"
        TEXT meaning "한국어 의미"
        TEXT reading_type "음독 / 훈독"
    }

    FAVORITES {
        INTEGER kanji_id PK, FK
        TIMESTAMP created_at "등록 일시"
    }

    SEARCH_HISTORY {
        INTEGER id PK
        TEXT query "검색어"
        TIMESTAMP created_at "검색 일시"
    }
```

---

## 📂 5. 프로젝트 디렉토리 구조 (Project Structure)

```text
Minjae_Code/
│
├── app.py                  # Streamlit 단일 메인 애플리케이션 (UI, 라우팅, DB연동 전체)
├── kanjinote.db            # SQLite3 로컬 데이터베이스 (한자 250자, 예시 단어 1,006개)
├── kanji_seeds.json        # 한자 메타데이터 및 예시 단어 시드 데이터 (급수당 50자)
├── kanji_strokes.json      # KanjiVG 획순 SVG 벡터 패스 데이터
├── requirements.txt        # 배포용 파이썬 패키지 의존성 정의 파일
└── README.md               # 포트폴리오용 상세 소개 및 가이드 문서
```

---

## 🚀 6. 설치 및 로컬 실행 방법 (Quick Start)

### 1) 저장소 클론 및 가상환경 설정
```bash
# 레포지토리 클론
git clone https://github.com/goodbyhee3/Minjae_Code.git
cd Minjae_Code

# (선택) 파이썬 가상환경 생성 및 활성화
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 2) 필수 패키지 설치
```bash
pip install -r requirements.txt
```

### 3) 앱 실행
```bash
streamlit run app.py
```

브라우저가 자동으로 열리며 `http://localhost:8501`로 접속됩니다.

---

## 🌐 7. 클라우드 배포 가이드 (Deployment Guide)

이 프로젝트는 **[Streamlit Community Cloud](https://streamlit.io/cloud)** 를 통해 무료로 손쉽게 배포할 수 있습니다.

1. 본 프로젝트 코드를 **GitHub 퍼블릭 저장소**에 푸시(Push)합니다.
2. [share.streamlit.io](https://share.streamlit.io)에 접속 후 GitHub 계정으로 로그인합니다.
3. **'New app'** 버튼을 클릭하고 해당 저장소와 브랜치를 선택합니다.
4. **Main file path**에 `app.py`를 지정합니다.
5. **'Deploy!'** 버튼을 누르면 자동으로 `requirements.txt`를 읽고 배포가 완료됩니다!

---

## 💡 8. 개발 하이라이트 & 트러블슈팅 (Engineering Highlights)

1. **Streamlit 상태 관리 및 라우팅 충돌 해결**:
   - `st.session_state`의 위젯 키 직접 수정 시 발생하는 `StreamlitWidgetAlreadyInstantiatedError`를 방지하기 위해, 동적 위젯 키(`search_input_{key}`) 패턴을 도입하여 안전한 상태 동기화 및 뷰 전환을 구현했습니다.
2. **표준 필순 정밀 교정 (KanjiVG SVG Optimization)**:
   - 오픈소스 SVG 라이브러리에서 발생할 수 있는 획순 불일치(예: '날 생(生)', '갤 청(晴)'의 가로/세로 관통 순서, '신하 신(臣)' 및 '클 거(巨)' 부수의 'ㄴ'자 일체형 마감 필순(`鑑`, `濫`, `拒`))을 한국/일본 표준 필순 규칙에 맞춰 벡터 좌표 수준에서 직접 결합 및 교정했습니다.
3. **사용자 경험(UX) 중심 검색 엔진**:
   - 다국어(한국어, 히라가나, 가타카나, 한자) 유니코드 매핑 알고리즘을 구현하여 사용자가 어떤 언어 입력 형태로 검색하더라도 의도한 한자를 찾아낼 수 있도록 설계했습니다.

---

## 📄 9. 라이선스 (License)

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.  
Stroke order data is based on the [KanjiVG](https://kanjivg.tagaini.net/) project by Ulrich Apel (CC BY-SA 3.0).

---

## 👨‍💻 10. 작성자 정보 (Author)

- **개발자**: Minjae
- **GitHub**: [github.com/goodbyhee3](https://github.com/goodbyhee3)
- **Repository**: [github.com/goodbyhee3/Minjae_Code](https://github.com/goodbyhee3/Minjae_Code)
