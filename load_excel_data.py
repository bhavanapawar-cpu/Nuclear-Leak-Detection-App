"""
Script to load and convert Excel data to the format expected by the pipeline
"""
import pandas as pd
import numpy as np
from pathlib import Path
import logging
from config import RAW_DATA_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_excel_data(excel_file="nuclear_coolant_dataset.xlsx"):
    """
    Load data from Excel file and convert to expected format
    
    Args:
        excel_file: Path to Excel file
    """
    excel_path = Path(__file__).parent / excel_file
    
    if not excel_path.exists():
        logger.error(f"Excel file not found: {excel_path}")
        return None, None
    
    logger.info(f"Loading data from {excel_path}")
    
    try:
        # Try to read Excel file
        # First, check what sheets are available
        xl_file = pd.ExcelFile(excel_path)
        logger.info(f"Available sheets: {xl_file.sheet_names}")
        
        # Load the first sheet (or specify sheet name)
        df = pd.read_excel(excel_path, sheet_name=0)
        logger.info(f"Loaded data: {df.shape}")
        logger.info(f"Columns: {df.columns.tolist()}")
        
        # Display first few rows
        print("\nFirst 5 rows:")
        print(df.head())
        
        print("\nData types:")
        print(df.dtypes)
        
        print("\nMissing values:")
        print(df.isnull().sum())
        
        # Check if timestamp column exists
        timestamp_cols = [col for col in df.columns if 'time' in col.lower() or 'date' in col.lower()]
        if timestamp_cols:
            logger.info(f"Found timestamp columns: {timestamp_cols}")
        else:
            logger.warning("No timestamp column found. Creating one...")
            # Create timestamp if not present
            df['timestamp'] = pd.date_range(start='2024-01-01', periods=len(df), freq='1min')
        
        # Check for leak/risk columns
        leak_cols = [col for col in df.columns if 'leak' in col.lower() or 'risk' in col.lower()]
        if leak_cols:
            logger.info(f"Found leak/risk columns: {leak_cols}")
        else:
            logger.warning("No leak/risk columns found. You may need to create them.")
        
        # Save as CSV for the pipeline
        output_file = RAW_DATA_DIR / "nuclear_sensors_raw.csv"
        df.to_csv(output_file, index=False)
        logger.info(f"Saved data to {output_file}")
        
        # Try to create events table if possible
        events_df = None
        if len(xl_file.sheet_names) > 1:
            # Check if there's an events sheet
            for sheet in xl_file.sheet_names:
                if 'event' in sheet.lower() or 'leak' in sheet.lower():
                    events_df = pd.read_excel(excel_path, sheet_name=sheet)
                    events_file = RAW_DATA_DIR / "nuclear_events_table.csv"
                    events_df.to_csv(events_file, index=False)
                    logger.info(f"Loaded events from sheet '{sheet}' and saved to {events_file}")
                    break
        
        return df, events_df
        
    except Exception as e:
        logger.error(f"Error loading Excel file: {str(e)}")
        import traceback
        traceback.print_exc()
        return None, None


if __name__ == "__main__":
    print("="*60)
    print("Loading Excel Data")
    print("="*60)
    
    df, events_df = load_excel_data()
    
    if df is not None:
        print("\n" + "="*60)
        print("Data loaded successfully!")
        print("="*60)
        print(f"\nShape: {df.shape}")
        print(f"\nColumns: {len(df.columns)}")
        print(f"\nYou can now run: python preprocess_transform.py")
    else:
        print("\nFailed to load data. Please check the Excel file.")

