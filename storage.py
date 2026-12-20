import csv
import os
import utils

USER_FILE = "users.csv"
VEHICLE_FILE = "vehicles.csv"
PRICE_FILE = "tariffs.csv"
TRIP_FILE = "trips.csv"

USER_TOP = ["User ID", "Name", "Email", "Password", "Role"]
VEHICLE_TOP = ["Vehicle ID", "Owner ID", "Model", "Battery Capacity (kWh)", "Efficiency (Wh/km)"]
PRICE_TOP = ["Min Units", "Max Units", "Peak Rate", "Off-Peak Rate", "Fixed Charge", "Tax Percent", "Peak Start Hour", "Peak End Hour"]
TRIP_TOP = ["Owner ID", "Vehicle ID", "Date", "Charge Hour", "Start", "Destination", "Distance (km)", "Energy Used (kWh)", "Peak kWh", "Off-Peak kWh"]

START_PRICES = [
    [0.0, 100.0, 35.0, 25.0, 500.0, 17.0, 18, 22],
    [101.0, 500.0, 42.0, 30.0, 800.0, 17.0, 18, 22],
]

def make_file(name, top_row, extra_rows=None):
    if not os.path.exists(name):
        f = open(name, "w", newline="")
        w = csv.writer(f)
        w.writerow(top_row)
        if extra_rows is not None:
            for row in extra_rows:
                w.writerow(row)
        f.close()

def add_row(name, top_row, row):
    make_file(name, top_row)
    f = open(name, "a", newline="")
    csv.writer(f).writerow(row)
    f.close()

def read_rows(name, top_row, extra_rows=None):
    make_file(name, top_row, extra_rows)
    f = open(name, "r", newline="")
    reader = csv.reader(f)
    next(reader, None)
    rows = []
    for row in reader:
        if len(row) > 0:
            rows.append(row)
    f.close()
    return rows

def save_user(user): add_row(USER_FILE, USER_TOP, user)
def save_vehicle(vehicle): add_row(VEHICLE_FILE, VEHICLE_TOP, vehicle)
def save_trip(trip): add_row(TRIP_FILE, TRIP_TOP, trip)
def load_users(): return read_rows(USER_FILE, USER_TOP)

def load_vehicles():
    vehicles = []
    for r in read_rows(VEHICLE_FILE, VEHICLE_TOP):
        if len(r) >= 5:
            vehicles.append([r[0], r[1], r[2], float(r[3]), float(r[4])])
    return vehicles

def load_tariffs():
    prices = []
    for r in read_rows(PRICE_FILE, PRICE_TOP, START_PRICES):
        if len(r) >= 8:
            prices.append([float(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5]), int(float(r[6])), int(float(r[7]))])
    return prices

def load_trips():
    trips = []
    for r in read_rows(TRIP_FILE, TRIP_TOP):
        if len(r) >= 10:
            trips.append([r[0], r[1], r[2], int(float(r[3])), r[4], r[5], float(r[6]), float(r[7]), float(r[8]), float(r[9])])
    return trips

def get_user_trips(trips, owner_id):
    my_id = utils.fix_id(owner_id)
    my_trips = []
    for r in trips:
        if len(r) >= 10 and utils.fix_id(r[0]) == my_id:
            my_trips.append(r)
    return my_trips
