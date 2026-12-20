import billing
import utils

def get_user_vehicles(vehicles, owner_id):
    my_id = utils.fix_id(owner_id)
    my_vehicles = []
    for v in vehicles:
        if len(v) >= 5 and utils.fix_id(v[1]) == my_id:
            my_vehicles.append(v)
    return my_vehicles

def run_trip_simulation(vehicles, owner_id, price_list=None, old_units=0.0):
    print("\n--- NEW TRIP ---")
    my_vehicles = get_user_vehicles(vehicles, owner_id)
    if len(my_vehicles) == 0:
        print("You have no vehicles yet. Add a vehicle first!")
        return None

    num = 1
    for v in my_vehicles:
        print(num, ".", v[2], "(ID:", v[0], "| Power:", v[4], "Wh/km)")
        num += 1

    pick = utils.get_value_in_range("Pick vehicle number: ", 1, len(my_vehicles))
    vehicle = my_vehicles[pick - 1]
    vehicle_id = str(vehicle[0]).strip()
    vehicle_name = str(vehicle[2]).strip()
    power_use = float(vehicle[4])

    date = utils.get_date("Trip Date (YYYY-MM-DD): ")
    hour = utils.get_value_in_range("Charging Hour (0 to 23): ", 0, 23)
    start = utils.get_non_empty_input("Start Place: ")
    end = utils.get_non_empty_input("End Place: ")
    km = utils.get_positive_float("Distance (km): ")

    units = round((km * power_use) / 1000.0, 2)

    peak_start = 18
    peak_end = 22
    if price_list is not None and len(price_list) > 0:
        peak_start = int(price_list[0][6])
        peak_end = int(price_list[0][7])

    if peak_start <= hour < peak_end:
        time_type = "Peak"
        peak_units = units
        normal_units = 0.0
    else:
        time_type = "Off-Peak"
        peak_units = 0.0
        normal_units = units

    print("\nTrip Summary:", vehicle_name, "|", start, "to", end, "|", km, "km")
    print("Energy Used :", utils.format_energy(units), "(" + time_type + ")")

    if price_list is not None:
        preview = billing.calculate_bill_summary(peak_units, normal_units, price_list)
        if preview is not None:
            print("Total Month Units :", utils.format_energy(old_units + units))
            print("Trip Cost         :", utils.format_money(preview["total_bill"]))

    if not utils.confirm_action("Save this trip?"):
        print("Trip not saved.")
        return {"status": "Cancelled"}

    return {
        "status": "Successful",
        "vehicle_id": vehicle_id,
        "charge_date": date,
        "charge_hour": hour,
        "start": start,
        "destination": end,
        "distance": km,
        "energy_consumed": units,
        "peak_kwh": peak_units,
        "offpeak_kwh": normal_units,
    }
