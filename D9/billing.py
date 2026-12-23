import utils


class BillingEngine:
    def __init__(self, tariff):
        self.tariff = tariff

    def generate_bill(self, user, month, charging_logs, previous_bill=None):
        total_km = 0.0
        offpeak_kwh = 0.0
        peak_kwh = 0.0

        for log_row in charging_logs:
            total_km = total_km + float(log_row[3])
            peak_kwh = peak_kwh + float(log_row[7])
            offpeak_kwh = offpeak_kwh + float(log_row[8])

        total_km = round(total_km, 2)
        offpeak_kwh = round(offpeak_kwh, 2)
        peak_kwh = round(peak_kwh, 2)
        total_kwh = round(offpeak_kwh + peak_kwh, 2)

        slab_breakdown, energy_charge = self.tariff.calculate_slab_energy_cost(offpeak_kwh, peak_kwh)
        active_slab = self.tariff.get_slab_for_units(total_kwh)

        fixed_charge = round(float(active_slab[4]), 2)
        tax_percent = float(active_slab[5])

        subtotal = energy_charge + fixed_charge
        tax_amount = round((subtotal * tax_percent) / 100.0, 2)
        total_payable = round(subtotal + tax_amount, 2)

        if total_km > 0:
            cost_per_km = round(total_payable / total_km, 2)
        else:
            cost_per_km = 0.0

        # Due date: 15th of the following month
        date_parts = month.split("-")
        due_year = int(date_parts[0])
        due_month = int(date_parts[1]) + 1
        if due_month > 12:
            due_month = 1
            due_year = due_year + 1
        due_date = str(due_year) + "-" + str(due_month).zfill(2) + "-15"

        percent_change = None
        if previous_bill is not None:
            previous_total = float(previous_bill[9])
            if previous_total > 0:
                percent_change = round(((total_payable - previous_total) / previous_total) * 100.0, 2)

        return {
            "user_id": user.user_id,
            "month": month,
            "total_km": total_km,
            "offpeak_kwh": offpeak_kwh,
            "peak_kwh": peak_kwh,
            "total_kwh": total_kwh,
            "energy_charge": energy_charge,
            "fixed_charge": fixed_charge,
            "tax": tax_amount,
            "tax_percent": tax_percent,
            "total_payable": total_payable,
            "cost_per_km": cost_per_km,
            "due_date": due_date,
            "slabs": slab_breakdown,
            "pct_change": percent_change,
        }

    def print_receipt(self, user, bill):
        print("\n==============================================")
        print("       EV CHARGING BILL (" + bill["month"] + ")")
        print("==============================================")
        print("Customer       :", user.name, "(ID:", user.user_id + ")")
        print("Distance Driven:", bill["total_km"], "km")
        print("Off-Peak Units :", utils.format_energy(bill["offpeak_kwh"]))
        print("Peak Units     :", utils.format_energy(bill["peak_kwh"]))
        print("Total Units    :", utils.format_energy(bill["total_kwh"]))
        print("----------------------------------------------")
        print("Slab Charges:")
        for slab_item in bill["slabs"]:
            print("  Slab", slab_item[0], "kWh (", slab_item[1], "kWh) :", utils.format_money(slab_item[2]))
        print("----------------------------------------------")
        print("Energy Charge  :", utils.format_money(bill["energy_charge"]))
        print("Fixed Charge   :", utils.format_money(bill["fixed_charge"]))
        print("Tax (" + str(bill["tax_percent"]) + "%)    :", utils.format_money(bill["tax"]))
        print("==============================================")
        print("TOTAL PAYABLE  :", utils.format_money(bill["total_payable"]))
        print("Cost per km    :", utils.format_money(bill["cost_per_km"]))
        print("Due Date       :", bill["due_date"])

        if bill["pct_change"] is not None:
            if bill["pct_change"] >= 0:
                print("Vs Last Month  : Increased by", bill["pct_change"], "%")
            else:
                print("Vs Last Month  : Decreased by", abs(bill["pct_change"]), "%")

        if bill["total_payable"] > user.monthly_budget:
            extra_amount = round(bill["total_payable"] - user.monthly_budget, 2)
            print("WARNING: Bill is over your budget by", utils.format_money(extra_amount))
        print("==============================================")
        self.save_text_receipt(user, bill)

    def save_text_receipt(self, user, bill):
        filepath = "data/bills/" + str(bill["user_id"]) + "_" + str(bill["month"]) + "_receipt.txt"
        try:
            receipt_file = open(filepath, "w")
            receipt_file.write("==============================================\n")
            receipt_file.write("       EV CHARGING BILL (" + bill["month"] + ")\n")
            receipt_file.write("==============================================\n")
            receipt_file.write("Customer       : " + user.name + " (ID: " + user.user_id + ")\n")
            receipt_file.write("Distance Driven: " + str(bill["total_km"]) + " km\n")
            receipt_file.write("Off-Peak Units : " + utils.format_energy(bill["offpeak_kwh"]) + "\n")
            receipt_file.write("Peak Units     : " + utils.format_energy(bill["peak_kwh"]) + "\n")
            receipt_file.write("Total Units    : " + utils.format_energy(bill["total_kwh"]) + "\n")
            receipt_file.write("----------------------------------------------\n")
            receipt_file.write("Slab Charges:\n")
            for slab_item in bill["slabs"]:
                receipt_file.write("  Slab " + str(slab_item[0]) + " kWh (" + str(slab_item[1]) + " kWh) : " + utils.format_money(slab_item[2]) + "\n")
            receipt_file.write("----------------------------------------------\n")
            receipt_file.write("Energy Charge  : " + utils.format_money(bill["energy_charge"]) + "\n")
            receipt_file.write("Fixed Charge   : " + utils.format_money(bill["fixed_charge"]) + "\n")
            receipt_file.write("Tax (" + str(bill["tax_percent"]) + "%)    : " + utils.format_money(bill["tax"]) + "\n")
            receipt_file.write("==============================================\n")
            receipt_file.write("TOTAL PAYABLE  : " + utils.format_money(bill["total_payable"]) + "\n")
            receipt_file.write("Cost per km    : " + utils.format_money(bill["cost_per_km"]) + "\n")
            receipt_file.write("Due Date       : " + bill["due_date"] + "\n")
            receipt_file.write("==============================================\n")
            receipt_file.close()
            print("Formatted text receipt saved to:", filepath)
        except PermissionError:
            print("Error: Could not save", filepath, "because it is open. Please close it and try again.")
            utils.log_event("ERROR", "Permission denied saving " + filepath)

    def consolidated_report(self, all_bills):
        total_kwh = 0.0
        total_km = 0.0
        total_revenue = 0.0
        energy_by_user = {}

        for bill_row in all_bills:
            customer_id = bill_row[0]
            distance_km = float(bill_row[2])
            energy_kwh = float(bill_row[5])
            bill_amount = float(bill_row[9])

            total_km = total_km + distance_km
            total_kwh = total_kwh + energy_kwh
            total_revenue = total_revenue + bill_amount

            if customer_id in energy_by_user:
                energy_by_user[customer_id] = energy_by_user[customer_id] + energy_kwh
            else:
                energy_by_user[customer_id] = energy_kwh

        print("\n--- CONSOLIDATED ADMIN REPORT ---")
        print("Total Distance Driven :", round(total_km, 2), "km")
        print("Total Energy Charged  :", utils.format_energy(total_kwh))
        print("Total Revenue         :", utils.format_money(total_revenue))
        print("\nTop Consumers:")
        for customer_id in energy_by_user:
            print("  User ID", customer_id, ":", utils.format_energy(energy_by_user[customer_id]))
