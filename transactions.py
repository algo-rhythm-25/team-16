from config import (
    income_limit_percentage,
    severity_normal,
    severity_income_limit,
    severity_insufficient_balance,
    severity_unusual_amount
)

from customers import (
    get_customer,
    validate_amount,
    validate_recipient
)

from events import next_event_id

from authentication import verify_transaction_pin

from behaviour import check_unusual_amount, update_history

#true => rule violated
#false => rule not violated

def check_income_limit(amount, income):
    limit = income_limit_percentage * income

    if amount > limit:
        return True
    else:
        return False

def check_balance(amount, balance):

    if amount > balance:
        return True
    else:
        return False

def evaluate_transaction(customer_id, amount, behaviour_result=None):

    customer = get_customer(customer_id)

    if customer is None:
        return None

    income = customer["income"]
    balance = customer["balance"]

    severity = severity_normal
    reasons = []

    # Rule 1: Income-based limit

    if check_income_limit(amount, income):

        severity = max(severity, severity_income_limit)
        reasons.append("Amount exceeds income-based limit")

    # Rule 2: Personalised behavioural limit

    if behaviour_result is not None:

        if behaviour_result["flagged"]:

            severity = max(severity, severity_unusual_amount)
            reasons.append("Unusual transaction amount")

    # Rule 3: Available bank balance

    if check_balance(amount, balance):

        severity = max(severity, severity_insufficient_balance)
        reasons.append("Insufficient bank balance")

    return {
        "customer_id": customer_id,
        "amount": amount,
        "severity": severity,
        "reasons": reasons,
        "income_limit": income_limit_percentage * income,
        "balance": balance,
        "behaviour": behaviour_result
    }
def prepare_amount_alert(evaluation, event_id, transaction_id):

    if evaluation is None:
        return None

    if evaluation["severity"] == severity_normal:
        return None
    #determine transaction outcome at detection

    if evaluation["amount"] > evaluation["balance"]:
        outcome = "REJECTED_INSUFFICIENT_BALANCE"
    else:
        outcome = "PENDING_PIN"

    #preserve behavioural evidence
    behaviour_details = evaluation["behaviour"]

    if behaviour_details is not None:
        behaviour_details = behaviour_details.copy()

    #prepare alert information
    return {
        "event_id": event_id,
        "customer_id": evaluation["customer_id"],
        "severity": evaluation["severity"],
        "reasons": evaluation["reasons"].copy(),
        "event_type": "TRANSACTION",

        "details": {
            "transaction_id": transaction_id,
            "amount": evaluation["amount"],
            "income_limit": evaluation["income_limit"],
            "balance_at_detection": evaluation["balance"],
            "behaviour": behaviour_details,
            "outcome_at_detection": outcome
        }
    }
# Complete a transaction after successful authentication

def execute_transaction(customer_id, amount, pin_verified):

    customer = get_customer(customer_id)

    if customer is None:
        return {
            "status": "FAILED",
            "reason": "Invalid customer ID"
        }

    # Ensure the amount is valid

    if type(amount) != int or amount <= 0:
        return {
            "status": "FAILED",
            "reason": "Invalid transaction amount"
        }

    # Check available balance

    if check_balance(amount, customer["balance"]):
        return {
            "status": "FAILED",
            "reason": "Insufficient bank balance"
        }

    # Check authentication result

    if not pin_verified:
        return {
            "status": "FAILED",
            "reason": "PIN verification failed"
        }

    # Store balance before completing transaction

    previous_balance = customer["balance"]

    # Complete transaction

    customer["balance"] -= amount

    return {
        "status": "SUCCESS",
        "customer_id": customer_id,
        "amount": amount,
        "previous_balance": previous_balance,
        "remaining_balance": customer["balance"]
    }

def process_transaction(customer_id, alert_handler=None):

    print("\n----- MAKE A TRANSACTION -----")

    #step 1: select a payment method

    print("1. Phone number")
    print("2. QR Code")
    print("3. Cancel transaction")

    choice = input("Select payment method: ").strip()

    if choice == "1":
        method = "phone"
        recipient = input("Enter recipient phone number: ")

    elif choice == "2":
        method = "qr"
        recipient = input("Enter recipient UPI ID: ")

    elif choice == "3":
        print("Transaction cancelled.")
        return

    else:
        print("Invalid payment method.")
        return

    #step 2: validate recipient

    recipient = recipient.strip()

    if not validate_recipient(recipient, method):
        print("Invalid recipient details")
        return

    #step 3: accept and validate transaction amt

    raw_amount = input("Enter transaction amount (Rs.): ")

    event_id = next_event_id()

    amount = validate_amount(raw_amount)

    if amount is None:
        print("Invalid transaction amount")
        return

    transaction_id = f"T{event_id:04d}"
    print("Event ID:", event_id)
    print("Transaction ID:", transaction_id)

    #step 4: check personalised behaviour
    behaviour_result = check_unusual_amount(customer_id, amount)

    evaluation = evaluate_transaction(customer_id, amount, behaviour_result)

    if evaluation is None:
        print("Invalid customer ID.")
        return

    #step 5: identify sus activity
    if evaluation["severity"] > severity_normal:

        print("\nSuspcious activity detected.")
        print("Severity:", evaluation["severity"])

        print("Reasons:")

        for reason in evaluation["reasons"]:
            print("-", reason)

        alert_data = prepare_amount_alert(
            evaluation,
            event_id,
            transaction_id
        )

        if alert_handler is not None:
            alert_handler(alert_data)
        else:
            print("Alert storage pending integration.")
            #integrate alert storage here
    else:
        print("\nNo suspicious amount detected.")
    
    #step 6: check if payment can proceed

    if amount > evaluation["balance"]:
        print("Transaction rejected: Insufficient bank balance.")
        return 
    
    #step 7: pin verification (PENDING INTEGRATION)

    pin_verified = verify_transaction_pin(
        customer_id,
        alert_handler=alert_handler,
        transaction_id=transaction_id
    )

    if not pin_verified:
        print("Transaction rejected: PIN verification failed.")
        return

    #step 8: execute transaction

    result = execute_transaction(
        customer_id,
        amount,
        pin_verified
    )

    if result["status"] == "SUCCESS":

        print("\nTransaction completed successfully.")
        print("Amount paid: Rs.", amount)
        print("Remaining balance: Rs.",
              result["remaining_balance"])

        #step 9: update behavioural history

        if evaluation["severity"] == severity_normal:
            update_history(customer_id, amount)

    else:
        print("Transaction failed:", result["reason"])