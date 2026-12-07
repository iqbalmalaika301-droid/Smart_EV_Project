import csv
import os

USER_FILE = "users.csv"
VEHICLE_FILE = "vehicles.csv"
TARIFF_FILE = "tariffs.csv"
TRIP_FILE = "trips.csv"

USER_HEADERS = ["User ID", "Name", "Email", "Password", "Role"]
VEHICLE_HEADERS = [
    "Vehicle ID",
    "Owner ID",
    "Model",
    "Battery Capacity (kWh)",
    "Efficiency (Wh/km)"
]
TARIFF_HEADERS = [
    "Min Units",
    "Max Units",
    "Peak Rate",
    "Off-Peak Rate",
    "Fixed Charge",
    "Tax Percent",
    "Peak Start Hour",
    "Peak End Hour"
]
TRIP_HEADERS = [
    "Owner ID",
    "Vehicle ID",
    "Date",
    "Charge Hour",
    "Start",
    "Destination",
    "Distance (km)",
    "Energy Used (kWh)",
    "Peak kWh",
    "Off-Peak kWh"
]

DEFAULT_TARIFF_ROWS = [
    [0.0, 100.0, 35.0, 25.0, 500.0, 17.0, 18, 22],
    [101.0, 500.0, 42.0, 30.0, 800.0, 17.0, 18, 22]
]


def create_file(file_name, headers, default_rows=None):
    if not os.path.exists(file_name):
        with open(file_name, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(headers)
            if default_rows:
                for row in default_rows:
                    writer.writerow(row)


def save_user(user_data):
    create_file(USER_FILE, USER_HEADERS)

    with open(USER_FILE, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(user_data)


def save_vehicle(vehicle_data):
    create_file(VEHICLE_FILE, VEHICLE_HEADERS)

    with open(VEHICLE_FILE, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(vehicle_data)


def save_trip(trip_data):
    create_file(TRIP_FILE, TRIP_HEADERS)

    with open(TRIP_FILE, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(trip_data)


def load_users():
    create_file(USER_FILE, USER_HEADERS)

    with open(USER_FILE, "r", newline="") as file:
        reader = csv.reader(file)
        next(reader, None)
        return [row for row in reader if row]


def load_vehicles():
    create_file(VEHICLE_FILE, VEHICLE_HEADERS)

    with open(VEHICLE_FILE, "r", newline="") as file:
        reader = csv.reader(file)
        next(reader, None)

        vehicles = []

        for row in reader:
            if row:
                row[3] = float(row[3])
                row[4] = float(row[4])
                vehicles.append(row)

        return vehicles


def load_tariffs():
    create_file(TARIFF_FILE, TARIFF_HEADERS, DEFAULT_TARIFF_ROWS)

    with open(TARIFF_FILE, "r", newline="") as file:
        reader = csv.reader(file)
        next(reader, None)

        tariffs = []

        for row in reader:
            if row and len(row) >= 8:
                tariffs.append([
                    float(row[0]),
                    float(row[1]),
                    float(row[2]),
                    float(row[3]),
                    float(row[4]),
                    float(row[5]),
                    int(float(row[6])),
                    int(float(row[7]))
                ])

        return tariffs


def load_trips():
    create_file(TRIP_FILE, TRIP_HEADERS)

    with open(TRIP_FILE, "r", newline="") as file:
        reader = csv.reader(file)
        next(reader, None)

        trips = []

        for row in reader:
            if row and len(row) >= 10:
                trips.append([
                    row[0],
                    row[1],
                    row[2],
                    int(float(row[3])),
                    row[4],
                    row[5],
                    float(row[6]),
                    float(row[7]),
                    float(row[8]),
                    float(row[9])
                ])

        return trips


def get_user_trips(trips, owner_id):
    user_trips = []
    target_id = str(owner_id).strip()

    for row in trips:
        if len(row) >= 10 and str(row[0]).strip() == target_id:
            user_trips.append(row)

    return user_trips
