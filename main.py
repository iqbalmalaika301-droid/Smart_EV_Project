import billing
import models
import prediction
import simulation
import storage
import utils
import visualisation


def get_totals(trips, my_id, month=None):
    peak = 0.0
    normal = 0.0
    for row in storage.get_user_trips(trips, my_id):
        if month is None or utils.fix_date(row[2])[:7] == month:
            peak = peak + float(row[8])
            normal = normal + float(row[9])
    return round(peak, 2), round(normal, 2), round(peak + normal, 2)


def show_history(trips, my_id):
    my_trips = storage.get_user_trips(trips, my_id)
    print("\n--- MY TRIPS ---")
    if len(my_trips) == 0:
        print("No trips yet.")
        return

    for row in my_trips:
        print(row[2], "| Car:", row[1], "|", row[4], "to", row[5], "|", utils.format_energy(float(row[7])))

    peak, normal, total = get_totals(trips, my_id)
    print("Total Trips:", len(my_trips), "| Total Energy:", utils.format_energy(total))


def login(users, role):
    while True:
        print("\n---", role, "LOGIN (type 'back' to go back) ---")
        name = utils.get_non_empty_input("Email or ID: ")
        if name.lower() == "back":
            return None

        pw = utils.get_non_empty_input("Password: ")
        if pw.lower() == "back":
            return None

        user = models.verify_credentials(users, name, pw, role)
        if user is not None:
            print("Hello,", user[1] + "!")
            return user
        print("Wrong login. Try again.")


def customer_menu(user, cars, prices, trips):
    my_id = user[0]
    while True:
        print("\n--- CUSTOMER MENU ---")
        print("1. Add Car  2. New Trip  3. My Trips  4. Bill  5. Charts  6. Predict  9. Back")
        pick = utils.get_value_in_range("Pick number: ", 1, 9)

        if pick == 1:
            car = models.register_vehicle(cars, my_id)
            if car is not None:
                cars.append(car)
                storage.save_vehicle(car)
                models.display_vehicle(car)

        elif pick == 2:
            peak, normal, old_units = get_totals(trips, my_id)
            trip = simulation.run_trip_simulation(cars, my_id, prices, old_units)
            if trip is not None and trip["status"] == "Successful":
                row = [
                    my_id,
                    trip["vehicle_id"],
                    trip["charge_date"],
                    trip["charge_hour"],
                    trip["start"],
                    trip["destination"],
                    trip["distance"],
                    trip["energy_consumed"],
                    trip["peak_kwh"],
                    trip["offpeak_kwh"],
                ]
                trips.append(row)
                storage.save_trip(row)
                print("Trip saved!")

        elif pick == 3:
            show_history(trips, my_id)

        elif pick == 4:
            month = utils.get_month("Month (YYYY-MM): ")
            peak, normal, total = get_totals(trips, my_id, month)
            if total <= 0:
                print("No trips in", month)
            else:
                bill = billing.calculate_bill_summary(peak, normal, prices)
                if bill is not None:
                    billing.display_bill(month, peak, normal, bill)

        elif pick == 5:
            month = utils.get_month("Month (YYYY-MM): ")
            visualisation.show_user_usage_chart(trips, my_id, cars, prices, month)

        elif pick == 6:
            prediction.predict_energy_demand(trips, my_id)

        elif pick == 9:
            break


def admin_menu(users, cars):
    while True:
        print("\n--- ADMIN MENU ---")
        print("1. Add User  2. All Users  3. All Cars  9. Back")
        pick = utils.get_value_in_range("Pick number: ", 1, 9)

        if pick == 1:
            user = models.register_user(users)
            if user is not None:
                users.append(user)
                storage.save_user(user)
                models.display_user(user)

        elif pick == 2:
            for user in users:
                models.display_user(user)

        elif pick == 3:
            for car in cars:
                models.display_vehicle(car)

        elif pick == 9:
            break


def main():
    users = storage.load_users()
    cars = storage.load_vehicles()
    prices = storage.load_tariffs()
    trips = storage.load_trips()

    print("Welcome! (Type 0 anytime to stop)")
    while True:
        print("\n1. Admin  2. Customer  3. Exit")
        pick = utils.get_value_in_range("Pick number: ", 1, 3)

        if pick == 1:
            admin = login(users, "ADMIN")
            if admin is not None:
                admin_menu(users, cars)

        elif pick == 2:
            customer = login(users, "CUSTOMER")
            if customer is not None:
                customer_menu(customer, cars, prices, trips)

        elif pick == 3:
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
