class User:
    def __init__(self, user_id, name, role, password, monthly_budget, target_soc):
        self.user_id = str(user_id).strip()
        self.name = str(name).strip()
        self.role = str(role).strip().lower()
        self.password = str(password).strip()
        self.monthly_budget = float(monthly_budget)
        self.target_soc = float(target_soc)
        self.vehicles = []

    def to_row(self):
        return [
            self.user_id,
            self.name,
            self.role,
            self.password,
            round(self.monthly_budget, 2),
            round(self.target_soc, 2),
        ]


class Vehicle:
    def __init__(self, user_id, vehicle_name, category, battery_kwh,
                 efficiency_wh_per_km, charger_kw, fixed_route, route_km):
        self.user_id = str(user_id).strip()
        self.vehicle_name = str(vehicle_name).strip()
        self.category = str(category).strip()
        self.battery_kwh = float(battery_kwh)
        self.efficiency_wh_per_km = float(efficiency_wh_per_km)
        self.charger_kw = float(charger_kw)
        self.fixed_route = bool(fixed_route)
        if self.fixed_route:
            self.route_km = float(route_km)
        else:
            self.route_km = 0.0
        self.soc = 100.0

    def get_spec_tuple(self):
        # Tuple for fixed vehicle specs 
        return (self.vehicle_name, self.battery_kwh, self.efficiency_wh_per_km, self.charger_kw)

    def get_full_range(self):
        #  (battery_kwh * 1000) / efficiency_wh_per_km
        return round((self.battery_kwh * 1000.0) / self.efficiency_wh_per_km, 2)

    def to_row(self):
        return [
            self.user_id,
            self.vehicle_name,
            self.category,
            round(self.battery_kwh, 2),
            round(self.efficiency_wh_per_km, 2),
            round(self.charger_kw, 2),
            str(self.fixed_route),
            round(self.route_km, 2),
        ]


class ChargingSession:
    def __init__(self, date, day_no, vehicle_name, distance_km, kwh_used,
                 start_hour, kwh_charged, peak_kwh, offpeak_kwh, soc_end):
        self.date = str(date)
        self.day_no = int(day_no)
        self.vehicle_name = str(vehicle_name)
        self.distance_km = round(float(distance_km), 2)
        self.kwh_used = round(float(kwh_used), 2)
        self.start_hour = int(start_hour)
        self.kwh_charged = round(float(kwh_charged), 2)
        self.peak_kwh = round(float(peak_kwh), 2)
        self.offpeak_kwh = round(float(offpeak_kwh), 2)
        self.soc_end = round(float(soc_end), 2)

    def to_row(self):
        return [
            self.date,
            self.day_no,
            self.vehicle_name,
            self.distance_km,
            self.kwh_used,
            self.start_hour,
            self.kwh_charged,
            self.peak_kwh,
            self.offpeak_kwh,
            self.soc_end,
        ]
