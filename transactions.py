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

    #rule 1: income based limit
    if check_income_limit(amount, income):
        severity = max(severity, severity_income_limit)
        reasons.append("Amount exceeds income-based limit")
    
    #rule 2: personalised behaviour limit
    if behaviour_result is not None:
         if behaviour_result["flagged"]:

            severity = max(severity, severity_unusual_amount)
            reasons.append("Unusual transaction amount")

    #rule 3: available bank balance
    if check_balance(amount, balance):
        severity = max(severity, severity_insufficient_balance)
        reasons.append("Insufficient bank balance")

    #return evaluation result
    return {
        "customer_id": customer_id,
        "amount": amount,
        "severity": severity,
        "reasons": reasons,
        "income_limit": income_limit_percentage * income,
        "balance": balance,
        "bheaviour": behaviour_result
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

def process_transaction(customer_id):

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

    #step 4: evaluate transaction
    evaluation = evaluate_transaction(customer_id, amount)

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

            #integrate alert storage here
    else:
        print("\nNo suspicious amount detected.")
    
    #step 6: check if payment can proceed

    if amount > evaluation["balance"]:
        print("Transaction rejected: Insufficient bank balance.")
        return 
    
    #step 7: pin verification (PENDING INTEGRATION)

    print("PIN verification module pending integration")
    print("Transaction has been completed.")