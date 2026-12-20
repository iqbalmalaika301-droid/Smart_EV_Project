import tariff
import utils

def calculate_bill_summary(peak_units, normal_units, price_list):
    total = peak_units + normal_units
    energy = tariff.calculate_energy_charge(peak_units, normal_units, total, price_list)
    fixed = tariff.calculate_fixed_charge(total, price_list)
    tax_pct = tariff.calculate_tax_percent(total, price_list)

    if energy is None or fixed is None or tax_pct is None:
        return None

    tax_money = tariff.calculate_tax_amount(energy + fixed, tax_pct)
    final_bill = tariff.calculate_total_bill(energy, fixed, tax_pct)

    return {
        "total_units": total,
        "energy_charge": energy,
        "fixed_charge": fixed,
        "tax_percent": tax_pct,
        "tax_amount": tax_money,
        "total_bill": final_bill,
    }

def display_bill(month, peak_units, normal_units, bill):
    print("\n--- ELECTRICITY BILL (" + month + ") ---")
    print("Peak Units     :", utils.format_energy(peak_units))
    print("Off-Peak Units :", utils.format_energy(normal_units))
    print("Total Units    :", utils.format_energy(bill["total_units"]))
    print("Energy Cost    :", utils.format_money(bill["energy_charge"]))
    print("Fixed Cost     :", utils.format_money(bill["fixed_charge"]))
    print("Tax (" + str(bill["tax_percent"]) + "%)     :", utils.format_money(bill["tax_amount"]))
    print("TOTAL BILL     :", utils.format_money(bill["total_bill"]))
