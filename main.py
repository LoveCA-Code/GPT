"""Gemini 키워드 분류 프로그램

키워드를 Gemini API로 의미 기준 분리 → 타입 분류 → 세부 분류 → CSV 저장
"""

import os
import sys

from config import (
    BATCH_SIZE,
    DETAIL_TYPES,
    INPUT_FILE,
    OUTPUT_CSV,
    SUB_CATEGORIES_FILE,
    WORD_TYPES_FILE,
)
from csv_exporter import export_to_csv
from data_store import DataStore
from gemini_client import create_client, segment_keywords
from user_interaction import (
    approve_sub_category,
    approve_word_type,
    handle_unknown_segment,
)


def load_keywords(filepath: str) -> list[str]:
    """Load keywords from a text file, one per line."""
    if not os.path.exists(filepath):
        print(f"오류: 입력 파일 '{filepath}'을 찾을 수 없습니다.")
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        keywords = [line.strip() for line in f if line.strip()]

    if not keywords:
        print(f"오류: 입력 파일 '{filepath}'에 키워드가 없습니다.")
        sys.exit(1)

    print(f"총 {len(keywords)}개 키워드 로드 완료")
    return keywords


def process_batch(client, keywords: list[str], store: DataStore) -> list[dict]:
    """Process a batch of keywords through Gemini and return results."""
    print(f"\n  Gemini API 호출 중... ({len(keywords)}개 키워드)")
    results = segment_keywords(client, keywords)
    return results


def apply_saved_word_types(result: dict, store: DataStore) -> dict:
    """Apply saved word-type mappings to segments where available.

    For segments whose word+type have been seen before, replace with saved data.
    Returns the result with segments updated.
    """
    for seg in result.get("segments", []):
        word = seg.get("word", "")
        saved = store.get_word_type(word)
        if saved is not None:
            # Overwrite segment with saved data, keep 'word'
            seg_word = seg["word"]
            seg.clear()
            seg["word"] = seg_word
            seg.update(saved)
    return result


def step2_manage_word_types(results: list[dict], store: DataStore) -> list[dict]:
    """Step 2: For each segment, check if word+type is new. If so, ask user approval."""
    print("\n" + "=" * 60)
    print("  [Step 2] 단어 타입 관리")
    print("=" * 60)

    for result in results:
        original = result["original_keyword"]
        for seg in result.get("segments", []):
            word = seg.get("word", "")
            seg_type = seg.get("type", "unknown")

            if seg_type == "unknown":
                # Unknown will be handled in step 4
                continue

            # Check if this word+type combo is already saved
            if store.has_word(word, seg_type):
                # Already known — apply saved data
                saved = store.get_word_type(word)
                seg_word = seg["word"]
                seg.clear()
                seg["word"] = seg_word
                seg.update(saved)
                continue

            # New word+type combo — ask user
            details = {k: v for k, v in seg.items() if k not in ("word", "type")}
            confirmed = approve_word_type(original, word, seg_type, details)

            # Update segment
            seg_word = seg["word"]
            seg.clear()
            seg["word"] = seg_word
            seg.update(confirmed)

            # Save to store
            store.set_word_type(word, confirmed)

    return results


def step3_manage_sub_categories(results: list[dict], store: DataStore) -> list[dict]:
    """Step 3: For detail types, check if sub-category values are new. If so, ask user."""
    print("\n" + "=" * 60)
    print("  [Step 3] 세부 분류 관리")
    print("=" * 60)

    for result in results:
        for seg in result.get("segments", []):
            seg_type = seg.get("type", "")
            if seg_type not in DETAIL_TYPES:
                continue

            fields = DETAIL_TYPES[seg_type]
            for field in fields:
                value = seg.get(field, "")
                if not value:
                    continue

                # Check if this value has been mapped before
                saved_mapping = store.get_sub_category_mapping(seg_type, value)
                if saved_mapping is not None:
                    # Apply saved normalization
                    seg[field] = saved_mapping
                    continue

                # New sub-category value — ask user
                normalized = approve_sub_category(seg_type, field, value)
                seg[field] = normalized
                store.set_sub_category_mapping(seg_type, value, normalized)

                # Also update the word_type store with the normalized value
                word = seg.get("word", "")
                if word and word in store.word_types:
                    store.word_types[word][field] = normalized
                    store.save_word_types()

    return results


def step4_handle_unknowns(results: list[dict], store: DataStore) -> list[dict]:
    """Step 4: Handle all unknown-type segments by asking user to classify them."""
    print("\n" + "=" * 60)
    print("  [Step 4] Unknown 타입 처리")
    print("=" * 60)

    has_unknowns = False
    for result in results:
        original = result["original_keyword"]
        for seg in result.get("segments", []):
            if seg.get("type") != "unknown":
                continue

            has_unknowns = True
            word = seg.get("word", "")

            # Check if this unknown word was already resolved in store
            saved = store.get_word_type(word)
            if saved is not None and saved.get("type") != "unknown":
                seg_word = seg["word"]
                seg.clear()
                seg["word"] = seg_word
                seg.update(saved)
                continue

            # Ask user to classify
            confirmed = handle_unknown_segment(original, word)

            seg_word = seg["word"]
            seg.clear()
            seg["word"] = seg_word
            seg.update(confirmed)

            # Save
            store.set_word_type(word, confirmed)

            # Step 3 logic for new sub-categories
            seg_type = confirmed.get("type", "")
            if seg_type in DETAIL_TYPES:
                fields = DETAIL_TYPES[seg_type]
                for field in fields:
                    value = confirmed.get(field, "")
                    if not value:
                        continue
                    saved_mapping = store.get_sub_category_mapping(seg_type, value)
                    if saved_mapping is not None:
                        seg[field] = saved_mapping
                        if word in store.word_types:
                            store.word_types[word][field] = saved_mapping
                            store.save_word_types()
                    else:
                        normalized = approve_sub_category(seg_type, field, value)
                        seg[field] = normalized
                        store.set_sub_category_mapping(seg_type, value, normalized)
                        if word in store.word_types:
                            store.word_types[word][field] = normalized
                            store.save_word_types()

    if not has_unknowns:
        print("  Unknown 타입이 없습니다.")

    return results


def main():
    print("=" * 60)
    print("  Gemini 키워드 분류 프로그램")
    print("=" * 60)

    # Initialize
    store = DataStore(WORD_TYPES_FILE, SUB_CATEGORIES_FILE)
    client = create_client()
    keywords = load_keywords(INPUT_FILE)

    all_results = []

    # Step 1: Segment keywords via Gemini in batches
    print("\n" + "=" * 60)
    print("  [Step 1] 키워드 분리 (Gemini API)")
    print("=" * 60)

    for i in range(0, len(keywords), BATCH_SIZE):
        batch = keywords[i : i + BATCH_SIZE]
        batch_num = (i // BATCH_SIZE) + 1
        total_batches = (len(keywords) + BATCH_SIZE - 1) // BATCH_SIZE
        print(f"\n  배치 {batch_num}/{total_batches}")

        results = process_batch(client, batch, store)

        # Apply any previously saved word-type mappings
        for result in results:
            apply_saved_word_types(result, store)

        all_results.extend(results)

    print(f"\n  총 {len(all_results)}개 키워드 분리 완료")

    # Step 2: Manage word types with user approval
    all_results = step2_manage_word_types(all_results, store)

    # Step 3: Manage sub-category classifications
    all_results = step3_manage_sub_categories(all_results, store)

    # Step 4: Handle unknown types
    all_results = step4_handle_unknowns(all_results, store)

    # Step 5: Export to CSV
    print("\n" + "=" * 60)
    print("  [Step 5] CSV 저장")
    print("=" * 60)
    export_to_csv(all_results, OUTPUT_CSV)

    print("\n" + "=" * 60)
    print("  프로그램 완료!")
    print("=" * 60)


if __name__ == "__main__":
    main()
