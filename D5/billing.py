<<<<<<< Updated upstream
import tariff
import utils


def calculate_bill_summary(peak_kwh, offpeak_kwh, tariff_rows):

    total_units = peak_kwh + offpeak_kwh

    energy_charge = tariff.calculate_energy_charge(
        peak_kwh, offpeak_kwh, total_units, tariff_rows
    )

    fixed_charge = tariff.calculate_fixed_charge(
        total_units, tariff_rows
    )

    tax_percent = tariff.calculate_tax_percent(
        total_units, tariff_rows
    )

    if energy_charge is None or fixed_charge is None or tax_percent is None:
        return None

    subtotal = energy_charge + fixed_charge

    tax_amount = tariff.calculate_tax_amount(
        subtotal, tax_percent
    )

    total_bill = tariff.calculate_total_bill(
        energy_charge, fixed_charge, tax_percent
    )

    return {
        "total_units": total_units,
        "energy_charge": energy_charge,
        "fixed_charge": fixed_charge,
        "tax_percent": tax_percent,
        "tax_amount": tax_amount,
        "total_bill": total_bill
    }


def display_bill(month_str, peak_kwh, offpeak_kwh, bill):

    print("\n===== ELECTRICITY BILL =====")
    print("Billing Month:", month_str)

    print("Peak Units:", utils.format_energy(peak_kwh))

    print("Off-Peak Units:", utils.format_energy(offpeak_kwh))

    print("Total Units:", utils.format_energy(bill["total_units"]))

    print("Energy Charge:", utils.format_money(bill["energy_charge"]))

    print("Fixed Charge:", utils.format_money(bill["fixed_charge"]))

    print(
        "Tax (" + str(bill["tax_percent"]) + "%):",
        utils.format_money(bill["tax_amount"])
    )

    print("--------------------------------")

    print("Total Bill:", utils.format_money(bill["total_bill"]))

    print("================================")
=======
import tariff
import tariff
import utils


def calculate_bill_summary(peak_kwh, offpeak_kwh, tariff_rows):

    total_units = peak_kwh + offpeak_kwh

    energy_charge = tariff.calculate_energy_charge(
        peak_kwh, offpeak_kwh, total_units, tariff_rows
    )

    fixed_charge = tariff.calculate_fixed_charge(
        total_units, tariff_rows
    )

    tax_percent = tariff.calculate_tax_percent(
        total_units, tariff_rows
    )

    if energy_charge is None or fixed_charge is None or tax_percent is None:
        return None

    subtotal = energy_charge + fixed_charge

    tax_amount = tariff.calculate_tax_amount(
        subtotal, tax_percent
    )

    total_bill = tariff.calculate_total_bill(
        energy_charge, fixed_charge, tax_percent
    )

    return {
        "total_units": total_units,
        "energy_charge": energy_charge,
        "fixed_charge": fixed_charge,
        "tax_percent": tax_percent,
        "tax_amount": tax_amount,
        "total_bill": total_bill
    }


def display_bill(month_str, peak_kwh, offpeak_kwh, bill):

    print("\n===== ELECTRICITY BILL =====")
    print("Billing Month:", month_str)

    print("Peak Units:", utils.format_energy(peak_kwh))

    print("Off-Peak Units:", utils.format_energy(offpeak_kwh))

    print("Total Units:", utils.format_energy(bill["total_units"]))

    print("Energy Charge:", utils.format_money(bill["energy_charge"]))

    print("Fixed Charge:", utils.format_money(bill["fixed_charge"]))

    print(
        "Tax (" + str(bill["tax_percent"]) + "%):",
        utils.format_money(bill["tax_amount"])
    )

    print("--------------------------------")

    print("Total Bill:", utils.format_money(bill["total_bill"]))

    print("================================")
>>>>>>> Stashed changes
