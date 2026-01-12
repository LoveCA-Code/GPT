#!/usr/bin/env python3
"""
Example usage of the Embedding Sentence Matcher.
Demonstrates all main features with practical examples.
"""

from embedding_matcher import EmbeddingMatcher
from sentence_generator import SentenceGenerator


def example_1_basic_matching():
    """Example 1: Basic sentence-paragraph matching."""
    print("=" * 70)
    print("예제 1: 기본 문장-문단 매칭")
    print("=" * 70)

    matcher = EmbeddingMatcher()

    sentence = "AI 기술로 업무 효율을 높이는 솔루션"

    paragraphs = [
        "인공지능 기반 자동화 시스템으로 업무 생산성을 3배 향상시킵니다. 반복적인 작업을 AI가 처리하여 직원들은 창의적인 업무에 집중할 수 있습니다.",
        "저렴한 가격과 뛰어난 성능을 자랑하는 제품입니다. 경쟁사 대비 30% 저렴하면서도 품질은 동등하거나 더 우수합니다.",
        "머신러닝 알고리즘을 활용한 스마트 업무 관리 도구입니다. 데이터 분석을 통해 업무 패턴을 파악하고 최적의 작업 흐름을 제안합니다.",
        "24시간 고객 지원 서비스를 제공합니다. 언제든지 문의하시면 친절하게 답변해 드립니다.",
        "클라우드 기반 협업 플랫폼으로 팀워크를 강화합니다. 실시간 동기화와 공유 기능으로 원격 근무 환경을 완벽하게 지원합니다."
    ]

    print(f"\n대상 문장: \"{sentence}\"\n")

    results = matcher.match_sentence_to_paragraphs(sentence, paragraphs, top_k=3)

    print("상위 3개 매칭 결과:\n")
    for result in results:
        print(f"순위 {result['rank']}: {result['score']:.2f}%")
        print(f"문단: {result['paragraph']}\n")


def example_2_generate_sentences():
    """Example 2: Generate high-scoring sentences."""
    print("\n" + "=" * 70)
    print("예제 2: 고득점 문장 생성")
    print("=" * 70)

    generator = SentenceGenerator()

    target = """
    우리 회사의 혁신적인 클라우드 솔루션은 기업의 디지털 전환을 가속화합니다.
    안전한 데이터 저장, 실시간 협업, 자동화된 백업 기능을 제공하여
    비즈니스 연속성을 보장하고 생산성을 극대화합니다.
    """

    print(f"\n목표 문단: {target.strip()}\n")
    print("생성 중...\n")

    results = generator.generate_and_score(target, num_variations=3, style="marketing")

    print("생성된 마케팅 문장:\n")
    for result in results:
        print(f"{result['rank']}. [{result['score']:.2f}%] {result['sentence']}\n")


def example_3_optimize_sentence():
    """Example 3: Optimize an existing sentence."""
    print("\n" + "=" * 70)
    print("예제 3: 문장 최적화")
    print("=" * 70)

    generator = SentenceGenerator()

    original_sentence = "좋은 소프트웨어입니다"
    target_paragraph = """
    AI 기반 분석 엔진이 탑재된 차세대 비즈니스 인텔리전스 플랫폼입니다.
    실시간 데이터 시각화와 예측 분석으로 더 나은 의사결정을 지원합니다.
    """

    print(f"\n원본 문장: \"{original_sentence}\"")
    print(f"목표 문단: {target_paragraph.strip()}\n")
    print("최적화 중...\n")

    result = generator.optimize_sentence(original_sentence, target_paragraph, iterations=3)

    print(f"원본 문장: {result['original']}")
    print(f"원본 점수: {result['original_score']:.2f}%\n")

    print(f"최적화된 문장: {result['optimized']}")
    print(f"최적화 점수: {result['optimized_score']:.2f}%\n")

    print(f"개선도: {result['improvement']:+.2f}%\n")


def example_4_compare_sentences():
    """Example 4: Compare two sentences."""
    print("\n" + "=" * 70)
    print("예제 4: 두 문장 비교")
    print("=" * 70)

    matcher = EmbeddingMatcher()

    pairs = [
        ("AI로 업무를 자동화합니다", "인공지능 기반 업무 자동화 솔루션"),
        ("저렴한 가격", "합리적인 비용으로 제공"),
        ("고객 만족도가 높습니다", "빠른 배송 서비스")
    ]

    print("\n문장 유사도 비교:\n")
    for s1, s2 in pairs:
        result = matcher.compare_sentences(s1, s2)
        print(f"문장 1: \"{result['sentence1']}\"")
        print(f"문장 2: \"{result['sentence2']}\"")
        print(f"유사도: {result['score']:.2f}%")
        print("-" * 70 + "\n")


def example_5_marketing_headlines():
    """Example 5: Generate marketing headlines."""
    print("\n" + "=" * 70)
    print("예제 5: 마케팅 헤드라인 생성")
    print("=" * 70)

    generator = SentenceGenerator()

    content = """
    전 세계 10만 개 이상의 기업이 신뢰하는 프로젝트 관리 솔루션입니다.
    직관적인 인터페이스와 강력한 기능으로 팀의 생산성을 2배 향상시키고,
    프로젝트 완료율을 40% 높입니다. 지금 무료로 시작하세요.
    """

    print(f"\n컨텐츠: {content.strip()}\n")
    print("헤드라인 생성 중...\n")

    results = generator.generate_headlines(content, num_headlines=3)

    print("생성된 마케팅 헤드라인:\n")
    for result in results:
        print(f"{result['rank']}. [{result['score']:.2f}%] {result['headline']}\n")


def main():
    """Run all examples."""
    print("\n임베딩 문장 매칭 도구 - 예제 실행\n")

    try:
        example_1_basic_matching()
        example_2_generate_sentences()
        example_3_optimize_sentence()
        example_4_compare_sentences()
        example_5_marketing_headlines()

        print("\n" + "=" * 70)
        print("모든 예제 실행 완료!")
        print("=" * 70 + "\n")

    except Exception as e:
        print(f"\n오류 발생: {e}\n")
        print("OpenAI API 키가 .env 파일에 설정되어 있는지 확인하세요.")


if __name__ == "__main__":
    main()
