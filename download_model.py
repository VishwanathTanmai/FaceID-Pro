import os
import urllib.request
import zipfile
import shutil
import time

def download_and_extract(url, target_dir, retries=3):
    os.makedirs(target_dir, exist_ok=True)
    zip_path = os.path.join(target_dir, 'buffalo_l.zip')
    extract_dir = os.path.join(target_dir, 'buffalo_l')

    # Remove corrupted files if they exist
    if os.path.exists(zip_path):
        os.remove(zip_path)
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)

    print(f"Downloading {url} to {zip_path}")
    
    for attempt in range(retries):
        try:
            urllib.request.urlretrieve(url, zip_path)
            print("Download complete. Extracting...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            print("Extraction successful.")
            return True
        except zipfile.BadZipFile as e:
            print(f"Attempt {attempt + 1} failed with BadZipFile: {e}")
            if os.path.exists(zip_path):
                os.remove(zip_path)
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            time.sleep(2)
            
    print("All attempts failed.")
    return False

if __name__ == "__main__":
    home_dir = os.path.expanduser("~")
    models_dir = os.path.join(home_dir, ".insightface", "models")
    url = "https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip"
    
    success = download_and_extract(url, models_dir)
    if success:
        print("Model downloaded and extracted successfully. You can now run the app.")
    else:
        print("Could not download the model automatically. You may need to download it manually.")
