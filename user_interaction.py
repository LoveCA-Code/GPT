"""User interaction functions for approval and input collection."""

from config import VALID_TYPES, DETAIL_TYPES

TYPE_DISPLAY = {
    "brand": "Brand",
    "adjective": "Adjective",
    "material": "Material",
    "collection": "Collection",
    "celebrity": "Celebrity",
    "category": "Category",
    "other": "Other",
}

TYPE_NUMBERS = {str(i + 1): t for i, t in enumerate(VALID_TYPES)}


def approve_word_type(original_keyword: str, word: str, type_name: str, details: dict) -> dict:
    """Ask user to approve or change a word's type classification.

    Args:
        original_keyword: The original full keyword
        word: The segmented word
        type_name: The proposed type
        details: Additional detail fields from Gemini

    Returns:
        dict with confirmed type and details
    """
    print(f"\n{'='*60}")
    print(f"  원본 키워드: {original_keyword}")
    print(f"  새 단어:     {word}")
    print(f"  분류 타입:   {type_name} ({TYPE_DISPLAY.get(type_name, type_name)})")
    if details:
        for k, v in details.items():
            print(f"    {k}: {v}")
    print(f"{'='*60}")

    user_input = input("승인하시겠습니까? (y/Enter=승인, n=변경): ").strip().lower()

    if user_input in ("y", ""):
        # Approved as-is
        result = {"type": type_name}
        result.update(details)
        return result

    # User wants to change the type
    return prompt_type_change(word)


def prompt_type_change(word: str) -> dict:
    """Prompt user to select a new type and enter details.

    Args:
        word: The word to reclassify

    Returns:
        dict with new type and details
    """
    print(f"\n'{word}'의 새 타입을 선택하세요:")
    for i, t in enumerate(VALID_TYPES):
        print(f"  {i+1}. {TYPE_DISPLAY[t]}")

    while True:
        choice = input("타입 선택 (이름 또는 번호): ").strip().lower()
        if choice in VALID_TYPES:
            new_type = choice
            break
        elif choice in TYPE_NUMBERS:
            new_type = TYPE_NUMBERS[choice]
            break
        else:
            print("올바른 타입을 입력해주세요.")

    # Collect details for the new type
    details = collect_type_details(new_type)
    result = {"type": new_type}
    result.update(details)
    return result


def collect_type_details(type_name: str) -> dict:
    """Collect detail fields for a given type via user input.

    Args:
        type_name: The type to collect details for

    Returns:
        dict of detail field values
    """
    details = {}
    if type_name in DETAIL_TYPES:
        fields = DETAIL_TYPES[type_name]
        for field in fields:
            value = input(f"  {field} 입력: ").strip()
            details[field] = value
    return details


def approve_sub_category(type_name: str, field_name: str, original_value: str) -> str:
    """Ask user to confirm or rename a sub-category value.

    Args:
        type_name: The type (e.g., 'brand')
        field_name: The field name (e.g., 'brand')
        original_value: The original value from Gemini

    Returns:
        The normalized value to use
    """
    print(f"\n{'─'*50}")
    print(f"  [{TYPE_DISPLAY.get(type_name, type_name)}] 새 세부 분류 발견")
    print(f"  원본 값: {original_value}")
    print(f"{'─'*50}")

    user_input = input(f"저장할 이름을 입력하세요 (Enter={original_value}): ").strip()

    if user_input == "":
        return original_value
    return user_input


def handle_unknown_segment(original_keyword: str, word: str) -> dict:
    """Handle an unknown-type segment by asking user to classify it.

    Args:
        original_keyword: The original full keyword
        word: The unknown word

    Returns:
        dict with assigned type and details
    """
    print(f"\n{'*'*60}")
    print(f"  [Unknown 처리]")
    print(f"  원본 키워드: {original_keyword}")
    print(f"  분류 필요 단어: {word}")
    print(f"{'*'*60}")

    return prompt_type_change(word)
