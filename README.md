# 임베딩 문장 매칭 도구 (Embedding Sentence Matcher)

OpenAI의 임베딩 기술을 활용하여 문장과 문단 간의 의미적 유사도를 분석하고, 고득점 문장을 생성하는 마케터를 위한 도구입니다.

## 주요 기능

### 1. 문장-문단 매칭 (Match)
- 입력된 문장과 여러 문단들 간의 유사도를 점수화 (0-100%)
- 가장 관련성 높은 문단을 순위별로 표시
- 마케팅 캠페인에서 어떤 메시지가 특정 컨텐츠와 가장 잘 맞는지 분석

### 2. 고득점 문장 생성 (Generate)
- 목표 문단에 대해 높은 유사도 점수를 받는 문장 자동 생성
- 다양한 스타일 지원: marketing, professional, casual, technical
- 여러 변형을 생성하고 자동으로 점수 측정

### 3. 문장 최적화 (Optimize)
- 기존 문장을 목표 문단에 더 가깝게 개선
- 반복적 최적화를 통해 점수 향상
- 개선 전후 비교 및 개선도 측정

### 4. 마케팅 헤드라인 생성 (Headlines)
- 컨텐츠에 최적화된 마케팅 헤드라인 자동 생성
- 점수별로 순위화된 여러 옵션 제공
- 주목도 높은 헤드라인 작성 지원

## 설치 방법

### 1. 필수 요구사항
- Python 3.8 이상
- OpenAI API 키

### 2. 설치 단계

```bash
# 저장소 클론 (또는 파일 다운로드)
cd GPT

# 가상 환경 생성 (권장)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 필수 패키지 설치
pip install -r requirements.txt

# 환경 변수 설정
cp .env.example .env
# .env 파일을 열어 OPENAI_API_KEY를 입력하세요
```

### 3. API 키 설정

`.env` 파일에 OpenAI API 키를 추가합니다:

```
OPENAI_API_KEY=sk-your-api-key-here
```

## 사용 방법

### CLI 인터페이스

#### 1. 문장-문단 매칭

```bash
# 기본 사용법
python cli.py match "우리 제품은 혁신적입니다" \
  "이 제품은 최신 기술로 만들어졌습니다" \
  "가격이 저렴하고 품질이 좋습니다" \
  "고객 만족도가 매우 높습니다"

# 파일에서 문단 읽기
python cli.py match "우리 제품은 혁신적입니다" -f paragraphs.txt

# 상위 3개만 표시
python cli.py match "우리 제품은 혁신적입니다" -f paragraphs.txt -k 3
```

#### 2. 고득점 문장 생성

```bash
# 기본 사용법
python cli.py generate "우리 회사는 AI 기술로 비즈니스 효율을 높입니다"

# 스타일 지정
python cli.py generate "우리 회사는 AI 기술로 비즈니스 효율을 높입니다" -s professional

# 10개 생성
python cli.py generate "우리 회사는 AI 기술로 비즈니스 효율을 높입니다" -n 10

# 파일에서 읽기
python cli.py generate -f target.txt -n 5 -s marketing
```

#### 3. 문장 최적화

```bash
# 기본 사용법
python cli.py optimize \
  "좋은 제품입니다" \
  "우리 회사의 제품은 최첨단 AI 기술을 활용하여 고객의 업무 효율을 3배 향상시킵니다"

# 5번 반복 최적화
python cli.py optimize "좋은 제품입니다" "목표 문단..." -i 5

# 목표 문단을 파일에서 읽기
python cli.py optimize "좋은 제품입니다" -f target.txt
```

#### 4. 마케팅 헤드라인 생성

```bash
# 기본 사용법
python cli.py headlines "AI 기반 자동화 솔루션으로 업무 시간을 50% 절감하세요"

# 10개 헤드라인 생성
python cli.py headlines "AI 기반 자동화 솔루션..." -n 10

# 파일에서 읽기
python cli.py headlines -f content.txt -n 8
```

### Python 스크립트에서 사용

```python
from embedding_matcher import EmbeddingMatcher
from sentence_generator import SentenceGenerator

# 매칭 도구 초기화
matcher = EmbeddingMatcher()

# 문장-문단 매칭
sentence = "혁신적인 AI 솔루션"
paragraphs = [
    "우리의 AI 기술은 업계 최고 수준입니다",
    "저렴한 가격에 높은 품질을 제공합니다",
    "인공지능 기반의 혁신적인 자동화 시스템"
]

results = matcher.match_sentence_to_paragraphs(sentence, paragraphs)
for result in results:
    print(f"순위 {result['rank']}: {result['score']:.2f}% - {result['paragraph']}")

# 문장 생성기 초기화
generator = SentenceGenerator()

# 고득점 문장 생성
target = "AI 기술로 비즈니스 혁신을 이끕니다"
sentences = generator.generate_and_score(target, num_variations=5)
for s in sentences:
    print(f"{s['rank']}. [{s['score']:.2f}%] {s['sentence']}")

# 문장 최적화
optimized = generator.optimize_sentence(
    "좋은 제품",
    "최첨단 AI 기술을 활용한 혁신적 솔루션",
    iterations=3
)
print(f"원본: {optimized['original']} ({optimized['original_score']:.2f}%)")
print(f"최적화: {optimized['optimized']} ({optimized['optimized_score']:.2f}%)")
print(f"개선도: {optimized['improvement']:.2f}%")
```

## 점수 해석 가이드

- **90-100%**: 매우 높은 유사도 - 의미가 거의 동일
- **80-89%**: 높은 유사도 - 핵심 개념이 일치
- **70-79%**: 중간 유사도 - 관련성 있음
- **60-69%**: 낮은 유사도 - 부분적 연관성
- **60% 미만**: 매우 낮은 유사도 - 관련성 적음

## 활용 사례

### 1. 마케팅 캠페인 최적화
- 브랜드 메시지와 광고 카피의 일관성 검증
- 여러 마케팅 문구 중 제품 설명과 가장 잘 맞는 것 선택
- A/B 테스트용 변형 문구 생성

### 2. 컨텐츠 마케팅
- 블로그 포스트의 제목과 본문 일치도 확인
- SEO 최적화를 위한 키워드 밀접도 분석
- 소셜 미디어 포스트 최적화

### 3. 제품 설명 개선
- 제품 특징에 맞는 효과적인 카피 작성
- 기존 설명의 개선점 발견
- 다양한 타겟 고객층을 위한 메시지 변형

### 4. 브랜드 일관성 유지
- 모든 마케팅 자료의 브랜드 메시지 일관성 검증
- 새로운 캠페인이 브랜드 아이덴티티와 일치하는지 확인

## 기술 스택

- **OpenAI API**: 텍스트 임베딩 및 GPT 모델
- **임베딩 모델**: text-embedding-3-small (빠르고 효율적)
- **GPT 모델**: gpt-4o-mini (문장 생성)
- **코사인 유사도**: 벡터 간 유사도 측정
- **Rich**: 아름다운 CLI 인터페이스

## 장점

1. **객관적 점수화**: 주관적 판단 대신 수치로 측정
2. **시간 절약**: 수동으로 비교하는 시간 대폭 단축
3. **AI 기반 생성**: GPT를 활용한 고품질 문장 자동 생성
4. **쉬운 사용**: 직관적인 CLI 인터페이스
5. **확장 가능**: Python 스크립트로 커스터마이징 가능

## 비용 고려사항

- 임베딩 API 호출: 매우 저렴 (1M 토큰당 $0.02)
- GPT API 호출: 생성 기능 사용 시 (gpt-4o-mini 사용으로 비용 최소화)
- 일반적인 사용: 월 $5-10 이내로 충분

## 라이선스

MIT License

## 문의 및 지원

이슈가 있거나 기능 제안이 있으시면 GitHub Issues를 이용해 주세요.

---

**마케터를 위한 팁**:
- 먼저 `match` 명령으로 현재 메시지가 얼마나 효과적인지 확인하세요
- `generate` 명령으로 여러 대안을 빠르게 만들어보세요
- `optimize` 명령으로 기존 문장을 개선하세요
- `headlines` 명령으로 눈길을 끄는 헤드라인을 만드세요
- 점수는 참고용이며, 최종 판단은 타겟 고객과 브랜드 컨텍스트를 고려하세요
