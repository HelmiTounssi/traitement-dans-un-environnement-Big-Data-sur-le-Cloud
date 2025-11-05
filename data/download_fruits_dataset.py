import os
import subprocess

# Ensure kaggle is installed
try:
    import kaggle
except ImportError:
    print("Kaggle API client not found. Installing...")
    subprocess.check_call(['pip', 'install', 'kaggle'])
    import kaggle

# Set the dataset identifier
dataset_identifier = "moltean/fruits"
download_path = "data/" # Current directory is the project root, so 'data/' is correct

print(f"Attempting to download dataset: {dataset_identifier} to {download_path}")

try:
    # Authenticate using environment variables or kaggle.json
    # Make sure your kaggle.json is in ~/.kaggle/ (Linux/macOS) or C:\Users\<Windows-username>\.kaggle\ (Windows)
    # Or set KAGGLE_USERNAME and KAGGLE_KEY environment variables.
    
    # Download the dataset
    kaggle.api.dataset_download_files(dataset_identifier, path=download_path, unzip=True)
    print(f"Dataset '{dataset_identifier}' downloaded and unzipped successfully to '{download_path}'.")
except Exception as e:
    print(f"Error downloading dataset: {e}")
    print("Please ensure you have configured your Kaggle API credentials.")
    print("You can do this by placing your kaggle.json file in the correct directory:")
    print("  - Linux/macOS: ~/.kaggle/")
    print("  - Windows: C:\\Users\\<Your-Windows-Username>\\.kaggle\\")
    print("Or by setting KAGGLE_USERNAME and KAGGLE_KEY environment variables.")
