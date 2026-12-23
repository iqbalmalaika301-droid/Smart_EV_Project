import random
from models import ChargingSession
import storage
import utils


class EVSimulator:
    def __init__(self, tariff):
        self.tariff = tariff
        self.charging_efficiency = 0.90  #  90% charging efficiency
        self.low_soc_limit = 20.0        # Alert if State of Charge drops below 20%
        self.daily_kwh_limit = 60.0      # Alert if daily charging exceeds 60 kWh

    def get_season_factor(self, season_name):
        #  Summer +10% Wh/km, Winter +20% Wh/km
        cleaned_season = season_name.strip().lower()
        if cleaned_season == "summer":
            return 1.10
        if cleaned_season == "winter":
            return 1.20
        return 1.00

    def split_peak_offpeak(self, start_hour, kwh_charged, charger_kw):
        #  Split energy hour-by-hour into peak and off-peak kWh
        if kwh_charged <= 0 or charger_kw <= 0:
            return 0.0, 0.0

        total_hours = kwh_charged / charger_kw
        remaining_hours = total_hours
        current_hour = int(start_hour) % 24
        peak_kwh = 0.0
        offpeak_kwh = 0.0

        while remaining_hours > 0:
            if remaining_hours >= 1.0:
                hours_in_slot = 1.0
            else:
                hours_in_slot = remaining_hours

            energy_in_slot = hours_in_slot * charger_kw
            if self.tariff.is_peak_hour(current_hour):
                peak_kwh = peak_kwh + energy_in_slot
            else:
                offpeak_kwh = offpeak_kwh + energy_in_slot

            remaining_hours = remaining_hours - hours_in_slot
            current_hour = (current_hour + 1) % 24

        return round(peak_kwh, 2), round(offpeak_kwh, 2)

    def simulate_month(self, user, user_vehicles, month, days_count, simulation_mode, season_name):
        if len(user_vehicles) == 0:
            print("You have no vehicles. Please add a vehicle first.")
            return []

        season_factor = self.get_season_factor(season_name)
        sessions_list = []
        alert_days = set()  # Setting of unique days with alerts

        # Setting starting battery State of Charge to user's target SoC
        for vehicle in user_vehicles:
            vehicle.soc = user.target_soc

        for day_number in range(1, days_count + 1):
            date_text = month + "-" + str(day_number).zfill(2)
            daily_total_charged = 0.0

            for vehicle in user_vehicles:
                # 1. Determining trip distance
                if vehicle.fixed_route:
                    trip_distance = vehicle.route_km
                elif simulation_mode == "random":
                    trip_distance = round(random.uniform(15.0, 95.0), 1)
                else:
                    print("\nDay", day_number, "| Vehicle:", vehicle.vehicle_name)
                    trip_distance = utils.get_float("  Enter distance driven (km): ", 0.0, 1000.0)

                # 2. Checking remaining battery range and cap trip if needed 
                adjusted_efficiency = vehicle.efficiency_wh_per_km * season_factor
                remaining_battery_kwh = (vehicle.soc / 100.0) * vehicle.battery_kwh
                maximum_range_km = (remaining_battery_kwh * 1000.0) / adjusted_efficiency

                if trip_distance > maximum_range_km:
                    alert_message = (
                        "Trip " + str(trip_distance) + " km exceeded range "
                        + str(round(maximum_range_km, 1)) + " km. Capped."
                    )
                    print("  [ALERT]", alert_message)
                    storage.append_alert(
                        date_text, user.user_id, vehicle.vehicle_name,
                        "RANGE", trip_distance, maximum_range_km, alert_message
                    )
                    alert_days.add(day_number)
                    trip_distance = round(maximum_range_km, 2)

                # 3. Calculating energy consumed and update battery SoC 
                kwh_used = (trip_distance * adjusted_efficiency) / 1000.0
                soc_drop = (kwh_used / vehicle.battery_kwh) * 100.0
                vehicle.soc = vehicle.soc - soc_drop
                if vehicle.soc < 0:
                    vehicle.soc = 0.0

                # Low SoC alert check
                if vehicle.soc < self.low_soc_limit:
                    alert_message = (
                        "Battery SoC dropped to " + str(round(vehicle.soc, 1))
                        + "% (below " + str(self.low_soc_limit) + "%)"
                    )
                    print("  [ALERT]", alert_message)
                    storage.append_alert(
                        date_text, user.user_id, vehicle.vehicle_name,
                        "LOW_SOC", vehicle.soc, self.low_soc_limit, alert_message
                    )
                    alert_days.add(day_number)

                # 4. Choosing charging start hour
                if simulation_mode == "random":
                    start_hour = random.choice([7, 9, 14, 18, 19, 20, 22, 23])
                else:
                    start_hour = utils.get_int("  Enter charging start hour (0-23): ", 0, 23)

                # 5. Recharging battery back to user's target SoC 
                if vehicle.soc < user.target_soc:
                    soc_to_restore = user.target_soc - vehicle.soc
                    kwh_added_to_battery = (soc_to_restore / 100.0) * vehicle.battery_kwh
                    kwh_charged = kwh_added_to_battery / self.charging_efficiency
                    vehicle.soc = user.target_soc
                else:
                    kwh_charged = 0.0

                peak_kwh, offpeak_kwh = self.split_peak_offpeak(start_hour, kwh_charged, vehicle.charger_kw)
                daily_total_charged = daily_total_charged + kwh_charged

                session = ChargingSession(
                    date_text, day_number, vehicle.vehicle_name, trip_distance, kwh_used,
                    start_hour, kwh_charged, peak_kwh, offpeak_kwh, vehicle.soc
                )
                sessions_list.append(session)

            # Checking daily maximum charging limit alert
            if daily_total_charged > self.daily_kwh_limit:
                alert_message = (
                    "Daily charging " + str(round(daily_total_charged, 2))
                    + " kWh exceeded limit " + str(self.daily_kwh_limit) + " kWh"
                )
                print("  [ALERT] Day", day_number, ":", alert_message)
                storage.append_alert(
                    date_text, user.user_id, "ALL",
                    "DAILY_LIMIT", daily_total_charged, self.daily_kwh_limit, alert_message
                )
                alert_days.add(day_number)

        print("\nSimulation complete! Total sessions:", len(sessions_list), "| Days with alerts:", len(alert_days))
        utils.log_event("INFO", "Simulated " + str(days_count) + " days for user " + user.user_id)
        return sessions_list
