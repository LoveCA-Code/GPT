# 빠른 시작 가이드

## 5분 안에 시작하기

### 1. 설치
```bash
pip install -r requirements.txt
```

### 2. API 키 설정
```bash
cp .env.example .env
# .env 파일을 열어 다음과 같이 설정:
# OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 3. 첫 번째 테스트
```bash
python cli.py match "AI 기술로 혁신" \
  "인공지능 기반 솔루션으로 비즈니스를 혁신합니다" \
  "저렴한 가격에 좋은 품질" \
  "머신러닝을 활용한 혁신적 자동화"
```

## 주요 사용 사례

### 문장과 문단 매칭하기
```bash
python cli.py match "당신의 문장" -f examples/sample_paragraphs.txt -k 5
```

### 고득점 문장 생성하기
```bash
python cli.py generate "목표 문단 내용..." -n 5 -s marketing
```

### 문장 최적화하기
```bash
python cli.py optimize "개선할 문장" "목표가 되는 문단..." -i 3
```

### 마케팅 헤드라인 생성하기
```bash
python cli.py headlines "제품이나 서비스 설명..." -n 5
```

## Python 코드로 사용하기

```python
from embedding_matcher import EmbeddingMatcher
from sentence_generator import SentenceGenerator

# 매칭
matcher = EmbeddingMatcher()
results = matcher.match_sentence_to_paragraphs("문장", ["문단1", "문단2"])

# 생성
generator = SentenceGenerator()
sentences = generator.generate_and_score("목표 문단", num_variations=5)
```

## 예제 실행

```bash
python example_usage.py
```

## 문제 해결

### ImportError 발생 시
```bash
pip install --upgrade openai numpy python-dotenv rich
```

### API 키 오류 시
- `.env` 파일이 있는지 확인
- OpenAI API 키가 올바른지 확인
- 키에 충분한 크레딧이 있는지 확인

### 점수가 너무 낮게 나올 때
- 문장과 문단이 실제로 다른 주제일 수 있습니다
- 더 구체적인 키워드를 사용해보세요
- `optimize` 명령으로 문장을 개선해보세요

## 다음 단계

- [전체 문서](README.md) 읽기
- 예제 파일 확인: `examples/` 디렉토리
- Python 스크립트로 커스터마이징하기
