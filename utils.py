from datetime import datetime
import sys

def stop_if_zero(text):
    if str(text).strip() == "0":
        print("\n0 entered. Goodbye!")
        sys.exit(0)

def fix_id(text):
    word = str(text).strip().replace(".0", "")
    if word.isdigit():
        word = word.lstrip("0")
        if word == "":
            return "0"
    return word.lower()

def fix_date(text):
    word = str(text).strip()
    for f in ["%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%m/%d/%Y", "%d-%m-%Y"]:
        try:
            return datetime.strptime(word, f).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return word

def get_non_empty_input(question):
    while True:
        answer = input(question).strip()
        stop_if_zero(answer)
        if answer != "":
            return answer
        print("Please type something.")

def get_positive_float(question):
    while True:
        answer = input(question).strip()
        stop_if_zero(answer)
        try:
            num = float(answer)
            if num > 0:
                return num
        except ValueError:
            pass
        print("Type a number bigger than 0.")

def get_value_in_range(question, small, big):
    while True:
        answer = input(question).strip()
        stop_if_zero(answer)
        try:
            num = int(answer)
            if small <= num <= big:
                return num
        except ValueError:
            pass
        print("Type a number from", small, "to", big)

def get_date(question):
    while True:
        answer = input(question).strip()
        stop_if_zero(answer)
        try:
            return datetime.strptime(answer, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            print("Use YYYY-MM-DD (example: 2026-08-15).")

def get_month(question):
    while True:
        answer = input(question).strip()
        stop_if_zero(answer)
        try:
            return datetime.strptime(answer, "%Y-%m").strftime("%Y-%m")
        except ValueError:
            print("Use YYYY-MM (example: 2026-08).")

def confirm_action(question):
    while True:
        answer = input(question + " (y/n): ").strip().lower()
        stop_if_zero(answer)
        if answer == "y":
            return True
        if answer == "n":
            return False
        print("Type y or n.")

def get_valid_email(question):
    while True:
        email = input(question).strip()
        stop_if_zero(email)
        if "@" in email and "." in email and " " not in email:
            print("Email saved.")
            return email
        print("Invalid email. Try again.")

def prompt_valid_password(question):
    while True:
        pw = input(question)
        stop_if_zero(pw)
        if len(pw) >= 8 and pw != pw.lower() and pw != pw.upper():
            print("Password saved.")
            return pw
        print("Use 8+ letters with 1 BIG letter and 1 small letter.")

def get_min_length_string(question, min_size):
    while True:
        answer = input(question).strip()
        stop_if_zero(answer)
        if len(answer) >= min_size:
            return answer
        print("Type at least", min_size, "letters.")

def format_money(money):
    return "Rs. " + str(round(money, 2))

def format_energy(units):
    return str(round(units, 2)) + " kWh"
