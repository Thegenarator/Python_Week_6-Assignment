import requests
import os
import hashlib
from urllib.parse import urlparse
from werkzeug.utils import secure_filename

# Directory to save images
IMAGE_DIR = "Fetched_Images"

# Check if content is a duplicate (by comparing MD5 hashes)
def is_duplicate(content):
    hash_val = hashlib.md5(content).hexdigest()
    for existing_file in os.listdir(IMAGE_DIR):
        with open(os.path.join(IMAGE_DIR, existing_file), 'rb') as f:
            if hashlib.md5(f.read()).hexdigest() == hash_val:
                return True
    return False

# Main function to fetch images from a list of URLs
def fetch_images_from_urls(urls):
    os.makedirs(IMAGE_DIR, exist_ok=True)
    results = []

    for url in urls:
        url = url.strip()
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                results.append((url, f"✗ Not an image (Content-Type: {content_type})"))
                continue

            parsed_url = urlparse(url)
            filename = secure_filename(os.path.basename(parsed_url.path))
            if not filename:
                filename = "downloaded_image.jpg"

            if is_duplicate(response.content):
                results.append((url, "✗ Duplicate image — already exists"))
                continue

            filepath = os.path.join(IMAGE_DIR, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)

            results.append((url, f"✓ Downloaded and saved as {filename}"))

        except requests.exceptions.RequestException as e:
            results.append((url, f"✗ Connection error: {e}"))
        except Exception as e:
            results.append((url, f"✗ Error: {e}"))

    return results

# Example usage
if __name__ == "__main__":
    print("Welcome to the Ubuntu Image Fetcher")
    print("Paste multiple image URLs (separated by commas):")
    user_input = input("> ")
    url_list = user_input.split(',')

    results = fetch_images_from_urls(url_list)
    for url, message in results:
        print(f"{message} — {url}")
