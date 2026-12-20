import matplotlib.pyplot as plt
import utils

def show_user_usage_chart(trips, owner_id, vehicles=None, price_list=None, month=None):
    my_id = utils.fix_id(owner_id)
    days = list(range(1, 32))
    daily_energy = [0.0] * 31
    total_peak = 0.0
    total_offpeak = 0.0
    v_names = []
    v_energy = []

    for r in trips:
        if len(r) >= 10 and utils.fix_id(r[0]) == my_id:
            date_text = utils.fix_date(r[2])
            if month is None or date_text[:7] == month:
                day = int(date_text[8:10])
                daily_energy[day - 1] += float(r[7])
                total_peak += float(r[8])
                total_offpeak += float(r[9])

                label = "Vehicle " + str(r[1])
                if label in v_names:
                    idx = v_names.index(label)
                    v_energy[idx] += float(r[7])
                else:
                    v_names.append(label)
                    v_energy.append(float(r[7]))

    if total_peak + total_offpeak == 0:
        print("No charging data found for this month.")
        return

    # 1. Line Plot 
    plt.figure(figsize=(8, 4))
    plt.plot(days, daily_energy, marker="o", label="Energy (kWh)")
    plt.title("Daily Charging Energy")
    plt.xlabel("Day")
    plt.ylabel("Energy (kWh)")
    plt.legend()
    plt.grid(True)
    plt.show()

    # 2. Bar Plot
    plt.figure(figsize=(8, 4))
    plt.bar(v_names, v_energy)
    plt.title("Energy Used per Vehicle")
    plt.xlabel("Vehicle")
    plt.ylabel("Energy (kWh)")
    plt.show()

    # 3. Pie Chart 
    plt.figure(figsize=(6, 6))
    plt.pie([total_peak, total_offpeak], labels=["Peak", "Off-Peak"], autopct="%1.1f%%")
    plt.title("Peak vs Off-Peak Share")
    plt.show()
