import matplotlib.pyplot as plt
import simulator
simulate_no_battery = simulator.simulate_no_battery
simulate_single_battery = simulator.simulate_single_battery
simulate_hybrid_battery = simulator.simulate_hybrid_battery

# Residential Renewable Energy Simulator - No Battery Baseline Case
# This program simulates a residential solar system without battery storage
# It calculates energy flows and costs over 24 hours

# Step 1: Define the input data
# Hourly household electricity load in kWh (typical residential usage)
hourly_load = [
    0.5, 0.4, 0.3, 0.3, 0.4, 0.6, 0.8, 1.0, 1.2, 1.1, 1.0, 0.9,
    1.1, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.2, 2.5, 2.3, 2.0, 1.5
]

# Hourly solar generation in kWh
hourly_solar = [
    0.0, 0.0, 0.0, 0.0, 0.0, 0.1, 0.5, 1.2, 2.0, 2.8, 3.2, 3.5,
    3.8, 3.5, 3.0, 2.2, 1.5, 0.8, 0.3, 0.1, 0.0, 0.0, 0.0, 0.0
]

# Hourly electricity tariff in $/kWh
hourly_tariff = [
    0.12, 0.12, 0.12, 0.12, 0.12, 0.12, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15,
    0.20, 0.20, 0.20, 0.20, 0.20, 0.20, 0.15, 0.15, 0.15, 0.12, 0.12, 0.12
]

# Totals
battery_results = simulate_single_battery(hourly_load, hourly_solar, hourly_tariff)

# Print table header
print("Hourly Energy Simulation Results")
print("=" * 80)
print(f"{'Hour':<5} {'Load':<6} {'Solar':<6} {'Net Load':<9} {'Grid Import':<12} {'Excess Solar':<13} {'Charge':<7} {'Discharge':<10} {'SOC':<6} {'Tariff':<7} {'Hourly Cost':<12}")
print("-" * 110)

# Print each hour using the returned battery_results
for hour in battery_results["hours"]:
    print(
        f"{hour:<5} {battery_results['load_results'][hour]:<6.2f} {battery_results['solar_results'][hour]:<6.2f} "
        f"{battery_results['net_load_results'][hour]:<9.2f} {battery_results['grid_import_results'][hour]:<12.2f} "
        f"{battery_results['excess_solar_results'][hour]:<13.2f} {battery_results['battery_charge_results'][hour]:<7.2f} "
        f"{battery_results['battery_discharge_results'][hour]:<10.2f} {battery_results['battery_soc_results'][hour]:<6.2f} "
        f"{battery_results['tariff_results'][hour]:<7.2f} {battery_results['hourly_cost_results'][hour]:<12.2f}"
    )

# Print totals using battery_results
print("=" * 80)
print("Daily Totals:")
print(f"Total Household Load:     {battery_results['total_load']:.2f} kWh")
print(f"Total Solar Generation:   {battery_results['total_solar']:.2f} kWh")
print(f"Total Grid Import:        {battery_results['total_grid_import']:.2f} kWh")
print(f"Total Excess Solar:       {battery_results['total_excess_solar']:.2f} kWh")
print(f"Total Electricity Cost:   ${battery_results['total_cost']:.2f}")
print(f"Summary: Grid Import = {battery_results['total_grid_import']:.2f} kWh, Excess Solar = {battery_results['total_excess_solar']:.2f} kWh, Cost = ${battery_results['total_cost']:.2f}")

# Plot 1

plt.figure()
plt.plot(battery_results["hours"], battery_results["load_results"], label="Load", marker="o")
plt.plot(battery_results["hours"], battery_results["solar_results"], label="Solar", marker="o")
plt.plot(battery_results["hours"], battery_results["grid_import_results"], label="Grid Import", marker="o")
plt.title("House Load, Solar Generation, and Grid Import")
plt.xlabel("Hour")
plt.ylabel("Energy (kWh)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# Plot 2

plt.figure()
plt.plot(battery_results["hours"], battery_results["battery_soc_results"], label="Battery SOC", marker="o")
plt.title("Battery State of Charge Over Time")
plt.xlabel("Hour")
plt.ylabel("Battery SOC (kWh)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# Test the no-battery simulation function
no_battery_results = simulate_no_battery(hourly_load, hourly_solar, hourly_tariff)
print(f"Total Grid Import (No Battery): {no_battery_results['total_grid_import']:.2f} kWh")
print(f"Total Cost (No Battery): ${no_battery_results['total_cost']:.2f}")

# Plot 3: Grid import comparison

plt.figure()
plt.plot(no_battery_results["hours"], no_battery_results["grid_import_results"], label="No Battery", marker="o")
plt.plot(battery_results["hours"], battery_results["grid_import_results"], label="Battery", marker="o")
plt.title("Grid Import Comparison: No Battery vs Battery")
plt.xlabel("Hour")
plt.ylabel("Grid Import (kWh)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# Plot 4: Excess solar comparison

plt.figure()
plt.plot(no_battery_results["hours"], no_battery_results["excess_solar_results"], label="No Battery", marker="o")
plt.plot(battery_results["hours"], battery_results["excess_solar_results"], label="Battery", marker="o")
plt.title("Excess Solar Comparison: No Battery vs Battery")
plt.xlabel("Hour")
plt.ylabel("Excess Solar (kWh)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# Clean comparison between no-battery and single-battery cases
print("\nComparison: No Battery vs. Single Battery")
print("-" * 40)
print(f"No Battery Grid Import:     {no_battery_results['total_grid_import']:.2f} kWh")
print(f"Battery Grid Import:        {battery_results['total_grid_import']:.2f} kWh")
print(f"Grid Import Reduction:      {no_battery_results['total_grid_import'] - battery_results['total_grid_import']:.2f} kWh")
print(f"No Battery Excess Solar:    {no_battery_results['total_excess_solar']:.2f} kWh")
print(f"Battery Excess Solar:       {battery_results['total_excess_solar']:.2f} kWh")
print(f"Excess Solar Reduction:     {no_battery_results['total_excess_solar'] - battery_results['total_excess_solar']:.2f} kWh")
print(f"No Battery Cost:            ${no_battery_results['total_cost']:.2f}")
print(f"Battery Cost:               ${battery_results['total_cost']:.2f}")
print(f"Cost Savings:               ${no_battery_results['total_cost'] - battery_results['total_cost']:.2f}")

# Test the hybrid battery simulation function
hybrid_results = simulate_hybrid_battery(hourly_load, hourly_solar, hourly_tariff)
print("\nHybrid Battery Test Results:")
print(f"Total Grid Import: {hybrid_results['total_grid_import']:.2f} kWh")
print(f"Total Excess Solar: {hybrid_results['total_excess_solar']:.2f} kWh")
print(f"Total Cost: ${hybrid_results['total_cost']:.2f}")


print("\nComparison: Single Battery vs. Hybrid Battery")
print("-" * 45)
print(f"Single Battery Grid Import:  {battery_results['total_grid_import']:.2f} kWh")
print(f"Hybrid Battery Grid Import:  {hybrid_results['total_grid_import']:.2f} kWh")
print(f"Grid Import Reduction:       {battery_results['total_grid_import'] - hybrid_results['total_grid_import']:.2f} kWh")

print(f"Single Battery Excess Solar: {battery_results['total_excess_solar']:.2f} kWh")
print(f"Hybrid Battery Excess Solar: {hybrid_results['total_excess_solar']:.2f} kWh")
print(f"Excess Solar Reduction:      {battery_results['total_excess_solar'] - hybrid_results['total_excess_solar']:.2f} kWh")

print(f"Single Battery Cost:         ${battery_results['total_cost']:.2f}")
print(f"Hybrid Battery Cost:         ${hybrid_results['total_cost']:.2f}")
print(f"Cost Savings:                ${battery_results['total_cost'] - hybrid_results['total_cost']:.2f}")

print("\nOverall Comparison: No Battery vs Single Battery vs Hybrid")
print("-" * 60)
print(f"No Battery Grid Import:      {no_battery_results['total_grid_import']:.2f} kWh")
print(f"Single Battery Grid Import:  {battery_results['total_grid_import']:.2f} kWh")
print(f"Hybrid Battery Grid Import:  {hybrid_results['total_grid_import']:.2f} kWh")

print(f"No Battery Cost:             ${no_battery_results['total_cost']:.2f}")
print(f"Single Battery Cost:         ${battery_results['total_cost']:.2f}")
print(f"Hybrid Battery Cost:         ${hybrid_results['total_cost']:.2f}")


# Plot 5: Hybrid battery SOC comparison

plt.figure()
plt.plot(hybrid_results["hours"], hybrid_results["sodium_soc_results"], label="Sodium-ion SOC", marker="o")
plt.plot(hybrid_results["hours"], hybrid_results["lithium_soc_results"], label="Second-life Lithium SOC", marker="o")
plt.title("Hybrid Battery SOC: Sodium-ion vs Lithium")
plt.xlabel("Hour")
plt.ylabel("Battery SOC (kWh)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# Plot 6: Grid import comparison - Single Battery vs Hybrid

plt.figure()
plt.plot(battery_results["hours"], battery_results["grid_import_results"], label="Single Battery", marker="o")
plt.plot(hybrid_results["hours"], hybrid_results["grid_import_results"], label="Hybrid Battery", marker="o")
plt.title("Grid Import Comparison: Single Battery vs Hybrid")
plt.xlabel("Hour")
plt.ylabel("Grid Import (kWh)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

print("Finished all plots")