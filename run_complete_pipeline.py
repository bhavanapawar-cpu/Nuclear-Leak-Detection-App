"""
Master script to run the complete end-to-end pipeline
Runs: Data Generation → Preprocessing → Data Mining
"""
import subprocess
import sys
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def run_script(script_name, description):
    """Run a Python script and handle errors"""
    logger.info(f"\n{'='*60}")
    logger.info(f"Running: {description}")
    logger.info(f"Script: {script_name}")
    logger.info('='*60)
    
    try:
        result = subprocess.run(
            [sys.executable, script_name],
            check=True,
            capture_output=False
        )
        logger.info(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"✗ {description} failed with error: {e}")
        return False
    except FileNotFoundError:
        logger.error(f"✗ Script not found: {script_name}")
        return False


def main():
    """Run the complete pipeline"""
    logger.info("="*60)
    logger.info("NUCLEAR LEAK DETECTION - COMPLETE PIPELINE")
    logger.info("="*60)
    
    scripts = [
        ("generate_dataset.py", "Synthetic Data Generation"),
        ("preprocess_transform.py", "Data Preprocessing & Transformation"),
        ("data_mining_pipeline.py", "Data Mining Pipeline"),
    ]
    
    success = True
    for script, description in scripts:
        if not run_script(script, description):
            success = False
            logger.error(f"Pipeline stopped at: {description}")
            break
    
    if success:
        logger.info("\n" + "="*60)
        logger.info("✓ COMPLETE PIPELINE FINISHED SUCCESSFULLY")
        logger.info("="*60)
        logger.info("\nResults are available in:")
        logger.info("  - data/raw/ → Raw sensor data and events")
        logger.info("  - data/processed/ → Processed data and models")
        logger.info("  - results/mining_results/ → All visualizations and metrics")
        logger.info("  - data/models/ → Trained ML models")
    else:
        logger.error("\n" + "="*60)
        logger.error("✗ PIPELINE FAILED")
        logger.error("="*60)
        sys.exit(1)


if __name__ == "__main__":
    main()

