def get_tariff_for_units(total_units, price_list):
    for row in price_list:
        if row[0] <= total_units <= row[1]:
            return row
    return None

def is_peak_hour(hour, row):
    return row[6] <= hour < row[7]

def calculate_energy_charge(peak_units, normal_units, total_units, price_list):
    row = get_tariff_for_units(total_units, price_list)
    if row is None:
        return None
    return (peak_units * row[2]) + (normal_units * row[3])

def calculate_fixed_charge(total_units, price_list):
    row = get_tariff_for_units(total_units, price_list)
    if row is None:
        return None
    return row[4]

def calculate_tax_percent(total_units, price_list):
    row = get_tariff_for_units(total_units, price_list)
    if row is None:
        return None
    return row[5]

def calculate_tax_amount(money, tax_percent):
    return (money * tax_percent) / 100

def calculate_total_bill(energy_cost, fixed_cost, tax_percent):
    sub = energy_cost + fixed_cost
    return sub + calculate_tax_amount(sub, tax_percent)
