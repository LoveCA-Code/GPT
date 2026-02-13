"""Gemini API client for keyword segmentation."""

import json
import re
import time

from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL

SYSTEM_PROMPT = """당신은 한국어 키워드 분석 전문가입니다.
주어진 키워드를 의미 기준으로 단어 단위로 분리하고, 각 단어의 유형을 분류해주세요.

분류 가능한 type:
- brand: 브랜드명 (예: 티파니, 까르띠에, 구찌)
- adjective: 형용사/수식어 (예: 볼드한, 심플한, 럭셔리)
- material: 소재 (예: 골드, 실버, 다이아몬드)
- collection: 컬렉션명 (예: 링크, 저스트앵끌루, 러브)
- celebrity: 유명인 (예: 고현정, 제니, 수지)
- category: 제품 카테고리 (예: 팔찌, 반지, 목걸이)
- unknown: 분류가 불확실한 경우

각 segment에는 type에 따라 추가 필드를 포함해주세요:
- brand: "brand" 필드에 공식 브랜드명
- material: "material" 필드에 소재명
- collection: "brand" 필드에 해당 브랜드명, "collection" 필드에 컬렉션명, "description" 필드에 설명
- celebrity: "celebrity" 필드에 유명인 이름
- category: "category" 필드에 카테고리명

반드시 아래 JSON 형식으로만 응답해주세요. 다른 텍스트 없이 JSON만 출력하세요:
[
  {
    "original_keyword": "원본키워드",
    "segments": [
      { "word": "단어", "type": "타입", ...추가필드 }
    ]
  }
]"""


def create_client() -> genai.Client:
    """Create and return a Gemini API client."""
    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY 환경변수가 설정되지 않았습니다. "
            "export GEMINI_API_KEY='your-api-key' 로 설정해주세요."
        )
    return genai.Client(api_key=GEMINI_API_KEY)


def segment_keywords(client: genai.Client, keywords: list[str], max_retries: int = 3) -> list[dict]:
    """Send a batch of keywords to Gemini and get segmented results.

    Args:
        client: Gemini API client
        keywords: List of keywords to segment
        max_retries: Number of retries on failure

    Returns:
        List of keyword segmentation results
    """
    user_prompt = "다음 키워드들을 분석해주세요:\n" + "\n".join(
        f"{i+1}. {kw}" for i, kw in enumerate(keywords)
    )

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.1,
                ),
            )

            text = response.text.strip()
            # Extract JSON from response (handle markdown code blocks)
            json_match = re.search(r'\[.*\]', text, re.DOTALL)
            if json_match:
                text = json_match.group()

            results = json.loads(text)
            return results

        except (json.JSONDecodeError, Exception) as e:
            if attempt < max_retries - 1:
                wait = 2 ** (attempt + 1)
                print(f"  Gemini API 오류 (재시도 {attempt+1}/{max_retries}): {e}")
                time.sleep(wait)
            else:
                print(f"  Gemini API 최종 오류: {e}")
                # Return empty results for failed keywords
                return [
                    {"original_keyword": kw, "segments": [{"word": kw, "type": "unknown"}]}
                    for kw in keywords
                ]
