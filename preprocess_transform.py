"""
Preprocessing and Transformation Pipeline for Nuclear Plant Data
Event-aware cleaning, Savitzky-Golay filtering, Yeo-Johnson transform, PCA
"""
import pandas as pd
import numpy as np
from pathlib import Path
import logging
from scipy.signal import savgol_filter
from sklearn.preprocessing import PowerTransformer, StandardScaler
from sklearn.decomposition import PCA
from config import RAW_DATA_DIR, PROCESSED_DATA_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

np.random.seed(42)


def load_raw_data():
    """Load raw sensor data and events table"""
    raw_file = RAW_DATA_DIR / "nuclear_sensors_raw.csv"
    events_file = RAW_DATA_DIR / "nuclear_events_table.csv"
    
    if not raw_file.exists():
        raise FileNotFoundError(f"Raw data file not found: {raw_file}. Run generate_dataset.py first.")
    
    df = pd.read_csv(raw_file)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    events_df = None
    if events_file.exists():
        events_df = pd.read_csv(events_file)
        events_df['start_time'] = pd.to_datetime(events_df['start_time'])
        events_df['end_time'] = pd.to_datetime(events_df['end_time'])
    
    logger.info(f"Loaded data: {df.shape}")
    return df, events_df


def range_validation(df):
    """Validate sensor readings are within physical ranges"""
    df = df.copy()
    
    # Define physical ranges
    ranges = {
        'temperature': (0, 500),
        'pressure': (0, 20),
        'flow': (0, 10000),
        'radiation': (0, 10000),
        'level': (0, 100),
        'vibration': (0, 100),
        'ph': (0, 14),
    }
    
    violations = 0
    for col in df.select_dtypes(include=[np.number]).columns:
        col_lower = col.lower()
        for key, (min_val, max_val) in ranges.items():
            if key in col_lower:
                out_of_range = (df[col] < min_val) | (df[col] > max_val)
                if out_of_range.any():
                    violations += out_of_range.sum()
                    df.loc[out_of_range, col] = np.clip(df.loc[out_of_range, col], min_val, max_val)
    
    if violations > 0:
        logger.warning(f"Corrected {violations} out-of-range values")
    
    return df


def repair_missing_data(df, events_df=None):
    """
    Repair missing data with event-aware approach
    - Short gaps (≤5 min): forward/backward fill
    - Medium (≤30 min): interpolation
    - Long (>30 min): flagged
    """
    df = df.copy()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    # Remove non-sensor columns
    exclude_cols = ['leak_detected', 'risk_level', 'leak_rate_lpm']
    numeric_cols = [col for col in numeric_cols if col not in exclude_cols]
    
    flagged_cols = []
    
    for col in numeric_cols:
        if df[col].isnull().sum() == 0:
            continue
        
        # Identify missing segments
        missing_mask = df[col].isnull()
        missing_groups = []
        
        in_group = False
        group_start = None
        
        for i, is_missing in enumerate(missing_mask):
            if is_missing and not in_group:
                group_start = i
                in_group = True
            elif not is_missing and in_group:
                missing_groups.append((group_start, i - 1))
                in_group = False
        
        if in_group:
            missing_groups.append((group_start, len(df) - 1))
        
        # Repair based on gap length
        for start, end in missing_groups:
            gap_length = end - start + 1
            
            # Check if gap overlaps with leak event (preserve leak signals)
            is_leak_period = False
            if events_df is not None:
                for _, event in events_df[events_df['event_type'] == 'TRUE_LEAK'].iterrows():
                    if start <= event['end_index'] and end >= event['start_index']:
                        is_leak_period = True
                        break
            
            if gap_length <= 5:
                # Short gap: forward/backward fill
                df.loc[start:end, col] = df[col].ffill().bfill()
            elif gap_length <= 30:
                # Medium gap: interpolation
                df.loc[start:end, col] = df[col].interpolate(method='linear', limit_direction='both')
            else:
                # Long gap: flag for later handling
                if col not in flagged_cols:
                    flagged_cols.append(col)
                # Use median fill for long gaps
                median_val = df[col].median()
                df.loc[start:end, col] = df[col].fillna(median_val)
        
        # Final fill for any remaining NaN
        df[col] = df[col].ffill().bfill()
    
    if flagged_cols:
        logger.warning(f"Flagged columns with long gaps: {flagged_cols}")
    
    logger.info("Missing data repair complete")
    return df


def detect_and_cap_outliers(df, events_df=None):
    """
    Detect and cap outliers using IQR and Rolling MAD
    Preserve outliers during leak intervals
    """
    df = df.copy()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    exclude_cols = ['leak_detected', 'risk_level', 'leak_rate_lpm']
    numeric_cols = [col for col in numeric_cols if col not in exclude_cols]
    
    # Identify leak periods
    leak_mask = np.zeros(len(df), dtype=bool)
    if events_df is not None:
        for _, event in events_df[events_df['event_type'] == 'TRUE_LEAK'].iterrows():
            start = event['start_index']
            end = event['end_index']
            leak_mask[start:end+1] = True
    
    outliers_capped = 0
    
    for col in numeric_cols:
        # Global IQR method
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        # Identify outliers outside leak periods
        outlier_mask = ((df[col] < lower_bound) | (df[col] > upper_bound)) & (~leak_mask)
        
        if outlier_mask.any():
            outliers_capped += outlier_mask.sum()
            # Cap outliers
            df.loc[outlier_mask & (df[col] < lower_bound), col] = lower_bound
            df.loc[outlier_mask & (df[col] > upper_bound), col] = upper_bound
        
        # Rolling MAD for local outliers (window=60 minutes)
        window = 60
        if len(df) > window:
            rolling_median = df[col].rolling(window=window, center=True, min_periods=window//2).median()
            rolling_mad = (df[col] - rolling_median).abs().rolling(window=window, center=True, min_periods=window//2).median()
            
            # Threshold: 3 * MAD
            threshold = 3 * rolling_mad
            local_outlier_mask = ((df[col] - rolling_median).abs() > threshold) & (~leak_mask)
            
            if local_outlier_mask.any():
                outliers_capped += local_outlier_mask.sum()
                # Cap to rolling median ± threshold
                df.loc[local_outlier_mask & (df[col] > rolling_median), col] = rolling_median + threshold
                df.loc[local_outlier_mask & (df[col] < rolling_median), col] = rolling_median - threshold
    
    if outliers_capped > 0:
        logger.info(f"Capped {outliers_capped} outliers (preserved during leak periods)")
    
    return df


def correct_sensor_drift(df):
    """Correct sensor drift using median-shift logic"""
    df = df.copy()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    exclude_cols = ['leak_detected', 'risk_level', 'leak_rate_lpm']
    numeric_cols = [col for col in numeric_cols if col not in exclude_cols]
    
    # Split data into segments and detect drift
    n_segments = 10
    segment_size = len(df) // n_segments
    
    for col in numeric_cols:
        segment_medians = []
        for i in range(n_segments):
            start = i * segment_size
            end = (i + 1) * segment_size if i < n_segments - 1 else len(df)
            segment_medians.append(df[col].iloc[start:end].median())
        
        # Detect drift (monotonic increase/decrease)
        if len(segment_medians) > 1:
            initial_median = segment_medians[0]
            final_median = segment_medians[-1]
            drift_ratio = (final_median - initial_median) / initial_median if initial_median != 0 else 0
            
            # Correct if drift > 0.5%
            if abs(drift_ratio) > 0.005:
                correction_factor = -drift_ratio
                # Apply linear correction
                correction = np.linspace(0, correction_factor, len(df))
                df[col] = df[col] * (1 + correction)
                logger.info(f"Corrected drift in {col}: {drift_ratio*100:.2f}%")
    
    return df


def apply_savgol_filter(df, window_length=11, polyorder=3):
    """Apply Savitzky-Golay filter for noise smoothing"""
    df = df.copy()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    exclude_cols = ['leak_detected', 'risk_level', 'leak_rate_lpm']
    numeric_cols = [col for col in numeric_cols if col not in exclude_cols]
    
    # Ensure window_length is odd and less than data length
    if window_length >= len(df):
        window_length = len(df) - 1 if len(df) % 2 == 0 else len(df) - 2
    
    if window_length < polyorder + 1:
        window_length = polyorder + 1
        if window_length % 2 == 0:
            window_length += 1
    
    for col in numeric_cols:
        try:
            df[col] = savgol_filter(df[col].values, window_length, polyorder)
        except Exception as e:
            logger.warning(f"Could not apply Savitzky-Golay to {col}: {e}")
    
    logger.info("Applied Savitzky-Golay filter")
    return df


def apply_yeo_johnson_transform(df):
    """Apply Yeo-Johnson power transform for normalization"""
    df = df.copy()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    exclude_cols = ['leak_detected', 'risk_level', 'leak_rate_lpm']
    numeric_cols = [col for col in numeric_cols if col not in exclude_cols]
    
    transformer = PowerTransformer(method='yeo-johnson', standardize=False)
    
    # Store original column order
    col_order = df.columns.tolist()
    
    # Transform
    df_transformed = pd.DataFrame(
        transformer.fit_transform(df[numeric_cols]),
        columns=numeric_cols,
        index=df.index
    )
    
    # Replace transformed columns
    df[numeric_cols] = df_transformed
    
    logger.info("Applied Yeo-Johnson transform")
    return df, transformer


def create_domain_indices(df):
    """Create domain-specific composite indices"""
    df = df.copy()
    
    # Radiation Index
    if all(col in df.columns for col in ['containment_radiation', 'primary_loop_radiation', 'particulate_radiation']):
        df['radiation_index'] = (
            df['containment_radiation'] * 0.4 +
            df['primary_loop_radiation'] * 0.3 +
            df['particulate_radiation'] * 0.3
        )
    
    # Hydraulic Imbalance Index
    if all(col in df.columns for col in ['primary_coolant_flow', 'secondary_coolant_flow', 'sump_flow']):
        flow_balance = abs(df['primary_coolant_flow'] - df['secondary_coolant_flow'])
        df['hydraulic_imbalance_index'] = (
            flow_balance / (df['primary_coolant_flow'] + 1e-6) * 0.5 +
            df['sump_flow'] / (df['sump_flow'].max() + 1e-6) * 0.5
        )
    
    # Thermal Stress Index
    if all(col in df.columns for col in ['reactor_temperature', 'coolant_inlet_temp', 'coolant_outlet_temp']):
        temp_delta = df['coolant_outlet_temp'] - df['coolant_inlet_temp']
        df['thermal_stress_index'] = (
            df['reactor_temperature'] / df['reactor_temperature'].max() * 0.4 +
            temp_delta / temp_delta.max() * 0.3 +
            (df['reactor_temperature'] - df['coolant_inlet_temp']) / df['reactor_temperature'].max() * 0.3
        )
    
    logger.info("Created domain indices")
    return df


def apply_pca(df, variance_threshold=0.95, exclude_cols=None):
    """
    Apply PCA with variance threshold
    Returns transformed data and PCA object
    """
    if exclude_cols is None:
        exclude_cols = ['timestamp', 'leak_detected', 'risk_level', 'leak_rate_lpm']
    
    # Select numeric features
    feature_cols = [col for col in df.select_dtypes(include=[np.number]).columns 
                   if col not in exclude_cols]
    
    X = df[feature_cols].values
    
    # Standardize before PCA
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Apply PCA
    pca = PCA()
    X_pca = pca.fit_transform(X_scaled)
    
    # Find number of components for variance threshold
    cumsum_variance = np.cumsum(pca.explained_variance_ratio_)
    n_components = np.argmax(cumsum_variance >= variance_threshold) + 1
    
    # Retrain with selected components
    pca_final = PCA(n_components=n_components)
    X_pca_final = pca_final.fit_transform(X_scaled)
    
    # Create DataFrame with PCA components
    pca_cols = [f'PC{i+1}' for i in range(n_components)]
    df_pca = pd.DataFrame(X_pca_final, columns=pca_cols, index=df.index)
    
    logger.info(f"PCA: {len(feature_cols)} features → {n_components} components ({variance_threshold*100}% variance)")
    logger.info(f"Explained variance: {cumsum_variance[n_components-1]*100:.2f}%")
    
    return df_pca, pca_final, scaler, feature_cols


def main():
    """Main preprocessing pipeline"""
    logger.info("Starting preprocessing pipeline...")
    
    # Load data
    df, events_df = load_raw_data()
    
    # Step 1: Range validation
    logger.info("Step 1: Range validation...")
    df = range_validation(df)
    
    # Step 2: Repair missing data
    logger.info("Step 2: Repairing missing data...")
    df = repair_missing_data(df, events_df)
    
    # Step 3: Detect and cap outliers
    logger.info("Step 3: Detecting and capping outliers...")
    df = detect_and_cap_outliers(df, events_df)
    
    # Step 4: Correct sensor drift
    logger.info("Step 4: Correcting sensor drift...")
    df = correct_sensor_drift(df)
    
    # Step 5: Apply Savitzky-Golay filter
    logger.info("Step 5: Applying Savitzky-Golay filter...")
    df = apply_savgol_filter(df)
    
    # Step 6: Create domain indices
    logger.info("Step 6: Creating domain indices...")
    df = create_domain_indices(df)
    
    # Step 7: Apply Yeo-Johnson transform
    logger.info("Step 7: Applying Yeo-Johnson transform...")
    df, transformer = apply_yeo_johnson_transform(df)
    
    # Step 8: Apply PCA
    logger.info("Step 8: Applying PCA...")
    df_pca, pca_model, scaler, feature_cols = apply_pca(df)
    
    # Combine original features with PCA components
    # Keep important original features + first 5 PCA components
    important_features = ['radiation_index', 'hydraulic_imbalance_index', 'thermal_stress_index',
                        'sump_flow', 'containment_radiation', 'reactor_pressure']
    important_features = [f for f in important_features if f in df.columns]
    
    df_final = df[important_features + ['timestamp', 'leak_detected', 'risk_level', 'leak_rate_lpm']].copy()
    df_final = pd.concat([df_final, df_pca[['PC1', 'PC2', 'PC3', 'PC4', 'PC5']]], axis=1)
    
    # Handle infinite and very large values in final dataframe
    logger.info("Handling infinite and extreme values...")
    numeric_cols = df_final.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        # Replace inf with nan
        df_final[col] = df_final[col].replace([np.inf, -np.inf], np.nan)
        # Fill any remaining nan with median
        if df_final[col].isna().any():
            median_val = df_final[col].median()
            df_final[col] = df_final[col].fillna(median_val)
        # Cap extreme values to prevent overflow
        q99 = df_final[col].quantile(0.99)
        q1 = df_final[col].quantile(0.01)
        df_final[col] = df_final[col].clip(lower=q1, upper=q99)
    
    logger.info("Final data cleaning complete")
    
    # Save processed data
    processed_file = PROCESSED_DATA_DIR / "nuclear_sensors_processed.csv"
    df_final.to_csv(processed_file, index=False)
    logger.info(f"Saved processed data to {processed_file}")
    
    # Save PCA model and scaler
    import joblib
    joblib.dump(pca_model, PROCESSED_DATA_DIR / "pca_model.pkl")
    joblib.dump(scaler, PROCESSED_DATA_DIR / "scaler.pkl")
    logger.info("Saved PCA model and scaler")
    
    # Print summary
    print("\n" + "="*60)
    print("PREPROCESSING SUMMARY")
    print("="*60)
    print(f"Original features: {len(df.columns)}")
    print(f"Final features: {len(df_final.columns)}")
    print(f"PCA components: {pca_model.n_components} ({pca_model.explained_variance_ratio_.sum()*100:.2f}% variance)")
    print(f"Missing data: {df_final.isnull().sum().sum()} values")
    print("="*60)


if __name__ == "__main__":
    main()

