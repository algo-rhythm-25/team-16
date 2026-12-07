"""Unit tests for Member 4 authentication functions."""

import unittest

from authentication import check_login, check_pin


class TestLoginAuthentication(unittest.TestCase):

    def test_correct_login(self):
        result = check_login("C101", "demo123", 0)

        self.assertEqual(
            result,
            {
                "status": "SUCCESS",
                "failed_attempts": 0,
                "severity": 0,
                "reason": None,
            },
        )

    def test_invalid_customer_id(self):
        result = check_login("C999", None, 0)

        self.assertEqual(result["status"], "RETRY")
        self.assertEqual(result["failed_attempts"], 1)
        self.assertEqual(result["severity"], 1)
        self.assertEqual(result["reason"], "Invalid customer ID")

    def test_incorrect_password(self):
        result = check_login("C101", "wrong-password", 0)

        self.assertEqual(result["status"], "RETRY")
        self.assertEqual(result["failed_attempts"], 1)
        self.assertEqual(result["severity"], 2)

    def test_wrong_password_then_correct_password(self):
        first = check_login("C101", "wrong-password", 0)
        second = check_login("C101", "demo123", first["failed_attempts"])

        self.assertEqual(first["status"], "RETRY")
        self.assertEqual(second["status"], "SUCCESS")
        self.assertEqual(second["failed_attempts"], 0)

    def test_mixed_failures_block_on_third_attempt(self):
        first = check_login("C999", None, 0)
        second = check_login("C101", "wrong-password", first["failed_attempts"])
        third = check_login("C999", None, second["failed_attempts"])

        self.assertEqual(first["severity"], 1)
        self.assertEqual(second["severity"], 2)
        self.assertEqual(third["status"], "BLOCKED")
        self.assertEqual(third["failed_attempts"], 3)
        self.assertEqual(third["severity"], 1)

    def test_correct_login_resets_existing_failure_count(self):
        result = check_login("C102", "test123", 2)

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["failed_attempts"], 0)
        self.assertEqual(result["severity"], 0)
        self.assertIsNone(result["reason"])

    def test_already_blocked_login_is_not_processed_again(self):
        result = check_login("C101", "demo123", 3)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["failed_attempts"], 3)
        self.assertEqual(result["severity"], 0)

    def test_login_result_has_exactly_four_contract_keys(self):
        result = check_login("C101", "demo123", 0)

        self.assertEqual(
            set(result),
            {"status", "failed_attempts", "severity", "reason"},
        )


class TestPinAuthentication(unittest.TestCase):

    def test_correct_pin(self):
        result = check_pin("C102", "1234", 0)

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["failed_attempts"], 0)
        self.assertEqual(result["severity"], 0)
        self.assertIsNone(result["reason"])

    def test_leading_zero_pin_is_preserved(self):
        result = check_pin("C101", "0428", 0)

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["failed_attempts"], 0)

    def test_second_customer_leading_zero_pin_is_preserved(self):
        result = check_pin("C110", "0987", 0)

        self.assertEqual(result["status"], "SUCCESS")

    def test_first_wrong_pin_allows_retry(self):
        result = check_pin("C101", "1111", 0)

        self.assertEqual(result["status"], "RETRY")
        self.assertEqual(result["failed_attempts"], 1)
        self.assertEqual(result["severity"], 0)

    def test_second_wrong_pin_allows_retry(self):
        result = check_pin("C101", "1111", 1)

        self.assertEqual(result["status"], "RETRY")
        self.assertEqual(result["failed_attempts"], 2)
        self.assertEqual(result["severity"], 0)

    def test_correct_pin_after_two_failures_resets_counter(self):
        result = check_pin("C101", "0428", 2)

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["failed_attempts"], 0)
        self.assertEqual(result["severity"], 0)

    def test_third_wrong_pin_blocks_transaction(self):
        result = check_pin("C101", "1111", 2)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["failed_attempts"], 3)
        self.assertEqual(result["severity"], 5)
        self.assertEqual(
            result["reason"],
            "Three incorrect PIN attempts",
        )

    def test_already_blocked_transaction_does_not_create_second_alert(self):
        result = check_pin("C101", "0428", 3)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["failed_attempts"], 3)
        self.assertEqual(result["severity"], 0)

    def test_invalid_customer_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_pin("C999", "1234", 0)

    def test_pin_result_has_exactly_four_contract_keys(self):
        result = check_pin("C101", "0428", 0)

        self.assertEqual(
            set(result),
            {"status", "failed_attempts", "severity", "reason"},
        )


class TestAttemptCounterValidation(unittest.TestCase):

    def test_negative_login_counter_is_rejected(self):
        with self.assertRaises(ValueError):
            check_login("C101", "demo123", -1)

    def test_non_integer_pin_counter_is_rejected(self):
        with self.assertRaises(TypeError):
            check_pin("C101", "0428", "1")

    def test_boolean_counter_is_rejected(self):
        with self.assertRaises(TypeError):
            check_login("C101", "demo123", True)


if __name__ == "__main__":
    unittest.main()
