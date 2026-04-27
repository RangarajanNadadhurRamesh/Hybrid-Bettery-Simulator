def _validate_profiles(load_profile, solar_profile, tariff_profile):
    """
    Basic validation to make sure all input profiles have the same length.
    """
    if not (len(load_profile) == len(solar_profile) == len(tariff_profile)):
        raise ValueError("Load, solar, and tariff profiles must have the same length.")


def simulate_no_battery(load_profile, solar_profile, tariff_profile):
    """
    Simulates a residential solar energy system without battery storage.

    Energy logic:
    - If load > solar, the remaining demand is imported from the grid.
    - If solar > load, the extra solar is counted as excess solar.
    """

    _validate_profiles(load_profile, solar_profile, tariff_profile)

    hours = []
    load_results = []
    solar_results = []
    net_load_results = []
    grid_import_results = []
    excess_solar_results = []
    tariff_results = []
    hourly_cost_results = []

    total_load = 0.0
    total_solar = 0.0
    total_grid_import = 0.0
    total_excess_solar = 0.0
    total_cost = 0.0

    for hour in range(len(load_profile)):
        load = load_profile[hour]
        solar = solar_profile[hour]
        tariff = tariff_profile[hour]

        net_load = load - solar

        if net_load > 0:
            grid_import = net_load
            excess_solar = 0.0
        else:
            grid_import = 0.0
            excess_solar = abs(net_load)

        hourly_cost = grid_import * tariff

        total_load += load
        total_solar += solar
        total_grid_import += grid_import
        total_excess_solar += excess_solar
        total_cost += hourly_cost

        hours.append(hour)
        load_results.append(load)
        solar_results.append(solar)
        net_load_results.append(net_load)
        grid_import_results.append(grid_import)
        excess_solar_results.append(excess_solar)
        tariff_results.append(tariff)
        hourly_cost_results.append(hourly_cost)

    return {
        "hours": hours,
        "load_results": load_results,
        "solar_results": solar_results,
        "net_load_results": net_load_results,
        "grid_import_results": grid_import_results,
        "excess_solar_results": excess_solar_results,
        "tariff_results": tariff_results,
        "hourly_cost_results": hourly_cost_results,
        "total_load": total_load,
        "total_solar": total_solar,
        "total_grid_import": total_grid_import,
        "total_excess_solar": total_excess_solar,
        "total_cost": total_cost
    }


def simulate_single_battery(
    load_profile,
    solar_profile,
    tariff_profile,
    battery_capacity=10.0,
    initial_soc=2.0,
    min_soc=2.0,
    max_soc=None,
    charge_efficiency=0.95,
    discharge_efficiency=0.95,
    max_charge_per_hour=2.0,
    max_discharge_per_hour=2.0
):
    """
    Simulates a residential solar system with one battery.

    Battery logic:
    - Battery charges when solar generation is greater than load.
    - Battery discharges when load is greater than solar generation.
    - Charging and discharging respect SOC limits, efficiency, and hourly rate limits.
    """

    _validate_profiles(load_profile, solar_profile, tariff_profile)

    if max_soc is None:
        max_soc = battery_capacity

    battery_soc = max(min(initial_soc, max_soc), min_soc)

    total_load = 0.0
    total_solar = 0.0
    total_grid_import = 0.0
    total_excess_solar = 0.0
    total_cost = 0.0

    hours = []
    load_results = []
    solar_results = []
    net_load_results = []
    grid_import_results = []
    excess_solar_results = []
    tariff_results = []
    hourly_cost_results = []
    battery_soc_results = []
    battery_charge_results = []
    battery_discharge_results = []

    for hour in range(len(load_profile)):
        load = load_profile[hour]
        solar = solar_profile[hour]
        tariff = tariff_profile[hour]

        battery_charge = 0.0
        battery_discharge = 0.0
        net_load = load - solar

        if solar > load:
            grid_import = 0.0
            excess_solar = solar - load

            available_battery_space = max_soc - battery_soc
            max_charge_possible = min(max_charge_per_hour, available_battery_space)

            charge_from_solar = min(
                excess_solar,
                max_charge_possible / charge_efficiency
            )

            battery_charge = charge_from_solar * charge_efficiency
            battery_soc += battery_charge
            excess_solar -= charge_from_solar

            if excess_solar < 0.0:
                excess_solar = 0.0

        else:
            excess_solar = 0.0
            remaining_load = load - solar

            available_discharge = battery_soc - min_soc
            max_discharge_possible = min(max_discharge_per_hour, available_discharge)

            discharge_available_to_load = max_discharge_possible * discharge_efficiency
            battery_discharge = min(remaining_load, discharge_available_to_load)

            if battery_discharge > 0.0:
                battery_soc -= battery_discharge / discharge_efficiency

            grid_import = remaining_load - battery_discharge

            if grid_import < 0.0:
                grid_import = 0.0

        hourly_cost = grid_import * tariff

        total_load += load
        total_solar += solar
        total_grid_import += grid_import
        total_excess_solar += excess_solar
        total_cost += hourly_cost

        hours.append(hour)
        load_results.append(load)
        solar_results.append(solar)
        net_load_results.append(net_load)
        grid_import_results.append(grid_import)
        excess_solar_results.append(excess_solar)
        tariff_results.append(tariff)
        hourly_cost_results.append(hourly_cost)
        battery_soc_results.append(battery_soc)
        battery_charge_results.append(battery_charge)
        battery_discharge_results.append(battery_discharge)

    return {
        "hours": hours,
        "load_results": load_results,
        "solar_results": solar_results,
        "net_load_results": net_load_results,
        "grid_import_results": grid_import_results,
        "excess_solar_results": excess_solar_results,
        "tariff_results": tariff_results,
        "hourly_cost_results": hourly_cost_results,
        "battery_soc_results": battery_soc_results,
        "battery_charge_results": battery_charge_results,
        "battery_discharge_results": battery_discharge_results,
        "total_load": total_load,
        "total_solar": total_solar,
        "total_grid_import": total_grid_import,
        "total_excess_solar": total_excess_solar,
        "total_cost": total_cost
    }


def simulate_hybrid_battery(
    load_profile,
    solar_profile,
    tariff_profile,
    sodium_capacity=8.0,
    sodium_initial_soc=2.0,
    sodium_min_soc=2.0,
    sodium_max_soc=None,
    sodium_charge_efficiency=0.90,
    sodium_discharge_efficiency=0.90,
    sodium_max_charge_per_hour=2.0,
    sodium_max_discharge_per_hour=2.0,
    lithium_capacity=4.0,
    lithium_initial_soc=2.0,
    lithium_min_soc=1.0,
    lithium_max_soc=None,
    lithium_charge_efficiency=0.95,
    lithium_discharge_efficiency=0.95,
    lithium_max_charge_per_hour=1.5,
    lithium_max_discharge_per_hour=1.5
):
    """
    Simulates a hybrid battery system using:
    1. Sodium-ion battery
    2. Second-life lithium battery

    Hybrid strategy:
    - During excess solar, sodium charges first, then lithium.
    - During load shortage, sodium discharges first, then lithium.
    """

    _validate_profiles(load_profile, solar_profile, tariff_profile)

    if sodium_max_soc is None:
        sodium_max_soc = sodium_capacity

    if lithium_max_soc is None:
        lithium_max_soc = lithium_capacity

    sodium_soc = max(min(sodium_initial_soc, sodium_max_soc), sodium_min_soc)
    lithium_soc = max(min(lithium_initial_soc, lithium_max_soc), lithium_min_soc)

    hours = []
    load_results = []
    solar_results = []
    net_load_results = []
    grid_import_results = []
    excess_solar_results = []
    tariff_results = []
    hourly_cost_results = []

    sodium_soc_results = []
    sodium_charge_results = []
    sodium_discharge_results = []

    lithium_soc_results = []
    lithium_charge_results = []
    lithium_discharge_results = []

    total_load = 0.0
    total_solar = 0.0
    total_grid_import = 0.0
    total_excess_solar = 0.0
    total_cost = 0.0

    for hour in range(len(load_profile)):
        load = load_profile[hour]
        solar = solar_profile[hour]
        tariff = tariff_profile[hour]

        net_load = load - solar

        sodium_charge = 0.0
        sodium_discharge = 0.0
        lithium_charge = 0.0
        lithium_discharge = 0.0

        if solar > load:
            excess_solar = solar - load
            grid_import = 0.0

            # Charge sodium-ion battery first
            available_sodium_space = sodium_max_soc - sodium_soc
            max_sodium_charge_possible = min(
                sodium_max_charge_per_hour,
                available_sodium_space
            )

            charge_from_solar_sodium = min(
                excess_solar,
                max_sodium_charge_possible / sodium_charge_efficiency
            )

            sodium_charge = charge_from_solar_sodium * sodium_charge_efficiency
            sodium_soc += sodium_charge
            excess_solar -= charge_from_solar_sodium

            # Charge lithium battery second
            if excess_solar > 0.0:
                available_lithium_space = lithium_max_soc - lithium_soc
                max_lithium_charge_possible = min(
                    lithium_max_charge_per_hour,
                    available_lithium_space
                )

                charge_from_solar_lithium = min(
                    excess_solar,
                    max_lithium_charge_possible / lithium_charge_efficiency
                )

                lithium_charge = charge_from_solar_lithium * lithium_charge_efficiency
                lithium_soc += lithium_charge
                excess_solar -= charge_from_solar_lithium

            if excess_solar < 0.0:
                excess_solar = 0.0

        else:
            remaining_load = load - solar
            excess_solar = 0.0

            # Discharge sodium-ion battery first
            available_sodium_discharge = sodium_soc - sodium_min_soc
            max_sodium_discharge_possible = min(
                sodium_max_discharge_per_hour,
                available_sodium_discharge
            )

            sodium_available_to_load = (
                max_sodium_discharge_possible * sodium_discharge_efficiency
            )

            sodium_discharge = min(remaining_load, sodium_available_to_load)

            if sodium_discharge > 0.0:
                sodium_soc -= sodium_discharge / sodium_discharge_efficiency

            remaining_load -= sodium_discharge

            # Discharge lithium battery second
            if remaining_load > 0.0:
                available_lithium_discharge = lithium_soc - lithium_min_soc
                max_lithium_discharge_possible = min(
                    lithium_max_discharge_per_hour,
                    available_lithium_discharge
                )

                lithium_available_to_load = (
                    max_lithium_discharge_possible * lithium_discharge_efficiency
                )

                lithium_discharge = min(remaining_load, lithium_available_to_load)

                if lithium_discharge > 0.0:
                    lithium_soc -= lithium_discharge / lithium_discharge_efficiency

                remaining_load -= lithium_discharge

            grid_import = remaining_load

            if grid_import < 0.0:
                grid_import = 0.0

        hourly_cost = grid_import * tariff

        total_load += load
        total_solar += solar
        total_grid_import += grid_import
        total_excess_solar += excess_solar
        total_cost += hourly_cost

        hours.append(hour)
        load_results.append(load)
        solar_results.append(solar)
        net_load_results.append(net_load)
        grid_import_results.append(grid_import)
        excess_solar_results.append(excess_solar)
        tariff_results.append(tariff)
        hourly_cost_results.append(hourly_cost)

        sodium_soc_results.append(sodium_soc)
        sodium_charge_results.append(sodium_charge)
        sodium_discharge_results.append(sodium_discharge)

        lithium_soc_results.append(lithium_soc)
        lithium_charge_results.append(lithium_charge)
        lithium_discharge_results.append(lithium_discharge)

    return {
        "hours": hours,
        "load_results": load_results,
        "solar_results": solar_results,
        "net_load_results": net_load_results,
        "grid_import_results": grid_import_results,
        "excess_solar_results": excess_solar_results,
        "tariff_results": tariff_results,
        "hourly_cost_results": hourly_cost_results,

        "sodium_soc_results": sodium_soc_results,
        "sodium_charge_results": sodium_charge_results,
        "sodium_discharge_results": sodium_discharge_results,

        "lithium_soc_results": lithium_soc_results,
        "lithium_charge_results": lithium_charge_results,
        "lithium_discharge_results": lithium_discharge_results,

        "total_load": total_load,
        "total_solar": total_solar,
        "total_grid_import": total_grid_import,
        "total_excess_solar": total_excess_solar,
        "total_cost": total_cost
    }