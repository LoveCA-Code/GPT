# CLAUDE.md

## Project Overview

**Gemini 키워드 분류 프로그램** — A Python CLI tool that uses Google's Gemini API to segment Korean keywords by meaning, classify each segment into types (brand, material, collection, celebrity, category, etc.), and export results to CSV.

The program is designed for e-commerce/luxury goods keyword analysis. It breaks compound Korean keywords (e.g., "티파니볼드한골드링크고현정팔찌") into meaningful segments and classifies each one.

## Repository Structure

```
GPT/
├── main.py              # Entry point — orchestrates the 5-step pipeline
├── config.py            # Configuration: API key, file paths, constants
├── gemini_client.py     # Gemini API client for keyword segmentation
├── data_store.py        # Persistent JSON storage for word-type & sub-category mappings
├── user_interaction.py  # User prompts, approval flows, type selection
├── csv_exporter.py      # CSV output generation
├── requirements.txt     # Python dependencies
├── list.txt             # Input keyword list (one keyword per line)
├── .gitignore
├── README.md
├── CLAUDE.md            # This file
├── data/                # Persistent state (gitignored)
│   ├── word_types.json      # word → {type, ...details} mappings
│   └── sub_categories.json  # type → {original → normalized} mappings
└── output/              # Generated output (gitignored)
    └── result.csv       # Final classified CSV
```

## Architecture & Data Flow

The program runs a 5-step sequential pipeline:

1. **Step 1 — Keyword Segmentation**: Reads `list.txt`, sends keywords to Gemini API in batches of 10. Gemini returns JSON with segmented words and their types.
2. **Step 2 — Word-Type Management**: For each new word+type pair, asks user approval (y/n). If rejected, user picks a new type and enters details. Persists to `data/word_types.json`.
3. **Step 3 — Sub-Category Normalization**: For detail types (brand, material, collection, celebrity, category), checks if sub-category values are new. User can rename/normalize them. Persists to `data/sub_categories.json`.
4. **Step 4 — Unknown Handling**: Processes any `unknown`-type segments — user assigns a type and enters details.
5. **Step 5 — CSV Export**: Writes results to `output/result.csv` with columns: 키워드, 브랜드, 브랜드 세부, 컬렉션, 컬렉션 세부, 소재, 소재 세부, 카테고리, 카테고리 세부.

### Persistence

- `data/word_types.json` and `data/sub_categories.json` store learned mappings.
- Data is saved immediately on every new entry (crash-safe).
- On subsequent runs, known words skip user prompts.

## Setup & Running

```bash
# Install dependencies
pip install -r requirements.txt

# Set Gemini API key
export GEMINI_API_KEY='your-api-key-here'

# Add keywords to list.txt (one per line)
# Then run:
python main.py
```

### Requirements

- Python 3.10+ (uses `X | None` type hints)
- `google-genai` package (Google Generative AI SDK)
- A valid Gemini API key (set via `GEMINI_API_KEY` environment variable)

## Key Configuration (config.py)

| Variable | Default | Description |
|---|---|---|
| `GEMINI_MODEL` | `gemini-2.0-flash` | Gemini model to use |
| `BATCH_SIZE` | `10` | Keywords per API call |
| `INPUT_FILE` | `list.txt` | Input keywords file |
| `OUTPUT_CSV` | `output/result.csv` | Output CSV path |
| `WORD_TYPES_FILE` | `data/word_types.json` | Persistent word-type mappings |
| `SUB_CATEGORIES_FILE` | `data/sub_categories.json` | Persistent sub-category mappings |

## Segment Types

| Type | Detail Fields | Description |
|---|---|---|
| `brand` | `brand` | Brand name (e.g., 티파니앤코) |
| `adjective` | — | Adjective/modifier (e.g., 볼드한) |
| `material` | `material` | Material (e.g., 골드, 실버) |
| `collection` | `brand`, `collection`, `description` | Product collection |
| `celebrity` | `celebrity` | Celebrity name |
| `category` | `category` | Product category (e.g., 팔찌, 반지) |
| `other` | — | Catch-all for uncategorized words |
| `unknown` | — | Unclassified (resolved in Step 4) |

## Development Conventions

- **Language**: Python 3.10+. Use type hints (`dict`, `list`, `str | None`).
- **Encoding**: All file I/O uses `utf-8`. CSV uses `utf-8-sig` for Excel compatibility.
- **Persistence**: JSON files in `data/`. Save immediately after mutation.
- **Error handling**: Gemini API calls retry 3 times with exponential backoff. On final failure, segments are marked `unknown`.
- **User interaction**: All user prompts go through `user_interaction.py`. The program is interactive (stdin).
- **No external state**: No database. All state is in local JSON files.

## Modifying the Program

- **Adding a new type**: Update `VALID_TYPES` and `DETAIL_TYPES` in `config.py`, add display name in `user_interaction.py:TYPE_DISPLAY`.
- **Changing Gemini prompt**: Edit `SYSTEM_PROMPT` in `gemini_client.py`.
- **Changing CSV format**: Edit `headers` and `build_csv_row()` in `csv_exporter.py`.
- **Changing batch size**: Update `BATCH_SIZE` in `config.py`.
