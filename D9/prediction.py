import math
import matplotlib.pyplot as plt
import storage
import utils
import os
os.makedirs("plots",exist_ok=True)


class LinearRegressionModel:
    def __init__(self):
        self.slope = 0.0
        self.intercept = 0.0

    def fit(self, day_numbers, daily_energy_values):
        # Ordinary Least Squares formulas:
        # slope = sum((x - mean_x) * (y - mean_y)) / sum((x - mean_x)^2)
        # intercept = mean_y - slope * mean_x
        total_points = len(day_numbers)
        if total_points < 2:
            self.slope = 0.0
            if total_points == 1:
                self.intercept = daily_energy_values[0]
            else:
                self.intercept = 0.0
            return

        mean_day = sum(day_numbers) / total_points
        mean_energy = sum(daily_energy_values) / total_points

        numerator = 0.0
        denominator = 0.0
        for index in range(total_points):
            day_difference = day_numbers[index] - mean_day
            energy_difference = daily_energy_values[index] - mean_energy
            numerator = numerator + (day_difference * energy_difference)
            denominator = denominator + (day_difference * day_difference)

        if denominator == 0:
            self.slope = 0.0
        else:
            self.slope = numerator / denominator

        self.intercept = mean_energy - (self.slope * mean_day)

    def predict_one(self, day_number):
        predicted_value = (self.slope * day_number) + self.intercept
        if predicted_value < 0:
            predicted_value = 0.0
        return round(predicted_value, 2)

    def evaluate(self, day_numbers, actual_energy_values):
        # Compute R^2 and RMSE  
        total_points = len(day_numbers)
        if total_points == 0:
            return 0.0, 0.0

        mean_energy = sum(actual_energy_values) / total_points
        sum_squared_errors = 0.0
        sum_total_variance = 0.0

        for index in range(total_points):
            predicted_value = self.predict_one(day_numbers[index])
            residual_error = actual_energy_values[index] - predicted_value
            sum_squared_errors = sum_squared_errors + (residual_error * residual_error)

            deviation_from_mean = actual_energy_values[index] - mean_energy
            sum_total_variance = sum_total_variance + (deviation_from_mean * deviation_from_mean)

        rmse_value = math.sqrt(sum_squared_errors / total_points)
        if sum_total_variance == 0:
            r_squared = 1.0
        else:
            r_squared = 1.0 - (sum_squared_errors / sum_total_variance)

        return round(r_squared, 4), round(rmse_value, 4)


def run_prediction(user, month, charging_logs, billing_engine):
    if len(charging_logs) == 0:
        print("No charging logs found for", month)
        return

    # Group daily kWh by day number
    daily_totals = {}
    total_peak = 0.0
    total_offpeak = 0.0

    for log_row in charging_logs:
        day_number = int(log_row[1])
        kwh_charged = float(log_row[6])
        total_peak = total_peak + float(log_row[7])
        total_offpeak = total_offpeak + float(log_row[8])

        if day_number in daily_totals:
            daily_totals[day_number] = daily_totals[day_number] + kwh_charged
        else:
            daily_totals[day_number] = kwh_charged

    sorted_days = sorted(daily_totals.keys())
    actual_energy_list = []
    for day_number in sorted_days:
        actual_energy_list.append(daily_totals[day_number])

    regression_model = LinearRegressionModel()
    regression_model.fit(sorted_days, actual_energy_list)
    r_squared, rmse_value = regression_model.evaluate(sorted_days, actual_energy_list)

    # Predict next 30 days
    first_future_day = sorted_days[-1] + 1
    predicted_days_rows = []
    future_day_numbers = []
    future_energy_values = []
    predicted_total_kwh = 0.0

    for offset in range(30):
        future_day = first_future_day + offset
        predicted_kwh = regression_model.predict_one(future_day)
        predicted_days_rows.append([offset + 1, predicted_kwh])
        future_day_numbers.append(future_day)
        future_energy_values.append(predicted_kwh)
        predicted_total_kwh = predicted_total_kwh + predicted_kwh

    predicted_total_kwh = round(predicted_total_kwh, 2)

    # Estimate peak/off-peak share for projected bill
    current_total_kwh = total_peak + total_offpeak
    if current_total_kwh > 0:
        peak_ratio = total_peak / current_total_kwh
    else:
        peak_ratio = 0.3

    predicted_peak_kwh = round(predicted_total_kwh * peak_ratio, 2)
    predicted_offpeak_kwh = round(predicted_total_kwh - predicted_peak_kwh, 2)

    projected_log_rows = [[
        month + "-01", 1, "Predicted", 0, 0, 12,
        predicted_total_kwh, predicted_peak_kwh, predicted_offpeak_kwh, user.target_soc
    ]]
    projected_bill = billing_engine.generate_bill(user, month, projected_log_rows)

    storage.save_predictions(user.user_id, month, predicted_days_rows, predicted_total_kwh)

    print("\n--- NEXT MONTH DEMAND PREDICTION ---")
    print("Regression Equation : y =", round(regression_model.slope, 4), "* x +", round(regression_model.intercept, 4))
    print("R-Squared (R^2)     :", r_squared)
    print("RMSE                :", rmse_value, "kWh")
    print("Predicted Total kWh :", utils.format_energy(predicted_total_kwh))
    print("Projected Next Bill :", utils.format_money(projected_bill["total_payable"]))

    if projected_bill["total_payable"] > user.monthly_budget:
        shortfall_amount = round(projected_bill["total_payable"] - user.monthly_budget, 2)
        print("BUDGET WARNING: Projected bill exceeds your budget by", utils.format_money(shortfall_amount))

    #  Current vs Predicted Month Dual Line Chart
    fitted_energy_values = []
    for day_number in sorted_days:
        fitted_energy_values.append(regression_model.predict_one(day_number))

    plt.figure(figsize=(9, 4.5))
    plt.plot(sorted_days, actual_energy_list, marker="o", label="Current Month Actual (kWh)")
    plt.plot(sorted_days, fitted_energy_values, linestyle="--", label="Fitted Regression Line")
    plt.plot(future_day_numbers, future_energy_values, marker="x", label="Predicted Next Month (kWh)")
    plt.title("Current vs Predicted Daily Charging Energy")
    plt.xlabel("Day Number")
    plt.ylabel("Charging Energy (kWh)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    chart_filepath = "plots/" + str(user.user_id) + "_prediction.png"
    plt.savefig(chart_filepath)
    plt.show()
    plt.close()
    print("Saved prediction chart to", chart_filepath)


def show_recommendations(charging_logs, tariff):
    #  Rule-based cost-saving and CO2 recommendations
    if len(charging_logs) == 0:
        print("No logs available for recommendations.")
        return

    energy_by_vehicle = {}
    total_km = 0.0
    total_kwh = 0.0
    peak_kwh = 0.0

    for log_row in charging_logs:
        vehicle_name = log_row[2]
        distance_km = float(log_row[3])
        kwh_charged = float(log_row[6])
        peak_units = float(log_row[7])

        total_km = total_km + distance_km
        total_kwh = total_kwh + kwh_charged
        peak_kwh = peak_kwh + peak_units

        if vehicle_name in energy_by_vehicle:
            energy_by_vehicle[vehicle_name] = energy_by_vehicle[vehicle_name] + kwh_charged
        else:
            energy_by_vehicle[vehicle_name] = kwh_charged

    print("\n--- SMART COST-SAVING & ECO RECOMMENDATIONS ---")

    # 1. Top two vehicles eco-driving savings (10% and 20%)
    sorted_vehicles = sorted(energy_by_vehicle.items(), key=lambda pair: pair[1], reverse=True)
    offpeak_rate = 25.0
    if len(tariff.slabs) > 0:
        offpeak_rate = tariff.slabs[0][2]

    print("1. Top Energy-Consuming Vehicles:")
    vehicles_to_check = min(2, len(sorted_vehicles))
    for index in range(vehicles_to_check):
        vehicle_name = sorted_vehicles[index][0]
        vehicle_units = sorted_vehicles[index][1]
        savings_10_percent = round(vehicle_units * 0.10 * offpeak_rate, 2)
        savings_20_percent = round(vehicle_units * 0.20 * offpeak_rate, 2)
        print(
            "   -", vehicle_name, "(" + str(round(vehicle_units, 2)) + " kWh): 10% eco-driving saves",
            utils.format_money(savings_10_percent), "| 20% saves", utils.format_money(savings_20_percent)
        )

    # 2. Shifting peak hours to off-peak hours
    if peak_kwh > 0 and len(tariff.slabs) > 0:
        rate_difference = tariff.slabs[0][3] - tariff.slabs[0][2]
        peak_shift_savings = round(peak_kwh * rate_difference, 2)
        print(
            "2. Peak-to-Off-Peak Shift: You charged", round(peak_kwh, 2),
            "kWh during peak hours. Shifting to overnight off-peak saves", utils.format_money(peak_shift_savings)
        )
    else:
        print("2. Peak-to-Off-Peak Shift: Great job! Zero peak-hour charging detected.")

    # 3. Petrol vs EV comparison 
    petrol_km_per_litre = 15.0
    petrol_price_per_litre = 260.0
    petrol_co2_per_litre = 2.31
    grid_co2_per_kwh = 0.45

    litres_needed = total_km / petrol_km_per_litre
    petrol_cost = litres_needed * petrol_price_per_litre
    electric_cost = total_kwh * offpeak_rate
    money_saved = round(petrol_cost - electric_cost, 2)

    petrol_co2_kg = litres_needed * petrol_co2_per_litre
    electric_co2_kg = total_kwh * grid_co2_per_kwh
    co2_saved_kg = round(petrol_co2_kg - electric_co2_kg, 2)

    print("3. Petrol vs EV Comparison:")
    print("   - Money saved vs Petrol :", utils.format_money(money_saved))
    print("   - CO2 emissions saved   :", co2_saved_kg, "kg CO2")
