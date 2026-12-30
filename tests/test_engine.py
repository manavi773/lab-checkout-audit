from src.engine import process_scans

CATALOG = {
    "LAB-101": {"name": "Digital Multimeter"},
    "LAB-102": {"name": "ESP32 Kit"},
}


def test_checkout_and_return_happy_path():
    scans = [
        {"timestamp": "t1", "item_id": "LAB-101", "user_id": "STU-01", "action": "checkout"},
        {"timestamp": "t2", "item_id": "LAB-101", "user_id": "STU-01", "action": "return", "days_out": 2},
    ]
    state, log = process_scans(CATALOG, scans, max_days=7)

    assert state["LAB-101"]["status"] == "available"
    assert state["LAB-101"]["borrower"] is None
    assert [e.status for e in log] == ["ACCEPTED", "ACCEPTED"]


def test_double_checkout_is_flagged_and_preserves_borrower():
    scans = [
        {"timestamp": "t1", "item_id": "LAB-101", "user_id": "STU-01", "action": "checkout"},
        {"timestamp": "t2", "item_id": "LAB-101", "user_id": "STU-02", "action": "checkout"},
    ]
    state, log = process_scans(CATALOG, scans)

    assert state["LAB-101"]["status"] == "checked_out"
    assert state["LAB-101"]["borrower"] == "STU-01"
    assert log[1].status == "FLAGGED"
    assert log[1].reason == "DOUBLE_CHECKOUT"


def test_unknown_item_and_orphan_return_are_logged():
    scans = [
        {"timestamp": "t1", "item_id": "LAB-999", "user_id": "STU-01", "action": "checkout"},
        {"timestamp": "t2", "item_id": "LAB-102", "user_id": "STU-03", "action": "return"},
    ]
    _, log = process_scans(CATALOG, scans)

    assert [(e.status, e.reason) for e in log] == [
        ("FLAGGED", "UNKNOWN_ITEM"),
        ("FLAGGED", "ORPHAN_RETURN"),
    ]