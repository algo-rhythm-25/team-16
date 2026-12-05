from transactions import (
    check_income_limit,
    check_balance,
    evaluate_transaction,
    execute_transaction,
    prepare_amount_alert
)

from customers import get_customer

#test 1: income based flagging

assert check_income_limit(15000, 40000) == True
assert check_income_limit(5000, 40000) == False
assert check_income_limit(10000, 40000) == False
assert check_income_limit(10001, 40000) == True

print("TEST 1: Passed")

#test 2: balance based flagging

assert check_balance(30000, 25000) == True
assert check_balance(5000, 25000) == False
assert check_balance(25000, 25000) == False
assert check_balance(25001, 25000) == True
assert check_balance(1, 0) == True

print("TEST 2: Passed")

#test 3: normal transaction

result = evaluate_transaction("C101", 5000)

assert result["severity"] == 0
assert result["reasons"] == []

print("TEST 3: Passed")

#test 4: income limit violation

result = evaluate_transaction("C101", 15000)

assert result["severity"] == 3
assert len(result["reasons"]) == 1
assert "Amount exceeds income-based limit" in result["reasons"]

print("TEST 4: Passed")

#test 5: multiple rule violations

result = evaluate_transaction("C101", 30000)

assert result["severity"] == 4
assert len(result["reasons"]) == 2
assert "Amount exceeds income-based limit" in result["reasons"]
assert "Insufficient bank balance" in result["reasons"]

print("TEST 5: Passed")

#test 6: only balance rule violated

result = evaluate_transaction("C108", 100001)

result = evaluate_transaction("C103", 13000)

assert result["severity"] == 4

print("TEST 6: Passed")

#test 7: invalid customer ID
assert evaluate_transaction("C999", 5000) is None

print("TEST 7: Passed")

#test 8: evaluation must not modify balance
from customers import get_customer

original_balance = get_customer("C101")["balance"]

evaluate_transaction("C101", 5000)

assert get_customer("C101")["balance"] == original_balance

print("TEST 8: Passed")

# TEST 9: Successful transaction

customer = get_customer("C101")
original_balance = customer["balance"]

result = execute_transaction("C101", 5000, True)

assert result["status"] == "SUCCESS"
assert result["previous_balance"] == original_balance
assert result["remaining_balance"] == original_balance - 5000
assert customer["balance"] == original_balance - 5000

# Restore balance for subsequent tests

customer["balance"] = original_balance

print("TEST 9: Passed")


# TEST 10: Insufficient balance

result = execute_transaction("C101", 30000, True)

assert result["status"] == "FAILED"
assert result["reason"] == "Insufficient bank balance"
assert customer["balance"] == original_balance

print("TEST 10: Passed")


# TEST 11: Incorrect PIN

result = execute_transaction("C101", 5000, False)

assert result["status"] == "FAILED"
assert result["reason"] == "PIN verification failed"
assert customer["balance"] == original_balance

print("TEST 11: Passed")


# TEST 12: Transaction equal to available balance

result = execute_transaction("C101", original_balance, True)

assert result["status"] == "SUCCESS"
assert customer["balance"] == 0

customer["balance"] = original_balance

print("TEST 12: Passed")


# TEST 13: Invalid customer ID

result = execute_transaction("C999", 5000, True)

assert result["status"] == "FAILED"
assert result["reason"] == "Invalid customer ID"

print("TEST 13: Passed")


# TEST 14: Invalid transaction amounts

assert execute_transaction("C101", 0, True)["status"] == "FAILED"
assert execute_transaction("C101", -500, True)["status"] == "FAILED"
assert execute_transaction("C101", 500.50, True)["status"] == "FAILED"
assert execute_transaction("C101", "500", True)["status"] == "FAILED"

assert customer["balance"] == original_balance

print("TEST 14: Passed")


# TEST 15: Flagged but permissible transaction

evaluation = evaluate_transaction("C101", 15000)

assert evaluation["severity"] == 3

result = execute_transaction("C101", 15000, True)

assert result["status"] == "SUCCESS"
assert customer["balance"] == original_balance - 15000

customer["balance"] = original_balance

print("TEST 15: Passed")

# Sample behavioural results for integration testing

unusual_behaviour = {
    "flagged": True,
    "severity": 3,
    "average": 300,
    "threshold": 900,
    "history_count": 5
}

normal_behaviour = {
    "flagged": False,
    "severity": 0,
    "average": 300,
    "threshold": 900,
    "history_count": 5
}

insufficient_history = {
    "flagged": False,
    "severity": 0,
    "average": None,
    "threshold": None,
    "history_count": 2
}


# TEST 16: Behavioural anomaly only

result = evaluate_transaction("C101", 5000, unusual_behaviour)

assert result["severity"] == 3
assert result["reasons"] == ["Unusual transaction amount"]

print("TEST 16: Passed")


# TEST 17: Normal behavioural result

result = evaluate_transaction("C101", 500, normal_behaviour)

assert result["severity"] == 0
assert result["reasons"] == []

print("TEST 17: Passed")


# TEST 18: Income and behavioural rules violated

result = evaluate_transaction("C101", 15000, unusual_behaviour)

assert result["severity"] == 3
assert len(result["reasons"]) == 2

print("TEST 18: Passed")


# TEST 19: All three rules violated

result = evaluate_transaction("C101", 30000, unusual_behaviour)

assert result["severity"] == 4
assert len(result["reasons"]) == 3

print("TEST 19: Passed")


# TEST 20: Insufficient behavioural history

result = evaluate_transaction("C101", 5000, insufficient_history)

assert result["severity"] == 0
assert result["reasons"] == []

print("TEST 20: Passed")


# TEST 21: Behavioural evidence retained

result = evaluate_transaction("C101", 5000, unusual_behaviour)

assert result["behaviour"]["average"] == 300
assert result["behaviour"]["threshold"] == 900
assert result["behaviour"]["history_count"] == 5

print("TEST 21: Passed")


# TEST 22: Behaviour module unavailable

result = evaluate_transaction("C101", 15000)

assert result["behaviour"] is None
assert result["severity"] == 3

print("TEST 22: Passed")

# TEST 23: Normal transaction generates no alert

evaluation = evaluate_transaction("C101", 500)

alert_data = prepare_amount_alert(evaluation, 1, "T0001")

assert alert_data is None

print("TEST 23: Passed")


# TEST 24: Income-based alert

evaluation = evaluate_transaction("C101", 15000)

alert_data = prepare_amount_alert(evaluation, 2, "T0002")

assert alert_data["severity"] == 3
assert alert_data["customer_id"] == "C101"
assert alert_data["event_id"] == 2
assert alert_data["details"]["transaction_id"] == "T0002"
assert alert_data["details"]["amount"] == 15000

assert alert_data["details"]["outcome_at_detection"] == "PENDING_PIN"

print("TEST 24: Passed")


# TEST 25: Insufficient balance alert

evaluation = evaluate_transaction("C101", 30000)

alert_data = prepare_amount_alert(evaluation, 3, "T0003")

assert alert_data["severity"] == 4
assert len(alert_data["reasons"]) == 2
assert alert_data["details"]["balance_at_detection"] == 25000

assert alert_data["details"]["outcome_at_detection"] == (
    "REJECTED_INSUFFICIENT_BALANCE"
)

print("TEST 25: Passed")


# TEST 26: Behavioural anomaly evidence

evaluation = evaluate_transaction(
    "C101", 5000, unusual_behaviour
)

alert_data = prepare_amount_alert(evaluation, 4, "T0004")

assert alert_data["severity"] == 3

assert alert_data["details"]["behaviour"]["average"] == 300
assert alert_data["details"]["behaviour"]["threshold"] == 900
assert alert_data["details"]["behaviour"]["history_count"] == 5

print("TEST 26: Passed")


# TEST 27: Alert preserves original evidence

evaluation = evaluate_transaction(
    "C101", 15000, unusual_behaviour.copy()
)

alert_data = prepare_amount_alert(evaluation, 5, "T0005")

evaluation["reasons"].clear()
evaluation["behaviour"]["average"] = 1000

assert len(alert_data["reasons"]) == 2
assert alert_data["details"]["behaviour"]["average"] == 300

print("TEST 27: Passed")


# TEST 28: Invalid customer evaluation

assert prepare_amount_alert(None, 6, "T0006") is None

print("TEST 28: Passed")

print("\nAll transaction tests passed.")
