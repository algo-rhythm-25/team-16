"""
SecurePay - Member 4: Login and transaction PIN authentication.

This module verifies credentials and returns structured results.
It does not collect input, print menus, create alerts, modify balances,
or maintain global attempt counters. The caller owns the counters.
"""

from customers import get_customer
from config import (
    max_login_attempts,
    max_pin_attempts,
    severity_normal,
    severity_invalid_id,
    severity_wrong_password,
    severity_wrong_pin,
)


def _validate_failed_attempts(failed_attempts):
    """Ensure the caller supplies a valid, non-negative attempt counter."""
    if isinstance(failed_attempts, bool) or not isinstance(failed_attempts, int):
        raise TypeError("failed_attempts must be an integer")
    if failed_attempts < 0:
        raise ValueError("failed_attempts cannot be negative")


def _create_result(status, failed_attempts, severity, reason):
    """Return the four-field response required by the team contract."""
    return {
        "status": status,
        "failed_attempts": failed_attempts,
        "severity": severity,
        "reason": reason,
    }


def check_login(customer_id, password, failed_attempts):
    """
    Verify one login attempt.

    Args:
        customer_id: Customer identifier supplied by the caller.
        password: Password supplied by the caller; may be None for an
            invalid customer ID because the caller need not request it.
        failed_attempts: Number of earlier failures in this login session.

    Returns:
        A dictionary with status, failed_attempts, severity and reason.

    A successful login resets the counter. Invalid IDs and incorrect
    passwords each count as one failure. The third failure blocks the
    login session.
    """
    _validate_failed_attempts(failed_attempts)

    # Defensive guard: do not evaluate credentials for a blocked session.
    if failed_attempts >= max_login_attempts:
        return _create_result(
            "BLOCKED",
            failed_attempts,
            severity_normal,
            "Login session is already blocked",
        )

    customer = get_customer(customer_id)

    if customer is None:
        updated_attempts = failed_attempts + 1
        status = (
            "BLOCKED"
            if updated_attempts >= max_login_attempts
            else "RETRY"
        )
        return _create_result(
            status,
            updated_attempts,
            severity_invalid_id,
            "Invalid customer ID",
        )

    if password != customer["password"]:
        updated_attempts = failed_attempts + 1
        status = (
            "BLOCKED"
            if updated_attempts >= max_login_attempts
            else "RETRY"
        )
        return _create_result(
            status,
            updated_attempts,
            severity_wrong_password,
            "Incorrect password",
        )

    return _create_result(
        "SUCCESS",
        0,
        severity_normal,
        None,
    )


def check_pin(customer_id, entered_pin, failed_attempts):
    """
    Verify one transaction PIN attempt for an authenticated customer.

    Args:
        customer_id: Already-authenticated customer identifier.
        entered_pin: PIN as a string. Keep it as a string so leading zeros
            (for example, "0428") are preserved.
        failed_attempts: Number of earlier incorrect PIN attempts for the
            current transaction.

    Returns:
        A dictionary with status, failed_attempts, severity and reason.

    The first two incorrect attempts return RETRY with severity 0.
    The third incorrect attempt returns BLOCKED with severity 5.
    A correct PIN resets the counter to zero.

    Raises:
        ValueError: If customer_id does not identify a customer. The team
            contract says check_pin is called only after successful login.
    """
    _validate_failed_attempts(failed_attempts)

    customer = get_customer(customer_id)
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
