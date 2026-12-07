<<<<<<< Updated upstream
=======

def predict_energy_demand(trips, owner_id):

    monthly_energy = {}

    for row in trips:
      if str(row[0]).strip() == str(owner_id).strip():

            month = str(row[2])[:7]
            energy = float(row[7])

            if month not in monthly_energy:
                monthly_energy[month] = 0.0

            monthly_energy[month] += energy

    if not monthly_energy:
        print("No previous charging records found.")
        return None

    print("\n===== MONTHLY ENERGY CONSUMPTION =====")

    total_energy = 0.0

    for month in sorted(monthly_energy):
        energy = monthly_energy[month]
        total_energy += energy

        print(month, ":", round(energy, 2), "kWh")

    number_of_months = len(monthly_energy)

    average_energy = total_energy / number_of_months

    print("\n===== ENERGY DEMAND PREDICTION =====")

    print("Months Analysed:", number_of_months)

    print("Total Energy Consumed:",
          round(total_energy, 2), "kWh")

    print("Average Monthly Consumption:",
          round(average_energy, 2), "kWh")

    print("Predicted Energy Demand for Next Month:",
          round(average_energy, 2), "kWh")

    return average_energy
>>>>>>> Stashed changes
