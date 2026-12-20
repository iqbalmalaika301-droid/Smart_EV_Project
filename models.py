import utils

def make_new_id(rows):
    biggest = 0
    for r in rows:
        if len(r) > 0 and str(r[0]).isdigit():
            num = int(r[0])
            if num > biggest:
                biggest = num
    new_num = biggest + 1
    if len(rows) + 1 > new_num:
        new_num = len(rows) + 1
    word = str(new_num)
    while len(word) < 4:
        word = "0" + word
    return word

def register_user(users):
    print("\n--- NEW USER ---")
    name = utils.get_non_empty_input("Name: ")
    email = utils.get_valid_email("Email: ")
    pw = utils.prompt_valid_password("Password: ")
    role = utils.get_non_empty_input("Role (ADMIN or CUSTOMER): ").upper()
    if role != "ADMIN" and role != "CUSTOMER":
        print("Please type ADMIN or CUSTOMER.")
        return None
    new_id = make_new_id(users)
    print("User created! ID:", new_id)
    return [new_id, name, email, pw, role]

def display_user(u):
    if u is not None:
        print("ID:", u[0], "| Name:", u[1], "| Email:", u[2], "| Role:", u[4])

def register_vehicle(vehicles, owner_id=None):
    print("\n--- NEW VEHICLE ---")
    vehicle_id = make_new_id(vehicles)
    if owner_id is None:
        owner_id = utils.get_non_empty_input("Owner ID: ")
    name = utils.get_min_length_string("Vehicle Model: ", 5)
    battery = utils.get_positive_float("Battery Size (kWh): ")
    power_use = utils.get_positive_float("Power Used per km (Wh/km): ")
    print("Vehicle added! Vehicle ID:", vehicle_id)
    return [vehicle_id, owner_id, name, battery, power_use]

def display_vehicle(v):
    if v is not None:
        print("Vehicle ID:", v[0], "| Owner:", v[1], "| Model:", v[2], "| Battery:", v[3], "kWh | Power:", v[4], "Wh/km")

def verify_credentials(users, login_name, password, role):
    my_id = utils.fix_id(login_name)
    my_email = login_name.strip().lower()
    my_role = role.strip().upper()
    for u in users:
        if len(u) >= 5:
            if utils.fix_id(u[0]) == my_id or u[2].strip().lower() == my_email:
                if password == u[3].strip() and u[4].strip().upper() == my_role:
                    return u
    return None
