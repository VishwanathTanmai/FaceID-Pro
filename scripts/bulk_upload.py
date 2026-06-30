import os
import sys

# Add parent directory to path so we can import services and database
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.embedding import get_embedding
from database.supabase import add_user, add_face, add_embedding

SAMPLE_DIR = r"c:\Users\VISHWANATH\Downloads\IIIT HYD\sample"

def process_directory(directory):
    if not os.path.exists(directory):
        print(f"Directory {directory} does not exist.")
        return

    count = 0
    for filename in os.listdir(directory):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            path = os.path.join(directory, filename)
            print(f"Processing {filename}...")
            
            # Using the filename as a dummy username, e.g., 'img_0001'
            name = os.path.splitext(filename)[0]
            
            try:
                embedding = get_embedding(path)
                if embedding is None:
                    print(f"  -> No face detected in {filename}. Skipping.")
                    continue
                
                # Upload to Supabase Storage
                from database.supabase import upload_image_to_storage
                with open(path, "rb") as f:
                    file_bytes = f.read()
                public_url = upload_image_to_storage(file_bytes, filename)
                
                # Insert into DB
                user_id = add_user(name)
                face_id = add_face(user_id, public_url)
                add_embedding(face_id, embedding)
                print(f"  -> Successfully enrolled {name}.")
                count += 1
                
            except Exception as e:
                print(f"  -> Error processing {filename}: {e}")

    print(f"\nCompleted! Enrolled {count} faces.")

if __name__ == "__main__":
    process_directory(SAMPLE_DIR)
