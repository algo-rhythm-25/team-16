from customers import display_customer
from transactions import process_transaction
from authentication import login_session

from alert_ds import (create_alert, add_alert, get_next_alert, display_all_alerts)

def store_alert(alert_data):

    alert = create_alert(
        event_id=alert_data["event_id"],
        customer_id=alert_data["customer_id"],
        severity=alert_data["severity"],
        reasons=alert_data["reasons"],
        event_type=alert_data["event_type"],
        details=alert_data["details"]
    )

    add_alert(alert)

def customer_menu(customer_id):

    while True:

        print("\n----- CUSTOMER MENU -----")
        print("1. Make a transaction")
        print("2. View customer profile")
        print("3. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
           process_transaction(customer_id, store_alert)

        elif choice == "2":
            display_customer(customer_id)

        elif choice == "3":
            print("Logged out successfully.")
            break

        else:
            print("Invalid choice. Please try again.")


def review_alerts():
    while True:
        print("\n----- ALERT REVIEW MENU -----")
        print("1. Display all pending alerts")
        print("2. Review next highest-priority alert")
        print("3. Return to main menu")

        choice = input("Enter your choice: ").strip()

        if choice == "1":

            display_all_alerts()

        elif choice == "2":

            alert = get_next_alert()

            if alert is None:
                print("No pending alerts.")

            else:
                print("\n----- ALERT DETAILS -----")

                for key, value in alert.items():
                    if key == "reasons":
                        continue

                    elif key == "reasons":
                        print("\nReasons:")
                        for reason in value:
                            print(" -", reason)

                    elif key =="details":
                        print("\nAdditional details:")
                        for k, v in value.items():
                            print(k.replace("-", " ").title(), ":", v)

                    else:
                        print(key.replace("-", " ").title(), ":", value)

        elif choice == "3":
            break

        else:
            print("Invalid choice.")

def main():

    print("==============================")
    print("          SECUREPAY")
    print(" Suspicious Activity Monitor")
    print("==============================")

    while True:

        print("\n----- MAIN MENU -----")
        print("1. Customer login")
        print("2. Review suspicious alerts")
        print("3. Exit")

        choice = input("Enter your choice: ").strip()

        ########!!!!!!!!!!!

        if choice == "1":

            customer_id = login_session(alert_handler=store_alert)

            if customer_id is not None:
                customer_menu(customer_id)
            else:
                print("Login unsuccessful.")

        elif choice == "2":
            review_alerts()

        elif choice == "3":
            print("Thank you for using SecurePay.")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()