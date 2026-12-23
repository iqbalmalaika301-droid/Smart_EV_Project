import matplotlib.pyplot as plt
import seaborn as sns
import utils
import os
os.makedirs("plots", exist_ok=True)



def generate_all_charts(user, month, charging_logs, user_vehicles):
    if len(charging_logs) == 0:
        print("No charging logs found for", month)
        return

    # Map each vehicle name to its category
    vehicle_category_map = {}
    for vehicle in user_vehicles:
        vehicle_category_map[vehicle.vehicle_name] = vehicle.category

    daily_total_energy = {}
    daily_peak_energy = {}
    daily_offpeak_energy = {}
    energy_by_vehicle = {}
    energy_by_category = {}
    weekly_costs = [0.0, 0.0, 0.0, 0.0, 0.0]

    # Prepare 30-day SoC table for heatmap
    soc_by_vehicle = {}
    for vehicle in user_vehicles:
        soc_by_vehicle[vehicle.vehicle_name] = [user.target_soc] * 30

    selected_day = utils.get_int("Enter day number (1-30) for Chart 1 (Daily per vehicle): ", 1, 30)
    selected_day_vehicles = {}

    for log_row in charging_logs:
        day_number = int(log_row[1])
        vehicle_name = log_row[2]
        kwh_charged = float(log_row[6])
        peak_kwh = float(log_row[7])
        offpeak_kwh = float(log_row[8])
        ending_soc = float(log_row[9])

        daily_total_energy[day_number] = daily_total_energy.get(day_number, 0.0) + kwh_charged
        daily_peak_energy[day_number] = daily_peak_energy.get(day_number, 0.0) + peak_kwh
        daily_offpeak_energy[day_number] = daily_offpeak_energy.get(day_number, 0.0) + offpeak_kwh

        energy_by_vehicle[vehicle_name] = energy_by_vehicle.get(vehicle_name, 0.0) + kwh_charged

        category_name = vehicle_category_map.get(vehicle_name, "Other")
        energy_by_category[category_name] = energy_by_category.get(category_name, 0.0) + kwh_charged

        week_index = (day_number - 1) // 7
        if week_index > 4:
            week_index = 4
        weekly_costs[week_index] = weekly_costs[week_index] + (peak_kwh * 35.0) + (offpeak_kwh * 25.0)

        if day_number == selected_day:
            selected_day_vehicles[vehicle_name] = selected_day_vehicles.get(vehicle_name, 0.0) + kwh_charged

        if vehicle_name not in soc_by_vehicle:
            soc_by_vehicle[vehicle_name] = [user.target_soc] * 30
        if 1 <= day_number <= 30:
            soc_by_vehicle[vehicle_name][day_number - 1] = ending_soc

    file_prefix = "plots/" + str(user.user_id) + "_"

    #  Daily charging energy per vehicle (Bar chart)
    plt.figure(figsize=(8, 4))
    if len(selected_day_vehicles) > 0:
        plt.bar(list(selected_day_vehicles.keys()), list(selected_day_vehicles.values()), color="steelblue")
    plt.title("Chart 1: Daily Charging Energy per Vehicle (Day " + str(selected_day) + ")")
    plt.xlabel("Vehicle")
    plt.ylabel("Energy Charged (kWh)")
    plt.tight_layout()
    plt.savefig(file_prefix + "daily_per_vehicle.png")
    plt.show()

    #  Total charging energy per user over a month (Line chart)
    sorted_days = sorted(daily_total_energy.keys())
    daily_energy_values = []
    for day_number in sorted_days:
        daily_energy_values.append(daily_total_energy[day_number])

    plt.figure(figsize=(8, 4))
    plt.plot(sorted_days, daily_energy_values, marker="o", color="green", label="Total Daily Energy")
    plt.title("Chart 2: Total Charging Energy Over Month (" + month + ")")
    plt.xlabel("Day of Month")
    plt.ylabel("Energy Charged (kWh)")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(file_prefix + "monthly_trend.png")
    plt.show()

    #  Peak vs Off-Peak charging trends (Stacked bar chart)
    peak_values = []
    offpeak_values = []
    for day_number in sorted_days:
        peak_values.append(daily_peak_energy[day_number])
        offpeak_values.append(daily_offpeak_energy[day_number])

    plt.figure(figsize=(9, 4))
    plt.bar(sorted_days, offpeak_values, label="Off-Peak (kWh)", color="skyblue")
    plt.bar(sorted_days, peak_values, bottom=offpeak_values, label="Peak (kWh)", color="orange")
    plt.title("Chart 3: Peak vs Off-Peak Daily Charging")
    plt.xlabel("Day of Month")
    plt.ylabel("Energy Charged (kWh)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(file_prefix + "peak_offpeak.png")
    plt.show()

    #  Top energy-consuming vehicles (Sorted horizontal bar chart)
    sorted_vehicle_pairs = sorted(energy_by_vehicle.items(), key=lambda pair: pair[1])
    vehicle_labels = []
    vehicle_energy_values = []
    for pair in sorted_vehicle_pairs:
        vehicle_labels.append(pair[0])
        vehicle_energy_values.append(pair[1])

    plt.figure(figsize=(8, 4))
    plt.barh(vehicle_labels, vehicle_energy_values, color="teal")
    plt.title("Chart 4: Top Energy-Consuming Vehicles")
    plt.xlabel("Total Energy Charged (kWh)")
    plt.ylabel("Vehicle")
    plt.tight_layout()
    plt.savefig(file_prefix + "top_vehicles.png")
    plt.show()

    #  Vehicle x Day state-of-charge heatmap (Seaborn heatmap)
    heatmap_vehicle_names = list(soc_by_vehicle.keys())
    heatmap_matrix = []
    for vehicle_name in heatmap_vehicle_names:
        heatmap_matrix.append(soc_by_vehicle[vehicle_name])

    plt.figure(figsize=(11, 4))
    

    sns.heatmap(
        heatmap_matrix,
        yticklabels=heatmap_vehicle_names,
        xticklabels=list(range(1, 31)),
        cmap="YlGnBu",
        vmin=0,
        vmax=100,
        cbar_kws={"label": "State of Charge (%)"},
    )
    plt.title("Chart 5: Vehicle x Day State-of-Charge (SoC %) Heatmap")
    plt.xlabel("Day of Month")
    plt.ylabel("Vehicle")
    plt.tight_layout()
    plt.savefig(file_prefix + "soc_heatmap.png")
    plt.show()

    #  Weekly charging cost with budget line (Bar chart + horizontal line)
    week_labels = ["Week 1", "Week 2", "Week 3", "Week 4", "Week 5"]
    weekly_budget_limit = user.monthly_budget / 4.0
    plt.figure(figsize=(8, 4))
    plt.bar(week_labels, weekly_costs, color="slateblue", label="Weekly Cost (Rs.)")
    plt.axhline(weekly_budget_limit, color="red", linestyle="--", label="Weekly Budget Target")
    plt.title("Chart 6: Weekly Charging Cost vs Budget")
    plt.xlabel("Week")
    plt.ylabel("Cost (Rs.)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(file_prefix + "weekly_budget.png")
    plt.show()

    #  Charging share by vehicle category (Pie chart)
    plt.figure(figsize=(6, 6))
    plt.pie(list(energy_by_category.values()), labels=list(energy_by_category.keys()), autopct="%1.1f%%")
    plt.title("Chart 7: Charging Share by Vehicle Category")
    plt.tight_layout()
    plt.savefig(file_prefix + "category_share.png")
    plt.show()

    print("All 7 charts displayed and saved in plots/ folder!")
