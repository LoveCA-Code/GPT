"""Configuration constants for the keyword classifier."""

import os

# Gemini API
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.0-flash"

# File paths
INPUT_FILE = "list.txt"
WORD_TYPES_FILE = "data/word_types.json"
SUB_CATEGORIES_FILE = "data/sub_categories.json"
OUTPUT_CSV = "output/result.csv"

# Processing
BATCH_SIZE = 10  # Number of keywords to send to Gemini at once

# Valid types
VALID_TYPES = ["brand", "adjective", "material", "collection", "celebrity", "category", "other"]

# Types that have sub-category details
DETAIL_TYPES = {
    "brand": ["brand"],
    "material": ["material"],
    "collection": ["brand", "collection", "description"],
    "celebrity": ["celebrity"],
    "category": ["category"],
}
