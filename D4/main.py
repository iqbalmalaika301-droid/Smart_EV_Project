import models
import utils
import storage
import simulation

def customer_menu(current_user, users, vehicles):
    while True:
        print("\n===== CUSTOMER MENU =====")
        print("1. Register EV")
        print("2. Simulate Trips")
        print("3. Charging History")
        print("4. Generate Bill")
        print("5. View Chart")
        print("6. Predict Energy Demand")
        print("7. Back to Role Selection")

        choice = int(utils.get_value_in_range("Enter your choice: ", 1, 7))

        if choice == 1:
                vehicle_data = models.register_vehicle(vehicles)
                if vehicle_data is not None:
                    vehicles.append(vehicle_data)
                    storage.save_vehicle(vehicle_data)
                    models.display_vehicle(vehicle_data)

        elif choice == 2:
            trip_result = simulation.run_trip_simulation(
                vehicles,
                owner_id=current_user[0],
            )
        elif choice == 3:
            print("Displaying charging history")

        elif choice == 4:
            print("Calculating electricity bills")

        elif choice == 5:
            print("Visualization section")

        elif choice == 6:
            print("Calculating energy usage")

        elif choice == 7:
            break


def admin_menu(admin_user, users, vehicles):
    while True:
        print("\n===== ADMIN MENU =====")
        print("1. Register User")
        print("2. View All Users")
        print("3. View All Vehicles")
        print("4. Back to Role Selection")

        choice = int(utils.get_value_in_range("Enter your choice: ", 1, 4))

        if choice == 1:
            user_data = models.register_user(users)
            if user_data is not None:
                users.append(user_data)
                storage.save_user(user_data)
                models.display_user(user_data)

        elif choice == 2:
            print("\n===== REGISTERED USERS =====")
            for row in users:
                models.display_user(row)

        elif choice == 3:
            print("\n===== REGISTERED VEHICLES =====")
            for row in vehicles:
                models.display_vehicle(row)

        elif choice == 4:
            break


def main():
    users = storage.load_users()
    vehicles = storage.load_vehicles()

    print("Smart EV Charging, Billing and Demand Prediction System")

    while True:
        print("\n===== SELECT ROLE =====")
        print("1. Admin")
        print("2. Customer")
        print("3. Exit")

        role_choice = int(utils.get_value_in_range("Are you an Admin or Customer? ", 1, 3))

        if role_choice == 1:
            print("\n===== ADMIN LOGIN =====")
            identifier = utils.get_non_empty_input("Enter Admin Email or User ID: ")
            password = utils.get_non_empty_input("Enter Password: ")

            admin_user = models.verify_credentials(users, identifier, password, "ADMIN")
            if admin_user is not None:
                print("Admin login successful. Welcome,", admin_user[1])
                admin_menu(admin_user, users, vehicles)
            else:
                print("Invalid admin credentials or unauthorized role.")

        elif role_choice == 2:
                    print("\n===== CUSTOMER LOGIN =====")
                    identifier = utils.get_non_empty_input("Enter Customer Email or User ID: ")
                    password = utils.get_non_empty_input("Enter Password: ")

                    customer_user = models.verify_credentials(users, identifier, password, "CUSTOMER")
                    if customer_user is not None:
                        print("Customer login successful. Welcome,", customer_user[1])
                        customer_menu(customer_user, users, vehicles)
                    else:
                        print("Invalid customer credentials or unauthorized role.")

        elif role_choice == 3:
            print("Exiting the system")
            break


if __name__ == "__main__":
    main()
