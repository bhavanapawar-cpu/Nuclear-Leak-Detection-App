"""
Data loading utilities for nuclear plant sensor data
"""
import pandas as pd
import numpy as np
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """Load and manage nuclear plant sensor data"""
    
    def __init__(self, data_path=None):
        """
        Initialize DataLoader
        
        Args:
            data_path: Path to data directory
        """
        self.data_path = Path(data_path) if data_path else Path(__file__).parent.parent.parent / "data" / "raw"
        self.data = None
        
    def load_csv(self, filename):
        """
        Load data from CSV file
        
        Args:
            filename: Name of CSV file
            
        Returns:
            DataFrame with loaded data
        """
        filepath = self.data_path / filename
        try:
            self.data = pd.read_csv(filepath)
            logger.info(f"Loaded data from {filepath}: {self.data.shape}")
            return self.data
        except FileNotFoundError:
            logger.error(f"File not found: {filepath}")
            raise
        except Exception as e:
            logger.error(f"Error loading file {filepath}: {str(e)}")
            raise
    
    def load_excel(self, filename, sheet_name=0):
        """
        Load data from Excel file
        
        Args:
            filename: Name of Excel file
            sheet_name: Sheet name or index
            
        Returns:
            DataFrame with loaded data
        """
        filepath = self.data_path / filename
        try:
            self.data = pd.read_excel(filepath, sheet_name=sheet_name)
            logger.info(f"Loaded data from {filepath}: {self.data.shape}")
            return self.data
        except FileNotFoundError:
            logger.error(f"File not found: {filepath}")
            raise
        except Exception as e:
            logger.error(f"Error loading file {filepath}: {str(e)}")
            raise
    
    def generate_sample_data(self, n_samples=1000, n_features=10, leak_probability=0.1):
        """
        Generate sample nuclear plant sensor data for testing
        
        Args:
            n_samples: Number of samples to generate
            n_features: Number of sensor features
            leak_probability: Probability of leak occurrence
            
        Returns:
            DataFrame with generated data
        """
        np.random.seed(42)
        
        # Generate base sensor readings
        data = {}
        
        # Temperature sensor (0-500°C)
        data['temperature'] = np.random.normal(250, 50, n_samples)
        data['temperature'] = np.clip(data['temperature'], 0, 500)
        
        # Pressure sensor (0-100 bar)
        data['pressure'] = np.random.normal(50, 15, n_samples)
        data['pressure'] = np.clip(data['pressure'], 0, 100)
        
        # Radiation sensor (0-1000 mSv)
        data['radiation'] = np.random.gamma(2, 50, n_samples)
        data['radiation'] = np.clip(data['radiation'], 0, 1000)
        
        # Flow rate sensor (0-100 L/min)
        data['flow_rate'] = np.random.normal(50, 10, n_samples)
        data['flow_rate'] = np.clip(data['flow_rate'], 0, 100)
        
        # Vibration sensor (0-50 mm/s)
        data['vibration'] = np.random.exponential(5, n_samples)
        data['vibration'] = np.clip(data['vibration'], 0, 50)
        
        # Additional sensors
        for i in range(n_features - 5):
            data[f'sensor_{i+6}'] = np.random.normal(0, 1, n_samples)
        
        # Generate leak labels
        leak_indices = np.random.choice(n_samples, int(n_samples * leak_probability), replace=False)
        data['leak_detected'] = [0] * n_samples
        
        # Add anomalies for leak cases
        for idx in leak_indices:
            data['leak_detected'][idx] = 1
            # Increase radiation and temperature during leaks
            data['radiation'][idx] *= np.random.uniform(1.5, 3.0)
            data['temperature'][idx] *= np.random.uniform(1.1, 1.3)
            data['pressure'][idx] *= np.random.uniform(0.7, 0.9)  # Pressure drops
        
        # Add timestamp
        data['timestamp'] = pd.date_range(start='2024-01-01', periods=n_samples, freq='H')
        
        self.data = pd.DataFrame(data)
        logger.info(f"Generated sample data: {self.data.shape}")
        return self.data
    
    def save_data(self, filename, data=None):
        """
        Save data to CSV file
        
        Args:
            filename: Output filename
            data: DataFrame to save (uses self.data if None)
        """
        if data is None:
            data = self.data
        
        if data is None:
            logger.error("No data to save")
            return
        
        output_path = self.data_path.parent / "processed" / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        data.to_csv(output_path, index=False)
        logger.info(f"Saved data to {output_path}")
    
    def get_data(self):
        """Get loaded data"""
        return self.data

