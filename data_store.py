"""Persistent data storage for word-type mappings and sub-category normalization."""

import json
import os


class DataStore:
    """Manages persistent storage of word→type mappings and sub-category normalization."""

    def __init__(self, word_types_path: str, sub_categories_path: str):
        self.word_types_path = word_types_path
        self.sub_categories_path = sub_categories_path
        self.word_types: dict[str, dict] = {}       # {word: {type, ...details}}
        self.sub_categories: dict[str, dict] = {}   # {type: {original_value: normalized_value}}
        self._load()

    def _load(self):
        """Load saved data from JSON files."""
        if os.path.exists(self.word_types_path):
            with open(self.word_types_path, "r", encoding="utf-8") as f:
                self.word_types = json.load(f)
        if os.path.exists(self.sub_categories_path):
            with open(self.sub_categories_path, "r", encoding="utf-8") as f:
                self.sub_categories = json.load(f)

    def save_word_types(self):
        """Persist word_types to disk."""
        os.makedirs(os.path.dirname(self.word_types_path), exist_ok=True)
        with open(self.word_types_path, "w", encoding="utf-8") as f:
            json.dump(self.word_types, f, ensure_ascii=False, indent=2)

    def save_sub_categories(self):
        """Persist sub_categories to disk."""
        os.makedirs(os.path.dirname(self.sub_categories_path), exist_ok=True)
        with open(self.sub_categories_path, "w", encoding="utf-8") as f:
            json.dump(self.sub_categories, f, ensure_ascii=False, indent=2)

    def get_word_type(self, word: str) -> dict | None:
        """Look up a saved word→type mapping. Returns None if not found."""
        return self.word_types.get(word)

    def set_word_type(self, word: str, type_info: dict):
        """Save a word→type mapping and persist immediately."""
        self.word_types[word] = type_info
        self.save_word_types()

    def get_sub_category_mapping(self, type_name: str, original_value: str) -> str | None:
        """Look up a saved sub-category normalization. Returns None if not found."""
        type_mappings = self.sub_categories.get(type_name, {})
        return type_mappings.get(original_value)

    def set_sub_category_mapping(self, type_name: str, original_value: str, normalized_value: str):
        """Save a sub-category normalization and persist immediately."""
        if type_name not in self.sub_categories:
            self.sub_categories[type_name] = {}
        self.sub_categories[type_name][original_value] = normalized_value
        self.save_sub_categories()

    def has_word(self, word: str, type_name: str) -> bool:
        """Check if a word with a specific type already exists."""
        entry = self.word_types.get(word)
        if entry is None:
            return False
        return entry.get("type") == type_name
