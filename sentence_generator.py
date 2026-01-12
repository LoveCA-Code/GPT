"""
Sentence generator for creating high-scoring variations.
Uses GPT to generate sentences that are semantically similar to target paragraphs.
"""

import os
from typing import List, Dict
from openai import OpenAI
from dotenv import load_dotenv
from embedding_matcher import EmbeddingMatcher

load_dotenv()


class SentenceGenerator:
    """
    Generates sentences optimized for high similarity scores with target paragraphs.
    """

    def __init__(self, api_key: str = None, gpt_model: str = "gpt-4o-mini"):
        """
        Initialize the SentenceGenerator.

        Args:
            api_key: OpenAI API key
            gpt_model: GPT model to use for generation
        """
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.gpt_model = gpt_model
        self.matcher = EmbeddingMatcher(api_key=api_key)

    def generate_similar_sentences(
        self,
        target_paragraph: str,
        num_variations: int = 5,
        style: str = "marketing"
    ) -> List[str]:
        """
        Generate sentences that should score highly with the target paragraph.

        Args:
            target_paragraph: The paragraph to match against
            num_variations: Number of sentence variations to generate
            style: Writing style (marketing, professional, casual, technical)

        Returns:
            List of generated sentences
        """
        style_prompts = {
            "marketing": "engaging, persuasive marketing copy",
            "professional": "professional and formal business language",
            "casual": "casual and friendly conversational tone",
            "technical": "precise technical and analytical language"
        }

        style_description = style_prompts.get(style, style_prompts["marketing"])

        prompt = f"""Given the following paragraph, generate {num_variations} short sentences (10-20 words each) that capture its main message and key concepts. The sentences should be in {style_description}.

Paragraph:
{target_paragraph}

Generate {num_variations} concise sentences that express the core idea. Return only the sentences, one per line, without numbering or bullet points."""

        response = self.client.chat.completions.create(
            model=self.gpt_model,
            messages=[
                {"role": "system", "content": "You are a skilled copywriter who creates clear, impactful sentences."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=500
        )

        content = response.choices[0].message.content.strip()
        sentences = [s.strip() for s in content.split('\n') if s.strip()]

        return sentences

    def generate_and_score(
        self,
        target_paragraph: str,
        num_variations: int = 5,
        style: str = "marketing"
    ) -> List[Dict[str, any]]:
        """
        Generate sentences and score them against the target paragraph.

        Args:
            target_paragraph: The paragraph to match against
            num_variations: Number of variations to generate
            style: Writing style

        Returns:
            List of dicts with 'sentence', 'score', sorted by score (highest first)
        """
        sentences = self.generate_similar_sentences(target_paragraph, num_variations, style)

        results = []
        for sentence in sentences:
            comparison = self.matcher.compare_sentences(sentence, target_paragraph)
            results.append({
                'sentence': sentence,
                'score': comparison['score'],
                'similarity': comparison['similarity']
            })

        results.sort(key=lambda x: x['score'], reverse=True)

        for rank, result in enumerate(results, 1):
            result['rank'] = rank

        return results

    def optimize_sentence(
        self,
        initial_sentence: str,
        target_paragraph: str,
        iterations: int = 3
    ) -> Dict[str, any]:
        """
        Iteratively optimize a sentence to better match a target paragraph.

        Args:
            initial_sentence: Starting sentence
            target_paragraph: Target paragraph to match
            iterations: Number of optimization iterations

        Returns:
            Dict with 'original', 'optimized', 'original_score', 'optimized_score', 'improvement'
        """
        current_sentence = initial_sentence
        original_score = self.matcher.compare_sentences(initial_sentence, target_paragraph)['score']

        for i in range(iterations):
            prompt = f"""Rewrite the following sentence to better capture the meaning and key concepts of the target paragraph. Keep it concise (10-20 words) and natural.

Current sentence:
{current_sentence}

Target paragraph:
{target_paragraph}

Provide only the rewritten sentence, nothing else."""

            response = self.client.chat.completions.create(
                model=self.gpt_model,
                messages=[
                    {"role": "system", "content": "You are an expert at refining sentences for clarity and semantic accuracy."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=150
            )

            current_sentence = response.choices[0].message.content.strip()

        final_score = self.matcher.compare_sentences(current_sentence, target_paragraph)['score']
        improvement = final_score - original_score

        return {
            'original': initial_sentence,
            'optimized': current_sentence,
            'original_score': original_score,
            'optimized_score': final_score,
            'improvement': improvement
        }

    def generate_headlines(
        self,
        target_paragraph: str,
        num_headlines: int = 5
    ) -> List[Dict[str, any]]:
        """
        Generate marketing headlines optimized for the target paragraph.

        Args:
            target_paragraph: Target content
            num_headlines: Number of headlines to generate

        Returns:
            List of headlines with scores
        """
        prompt = f"""Create {num_headlines} compelling marketing headlines (5-12 words each) that capture the essence of this paragraph. Make them attention-grabbing and clear.

Paragraph:
{target_paragraph}

Return only the headlines, one per line, without numbering."""

        response = self.client.chat.completions.create(
            model=self.gpt_model,
            messages=[
                {"role": "system", "content": "You are a creative marketing headline writer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.9,
            max_tokens=300
        )

        content = response.choices[0].message.content.strip()
        headlines = [s.strip() for s in content.split('\n') if s.strip()]

        results = []
        for headline in headlines:
            comparison = self.matcher.compare_sentences(headline, target_paragraph)
            results.append({
                'headline': headline,
                'score': comparison['score'],
                'similarity': comparison['similarity']
            })

        results.sort(key=lambda x: x['score'], reverse=True)

        for rank, result in enumerate(results, 1):
            result['rank'] = rank

        return results
