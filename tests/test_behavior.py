import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import behavior

def reset_behavior():
    """Clear stored customer histories before each test."""
    behavior.behavior.clear()


def test_empty_history():
    reset_behavior()

    assert behavior.calculate_average("C101") is None


def test_four_observations():
    reset_behavior()

    for amount in [100, 200, 300, 400]:
        behavior.update_history("C101", amount)

    result = behavior.check_unusual_amount("C101", 2000)

    assert result["flagged"] is False
    assert result["history_count"] == 4
    assert result["threshold"] is None


def test_five_observations():
    reset_behavior()

    for amount in [100, 200, 300, 400, 500]:
        behavior.update_history("C101", amount)

    result = behavior.check_unusual_amount("C101", 2000)

    assert result["flagged"] is True
    assert result["average"] == 300
    assert result["threshold"] == 900
    assert result["severity"] == 3


def test_exact_threshold():
    reset_behavior()

    for amount in [100, 200, 300, 400, 500]:
        behavior.update_history("C101", amount)

    result = behavior.check_unusual_amount("C101", 900)

    assert result["flagged"] is False


def test_amount_above_threshold():
    reset_behavior()

    for amount in [100, 200, 300, 400, 500]:
        behavior.update_history("C101", amount)

    result = behavior.check_unusual_amount("C101", 901)

    assert result["flagged"] is True


def test_two_customers():
    reset_behavior()

    for amount in [100, 200, 300, 400, 500]:
        behavior.update_history("C101", amount)

    for amount in [1000, 2000, 3000, 4000, 5000]:
        behavior.update_history("C102", amount)

    assert behavior.calculate_average("C101") == 300
    assert behavior.calculate_average("C102") == 3000


def test_twenty_first_transaction():
    reset_behavior()

    for amount in range(1, 22):
        behavior.update_history("C101", amount)

    history = behavior.behavior["C101"]["transaction_history"]

    assert history.size() == 20
    assert history.front.value == 2
    assert history.rear.value == 21


def test_running_sum_after_eviction():
    reset_behavior()

    for amount in range(1, 22):
        behavior.update_history("C101", amount)

    assert behavior.behavior["C101"]["running_sum"] == 230
    assert behavior.calculate_average("C101") == 11.5


def test_check_does_not_modify_history():
    reset_behavior()

    for amount in [100, 200, 300, 400, 500]:
        behavior.update_history("C101", amount)

    before = (
        behavior.behavior["C101"]["transaction_history"].size(),
        behavior.behavior["C101"]["running_sum"]
    )

    behavior.check_unusual_amount("C101", 2000)

    after = (
        behavior.behavior["C101"]["transaction_history"].size(),
        behavior.behavior["C101"]["running_sum"]
    )

    assert before == after


def test_invalid_customer():
    reset_behavior()

    result = behavior.check_unusual_amount("INVALID", 2000)

    assert result["flagged"] is False
    assert result["severity"] == behavior.config.severity_invalid_id
    assert result["history_count"] == 0


def test_initialization_is_idempotent():
    reset_behavior()

    behavior.update_history("C101", 100)
    behavior.initialize_behavior("C101")
    behavior.initialize_behavior("C101")

    assert behavior.calculate_average("C101") == 100
    assert behavior.behavior["C101"]["transaction_history"].size() == 1


if __name__ == "__main__":
    test_empty_history()
    test_four_observations()
    test_five_observations()
    test_exact_threshold()
    test_amount_above_threshold()
    test_two_customers()
    test_twenty_first_transaction()
    test_running_sum_after_eviction()
    test_check_does_not_modify_history()
    test_invalid_customer()
    test_initialization_is_idempotent()

    print("All 11 behavior tests passed!")
