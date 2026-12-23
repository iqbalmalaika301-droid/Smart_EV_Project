from datetime import datetime
import getpass


def log_event(level, message):
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_file = open("system_log.txt", "a")
    log_file.write(current_time + " | " + level + " | " + message + "\n")
    log_file.close()


def fix_id(raw_id):
    clean_id = str(raw_id).strip().replace(".0", "")
    if clean_id.isdigit():
        clean_id = clean_id.lstrip("0")
        if clean_id == "":
            return "0"
    return clean_id


def get_non_empty(prompt_text):
    while True:
        user_input = input(prompt_text).strip()
        if user_input != "":
            return user_input
        print("Please type something.")


def get_password(prompt_text="Password: "):
    while True:
        password_input = getpass.getpass(prompt_text)
        if password_input.strip() != "":
            return password_input
        print("Password cannot be empty.")


def get_int(prompt_text, minimum_value, maximum_value):
    while True:
        user_input = input(prompt_text).strip()
        try:
            number = int(user_input)
            if minimum_value <= number <= maximum_value:
                return number
            print("Please enter a number between", minimum_value, "and", maximum_value)
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def get_float(prompt_text, minimum_value, maximum_value):
    while True:
        user_input = input(prompt_text).strip()
        try:
            number = float(user_input)
            if minimum_value <= number <= maximum_value:
                return number
            print("Please enter a number between", minimum_value, "and", maximum_value)
        except ValueError:
            print("Invalid input. Please enter a valid number.")


def get_month(prompt_text="Month (YYYY-MM): "):
    while True:
        month_input = input(prompt_text).strip()
        try:
            datetime.strptime(month_input, "%Y-%m")
            return month_input
        except ValueError:
            print("Use YYYY-MM format (example: 2026-08).")


def confirm(prompt_text):
    while True:
        answer = input(prompt_text + " (y/n): ").strip().lower()
        if answer == "y":
            return True
        if answer == "n":
            return False
        print("Please type y or n.")


def format_money(amount):
    return "Rs. " + str(round(amount, 2))


def format_energy(kilowatt_hours):
    return str(round(kilowatt_hours, 2)) + " kWh"
