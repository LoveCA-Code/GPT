"""CSV export functionality for classified keyword results."""

import csv
import os


def export_to_csv(results: list[dict], output_path: str):
    """Export classified keyword results to CSV.

    CSV columns:
    키워드, 브랜드, 브랜드 세부, 컬렉션, 컬렉션 세부, 소재, 소재 세부, 카테고리, 카테고리 세부

    Args:
        results: List of keyword result dicts with segments
        output_path: Path to write the CSV file
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    headers = [
        "키워드",
        "브랜드",
        "브랜드 세부",
        "컬렉션",
        "컬렉션 세부",
        "소재",
        "소재 세부",
        "카테고리",
        "카테고리 세부",
    ]

    rows = []
    for result in results:
        row = build_csv_row(result)
        rows.append(row)

    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nCSV 저장 완료: {output_path} ({len(rows)}개 키워드)")


def build_csv_row(result: dict) -> dict:
    """Build a single CSV row from a classified keyword result.

    Args:
        result: A keyword result dict with original_keyword and segments

    Returns:
        dict mapping header names to values
    """
    keyword = result["original_keyword"]
    segments = result.get("segments", [])

    # Collect values from segments
    brands = []
    collections = []
    materials = []
    categories = []

    for seg in segments:
        seg_type = seg.get("type", "")

        if seg_type == "brand":
            brand_val = seg.get("brand", "")
            if brand_val:
                brands.append(brand_val)

        elif seg_type == "collection":
            # Collection also contributes brand info
            brand_val = seg.get("brand", "")
            if brand_val and brand_val not in brands:
                brands.append(brand_val)
            coll_val = seg.get("collection", "")
            if coll_val:
                collections.append(coll_val)

        elif seg_type == "material":
            mat_val = seg.get("material", "")
            if mat_val:
                materials.append(mat_val)

        elif seg_type == "category":
            cat_val = seg.get("category", "")
            if cat_val:
                categories.append(cat_val)

    brand_detail = ", ".join(brands) if brands else ""
    collection_detail = ", ".join(collections) if collections else ""
    material_detail = ", ".join(materials) if materials else ""
    category_detail = ", ".join(categories) if categories else ""

    return {
        "키워드": keyword,
        "브랜드": "브랜드" if brand_detail else "",
        "브랜드 세부": brand_detail,
        "컬렉션": "컬렉션" if collection_detail else "",
        "컬렉션 세부": collection_detail,
        "소재": "소재" if material_detail else "",
        "소재 세부": material_detail,
        "카테고리": "카테고리" if category_detail else "",
        "카테고리 세부": category_detail,
    }
