"""
Data cleaning utilities for nuclear plant sensor data
"""
import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataCleaner:
    """Clean and preprocess nuclear plant sensor data"""
    
    def __init__(self):
        """Initialize DataCleaner"""
        self.cleaned_data = None
        
    def remove_missing_values(self, data, method='drop', threshold=0.5):
        """
        Handle missing values
        
        Args:
            data: Input DataFrame
            method: 'drop', 'mean', 'median', 'forward_fill', 'backward_fill'
            threshold: Maximum percentage of missing values allowed per column
            
        Returns:
            Cleaned DataFrame
        """
        df = data.copy()
        
        # Remove columns with too many missing values
        missing_ratio = df.isnull().sum() / len(df)
        cols_to_drop = missing_ratio[missing_ratio > threshold].index
        if len(cols_to_drop) > 0:
            logger.info(f"Dropping columns with >{threshold*100}% missing values: {cols_to_drop.tolist()}")
            df = df.drop(columns=cols_to_drop)
        
        # Handle remaining missing values
        if method == 'drop':
            df = df.dropna()
        elif method == 'mean':
            df = df.fillna(df.mean())
        elif method == 'median':
            df = df.fillna(df.median())
        elif method == 'forward_fill':
            df = df.fillna(method='ffill')
        elif method == 'backward_fill':
            df = df.fillna(method='bfill')
        else:
            logger.warning(f"Unknown method: {method}. Using forward fill.")
            df = df.fillna(method='ffill')
        
        logger.info(f"Missing values handled. Shape: {df.shape}")
        self.cleaned_data = df
        return df
    
    def remove_outliers(self, data, method='iqr', factor=1.5):
        """
        Remove outliers from data
        
        Args:
            data: Input DataFrame
            method: 'iqr' or 'zscore'
            factor: Factor for IQR method (default 1.5)
            
        Returns:
            DataFrame with outliers removed
        """
        df = data.copy()
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        initial_shape = df.shape
        
        if method == 'iqr':
            for col in numeric_cols:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - factor * IQR
                upper_bound = Q3 + factor * IQR
                df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
        elif method == 'zscore':
            from scipy import stats
            z_scores = np.abs(stats.zscore(df[numeric_cols]))
            df = df[(z_scores < 3).all(axis=1)]
        
        removed = initial_shape[0] - df.shape[0]
        logger.info(f"Removed {removed} outliers. Shape: {df.shape}")
        self.cleaned_data = df
        return df
    
    def normalize_data(self, data, method='standard'):
        """
        Normalize data
        
        Args:
            data: Input DataFrame
            method: 'standard', 'minmax', or 'robust'
            
        Returns:
            Normalized DataFrame
        """
        from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
        
        df = data.copy()
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        if method == 'standard':
            scaler = StandardScaler()
        elif method == 'minmax':
            scaler = MinMaxScaler()
        elif method == 'robust':
            scaler = RobustScaler()
        else:
            logger.warning(f"Unknown method: {method}. Using standard scaler.")
            scaler = StandardScaler()
        
        df[numeric_cols] = scaler.fit_transform(df[numeric_cols])
        logger.info(f"Data normalized using {method} method")
        self.cleaned_data = df
        return df
    
    def encode_categorical(self, data, method='onehot'):
        """
        Encode categorical variables
        
        Args:
            data: Input DataFrame
            method: 'onehot' or 'label'
            
        Returns:
            DataFrame with encoded categorical variables
        """
        df = data.copy()
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        if len(categorical_cols) == 0:
            logger.info("No categorical columns to encode")
            return df
        
        if method == 'onehot':
            df = pd.get_dummies(df, columns=categorical_cols, prefix=categorical_cols)
        elif method == 'label':
            from sklearn.preprocessing import LabelEncoder
            le = LabelEncoder()
            for col in categorical_cols:
                df[col] = le.fit_transform(df[col])
        
        logger.info(f"Encoded categorical columns: {categorical_cols.tolist()}")
        self.cleaned_data = df
        return df
    
    def clean(self, data, steps=None):
        """
        Apply all cleaning steps
        
        Args:
            data: Input DataFrame
            steps: List of cleaning steps to apply
            
        Returns:
            Cleaned DataFrame
        """
        if steps is None:
            steps = ['missing', 'outliers', 'normalize']
        
        df = data.copy()
        
        if 'missing' in steps:
            df = self.remove_missing_values(df)
        if 'outliers' in steps:
            df = self.remove_outliers(df)
        if 'normalize' in steps:
            df = self.normalize_data(df)
        if 'encode' in steps:
            df = self.encode_categorical(df)
        
        self.cleaned_data = df
        return df
    
    def get_cleaned_data(self):
        """Get cleaned data"""
        return self.cleaned_data

