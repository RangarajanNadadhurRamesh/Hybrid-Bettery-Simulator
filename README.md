# Hybrid Battery Simulator

A Streamlit-based simulation dashboard for comparing residential energy storage setups using solar power, a single battery, and a hybrid battery system made up of sodium-ion and second-life lithium-ion batteries.

The goal of this project is to demonstrate how a domestic energy system can reduce electricity cost and grid dependence by storing energy during solar generation or low-cost periods and dispatching stored energy during high-demand or peak-cost periods.

## Project Overview

This simulator compares three residential energy setups:

1. **No Battery System**  
   Solar energy is used directly by the household. Any shortage is imported from the grid, and any excess solar energy is treated as unused excess solar.

2. **Single Battery System**  
   A single battery stores excess solar energy and discharges when household demand is higher than solar generation.

3. **Hybrid Battery System**  
   A combined sodium-ion and second-life lithium-ion battery setup is used to store and dispatch energy. The hybrid setup is intended to show how alternative and reused battery technologies can reduce dependence on critical materials while improving energy cost savings.

## Why This Project Matters

Residential electricity demand is not constant throughout the day. Homes usually experience higher demand during morning and evening periods, while solar generation is strongest during midday. Without storage, excess solar energy may be wasted, and homes may still depend heavily on grid electricity during peak hours.

This project shows how battery storage can help:

- Store excess solar energy
- Reduce electricity imported from the grid
- Lower peak-hour electricity cost
- Compare single-battery and hybrid-battery performance
- Demonstrate the potential of sodium-ion and second-life lithium batteries in domestic energy storage

## Features

- Interactive 24-hour residential energy simulation
- Hourly load demand and solar generation profiles
- Time-of-use electricity tariff profile
- No-battery, single-battery, and hybrid-battery comparison
- Adjustable load, solar, and battery parameters
- Live Streamlit dashboard with sliders
- Separate graphs for easier presentation and demonstration
- State of charge tracking for batteries
- Final comparison of cost, grid import, and excess solar

## Dashboard Sections

The Streamlit dashboard includes the following sections:

### 1. Load and Solar Profile

Shows household electricity demand and solar generation across a 24-hour period.

Adjustable controls include:

- Overall load multiplier
- Peak demand hour
- Peak demand boost
- Solar generation multiplier

### 2. Hourly Grid Import Comparison

Compares hourly grid electricity import for:

- No battery
- Single battery
- Hybrid battery

This helps show how batteries reduce grid dependence during high-demand periods.

### 3. Battery State of Charge

Displays how the batteries charge and discharge over time.

The graph compares:

- Single battery state of charge
- Sodium-ion battery state of charge
- Second-life lithium-ion battery state of charge

### 4. Combined Hourly Energy Flow

Combines load demand, solar generation, and grid import into one graph to show how the full energy system behaves throughout the day.

### 5. Final Performance Comparison

Compares the three setups based on:

- Total electricity cost
- Total grid import
- Total excess solar energy

## Repository Structure

```text
Hybrid-Bettery-Simulator/
│
├── app.py              # Streamlit dashboard application
├── simulator.py        # Simulation logic for no battery, single battery, and hybrid battery systems
├── main.py             # Additional main file
├── requirements.txt    # Python package dependencies
└── README.md           # Project documentation
```

## Simulation Logic

### No Battery System

The no-battery system directly compares load demand and solar generation.

- If load is greater than solar generation, the remaining demand is imported from the grid.
- If solar generation is greater than load, the extra solar energy is counted as excess solar.

### Single Battery System

The single battery system adds battery storage.

- The battery charges when solar generation is higher than load.
- The battery discharges when load demand is higher than solar generation.
- Charging and discharging are limited by battery capacity, efficiency, minimum state of charge, maximum state of charge, and hourly charge or discharge limits.

### Hybrid Battery System

The hybrid system uses two battery types:

- Sodium-ion battery
- Second-life lithium-ion battery

The purpose of this setup is to explore whether a combination of alternative battery chemistry and reused lithium-ion battery storage can provide better cost and energy performance than a single battery setup.

## Technologies Used

- Python
- Streamlit
- Pandas
- Altair

## Installation

Clone the repository:

```bash
git clone https://github.com/RangarajanNadadhurRamesh/Hybrid-Bettery-Simulator.git
cd Hybrid-Bettery-Simulator
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

For Windows:

```bash
venv\Scripts\activate
```

For macOS or Linux:

```bash
source venv/bin/activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

If `requirements.txt` is empty, install the main dependencies manually:

```bash
pip install streamlit pandas altair
```

## Running the App

Run the Streamlit dashboard using:

```bash
streamlit run app.py
```

After running the command, Streamlit will open the dashboard in your browser.

## Suggested `requirements.txt`

If needed, use the following dependencies:

```text
streamlit
pandas
altair
```

## How to Use the Dashboard

1. Open the Streamlit app.
2. Start with the load and solar profile graph.
3. Adjust the load multiplier, peak hour, peak boost, and solar multiplier.
4. Observe how the grid import changes for each setup.
5. Use the battery state of charge graph to see how the battery charges and discharges.
6. Compare total cost, grid import, and excess solar in the final performance comparison section.

## Example Use Case

A household with rooftop solar may generate more electricity during the afternoon than it immediately needs. Instead of wasting that excess solar energy, the battery system stores it. Later, during evening peak demand, the stored energy is used to reduce grid electricity import.

The hybrid battery setup demonstrates how sodium-ion and second-life lithium-ion batteries can work together to support a lower-cost and more sustainable domestic energy system.

## Project Outcome

This project provides a simple but effective way to visualize the value of battery energy storage in a residential solar system. It shows that battery storage can reduce grid dependence, improve solar energy utilization, and lower electricity cost during peak demand periods.

The hybrid battery model also supports the broader idea that alternative battery technologies and second-life batteries can play an important role in future residential renewable energy systems.

## Future Improvements

Possible future improvements include:

- Adding real electricity tariff data
- Adding real solar generation data based on location
- Including battery degradation over time
- Adding lifecycle cost analysis
- Adding levelized cost of energy analysis
- Comparing more battery chemistries
- Adding carbon emission savings
- Deploying the app publicly using Streamlit Community Cloud

## Author

**Rangarajan Nadadhur Ramesh**

GitHub: [RangarajanNadadhurRamesh](https://github.com/RangarajanNadadhurRamesh)

## License

This project is currently for academic and demonstration purposes. A license can be added later depending on how the project is shared or reused.
