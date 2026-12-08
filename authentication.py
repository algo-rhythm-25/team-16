    if customer is None:
        raise ValueError(
            "check_pin requires an authenticated, valid customer ID"
        )

    # Defensive guard against accidental calls after the transaction
    # has already been blocked. Do not emit a second severity-5 event.
    if failed_attempts >= max_pin_attempts:
        return _create_result(
            "BLOCKED",
            failed_attempts,
            severity_normal,
            "Transaction is already blocked",
        )

    # Do not convert the stored PIN to an integer: leading zeros matter.
    if isinstance(entered_pin, str) and entered_pin == customer["pin"]:
        return _create_result(
            "SUCCESS",
            0,
            severity_normal,
            None,
        )

    updated_attempts = failed_attempts + 1

    if updated_attempts >= max_pin_attempts:
        return _create_result(
            "BLOCKED",
            updated_attempts,
            severity_wrong_pin,
            "Three incorrect PIN attempts",
        )

    return _create_result(
        "RETRY",
        updated_attempts,
        severity_normal,
        "Incorrect PIN",
    )


def login_session(input_fn=None):
    """Collect login credentials and return the customer ID on success.

    Prompts for a customer ID and, when it exists, a password. The function
    allows at most ``max_login_attempts`` failed attempts. It returns the
    authenticated customer ID after a successful login, or ``None`` after
    the attempt limit is reached.

    ``input_fn`` is injectable to make the function straightforward to test.
    Alert creation is intentionally left to the caller / Member 2's module.
    """
    if input_fn is None:
        input_fn = input

    failed_attempts = 0
    while failed_attempts < max_login_attempts:
        customer_id = input_fn("Customer ID: ").strip()
        password = (
            input_fn("Password: ")
            if get_customer(customer_id) is not None
            else None
        )

        result = check_login(customer_id, password, failed_attempts)
        failed_attempts = result["failed_attempts"]

        if result["status"] == "SUCCESS":
            return customer_id
        if result["status"] == "BLOCKED":
            return None

    return None


def verify_transaction_pin(customer_id, input_fn=None):
    """Collect and verify a transaction PIN, returning True or False.

    The function allows at most ``max_pin_attempts`` PIN attempts. It returns
    ``True`` when the PIN is verified and ``False`` after the third failure.
    The customer must already have authenticated successfully.

    ``input_fn`` is injectable to make the function straightforward to test.
    Alert creation is intentionally left to the caller / Member 2's module.
    """
    if get_customer(customer_id) is None:
        raise ValueError(
            "verify_transaction_pin requires a valid, authenticated customer ID"
        )

    if input_fn is None:
        input_fn = input

    failed_attempts = 0
    while failed_attempts < max_pin_attempts:
        entered_pin = input_fn("Transaction PIN: ")
        result = check_pin(customer_id, entered_pin, failed_attempts)
        failed_attempts = result["failed_attempts"]

        if result["status"] == "SUCCESS":
            return True
        if result["status"] == "BLOCKED":
            return False

    return False
