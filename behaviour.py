import config
from queue_ds import Queue
from customers import customer_exists
behaviour = {}

def initialize_behaviour(customer_id):
    if not customer_exists(customer_id):
        return

    if customer_id not in behaviour:
        behaviour[customer_id] = {
            "transaction_history": Queue(),
            "running_sum": 0
        }

def calculate_average(customer_id):
    if customer_id not in behaviour:
        return None

    history = behaviour[customer_id]["transaction_history"]
    count = history.size()

    if count == 0:
        return None

    return behaviour[customer_id]["running_sum"] / count


def check_unusual_amount(customer_id, amount):
    # Check whether the customer actually exists
    if not customer_exists(customer_id):
        return {
            "flagged": False,
            "severity": config.severity_normal,
            "average": None,
            "threshold": None,
            "history_count": 0
        }

    # Create a behaviour record if one doesn't exist
    initialize_behaviour(customer_id)

    history = behaviour[customer_id]["transaction_history"]
    count = history.size()
    average = calculate_average(customer_id)

    # Not enough historical data
    if count < config.min_history:
        return {
            "flagged": False,
            "severity": config.severity_normal,
            "average": average,
            "threshold": None,
            "history_count": count
        }

    # Calculate the anomaly threshold
    threshold = max(
        config.anomaly_multiplier * average,
        config.min_amount_threshold
    )

    flagged = amount > threshold

    return {
        "flagged": flagged,
        "severity": (
            config.severity_unusual_amount
            if flagged
            else config.severity_normal
        ),
        "average": average,
        "threshold": threshold,
        "history_count": count
    }

def update_history(customer_id, amount):
    if not customer_exists(customer_id):
        return

    if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
        return

    initialize_behaviour(customer_id)

    history = behaviour[customer_id]["transaction_history"]

    if history.size() >= config.history_size:
        oldest_amount = history.dequeue()
        behaviour[customer_id]["running_sum"] -= oldest_amount

    history.enqueue(amount)
    behaviour[customer_id]["running_sum"] += amount

