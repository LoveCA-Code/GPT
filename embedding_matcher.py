"""
Embedding-based sentence matcher using OpenAI embeddings.
Finds the most similar paragraphs to a given sentence.
"""

import os
from typing import List, Dict, Tuple
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class EmbeddingMatcher:
    """
    A tool for matching sentences to paragraphs using OpenAI embeddings.
    """

    def __init__(self, model: str = "text-embedding-3-small", api_key: str = None):
        """
        Initialize the EmbeddingMatcher.

        Args:
            model: OpenAI embedding model to use
            api_key: OpenAI API key (if not provided, reads from OPENAI_API_KEY env var)
        """
        self.model = model
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))

    def get_embedding(self, text: str) -> np.ndarray:
        """
        Get embedding vector for a text.

        Args:
            text: Input text to embed

        Returns:
            Embedding vector as numpy array
        """
        text = text.replace("\n", " ")
        response = self.client.embeddings.create(
            input=[text],
            model=self.model
        )
        return np.array(response.data[0].embedding)

    def get_embeddings_batch(self, texts: List[str]) -> List[np.ndarray]:
        """
        Get embedding vectors for multiple texts in batch.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        texts = [text.replace("\n", " ") for text in texts]
        response = self.client.embeddings.create(
            input=texts,
            model=self.model
        )
        return [np.array(item.embedding) for item in response.data]

    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two vectors.

        Args:
            vec1: First vector
            vec2: Second vector

        Returns:
            Cosine similarity score (-1 to 1)
        """
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        return dot_product / (norm1 * norm2)

    def similarity_to_percentage(self, similarity: float) -> float:
        """
        Convert cosine similarity (-1 to 1) to percentage (0 to 100).

        Args:
            similarity: Cosine similarity score

        Returns:
            Percentage score (0-100)
        """
        return ((similarity + 1) / 2) * 100

    def match_sentence_to_paragraphs(
        self,
        sentence: str,
        paragraphs: List[str],
        top_k: int = None
    ) -> List[Dict[str, any]]:
        """
        Find the most similar paragraphs to a sentence.

        Args:
            sentence: Target sentence to match
            paragraphs: List of paragraphs to search through
            top_k: Number of top results to return (None = all)

        Returns:
            List of dicts with 'paragraph', 'similarity', 'score' (0-100), 'rank'
        """
        # Get embeddings
        sentence_embedding = self.get_embedding(sentence)
        paragraph_embeddings = self.get_embeddings_batch(paragraphs)

        # Calculate similarities
        results = []
        for i, (paragraph, para_embedding) in enumerate(zip(paragraphs, paragraph_embeddings)):
            similarity = self.cosine_similarity(sentence_embedding, para_embedding)
            score = self.similarity_to_percentage(similarity)
            results.append({
                'paragraph': paragraph,
                'similarity': similarity,
                'score': score,
                'index': i
            })

        # Sort by similarity (descending)
        results.sort(key=lambda x: x['similarity'], reverse=True)

        # Add rank
        for rank, result in enumerate(results, 1):
            result['rank'] = rank

        # Return top_k if specified
        if top_k is not None:
            results = results[:top_k]

        return results

    def find_best_match(self, sentence: str, paragraphs: List[str]) -> Dict[str, any]:
        """
        Find the single best matching paragraph.

        Args:
            sentence: Target sentence
            paragraphs: List of paragraphs

        Returns:
            Dict with best match information
        """
        results = self.match_sentence_to_paragraphs(sentence, paragraphs, top_k=1)
        return results[0] if results else None

    def compare_sentences(self, sentence1: str, sentence2: str) -> Dict[str, any]:
        """
        Compare two sentences and return similarity metrics.

        Args:
            sentence1: First sentence
            sentence2: Second sentence

        Returns:
            Dict with similarity metrics
        """
        emb1 = self.get_embedding(sentence1)
        emb2 = self.get_embedding(sentence2)
        similarity = self.cosine_similarity(emb1, emb2)
        score = self.similarity_to_percentage(similarity)

        return {
            'sentence1': sentence1,
            'sentence2': sentence2,
            'similarity': similarity,
            'score': score
        }
