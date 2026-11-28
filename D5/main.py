import models
import simulation
import storage
import utils


def get_user_energy_totals(trips, owner_id, month_filter=None):
    total_peak = 0.0
    total_offpeak = 0.0

    for row in storage.get_user_trips(trips, owner_id):
        if month_filter is None or str(row[2]).startswith(month_filter):
            total_peak += float(row[8])
            total_offpeak += float(row[9])

    return total_peak, total_offpeak, total_peak + total_offpeak


def display_charging_history(trips, owner_id):
    user_trips = storage.get_user_trips(trips, owner_id)

    print("\n===== CHARGING HISTORY =====")
    if not user_trips:
        print("No charging or trip records found yet.")
        return

    total_energy = 0.0
    total_peak = 0.0
    total_offpeak = 0.0

    for idx, row in enumerate(user_trips, start=1):
        peak_kwh = float(row[8])
        offpeak_kwh = float(row[9])
        energy_kwh = float(row[7])
        session_type = "Peak" if peak_kwh > 0 else "Off-Peak"

        total_energy += energy_kwh
        total_peak += peak_kwh
        total_offpeak += offpeak_kwh

        print(
            f"{idx}. Date: {row[2]} | Time: {int(row[3]):02d}:00 ({session_type}) | "
            f"Vehicle: {row[1]} | Route: {row[4]} -> {row[5]} ({row[6]} km) | "
            f"Energy: {utils.format_energy(energy_kwh)}"
        )

    print("----------------------------------------")
    print("Total Sessions:", len(user_trips))
    print("Total Energy:", utils.format_energy(total_energy))
    print("Total Peak Energy:", utils.format_energy(total_peak))
    print("Total Off-Peak Energy:", utils.format_energy(total_offpeak))


def customer_menu(current_user, users, vehicles, tariff_rows, trips):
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
            vehicle_data = models.register_vehicle(vehicles, current_user[0])
            if vehicle_data is not None:
                vehicles.append(vehicle_data)
                storage.save_vehicle(vehicle_data)
                models.display_vehicle(vehicle_data)

        elif choice == 2:
            _, _, units_so_far = get_user_energy_totals(trips, current_user[0])
            trip_result = simulation.run_trip_simulation(
                vehicles,
                owner_id=current_user[0],
                tariff_rows=tariff_rows,
                monthly_units_so_far=units_so_far,
            )
            if trip_result is not None and trip_result.get("status") == "Successful":
                trip_row = [
                    current_user[0],
                    trip_result["vehicle_id"],
                    trip_result["charge_date"],
                    trip_result["charge_hour"],
                    trip_result["start"],
                    trip_result["destination"],
                    trip_result["distance"],
                    trip_result["energy_consumed"],
                    trip_result["peak_kwh"],
                    trip_result["offpeak_kwh"],
                ]
                trips.append(trip_row)
                storage.save_trip(trip_row)
                print("Trip and charging session saved to history.")

        elif choice == 3:
            display_charging_history(trips, current_user[0])

        elif choice == 4:
            month_str = utils.get_month("Enter Billing Month (YYYY-MM): ")
            peak_kwh, offpeak_kwh, total_units = get_user_energy_totals(
                trips, current_user[0], month_filter=month_str
            )

            if total_units <= 0:
                print("No charging sessions found for", month_str)
            else:
                bill = models.calculate_bill_summary(peak_kwh, offpeak_kwh, tariff_rows)
                if bill is None:
                    print("Unable to calculate bill for current unit slab.")
                else:
                    print(f"\n===== ELECTRICITY BILL ({month_str}) =====")
                    print("Peak Units:", utils.format_energy(peak_kwh))
                    print("Off-Peak Units:", utils.format_energy(offpeak_kwh))
                    print("Total Units:", utils.format_energy(bill["total_units"]))
                    print("Energy Charge:", utils.format_money(bill["energy_charge"]))
                    print("Fixed Charge:", utils.format_money(bill["fixed_charge"]))
                    print(
                        f"Tax ({bill['tax_percent']:.1f}%):",
                        utils.format_money(bill["tax_amount"]),
                    )
                    print("Total Bill:", utils.format_money(bill["total_bill"]))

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
    tariff_rows = storage.load_tariffs()
    trips = storage.load_trips()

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
                customer_menu(customer_user, users, vehicles, tariff_rows, trips)
            else:
                print("Invalid customer credentials or unauthorized role.")

        elif role_choice == 3:
            print("Exiting the system")
            break


if __name__ == "__main__":
    main()
