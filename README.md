# AI 재테크 주거 준비 플랫폼

20대~30대 대학생, 사회초년생, 직장인을 위한 **AI 기반 재테크·주거 준비 웹앱**입니다.

월수입, 월지출, 저축액, 목표 지역을 입력하면 원하는 주거 목표(전세·매매·월세 보증금)까지 걸리는 **현실적인 준비 기간**을 계산하고, 청년 지원 정책·금융상품을 함께 추천합니다.

## 주요 기능

- **재정 분석**: 월 저축 가능액, 남은 필요 금액, 예상 준비 기간 자동 계산
- **부동산 카드**: 지역별 mock 매물 정보 + 내 기준 준비 기간 표시
- **주거 준비 점수**: 저축률·지출·목표 달성 가능성 기반 100점 만점 점수
- **지원 정책·금융상품 추천**: 나이·소득·주거 목표에 맞는 mock 추천
- **AI 분석 리포트**: 규칙 기반 분석 (OpenAI API 연동 확장 가능)
- **데이터 시각화**: 저축 진행률, 수입·지출 비교, 지역별 가격, 기간 비교 차트

## 실행 방법

### 1. 저장소 클론 또는 다운로드

```bash
cd ai-retech-housing
```

### 2. 가상환경 생성 (권장)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

### 4. 앱 실행

```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 이 자동으로 열립니다.

## 설치 라이브러리

| 패키지 | 용도 |
|--------|------|
| streamlit | 웹 UI 프레임워크 |
| pandas | 데이터 처리 |
| plotly | 인터랙티브 차트 |

선택 사항 (향후 OpenAI 연동 시):

```bash
pip install openai
```

환경 변수 `OPENAI_API_KEY`를 설정하면 `recommendation.py`의 AI 리포트 함수에서 API 호출을 활성화할 수 있습니다.

## 파일 구조

```
ai-retech-housing/
├── app.py              # Streamlit 메인 UI
├── data.py             # Mock 부동산·금융지원 데이터
├── finance_utils.py    # 재정 계산 유틸리티
├── recommendation.py   # 지원 정책·금융상품 추천 및 AI 리포트
├── requirements.txt    # Python 의존성
└── README.md           # 프로젝트 문서
```

## 데이터 구조 설계

- `data.py`: pandas DataFrame 기반 mock 데이터. 추후 Supabase 테이블 또는 외부 API로 교체 가능
- `finance_utils.py`: 순수 계산 로직 (UI·데이터 소스와 분리)
- `recommendation.py`: 추천·리포트 생성 로직 (OpenAI API 확장 포인트 포함)

## 면책 안내

- 부동산 가격, 금융상품, 청년 지원 정책 정보는 **예시(mock) 데이터**입니다.
- 본 앱은 정보 제공 목적이며, 실제 가입·신청·투자를 권유하지 않습니다.
- 신청 전 반드시 **공식 기관·금융사**에서 최신 조건을 확인하세요.

## 향후 확장 아이디어

- **실제 부동산 API 연동** (국토교통부 실거래가, 네이버·직방 등)
- **청년 정책 API 연동** (복지로, 지자체 청년 정책 DB)
- **OpenAI API 기반 맞춤형 리포트 생성**
- **Supabase를 이용한 사용자 저장 기능** (입력값·목표·시뮬레이션 결과 저장)
- **로그인 기능** (소셜 로그인, 개인화 대시보드)
- **목표별 재테크 시뮬레이션** (여러 시나리오 비교)
- **지역별 부동산 가격 추이 분석** (시계열 차트, 예측)

## 라이선스

MIT License
