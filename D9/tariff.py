class Tariff:
    def __init__(self, tariff_slabs):
        # Each slab is a list:
        # [min_units, max_units, offpeak_rate, peak_rate, fixed_charge, tax_percent, peak_start, peak_end]
        self.slabs = tariff_slabs

    def is_peak_hour(self, hour):
        if len(self.slabs) == 0:
            return 18 <= hour < 22
        peak_start = int(self.slabs[0][6])
        peak_end = int(self.slabs[0][7])
        if peak_start <= peak_end:
            return peak_start <= hour < peak_end
        return hour >= peak_start or hour < peak_end

    def get_slab_for_units(self, total_units):
        for slab in self.slabs:
            if slab[0] <= total_units <= slab[1]:
                return slab
        if len(self.slabs) > 0:
            return self.slabs[-1]
        return None

    def calculate_slab_energy_cost(self, offpeak_kwh, peak_kwh):
        total_kwh = offpeak_kwh + peak_kwh
        if total_kwh <= 0:
            return [], 0.0

        peak_share = peak_kwh / total_kwh
        offpeak_share = offpeak_kwh / total_kwh

        remaining_units = total_kwh
        previous_limit = 0.0
        total_energy_cost = 0.0
        slab_breakdown = []

        for slab in self.slabs:
            if remaining_units <= 0:
                break
            slab_upper_limit = slab[1]
            slab_capacity = slab_upper_limit - previous_limit
            if slab_capacity <= 0:
                continue

            if remaining_units < slab_capacity:
                units_in_this_slab = remaining_units
            else:
                units_in_this_slab = slab_capacity

            peak_units_here = units_in_this_slab * peak_share
            offpeak_units_here = units_in_this_slab * offpeak_share
            cost_in_this_slab = (peak_units_here * slab[3]) + (offpeak_units_here * slab[2])

            total_energy_cost = total_energy_cost + cost_in_this_slab
            slab_range_label = str(int(slab[0])) + "-" + str(int(slab[1]))
            slab_breakdown.append([slab_range_label, round(units_in_this_slab, 2), round(cost_in_this_slab, 2)])

            remaining_units = remaining_units - units_in_this_slab
            previous_limit = slab_upper_limit

        return slab_breakdown, round(total_energy_cost, 2)
