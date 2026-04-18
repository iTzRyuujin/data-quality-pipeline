"""Generate realistic sensor sample data with injected anomalies for testing."""
import numpy as np
import pandas as pd

np.random.seed(42)
n = 500

timestamps = pd.date_range("2024-01-01", periods=n, freq="10min")

temperature = np.random.normal(45, 8, n)
pressure = np.random.normal(5.5, 1.2, n)
voltage = np.random.normal(4.2, 0.15, n)
rotational_speed = np.random.normal(1500, 200, n)
torque = np.random.normal(35, 10, n)

# Inject outliers
temperature[50] = 120.0
temperature[200] = -10.0
pressure[150] = 25.0
voltage[300] = 0.5
torque[420] = 200.0

# Inject drift in temperature (gradual increase from index 350)
temperature[350:] += np.linspace(0, 30, n - 350)

# Inject missing values
for col_arr in [temperature, pressure, voltage]:
    missing_idx = np.random.choice(n, size=8, replace=False)
    col_arr[missing_idx] = np.nan

df = pd.DataFrame({
    "timestamp": timestamps,
    "temperature": temperature,
    "pressure": pressure,
    "voltage": voltage,
    "rotational_speed": rotational_speed,
    "torque": torque,
})

df.to_csv("data/sensor_data.csv", index=False)
print(f"Generated {n} rows -> data/sensor_data.csv")
