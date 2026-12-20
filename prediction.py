from sklearn.linear_model import LinearRegression
import utils

def predict_energy_demand(trips, owner_id):
    my_id = utils.fix_id(owner_id)
    month_totals = {}

    for row in trips:
        if len(row) >= 8 and utils.fix_id(row[0]) == my_id:
            month = utils.fix_date(row[2])[:7]
            units = float(row[7])
            if month in month_totals:
                month_totals[month] += units
            else:
                month_totals[month] = units

    print("\n--- PAST MONTHS ---")
    if len(month_totals) == 0:
        print("No trips found yet.")
        return None

    month_numbers = []
    past_units = []
    count = 1

    for month in sorted(month_totals):
        units = round(month_totals[month], 2)
        print(month, ":", utils.format_energy(units))
        month_numbers.append([count])
        past_units.append(units)
        count += 1

    average = round(sum(past_units) / len(past_units), 2)

    if len(past_units) >= 2:
        model = LinearRegression()
        model.fit(month_numbers, past_units)
        next_month = [[count]]
        guess = float(model.predict(next_month)[0])
        if guess < 0.4 * average:
            guess = 0.4 * average
        guess = round(guess, 2)
    else:
        guess = average

    print("\n--- NEXT MONTH GUESS ---")
    print("Average per Month :", utils.format_energy(average))
    print("Next Month Guess  :", utils.format_energy(guess))
    return guess
