"""
Feature engineering for nuclear plant leak detection
"""
import pandas as pd
import numpy as np
import logging
from config import FEATURE_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Create features for leak detection"""
    
    def __init__(self, config=None):
        """
        Initialize FeatureEngineer
        
        Args:
            config: Feature configuration dictionary
        """
        self.config = config or FEATURE_CONFIG
        
    def create_lag_features(self, data, columns=None, lags=None):
        """
        Create lag features
        
        Args:
            data: Input DataFrame
            columns: Columns to create lags for (None = all numeric)
            lags: List of lag values
            
        Returns:
            DataFrame with lag features
        """
        if lags is None:
            lags = self.config.get('lag_features', [1, 2, 3, 5, 10])
        
        df = data.copy()
        
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
            if 'leak_detected' in columns:
                columns.remove('leak_detected')
        
        for col in columns:
            for lag in lags:
                df[f'{col}_lag_{lag}'] = df[col].shift(lag)
        
        logger.info(f"Created lag features for {len(columns)} columns with lags {lags}")
        return df
    
    def create_rolling_features(self, data, columns=None, windows=None):
        """
        Create rolling window features
        
        Args:
            data: Input DataFrame
            columns: Columns to create rolling features for
            windows: List of window sizes
            
        Returns:
            DataFrame with rolling features
        """
        if windows is None:
            windows = self.config.get('rolling_windows', [5, 10, 20, 30])
        
        df = data.copy()
        
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
            if 'leak_detected' in columns:
                columns.remove('leak_detected')
        
        stats = self.config.get('statistical_features', ['mean', 'std', 'min', 'max', 'median'])
        
        for col in columns:
            for window in windows:
                rolling = df[col].rolling(window=window, min_periods=1)
                
                if 'mean' in stats:
                    df[f'{col}_rolling_mean_{window}'] = rolling.mean()
                if 'std' in stats:
                    df[f'{col}_rolling_std_{window}'] = rolling.std()
                if 'min' in stats:
                    df[f'{col}_rolling_min_{window}'] = rolling.min()
                if 'max' in stats:
                    df[f'{col}_rolling_max_{window}'] = rolling.max()
                if 'median' in stats:
                    df[f'{col}_rolling_median_{window}'] = rolling.median()
        
        logger.info(f"Created rolling features for {len(columns)} columns")
        return df
    
    def create_interaction_features(self, data, feature_pairs=None):
        """
        Create interaction features
        
        Args:
            data: Input DataFrame
            feature_pairs: List of (col1, col2) tuples for interactions
            
        Returns:
            DataFrame with interaction features
        """
        df = data.copy()
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if 'leak_detected' in numeric_cols:
            numeric_cols.remove('leak_detected')
        
        if feature_pairs is None:
            # Create interactions for key sensor pairs
            key_sensors = ['temperature', 'pressure', 'radiation', 'flow_rate', 'vibration']
            available_sensors = [col for col in key_sensors if col in numeric_cols]
            
            if len(available_sensors) >= 2:
                feature_pairs = []
                for i, col1 in enumerate(available_sensors):
                    for col2 in available_sensors[i+1:]:
                        feature_pairs.append((col1, col2))
        
        for col1, col2 in feature_pairs:
            if col1 in df.columns and col2 in df.columns:
                df[f'{col1}_x_{col2}'] = df[col1] * df[col2]
                df[f'{col1}_div_{col2}'] = df[col1] / (df[col2] + 1e-8)  # Avoid division by zero
        
        logger.info(f"Created {len(feature_pairs)} interaction features")
        return df
    
    def create_statistical_features(self, data, columns=None):
        """
        Create statistical features
        
        Args:
            data: Input DataFrame
            columns: Columns to create features for
            
        Returns:
            DataFrame with statistical features
        """
        df = data.copy()
        
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
            if 'leak_detected' in columns:
                columns.remove('leak_detected')
        
        window = self.config.get('window_size', 10)
        
        for col in columns:
            rolling = df[col].rolling(window=window, min_periods=1)
            df[f'{col}_skew'] = rolling.apply(lambda x: pd.Series(x).skew())
            df[f'{col}_kurtosis'] = rolling.apply(lambda x: pd.Series(x).kurtosis())
            df[f'{col}_range'] = rolling.max() - rolling.min()
            df[f'{col}_cv'] = rolling.std() / (rolling.mean() + 1e-8)  # Coefficient of variation
        
        logger.info(f"Created statistical features for {len(columns)} columns")
        return df
    
    def create_time_features(self, data, time_col='timestamp'):
        """
        Create time-based features
        
        Args:
            data: Input DataFrame
            time_col: Name of timestamp column
            
        Returns:
            DataFrame with time features
        """
        df = data.copy()
        
        if time_col not in df.columns:
            logger.warning(f"Time column '{time_col}' not found. Skipping time features.")
            return df
        
        df[time_col] = pd.to_datetime(df[time_col])
        
        df['hour'] = df[time_col].dt.hour
        df['day_of_week'] = df[time_col].dt.dayofweek
        df['day_of_month'] = df[time_col].dt.day
        df['month'] = df[time_col].dt.month
        df['is_weekend'] = (df[time_col].dt.dayofweek >= 5).astype(int)
        
        logger.info("Created time-based features")
        return df
    
    def engineer_features(self, data, steps=None):
        """
        Apply all feature engineering steps
        
        Args:
            data: Input DataFrame
            steps: List of feature engineering steps
            
        Returns:
            DataFrame with engineered features
        """
        if steps is None:
            steps = ['time', 'lag', 'rolling', 'statistical', 'interaction']
        
        df = data.copy()
        
        if 'time' in steps:
            df = self.create_time_features(df)
        if 'lag' in steps:
            df = self.create_lag_features(df)
        if 'rolling' in steps:
            df = self.create_rolling_features(df)
        if 'statistical' in steps:
            df = self.create_statistical_features(df)
        if 'interaction' in steps:
            df = self.create_interaction_features(df)
        
        # Remove rows with NaN values created by feature engineering
        initial_shape = df.shape
        df = df.dropna()
        removed = initial_shape[0] - df.shape[0]
        if removed > 0:
            logger.info(f"Removed {removed} rows with NaN values after feature engineering")
        
        logger.info(f"Feature engineering complete. Final shape: {df.shape}")
        return df

