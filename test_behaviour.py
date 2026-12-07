import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import behaviour

def reset_behaviour():
    """Clear stored customer histories before each test."""
    behaviour.behaviour.clear()


def test_empty_history():
    reset_behaviour()

    assert behaviour.calculate_average("C101") is None


def test_four_observations():
    reset_behaviour()

    for amount in [100, 200, 300, 400]:
        behaviour.update_history("C101", amount)

    result = behaviour.check_unusual_amount("C101", 2000)

    assert result["flagged"] is False
    assert result["history_count"] == 4
    assert result["threshold"] is None


def test_five_observations():
    reset_behaviour()

    for amount in [100, 200, 300, 400, 500]:
        behaviour.update_history("C101", amount)

    result = behaviour.check_unusual_amount("C101", 2000)

    assert result["flagged"] is True
    assert result["average"] == 300
    assert result["threshold"] == 900
    assert result["severity"] == 3


def test_exact_threshold():
    reset_behaviour()

    for amount in [100, 200, 300, 400, 500]:
        behaviour.update_history("C101", amount)

    result = behaviour.check_unusual_amount("C101", 900)

    assert result["flagged"] is False


def test_amount_above_threshold():
    reset_behaviour()

    for amount in [100, 200, 300, 400, 500]:
        behaviour.update_history("C101", amount)

    result = behaviour.check_unusual_amount("C101", 901)

    assert result["flagged"] is True


def test_two_customers():
    reset_behaviour()

    for amount in [100, 200, 300, 400, 500]:
        behaviour.update_history("C101", amount)

    for amount in [1000, 2000, 3000, 4000, 5000]:
        behaviour.update_history("C102", amount)

    assert behaviour.calculate_average("C101") == 300
    assert behaviour.calculate_average("C102") == 3000


def test_twenty_first_transaction():
    reset_behaviour()

    for amount in range(1, 22):
        behaviour.update_history("C101", amount)

    history = behaviour.behaviour["C101"]["transaction_history"]

    assert history.size() == 20
    assert history.front.value == 2
    assert history.rear.value == 21


def test_running_sum_after_eviction():
    reset_behaviour()

    for amount in range(1, 22):
        behaviour.update_history("C101", amount)

    assert behaviour.behaviour["C101"]["running_sum"] == 230
    assert behaviour.calculate_average("C101") == 11.5


def test_check_does_not_modify_history():
    reset_behaviour()

    for amount in [100, 200, 300, 400, 500]:
        behaviour.update_history("C101", amount)

    before = (
        behaviour.behaviour["C101"]["transaction_history"].size(),
        behaviour.behaviour["C101"]["running_sum"]
    )

    behaviour.check_unusual_amount("C101", 2000)

    after = (
        behaviour.behaviour["C101"]["transaction_history"].size(),
        behaviour.behaviour["C101"]["running_sum"]
    )

    assert before == after


def test_invalid_customer():
    reset_behaviour()

    result = behaviour.check_unusual_amount("INVALID", 2000)

    assert result["flagged"] is False
    assert result["severity"] == behaviour.config.severity_normal
    assert result["history_count"] == 0


def test_initialization_is_idempotent():
    reset_behaviour()

    behaviour.update_history("C101", 100)
    behaviour.initialize_behaviour("C101")
    behaviour.initialize_behaviour("C101")

    assert behaviour.calculate_average("C101") == 100
    assert behaviour.behaviour["C101"]["transaction_history"].size() == 1

def test_update_history_rejects_invalid_amounts():
    reset_behaviour()

    behaviour.initialize_behaviour("C101")

    invalid_amounts = [0, -100, 250.5, "500", True]

    for amount in invalid_amounts:
        behaviour.update_history("C101", amount)

    assert behaviour.behaviour["C101"]["transaction_history"].size() == 0
    assert behaviour.behaviour["C101"]["running_sum"] == 0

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
    test_update_history_rejects_invalid_amounts()
    
    print("All 12 behaviour tests passed!")



