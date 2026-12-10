# 🎌 한자노트 (Kanji Note)

> **일본어 한자 학습자를 위한 올인원 인터랙티브 사전 & 획순 학습 웹 애플리케이션**  
> *한자 원문, 한국어 훈음, 일본어 음독·훈독, 실시간 KanjiVG 획순 애니메이션, JLPT N1~N5 급수별 단어장까지 한눈에!*

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![SQLite3](https://img.shields.io/badge/SQLite-3-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![JLPT](https://img.shields.io/badge/JLPT-N1~N5%20(250자)-4F46E5?style=flat-square)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](#license)

---

## 📖 1. 프로젝트 소개 (Project Overview)

**한자노트(Kanji Note)** 는 한국어권 일본어 학습자가 한자를 공부할 때 겪는 **발음 다의성(음독·훈독), 획순 혼동, 실용 예시 단어 부족** 문제를 해결하기 위해 설계·개발한 **인터랙티브 한자 사전 웹 앱**입니다.

한자 원문뿐만 아니라 한국어 뜻·훈음, 일본어 히라가나·가타카나 발음, 예시 단어까지 통합 검색을 지원하며, **KanjiVG SVG 벡터 기반의 실시간 획순 플레이어**와 **JLPT N5~N1 급수당 50자씩 총 250자 단어장**을 제공합니다.

별도의 외부 DB 서버 설치 없이 경량 내장형 **SQLite3(`kanjinote.db`)** 로 동작하도록 구성해 로컬 환경은 물론 **Streamlit Community Cloud** 등 클라우드 환경에도 즉시 배포할 수 있습니다.

---

## ✨ 2. 주요 핵심 기능 (Key Features)

### 🔍 1) 지능형 통합 검색 & 급수 맞춤 빠른 추천
- **다원적 통합 검색**:
  - 한자 원문 (예: `水`, `生`, `海`)
  - 한국어 훈음 및 뜻 (예: `물`, `날 생`, `경제`)
  - 일본어 발음 (예: `みず`, `スイ`, `すい` — 히라가나/가타카나 자동 상호 변환)
  - 예시 단어 및 복합어 (예: `학생`, `일본인`, `경제`)
- **💡 검색 매칭 사유 배지**:
  - 한자 일치(`🎯`), 한국어 매칭(`🇰🇷`), 음독·훈독 매칭(`🇯🇵`), 예시 단어 포함(`💡`) 배지로 검색 근거를 직관적으로 안내합니다.
- **⚡ 급수 맞춤 빠른 검색 추천 칩**:
  - 사용자가 현재 탐색하거나 조회 중인 JLPT 급수(`N5`~`N1`)에 맞춰 추천 한자 4개를 동적으로 전환해 원클릭 검색을 제공합니다.

### 🖌️ 2) KanjiVG 벡터 기반 인터랙티브 획순 플레이어
- **표준 필순 애니메이션**:
  - 오픈소스 KanjiVG SVG 벡터 패스를 기반으로 250자 전체의 획순을 부드럽게 드로잉합니다.
- **학습 제어 기능**:
  - `재생 / 일시정지 / 다시 재생`, `0.5x ~ 2.0x` 배속 조절
  - 획 시작 번호 마커(`①, ②, ③...`) 및 4분면 모눈 격자선 토글
  - 1획부터 완성까지 순서대로 누적되는 **단계별 분할 카드(Step Breakdown)** 제공

### 📖 3) JLPT 급수별(N1~N5) 단어장 & 연속 학습 네비게이션
- **총 250개 한자 & 1,006개 실용 어휘 수록 (급수당 50자 균등 구성)**:
  - `N5` (50자) · `N4` (50자) · `N3` (50자) · `N2` (50자) · `N1` (50자)
- **즉시 필터링 & 정렬**:
  - `전체 / N5 / N4 / N3 / N2 / N1` 급수 필터 1클릭 즉시 전환
  - `획수 적은 순`, `획수 많은 순`, `한자 가나다순` 정렬 지원
- **◀ 이전 / 다음 ▶ 연속 학습 이동**:
  - 단어장·검색·즐겨찾기 목록에서 한자 상세 화면으로 들어가면, 목록으로 돌아가지 않고도 현재 정렬 순서 그대로 이전/다음 한자를 넘겨보며 학습할 수 있습니다.

### ⭐ 4) 즐겨찾기 (단어장) & 최근 검색 기록
- **원클릭 즐겨찾기**: 상세 화면에서 저장한 한자를 로컬 SQLite DB에 보관하고 `⭐ 즐겨찾기` 탭에서 모아 복습할 수 있습니다.
- **검색 히스토리**: 최근 검색어를 자동 저장해 `다시 검색` 및 개별/전체 삭제를 지원합니다.

---

## 🧭 3. 사용법 (How to Use)

1. **🔍 통합 검색**:
   - 상단 검색창에 한자(`水`), 한국어 뜻/음(`물`, `날 생`), 또는 일본어 발음(`みず`, `スイ`, `すい`)을 입력하면 관련 한자와 매칭 사유가 표시됩니다.
   - 검색창 아래 **`⚡ 빠른 검색 추천`** 버튼은 현재 보고 있는 급수(`N5`~`N1`)에 맞춰 자동으로 바뀝니다.
2. **📖 급수별 단어장**:
   - 좌측 사이드바에서 **`📖 급수별 단어장`** 을 선택한 뒤 `JLPT 급수 필터`와 `정렬 순서`를 고르면 목록이 즉시 갱신됩니다.
   - 원하는 한자의 **`상세보기`** 를 누르면 상단의 **`◀ 이전` / `다음 ▶`** 버튼으로 같은 정렬 순서의 앞뒤 한자를 연속으로 학습할 수 있습니다.
3. **🖌️ 획순 & 예시 단어 학습**:
   - 상세 화면의 **`🖌️ 획순 학습`** 탭에서 재생 버튼과 배속/격자선 옵션을 활용해 필순을 익히고, **`📖 일본어 예시 단어`** 탭에서 음독·훈독 실전 어휘를 확인합니다.
4. **⭐ 즐겨찾기 & 🕒 최근 검색 기록**:
   - 자주 복습할 한자는 상세 화면 우측 상단 **`⭐ 즐겨찾기`** 로 보관하고, 이전 검색어는 **`🕒 최근 검색 기록`** 에서 `다시 검색`할 수 있습니다.

---

## 🛠️ 4. 기술 스택 (Tech Stack)

| 분류 | 기술 / 라이브러리 | 설명 |
| :--- | :--- | :--- |
| **Frontend & Backend** | `Python 3.9+`, `Streamlit (>=1.35.0)` | 반응형 웹 UI, 세션 상태 관리 및 풀스택 라우팅 |
| **Database** | `SQLite3` (Python 내장) | 무설치 경량 로컬 DB (`kanjinote.db`, 250자 / 1,006단어) |
| **Vector Engine** | `KanjiVG (SVG Path Engine)` | 표준 필순 기반 SVG 벡터 패스 애니메이션 |
| **UI Styling & Script** | `HTML5`, `CSS3`, `JavaScript (SVG DOM)` | 커스텀 카드 UI 및 인터랙티브 획순 플레이어 |

---

## 🗄️ 5. 데이터베이스 구조 (Database Schema)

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

## 📂 6. 프로젝트 구조 (Project Structure)

```text
Minjae_Code/
├── app.py                  # Streamlit 메인 애플리케이션 (UI, 검색, 상태/네비게이션, DB 연동)
├── kanjinote.db            # SQLite3 데이터베이스 (한자 250자, 예시 단어 1,006개)
├── kanji_seeds.json        # 한자 메타데이터 및 예시 단어 시드 데이터 (급수당 50자)
├── kanji_strokes.json      # KanjiVG 획순 SVG 벡터 패스 데이터 (250자 전체)
├── requirements.txt        # 배포용 Python 패키지 의존성 (streamlit>=1.35.0)
├── PRD.txt                 # 제품 요구사항 정의서 (PRD v1.1)
└── README.md               # 프로젝트 소개 및 실행·배포 가이드
```

---

## 🚀 7. 로컬 실행 방법 (Quick Start)

```bash
# 1) 저장소 클론
git clone https://github.com/goodbyhee3/Minjae_Code.git
cd Minjae_Code

# 2) (선택) 가상환경 생성 및 활성화
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 3) 필수 패키지 설치
pip install -r requirements.txt

# 4) 앱 실행
streamlit run app.py
```

실행 후 브라우저에서 `http://localhost:8501`로 접속하면 앱을 사용할 수 있습니다.

---

## 🌐 8. Streamlit Community Cloud 배포 가이드

이 저장소는 **[Streamlit Community Cloud](https://share.streamlit.io/)** 에 바로 배포할 수 있도록 구성되어 있습니다.

1. GitHub 저장소(`goodbyhee3/Minjae_Code`)의 `main` 브랜치에 코드와 `requirements.txt`가 푸시되어 있는지 확인합니다.
2. [share.streamlit.io](https://share.streamlit.io/)에 접속하여 GitHub 계정으로 로그인합니다.
3. **Create app** → **Deploy a public app from GitHub** 을 선택합니다.
4. 아래와 같이 입력 후 **Deploy!** 를 클릭합니다:
   - **Repository**: `goodbyhee3/Minjae_Code`
   - **Branch**: `main`
   - **Main file path**: `app.py`
5. 서버가 자동으로 `requirements.txt`의 `streamlit>=1.35.0`을 설치한 뒤 앱을 퍼블릭 URL로 배포합니다.

---

## 💡 9. 개발 하이라이트 & 트러블슈팅 (Engineering Highlights)

1. **Streamlit 위젯 상태 동기화 & 연속 네비게이션**:
   - `st.selectbox`·`st.radio`에서 `key`와 동적 `index`를 동시에 넘길 때 발생하는 재실행(rerun) 지연 및 `StreamlitWidgetAlreadyInstantiatedError`를 `st.session_state` 사전 초기화 + `on_change` 콜백 패턴으로 해결했습니다.
   - 목록 화면의 정렬 순서를 `detail_nav_list`에 유지해 상세 화면에서 `◀ 이전` / `다음 ▶` 연속 탐색이 가능하도록 구현했습니다.
2. **표준 필순 정밀 교정 (KanjiVG SVG Optimization)**:
   - 오픈소스 SVG 데이터에서 발생할 수 있는 획순 불일치(예: `生`, `晴`, `鑑`, `濫`, `拒`)를 표준 필순 규칙에 맞게 교정하고, 250자 전체의 획수와 SVG 패스 개수가 100% 일치하도록 검증했습니다.
3. **한·일 다국어 통합 검색 엔진**:
   - 한자, 한국어 훈음, 히라가나/가타카나 자동 상호 변환, 예시 단어 토큰 매칭과 함께 매칭 근거 배지를 제공합니다.

---

## 📄 10. 라이선스 (License) <a id="license"></a>

- This project is licensed under the **MIT License**.
- Stroke order data is based on the [KanjiVG](https://kanjivg.tagaini.net/) project by Ulrich Apel (CC BY-SA 3.0).

---

## 👨‍💻 11. 작성자 정보 (Author)

- **개발자**: Minjae
- **GitHub**: [github.com/goodbyhee3](https://github.com/goodbyhee3)
- **Repository**: [github.com/goodbyhee3/Minjae_Code](https://github.com/goodbyhee3/Minjae_Code)
