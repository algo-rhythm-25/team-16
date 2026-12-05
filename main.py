from customers import display_customer
from transactions import process_transaction

def customer_menu(customer_id):

    while True:

        print("\n----- CUSTOMER MENU -----")
        print("1. Make a transaction")
        print("2. View customer profile")
        print("3. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
           process_transaction(customer_id)

        elif choice == "2":
            display_customer(customer_id)

        elif choice == "3":
            print("Logged out successfully.")
            break

        else:
            print("Invalid choice. Please try again.")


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
            print("Authentication module pending integration.")

        elif choice == "2":
            print("Alert management module pending integration.")

        elif choice == "3":
            print("Thank you for using SecurePay.")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()