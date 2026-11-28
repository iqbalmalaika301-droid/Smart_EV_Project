import models
import utils


def simulate_trip(
    vehicle_data,
    start,
    destination,
    distance,
    battery_percentage,
    charge_date=None,
    charge_hour=0,
    tariff_rows=None,
    monthly_units_so_far=0.0,
):
    vehicle_id = vehicle_data[0]
    vehicle_model = vehicle_data[2]
    battery_capacity = float(vehicle_data[3])
    efficiency = float(vehicle_data[4])

    if distance <= 0:
        print("Invalid distance!")
        return None

    if battery_percentage <= 0 or battery_percentage > 100:
        print("Invalid battery percentage!")
        return None

    if not start or not destination:
        print("Location cannot be empty!")
        return None

    available_energy = battery_capacity * battery_percentage / 100
    energy_consumed = (distance * efficiency) / 1000
    remaining_energy = available_energy - energy_consumed
    possible_range = models.calculate_range(available_energy, efficiency)

    print("\n======= EV TRIP SIMULATION =======")
    print("Vehicle ID:", vehicle_id)
    print("Vehicle Model:", vehicle_model)
    print("Starting Location:", start)
    print("Destination:", destination)
    print("Trip Distance:", distance, "km")
    print("Starting Battery:", battery_percentage, "%")
    print("Available Energy:", round(available_energy, 2), "kWh")
    print("Required Energy:", round(energy_consumed, 2), "kWh")
    print("Estimated Range:", round(possible_range, 2), "km")

    if energy_consumed > available_energy:
        print("\nInsufficient Battery!")
        print("Your vehicle cannot complete this trip.")
        return {
            "status": "Failed",
            "vehicle_id": vehicle_id,
            "distance": distance,
            "energy_consumed": energy_consumed,
        }

    remaining_percentage = (remaining_energy / battery_capacity) * 100
    print("\nTrip Simulation Successful!")
    print("Energy Consumed:", round(energy_consumed, 2), "kWh")
    print("Remaining Energy:", round(remaining_energy, 2), "kWh")
    print("Remaining Battery:", round(remaining_percentage, 2), "%")

    estimated_charge_cost = None
    peak_kwh = 0.0
    offpeak_kwh = energy_consumed

    if tariff_rows:
        cost_info = models.estimate_charging_cost(
            energy_consumed,
            charge_hour,
            tariff_rows,
            prior_units=monthly_units_so_far,
        )
        if cost_info is not None and cost_info["energy_charge"] is not None:
            peak_kwh = cost_info["peak_kwh"]
            offpeak_kwh = cost_info["offpeak_kwh"]
            estimated_charge_cost = cost_info["energy_charge"]

            session_type = "Peak" if peak_kwh > 0 else "Off-Peak"
            print("Charging Date:", charge_date)
            print("Charging Hour:", f"{charge_hour:02d}:00 ({session_type})")
            print(
                "Estimated Recharge Energy Charge:",
                utils.format_money(estimated_charge_cost),
            )

    return {
        "status": "Successful",
        "vehicle_id": vehicle_id,
        "charge_date": charge_date,
        "charge_hour": charge_hour,
        "start": start,
        "destination": destination,
        "distance": distance,
        "energy_consumed": energy_consumed,
        "remaining_energy": remaining_energy,
        "remaining_battery": remaining_percentage,
        "peak_kwh": peak_kwh,
        "offpeak_kwh": offpeak_kwh,
        "estimated_charge_cost": estimated_charge_cost,
    }


def run_trip_simulation(vehicles, owner_id=None, tariff_rows=None, monthly_units_so_far=0.0):
    print("\n======= START EV TRIP =======")

    if not vehicles:
        print("No registered vehicles found!")
        return None

    available_vehicles = vehicles
    if owner_id is not None:
        available_vehicles = [
            v for v in vehicles if len(v) > 1 and str(v[1]).strip() == str(owner_id).strip()
        ]
        if not available_vehicles:
            print("No vehicles registered under your account yet.")
            return None

    print("\nRegistered Vehicles:")
    for vehicle in available_vehicles:
        print("Vehicle ID:", vehicle[0])
        print("Vehicle Model:", vehicle[2])
        print("----------------------")

    vehicle_id = utils.get_non_empty_input("Enter Vehicle ID: ")

    selected_vehicle = None
    for vehicle in available_vehicles:
        if vehicle[0] == vehicle_id:
            selected_vehicle = vehicle
            break

    if selected_vehicle is None:
        print("Vehicle not found!")
        return None

    start = utils.get_alpha_string("Enter Starting Location: ")
    destination = utils.get_alpha_string("Enter Destination: ")
    distance = utils.get_positive_float("Enter Trip Distance (km): ")
    battery_percentage = utils.get_value_in_range(
        "Enter Current Battery Percentage: ", 1, 100
    )
    charge_date = utils.get_date("Enter Charging Date (YYYY-MM-DD): ")
    charge_hour = int(
        utils.get_value_in_range("Enter Recharge Start Hour (0-23): ", 0, 23)
    )

    return simulate_trip(
        selected_vehicle,
        start,
        destination,
        distance,
        battery_percentage,
        charge_date=charge_date,
        charge_hour=charge_hour,
        tariff_rows=tariff_rows,
        monthly_units_so_far=monthly_units_so_far,
    )
