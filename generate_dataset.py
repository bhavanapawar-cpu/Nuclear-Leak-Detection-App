"""
Synthetic Data Generation for Nuclear Plant Leak Detection
Generates 14 days of realistic sensor telemetry with controlled leak events
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import logging
from config import RAW_DATA_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Fixed random seed for reproducibility
np.random.seed(42)


def generate_synthetic_nuclear_data(days=14, frequency_minutes=1):
    """
    Generate synthetic nuclear plant sensor data
    
    Args:
        days: Number of days to generate
        frequency_minutes: Sampling frequency in minutes
        
    Returns:
        DataFrame with sensor data and events table
    """
    # Calculate total rows
    total_minutes = days * 24 * 60
    n_samples = total_minutes // frequency_minutes
    
    logger.info(f"Generating {n_samples} samples for {days} days at {frequency_minutes}-minute intervals")
    
    # Create timestamp index
    start_time = datetime(2024, 1, 1, 0, 0, 0)
    timestamps = [start_time + timedelta(minutes=i * frequency_minutes) for i in range(n_samples)]
    
    # Initialize data dictionary
    data = {'timestamp': timestamps}
    
    # 1. Core Thermal Sensors
    base_temp = 280.0  # Base temperature in Celsius
    data['reactor_temperature'] = base_temp + np.random.normal(0, 5, n_samples)
    data['coolant_inlet_temp'] = base_temp - 20 + np.random.normal(0, 3, n_samples)
    data['coolant_outlet_temp'] = base_temp + 10 + np.random.normal(0, 3, n_samples)
    data['steam_generator_temp'] = 250.0 + np.random.normal(0, 4, n_samples)
    
    # 2. Pressure Sensors
    base_pressure = 15.5  # MPa
    data['reactor_pressure'] = base_pressure + np.random.normal(0, 0.3, n_samples)
    data['coolant_pressure'] = base_pressure + np.random.normal(0, 0.2, n_samples)
    data['steam_pressure'] = 6.0 + np.random.normal(0, 0.2, n_samples)
    
    # 3. Flow Sensors
    base_flow = 4500  # L/min
    data['primary_coolant_flow'] = base_flow + np.random.normal(0, 50, n_samples)
    data['secondary_coolant_flow'] = base_flow * 0.8 + np.random.normal(0, 40, n_samples)
    data['sump_flow'] = 5.0 + np.random.normal(0, 1, n_samples)  # Critical for leak detection
    data['makeup_water_flow'] = 10.0 + np.random.normal(0, 2, n_samples)
    
    # 4. Radiation Sensors
    base_radiation = 50.0  # mSv/h
    data['containment_radiation'] = base_radiation + np.random.exponential(5, n_samples)
    data['primary_loop_radiation'] = base_radiation * 0.8 + np.random.exponential(4, n_samples)
    data['particulate_radiation'] = 2.0 + np.random.exponential(0.5, n_samples)
    
    # 5. Vibration Sensors
    data['pump_vibration'] = 2.0 + np.random.exponential(0.5, n_samples)
    data['turbine_vibration'] = 1.5 + np.random.exponential(0.3, n_samples)
    
    # 6. Level Sensors
    data['reactor_level'] = 85.0 + np.random.normal(0, 2, n_samples)
    data['condensate_level'] = 60.0 + np.random.normal(0, 3, n_samples)
    data['sump_level'] = 10.0 + np.random.normal(0, 1, n_samples)
    
    # 7. Chemistry Sensors
    data['ph_level'] = 7.0 + np.random.normal(0, 0.1, n_samples)
    data['boron_concentration'] = 1200.0 + np.random.normal(0, 50, n_samples)
    data['dissolved_oxygen'] = 0.05 + np.random.exponential(0.01, n_samples)
    
    # 8. Derived/Calculated Features
    data['temperature_delta'] = data['coolant_outlet_temp'] - data['coolant_inlet_temp']
    data['pressure_delta'] = data['reactor_pressure'] - data['coolant_pressure']
    data['flow_ratio'] = data['primary_coolant_flow'] / (data['secondary_coolant_flow'] + 1e-6)
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # Add diurnal patterns (daily operational variations)
    hours = pd.Series([ts.hour for ts in timestamps])
    df['reactor_temperature'] += 2 * np.sin(2 * np.pi * hours / 24)
    df['primary_coolant_flow'] += 50 * np.sin(2 * np.pi * hours / 24 + np.pi/4)
    
    # Add sensor drift (gradual increase over time)
    drift_factor = np.linspace(0, 0.9, n_samples)  # 0.9% drift over period
    df['reactor_temperature'] *= (1 + drift_factor * 0.001)
    df['reactor_pressure'] *= (1 + drift_factor * 0.001)
    
    # Add noise to all sensors
    for col in df.columns:
        if col != 'timestamp' and df[col].dtype in [np.float64, np.int64]:
            noise = np.random.normal(0, df[col].std() * 0.02, n_samples)
            df[col] += noise
    
    # Generate leak events
    events_df = generate_leak_events(n_samples, timestamps)
    
    # Apply leak effects to sensor data
    df = apply_leak_effects(df, events_df)
    
    # Add missing data (2% random missingness)
    df = add_missing_data(df, missing_rate=0.02)
    
    # Add sensor outages (1-6 hour outages)
    df = add_sensor_outages(df, timestamps)
    
    # Add radiation spikes (occasional spikes)
    df = add_radiation_spikes(df, n_samples)
    
    # Ensure physical constraints
    df = enforce_physical_constraints(df)
    
    # Create risk level classification
    df['risk_level'] = classify_risk_level(df, events_df)
    
    # Add leak rate (LPM) for regression task
    df['leak_rate_lpm'] = calculate_leak_rate(df, events_df)
    
    logger.info(f"Generated dataset: {df.shape}")
    logger.info(f"Generated {len(events_df)} events")
    
    return df, events_df


def generate_leak_events(n_samples, timestamps):
    """Generate 8 true leaks and 5 false alarms"""
    events = []
    
    # 8 True Leaks
    leak_durations = [30, 45, 60, 90, 120, 180, 240, 300]  # minutes
    leak_intensities = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]  # LPM
    
    # Distribute leaks throughout the 14-day period
    leak_start_times = np.linspace(1000, n_samples - 500, 8, dtype=int)
    
    for i, (start, duration, intensity) in enumerate(zip(leak_start_times, leak_durations, leak_intensities)):
        end = min(start + duration, n_samples - 1)
        events.append({
            'event_id': f'LEAK_{i+1:02d}',
            'event_type': 'TRUE_LEAK',
            'start_index': start,
            'end_index': end,
            'start_time': timestamps[start],
            'end_time': timestamps[end],
            'duration_minutes': duration,
            'leak_rate_lpm': intensity,
            'severity': 'HIGH' if intensity > 2.5 else 'MEDIUM' if intensity > 1.5 else 'LOW'
        })
    
    # 5 False Alarms (sensor malfunctions, not actual leaks)
    false_alarm_starts = np.random.choice(range(500, n_samples - 200), 5, replace=False)
    false_alarm_durations = [15, 20, 25, 30, 35]
    
    for i, (start, duration) in enumerate(zip(false_alarm_starts, false_alarm_durations)):
        end = min(start + duration, n_samples - 1)
        events.append({
            'event_id': f'FALSE_ALARM_{i+1:02d}',
            'event_type': 'FALSE_ALARM',
            'start_index': start,
            'end_index': end,
            'start_time': timestamps[start],
            'end_time': timestamps[end],
            'duration_minutes': duration,
            'leak_rate_lpm': 0.0,
            'severity': 'NONE'
        })
    
    events_df = pd.DataFrame(events)
    return events_df


def apply_leak_effects(df, events_df):
    """Apply leak effects to sensor readings"""
    df = df.copy()
    leak_mask = np.zeros(len(df), dtype=bool)
    
    # Mark leak periods
    for _, event in events_df[events_df['event_type'] == 'TRUE_LEAK'].iterrows():
        start = event['start_index']
        end = event['end_index']
        leak_mask[start:end+1] = True
        
        leak_rate = event['leak_rate_lpm']
        
        # Leak effects on sensors
        df.loc[start:end, 'sump_flow'] += leak_rate * np.random.uniform(0.8, 1.2, end-start+1)
        df.loc[start:end, 'sump_level'] += leak_rate * 0.1 * np.random.uniform(0.8, 1.2, end-start+1)
        df.loc[start:end, 'containment_radiation'] *= (1 + leak_rate * 0.15)
        df.loc[start:end, 'particulate_radiation'] += leak_rate * 2.0
        df.loc[start:end, 'reactor_pressure'] *= (1 - leak_rate * 0.02)
        df.loc[start:end, 'coolant_pressure'] *= (1 - leak_rate * 0.025)
        df.loc[start:end, 'primary_coolant_flow'] -= leak_rate * 10
        df.loc[start:end, 'reactor_temperature'] += leak_rate * 0.5
        df.loc[start:end, 'makeup_water_flow'] += leak_rate * 1.5
    
    # False alarms cause sensor spikes but no actual leak
    for _, event in events_df[events_df['event_type'] == 'FALSE_ALARM'].iterrows():
        start = event['start_index']
        end = event['end_index']
        # Random sensor spike
        spike_sensor = np.random.choice(['containment_radiation', 'particulate_radiation', 'sump_flow'])
        df.loc[start:end, spike_sensor] *= np.random.uniform(1.5, 2.5)
    
    df['leak_detected'] = leak_mask.astype(int)
    return df


def add_missing_data(df, missing_rate=0.02):
    """Add 2% random missingness"""
    df = df.copy()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    for col in numeric_cols:
        if col not in ['leak_detected', 'risk_level']:
            n_missing = int(len(df) * missing_rate)
            missing_indices = np.random.choice(df.index, n_missing, replace=False)
            df.loc[missing_indices, col] = np.nan
    
    return df


def add_sensor_outages(df, timestamps):
    """Add 1-6 hour sensor outages"""
    df = df.copy()
    n_outages = 3
    outage_durations = [60, 180, 360]  # 1, 3, 6 hours in minutes
    
    for duration in outage_durations:
        start_idx = np.random.randint(0, len(df) - duration)
        end_idx = start_idx + duration
        
        # Randomly select 2-3 sensors to fail
        sensors_to_fail = np.random.choice(
            ['reactor_temperature', 'reactor_pressure', 'primary_coolant_flow', 
             'containment_radiation', 'sump_flow'],
            size=np.random.randint(2, 4),
            replace=False
        )
        
        for sensor in sensors_to_fail:
            df.loc[start_idx:end_idx, sensor] = np.nan
    
    return df


def add_radiation_spikes(df, n_samples):
    """Add occasional radiation spikes"""
    df = df.copy()
    n_spikes = 5
    spike_indices = np.random.choice(range(100, n_samples - 100), n_spikes, replace=False)
    
    for idx in spike_indices:
        spike_duration = np.random.randint(5, 15)
        end_idx = min(idx + spike_duration, n_samples - 1)
        df.loc[idx:end_idx, 'containment_radiation'] *= np.random.uniform(1.5, 3.0)
        df.loc[idx:end_idx, 'particulate_radiation'] *= np.random.uniform(2.0, 4.0)
    
    return df


def enforce_physical_constraints(df):
    """Ensure physical constraints are met"""
    df = df.copy()
    
    # Temperature constraints (0-500°C)
    temp_cols = [col for col in df.columns if 'temp' in col.lower()]
    for col in temp_cols:
        df[col] = df[col].clip(0, 500)
    
    # Pressure constraints (0-20 MPa)
    press_cols = [col for col in df.columns if 'pressure' in col.lower()]
    for col in press_cols:
        df[col] = df[col].clip(0, 20)
    
    # Flow constraints (0-10000 L/min)
    flow_cols = [col for col in df.columns if 'flow' in col.lower()]
    for col in flow_cols:
        df[col] = df[col].clip(0, 10000)
    
    # Radiation constraints (0-10000 mSv/h)
    rad_cols = [col for col in df.columns if 'radiation' in col.lower()]
    for col in rad_cols:
        df[col] = df[col].clip(0, 10000)
    
    # Level constraints (0-100%)
    level_cols = [col for col in df.columns if 'level' in col.lower()]
    for col in level_cols:
        df[col] = df[col].clip(0, 100)
    
    return df


def classify_risk_level(df, events_df):
    """Classify risk level: Normal, Low, Medium, High"""
    risk_levels = np.full(len(df), 'Normal', dtype=object)
    
    # High Risk during true leaks
    for _, event in events_df[events_df['event_type'] == 'TRUE_LEAK'].iterrows():
        start = event['start_index']
        end = event['end_index']
        if event['leak_rate_lpm'] > 2.5:
            risk_levels[start:end+1] = 'High Risk'
        elif event['leak_rate_lpm'] > 1.5:
            risk_levels[start:end+1] = 'Medium Risk'
        else:
            risk_levels[start:end+1] = 'Low Risk'
    
    # Check for abnormal sensor readings
    high_radiation = df['containment_radiation'] > df['containment_radiation'].quantile(0.95)
    high_sump_flow = df['sump_flow'] > df['sump_flow'].quantile(0.95)
    low_pressure = df['reactor_pressure'] < df['reactor_pressure'].quantile(0.05)
    
    # Medium risk for abnormal readings
    abnormal_mask = (high_radiation | high_sump_flow | low_pressure) & (risk_levels == 'Normal')
    risk_levels[abnormal_mask] = 'Low Risk'
    
    return risk_levels


def calculate_leak_rate(df, events_df):
    """Calculate leak rate in LPM for each time point"""
    leak_rate = np.zeros(len(df))
    
    for _, event in events_df[events_df['event_type'] == 'TRUE_LEAK'].iterrows():
        start = event['start_index']
        end = event['end_index']
        leak_rate[start:end+1] = event['leak_rate_lpm']
    
    return leak_rate


def main():
    """Main function to generate and save dataset"""
    logger.info("Starting synthetic data generation...")
    
    # Generate data
    df, events_df = generate_synthetic_nuclear_data(days=14, frequency_minutes=1)
    
    # Save raw data
    raw_file = RAW_DATA_DIR / "nuclear_sensors_raw.csv"
    df.to_csv(raw_file, index=False)
    logger.info(f"Saved raw sensor data to {raw_file}")
    
    # Save events table
    events_file = RAW_DATA_DIR / "nuclear_events_table.csv"
    events_df.to_csv(events_file, index=False)
    logger.info(f"Saved events table to {events_file}")
    
    # Print summary
    print("\n" + "="*60)
    print("DATASET GENERATION SUMMARY")
    print("="*60)
    print(f"Total samples: {len(df):,}")
    print(f"Total features: {len(df.columns)}")
    print(f"Time period: {df['timestamp'].min()} to {df['timestamp'].max()}")
    print(f"\nTrue leaks: {len(events_df[events_df['event_type'] == 'TRUE_LEAK'])}")
    print(f"False alarms: {len(events_df[events_df['event_type'] == 'FALSE_ALARM'])}")
    print(f"\nRisk level distribution:")
    print(df['risk_level'].value_counts())
    print(f"\nMissing data: {df.isnull().sum().sum()} values ({df.isnull().sum().sum() / df.size * 100:.2f}%)")
    print("="*60)


if __name__ == "__main__":
    main()

