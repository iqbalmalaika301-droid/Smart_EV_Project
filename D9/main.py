from models import User, Vehicle
from tariff import Tariff
from billing import BillingEngine
from simulation import EVSimulator
import prediction
import visualisation
import storage
import utils


def login_screen(users_dict):
    while True:
        print("\n==============================================")
        print("   SMART EV CHARGING & BILLING SYSTEM")
        print("==============================================")
        print("1. Login   2. Exit")
        menu_choice = utils.get_int("Choose option: ", 1, 2)
        if menu_choice == 2:
            return None

        entered_id = utils.fix_id(utils.get_non_empty("User ID: "))
        entered_password = utils.get_password("Password: ")

        for stored_id in users_dict:
            user_obj = users_dict[stored_id]
            if utils.fix_id(user_obj.user_id) == entered_id and user_obj.password == entered_password:
                print("\nWelcome,", user_obj.name, "(" + user_obj.role.upper() + ")!")
                utils.log_event("INFO", "User logged in: " + user_obj.user_id)
                return user_obj

        print("Invalid User ID or Password. Please try again.")
        utils.log_event("WARN", "Failed login attempt for ID: " + entered_id)


def get_vehicles_for_user(all_vehicles, user_id):
    matching_vehicles = []
    cleaned_user_id = utils.fix_id(user_id)
    for vehicle in all_vehicles:
        if utils.fix_id(vehicle.user_id) == cleaned_user_id:
            matching_vehicles.append(vehicle)
    return matching_vehicles


def admin_menu(users_dict, all_vehicles, tariff_obj, billing_engine):
    while True:
        print("\n--- ADMINISTRATOR MENU ---")
        print("1. Add User")
        print("2. Edit User")
        print("3. Remove User")
        print("4. View All Users")
        print("5. View & Modify Tariff Rates")
        print("6. View User Charging Logs")
        print("7. Generate Consolidated Report")
        print("8. Create Data Backup")
        print("9. Restore Data Backup")
        print("0. Logout")
        selected_option = utils.get_int("Pick option: ", 0, 9)

        if selected_option == 1:
            new_user_id = utils.fix_id(utils.get_non_empty("New User ID: "))
            if new_user_id in users_dict:
                print("Error: User ID already exists.")
                continue
            full_name = utils.get_non_empty("Name: ")
            user_role = utils.get_non_empty("Role (admin/customer): ").lower()
            if user_role not in ("admin", "customer"):
                print("Role must be admin or customer.")
                continue
            password = utils.get_non_empty("Password: ")
            monthly_budget = utils.get_float("Monthly Budget (Rs.): ", 100.0, 1000000.0)
            target_soc = utils.get_float("Target SoC (20-100%): ", 20.0, 100.0)

            users_dict[new_user_id] = User(new_user_id, full_name, user_role, password, monthly_budget, target_soc)
            storage.save_all_users(users_dict)
            utils.log_event("INFO", "Admin added user " + new_user_id)
            print("User added successfully!")

        elif selected_option == 2:
            target_user_id = utils.fix_id(utils.get_non_empty("Enter User ID to edit: "))
            if target_user_id not in users_dict:
                print("User not found.")
                continue
            target_user = users_dict[target_user_id]
            print("Editing:", target_user.name, "| Current Budget:", target_user.monthly_budget, "| Target SoC:", target_user.target_soc)
            target_user.name = utils.get_non_empty("New Name: ")
            target_user.password = utils.get_non_empty("New Password: ")
            target_user.monthly_budget = utils.get_float("New Monthly Budget (Rs.): ", 100.0, 1000000.0)
            target_user.target_soc = utils.get_float("New Target SoC (20-100%): ", 20.0, 100.0)

            storage.save_all_users(users_dict)
            utils.log_event("INFO", "Admin edited user " + target_user_id)
            print("User updated!")

        elif selected_option == 3:
            target_user_id = utils.fix_id(utils.get_non_empty("Enter User ID to remove: "))
            if target_user_id not in users_dict:
                print("User not found.")
                continue
            if utils.confirm("Delete user " + users_dict[target_user_id].name + "?"):
                del users_dict[target_user_id]
                storage.save_all_users(users_dict)
                utils.log_event("INFO", "Admin removed user " + target_user_id)
                print("User removed.")

        elif selected_option == 4:
            print("\n--- ALL USERS ---")
            for stored_id in users_dict:
                user_obj = users_dict[stored_id]
                print("ID:", user_obj.user_id, "| Name:", user_obj.name, "| Role:", user_obj.role, "| Budget:", user_obj.monthly_budget)

        elif selected_option == 5:
            print("\n--- CURRENT TARIFF SLABS ---")
            for index in range(len(tariff_obj.slabs)):
                slab = tariff_obj.slabs[index]
                print(
                    index + 1, ". Units:", slab[0], "-", slab[1], "| Off-Peak:", slab[2], "| Peak:", slab[3],
                    "| Fixed:", slab[4], "| Tax%:", slab[5], "| Peak Hours:", slab[6], "to", slab[7]
                )
            if utils.confirm("Do you want to modify a slab?"):
                slab_index = utils.get_int("Select slab number: ", 1, len(tariff_obj.slabs)) - 1
                new_offpeak_rate = utils.get_float("New Off-Peak Rate: ", 1.0, 500.0)
                new_peak_rate = utils.get_float("New Peak Rate: ", 1.0, 500.0)
                new_fixed_charge = utils.get_float("New Fixed Charge: ", 0.0, 50000.0)
                new_tax_percent = utils.get_float("New Tax Percent: ", 0.0, 100.0)
                new_peak_start = utils.get_int("Peak Start Hour (0-23): ", 0, 23)
                new_peak_end = utils.get_int("Peak End Hour (0-23): ", 0, 23)

                tariff_obj.slabs[slab_index][2] = new_offpeak_rate
                tariff_obj.slabs[slab_index][3] = new_peak_rate
                tariff_obj.slabs[slab_index][4] = new_fixed_charge
                tariff_obj.slabs[slab_index][5] = new_tax_percent
                for slab in tariff_obj.slabs:
                    slab[6] = new_peak_start
                    slab[7] = new_peak_end

                storage.save_tariffs(tariff_obj.slabs)
                utils.log_event("INFO", "Admin updated tariff rates")
                print("Tariff updated and saved!")

        elif selected_option == 6:
            customer_id = utils.fix_id(utils.get_non_empty("Enter Customer User ID: "))
            month = utils.get_month("Month (YYYY-MM): ")
            charging_logs = storage.load_logs(customer_id, month)
            if len(charging_logs) == 0:
                print("No logs found for that user and month.")
            else:
                for log_row in charging_logs[:15]:
                    print(log_row[0], "|", log_row[2], "| Dist:", log_row[3], "km | Charged:", log_row[6], "kWh | SoC:", log_row[9], "%")
                print("Total log rows:", len(charging_logs))

        elif selected_option == 7:
            all_bills = storage.load_all_bills()
            if len(all_bills) == 0:
                print("No bills generated yet.")
            else:
                billing_engine.consolidated_report(all_bills)

        elif selected_option == 8:
            backup_folder = storage.backup_data()
            print("Backup created at:", backup_folder)

        elif selected_option == 9:
            backup_folder_name = utils.get_non_empty("Enter backup folder name (e.g. backup_20261222_180000): ")
            if storage.restore_data(backup_folder_name):
                print("Backup restored! Reloading user records...")
                users_dict.clear()
                users_dict.update(storage.load_users())
            else:
                print("Backup folder not found.")

        elif selected_option == 0:
            break


def customer_menu(user, users_dict, all_vehicles, tariff_obj, billing_engine, simulator):
    while True:
        print("\n--- CUSTOMER MENU (" + user.name + ") ---")
        print("1. View My Vehicles")
        print("2. Add Vehicle")
        print("3. Remove Vehicle")
        print("4. Simulate / Enter Monthly Trips (30 Days)")
        print("5. Generate & View Monthly Bill")
        print("6. Set Monthly Budget & Target SoC")
        print("7. View All Charts (Saved to plots/)")
        print("8. Predict Next Month Demand & Bill")
        print("9. Cost-Saving & Eco Recommendations")
        print("0. Logout")
        selected_option = utils.get_int("Pick option: ", 0, 9)

        if selected_option == 1:
            customer_vehicles = get_vehicles_for_user(all_vehicles, user.user_id)
            if len(customer_vehicles) == 0:
                print("No vehicles registered yet.")
            else:
                unique_vehicle_names = set()  #  Set of unique vehicles per user
                for vehicle in customer_vehicles:
                    unique_vehicle_names.add(vehicle.vehicle_name)
                    print(
                        "-", vehicle.vehicle_name, "| Category:", vehicle.category, "| Battery:", vehicle.battery_kwh,
                        "kWh | Eff:", vehicle.efficiency_wh_per_km, "Wh/km | Charger:", vehicle.charger_kw,
                        "kW | Full Range:", vehicle.get_full_range(), "km | Fixed Route:", vehicle.fixed_route
                    )
                print("Total unique vehicles:", len(unique_vehicle_names))

        elif selected_option == 2:
            customer_vehicles = get_vehicles_for_user(all_vehicles, user.user_id)
            vehicle_name = utils.get_non_empty("Vehicle Name: ")

            # Reject duplicate vehicle names for same user 
            is_duplicate = False
            for vehicle in customer_vehicles:
                if vehicle.vehicle_name.lower() == vehicle_name.lower():
                    is_duplicate = True
            if is_duplicate:
                print("Error: You already have a vehicle with this name.")
                continue

            print("Categories: Car, Motorbike, Rickshaw, Van, Bus, Other")
            category_name = utils.get_non_empty("Category: ")
            battery_kwh = utils.get_float("Battery Capacity (1 - 500 kWh): ", 1.0, 500.0)
            efficiency_wh = utils.get_float("Efficiency (20 - 2000 Wh/km): ", 20.0, 2000.0)
            charger_kw = utils.get_float("Charger Power (1 - 350 kW): ", 1.0, 350.0)
            full_range_km = (battery_kwh * 1000.0) / efficiency_wh

            is_fixed_route = utils.confirm("Is this a fixed-route vehicle?")
            fixed_route_km = 0.0
            if is_fixed_route:
                fixed_route_km = utils.get_float(
                    "Daily fixed route distance (max " + str(round(full_range_km, 1)) + " km): ",
                    1.0,
                    full_range_km,
                )

            new_vehicle = Vehicle(
                user.user_id, vehicle_name, category_name, battery_kwh,
                efficiency_wh, charger_kw, is_fixed_route, fixed_route_km
            )
            all_vehicles.append(new_vehicle)
            storage.save_all_vehicles(all_vehicles)
            utils.log_event("INFO", "User " + user.user_id + " added vehicle " + vehicle_name)
            print("Vehicle added! Full battery range:", new_vehicle.get_full_range(), "km")

        elif selected_option == 3:
            customer_vehicles = get_vehicles_for_user(all_vehicles, user.user_id)
            if len(customer_vehicles) == 0:
                print("No vehicles to remove.")
                continue
            for index in range(len(customer_vehicles)):
                print(index + 1, ".", customer_vehicles[index].vehicle_name)
            chosen_index = utils.get_int("Pick vehicle number to remove: ", 1, len(customer_vehicles)) - 1
            vehicle_to_remove = customer_vehicles[chosen_index]
            all_vehicles.remove(vehicle_to_remove)
            storage.save_all_vehicles(all_vehicles)
            utils.log_event("INFO", "User " + user.user_id + " removed vehicle " + vehicle_to_remove.vehicle_name)
            print("Vehicle removed.")

        elif selected_option == 4:
            customer_vehicles = get_vehicles_for_user(all_vehicles, user.user_id)
            month = utils.get_month("Month to simulate (YYYY-MM): ")
            days_count = utils.get_int("Number of days (e.g. 30): ", 1, 31)
            print("1. Auto-Simulate Random Distances   2. Enter Distances Manually")
            mode_choice = utils.get_int("Choose mode: ", 1, 2)
            simulation_mode = "random" if mode_choice == 1 else "manual"
            season_name = utils.get_non_empty("Season (normal / summer / winter): ")

            sessions_list = simulator.simulate_month(user, customer_vehicles, month, days_count, simulation_mode, season_name)
            if len(sessions_list) > 0:
                saved_filepath = storage.save_logs(user.user_id, month, sessions_list)
                if saved_filepath:
                    print("Logs saved to:", saved_filepath)

        elif selected_option == 5:
            month = utils.get_month("Month for bill (YYYY-MM): ")
            charging_logs = storage.load_logs(user.user_id, month)
            if len(charging_logs) == 0:
                print("No charging logs found for", month, ". Run simulation first.")
                continue

            # Check previous month's bill if it exists
            date_parts = month.split("-")
            previous_year = int(date_parts[0])
            previous_month_num = int(date_parts[1]) - 1
            if previous_month_num == 0:
                previous_month_num = 12
                previous_year = previous_year - 1
            previous_month_text = str(previous_year) + "-" + str(previous_month_num).zfill(2)
            previous_bill = storage.load_bill(user.user_id, previous_month_text)

            generated_bill = billing_engine.generate_bill(user, month, charging_logs, previous_bill)
            billing_engine.print_receipt(user, generated_bill)
            bill_filepath = storage.save_bill(generated_bill)
            if bill_filepath:
                print("Bill exported to CSV:", bill_filepath)

        elif selected_option == 6:
            print("Current Monthly Budget:", utils.format_money(user.monthly_budget))
            print("Current Target SoC    :", user.target_soc, "%")
            user.monthly_budget = utils.get_float("New Monthly Budget (Rs.): ", 100.0, 1000000.0)
            user.target_soc = utils.get_float("New Target Charge Level (20-100%): ", 20.0, 100.0)
            users_dict[user.user_id] = user
            storage.save_all_users(users_dict)
            print("Settings saved!")

        elif selected_option == 7:
            month = utils.get_month("Month to visualize (YYYY-MM): ")
            charging_logs = storage.load_logs(user.user_id, month)
            customer_vehicles = get_vehicles_for_user(all_vehicles, user.user_id)
            visualisation.generate_all_charts(user, month, charging_logs, customer_vehicles)

        elif selected_option == 8:
            month = utils.get_month("Current month to base prediction on (YYYY-MM): ")
            charging_logs = storage.load_logs(user.user_id, month)
            prediction.run_prediction(user, month, charging_logs, billing_engine)

        elif selected_option == 9:
            month = utils.get_month("Month to analyze (YYYY-MM): ")
            charging_logs = storage.load_logs(user.user_id, month)
            prediction.show_recommendations(charging_logs, tariff_obj)

        elif selected_option == 0:
            break


def main():
    storage.make_folders()
    users_dict = storage.load_users()
    all_vehicles = storage.load_vehicles()
    tariff_slabs = storage.load_tariffs()

    tariff_obj = Tariff(tariff_slabs)
    billing_engine = BillingEngine(tariff_obj)
    simulator = EVSimulator(tariff_obj)

    while True:
        logged_in_user = login_screen(users_dict)
        if logged_in_user is None:
            print("Goodbye!")
            break

        if logged_in_user.role == "admin":
            admin_menu(users_dict, all_vehicles, tariff_obj, billing_engine)
        else:
            customer_menu(logged_in_user, users_dict, all_vehicles, tariff_obj, billing_engine, simulator)


if __name__ == "__main__":
    main()
