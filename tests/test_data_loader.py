from phase1.data_loader import batched


def test_batched_preserves_records_and_remainder() -> None:
    records = [{"id": number} for number in range(5)]

    assert list(batched(records, 2)) == [records[:2], records[2:4], records[4:]]


def test_batched_empty_input() -> None:
    assert list(batched([], 10)) == []

