def _parse_sequence(raw_text: str) -> list[str]:
    # Accept comma-separated or newline-separated filenames.
    normalized = raw_text.replace("\n", ",")
    return [item.strip() for item in normalized.split(",") if item.strip()]


def compare_planogram(expected_text: str, actual_text: str) -> dict:
    expected = _parse_sequence(expected_text)
    actual = _parse_sequence(actual_text)

    max_length = max(len(expected), len(actual))
    differences = []
    for index in range(max_length):
        expected_item = expected[index] if index < len(expected) else "(missing)"
        actual_item = actual[index] if index < len(actual) else "(missing)"
        if expected_item != actual_item:
            differences.append({
                "Position": index + 1,
                "Expected": expected_item,
                "Found": actual_item,
            })

    return {
        "expected": expected,
        "actual": actual,
        "compliant": expected == actual,
        "differences": differences,
    }
