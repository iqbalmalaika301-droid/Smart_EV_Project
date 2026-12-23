import csv
import os
from datetime import datetime
from models import User, Vehicle
import utils

USERS_HEADER = ["user_id", "name", "role", "password", "monthly_budget", "target_soc"]
VEHICLES_HEADER = ["user_id", "vehicle_name", "category", "battery_kwh", "efficiency_wh_per_km", "charger_kw", "fixed_route", "route_km"]
TARIFF_HEADER = ["slab_min_units", "slab_max_units", "offpeak_rate", "peak_rate", "fixed_charge", "tax_percent", "peak_start", "peak_end"]
LOG_HEADER = ["date", "day_no", "vehicle_name", "distance_km", "kwh_used", "start_hour", "kwh_charged", "peak_kwh", "offpeak_kwh", "soc_end"]
BILL_HEADER = ["user_id", "month", "total_km", "offpeak_kwh", "peak_kwh", "total_kwh", "energy_charge", "fixed_charge", "tax", "total_payable", "cost_per_km", "due_date"]
ALERTS_HEADER = ["date", "user_id", "vehicle_name", "alert_type", "value", "threshold", "message"]
PRED_HEADER = ["day_no", "predicted_kwh"]

DEFAULT_TARIFFS = [
    [0, 100, 25.0, 35.0, 500.0, 17.0, 18, 22],
    [101, 300, 30.0, 42.0, 800.0, 17.0, 18, 22],
    [301, 700, 34.0, 48.0, 1200.0, 18.0, 18, 22],
    [701, 99999, 39.0, 55.0, 1800.0, 18.0, 18, 22],
]


def make_folders():
    required_folders = ["data", "data/charging_logs", "data/bills", "data/predictions", "plots", "backups"]
    for folder_path in required_folders:
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)


def create_csv_if_missing(filepath, header_row, default_rows=None):
    make_folders()
    if not os.path.exists(filepath):
        csv_file = open(filepath, "w", newline="")
        writer = csv.writer(csv_file)
        writer.writerow(header_row)
        if default_rows is not None:
            for row in default_rows:
                writer.writerow(row)
        csv_file.close()


def read_csv_rows(filepath, header_row, default_rows=None):
    create_csv_if_missing(filepath, header_row, default_rows)
    data_rows = []
    csv_file = open(filepath, "r", newline="")
    reader = csv.reader(csv_file)
    next(reader, None)
    for row in reader:
        if len(row) > 0:
            data_rows.append(row)
    csv_file.close()
    return data_rows


def load_users():
     
    rows = read_csv_rows("data/users.csv", USERS_HEADER)
    users_dict = {}
    for row in rows:
        if len(row) >= 6:
            try:
                user_obj = User(row[0], row[1], row[2], row[3], float(row[4]), float(row[5]))
                users_dict[user_obj.user_id] = user_obj
            except ValueError:
                print("Skipped bad row in users.csv:", row)
    return users_dict


def load_vehicles():
    rows = read_csv_rows("data/vehicles.csv", VEHICLES_HEADER)
    vehicles_list = []
    for row in rows:
        if len(row) >= 8:
            try:
                is_fixed = (row[6].strip().lower() == "true")
                vehicle_obj = Vehicle(
                    row[0], row[1], row[2], float(row[3]),
                    float(row[4]), float(row[5]), is_fixed, float(row[7])
                )
                vehicles_list.append(vehicle_obj)
            except ValueError:
                print("Skipped bad row in vehicles.csv:", row)
    return vehicles_list


def save_all_vehicles(vehicles_list):
    make_folders()
    csv_file = open("data/vehicles.csv", "w", newline="")
    writer = csv.writer(csv_file)
    writer.writerow(VEHICLES_HEADER)
    for vehicle in vehicles_list:
        writer.writerow(vehicle.to_row())
    csv_file.close()


def load_tariffs():
    rows = read_csv_rows("data/tariff.csv", TARIFF_HEADER, DEFAULT_TARIFFS)
    tariff_slabs = []
    for row in rows:
        if len(row) >= 8:
            try:
                tariff_slabs.append([
                    float(row[0]), float(row[1]), float(row[2]), float(row[3]),
                    float(row[4]), float(row[5]), int(float(row[6])), int(float(row[7]))
                ])
            except ValueError:
                print("Skipped bad row in tariff.csv:", row)
    return tariff_slabs


def save_tariffs(tariff_slabs):
    make_folders()
    csv_file = open("data/tariff.csv", "w", newline="")
    writer = csv.writer(csv_file)
    writer.writerow(TARIFF_HEADER)
    for slab in tariff_slabs:
        writer.writerow(slab)
    csv_file.close()


def save_logs(user_id, month, sessions_list):
    make_folders()
    filepath = "data/charging_logs/" + str(user_id) + "_" + str(month) + ".csv"
    try:
        csv_file = open(filepath, "w", newline="")
        writer = csv.writer(csv_file)
        writer.writerow(LOG_HEADER)
        for session in sessions_list:
            writer.writerow(session.to_row())
        csv_file.close()
        return filepath
    except PermissionError:
        print("Error: Could not save", filepath, "because it is open in Excel. Please close Excel and try again.")
        utils.log_event("ERROR", "Permission denied saving " + filepath)
        return None


def load_logs(user_id, month):
    filepath = "data/charging_logs/" + str(user_id) + "_" + str(month) + ".csv"
    if not os.path.exists(filepath):
        return []
    return read_csv_rows(filepath, LOG_HEADER)


def save_bill(bill):
    make_folders()
    filepath = "data/bills/" + str(bill["user_id"]) + "_" + str(bill["month"]) + ".csv"
    try:
        csv_file = open(filepath, "w", newline="")
        writer = csv.writer(csv_file)
        writer.writerow(BILL_HEADER)
        writer.writerow([
            bill["user_id"], bill["month"], bill["total_km"],
            bill["offpeak_kwh"], bill["peak_kwh"], bill["total_kwh"],
            bill["energy_charge"], bill["fixed_charge"], bill["tax"],
            bill["total_payable"], bill["cost_per_km"], bill["due_date"]
        ])
        csv_file.close()
        return filepath
    except PermissionError:
        print("Error: Could not save", filepath, "because it is open in Excel. Please close Excel and try again.")
        utils.log_event("ERROR", "Permission denied saving " + filepath)
        return None


def load_bill(user_id, month):
    filepath = "data/bills/" + str(user_id) + "_" + str(month) + ".csv"
    if not os.path.exists(filepath):
        return None
    rows = read_csv_rows(filepath, BILL_HEADER)
    if len(rows) > 0:
        return rows[0]
    return None


def load_all_bills():
    make_folders()
    all_bills = []
    for filename in os.listdir("data/bills"):
        if filename.endswith(".csv"):
            rows = read_csv_rows("data/bills/" + filename, BILL_HEADER)
            for row in rows:
                all_bills.append(row)
    return all_bills


def append_alert(date, user_id, vehicle_name, alert_type, value, threshold, message):
    create_csv_if_missing("data/alerts.csv", ALERTS_HEADER)
    csv_file = open("data/alerts.csv", "a", newline="")
    writer = csv.writer(csv_file)
    writer.writerow([date, user_id, vehicle_name, alert_type, round(value, 2), round(threshold, 2), message])
    csv_file.close()


def save_predictions(user_id, month, predicted_days_list, total_predicted_kwh):
    make_folders()
    filepath = "data/predictions/" + str(user_id) + "_" + str(month) + ".csv"
    csv_file = open(filepath, "w", newline="")
    writer = csv.writer(csv_file)
    writer.writerow(PRED_HEADER)
    for day_entry in predicted_days_list:
        writer.writerow([day_entry[0], round(day_entry[1], 2)])
    writer.writerow(["TOTAL", round(total_predicted_kwh, 2)])
    csv_file.close()
    return filepath


def backup_data():
    make_folders()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_folder = "backups/backup_" + timestamp
    os.makedirs(backup_folder)
    filenames = ["users.csv", "vehicles.csv", "tariff.csv", "alerts.csv"]
    for filename in filenames:
        source_path = "data/" + filename
        if os.path.exists(source_path):
            source_file = open(source_path, "r")
            backup_file = open(backup_folder + "/" + filename, "w")
            backup_file.write(source_file.read())
            source_file.close()
            backup_file.close()
    utils.log_event("INFO", "Backup saved to " + backup_folder)
    return backup_folder


def save_all_users(users_dict):
    make_folders()
    try:
        csv_file = open("data/users.csv", "w", newline="")
        writer = csv.writer(csv_file)
        writer.writerow(USERS_HEADER)
        for user_id in users_dict:
            writer.writerow(users_dict[user_id].to_row())
        csv_file.close()
    except PermissionError:
        print("Error: Could not save data/users.csv because it is open in Excel. Please close Excel and try again.")
        utils.log_event("ERROR", "Permission denied saving data/users.csv")


def restore_data(backup_folder_name):
    backup_folder = "backups/" + backup_folder_name
    if not os.path.exists(backup_folder):
        return False
    filenames = ["users.csv", "vehicles.csv", "tariff.csv", "alerts.csv"]
    for filename in filenames:
        source_path = backup_folder + "/" + filename
        if os.path.exists(source_path):
            backup_file = open(source_path, "r")
            target_file = open("data/" + filename, "w")
            target_file.write(backup_file.read())
            backup_file.close()
            target_file.close()
    utils.log_event("INFO", "Restored backup from " + backup_folder)
    return True
