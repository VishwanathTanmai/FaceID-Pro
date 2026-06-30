import os
import psycopg2
from psycopg2.extras import RealDictCursor
import json
from dotenv import load_dotenv
from supabase import create_client, Client
import uuid

load_dotenv()

# Initialize Supabase client
supabase_url = os.environ.get("SUPABASE_REST_URL")
supabase_key = os.environ.get("SUPABASE_KEY")
supabase: Client = None
if supabase_url and supabase_key:
    supabase = create_client(supabase_url, supabase_key)

def get_db_connection():
    db_url = os.environ.get("SUPABASE_URL")
    if not db_url:
        raise ValueError("SUPABASE_URL environment variable is not set")
    
    conn = psycopg2.connect(db_url, cursor_factory=RealDictCursor)
    return conn

def execute_query(query, params=None, fetch=False):
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute(query, params)
            if fetch:
                result = cursor.fetchall()
            else:
                result = None
            conn.commit()
            return result
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Database error: {e}")
        raise e
    finally:
        if conn:
            conn.close()

def upload_image_to_storage(file_bytes, filename):
    if not supabase:
        raise Exception("Supabase client not initialized. Check REST URL and KEY.")
    
    # Generate a unique filename to prevent overwriting
    ext = os.path.splitext(filename)[1]
    unique_filename = f"{uuid.uuid4()}{ext}"
    
    # Upload to 'faces' bucket
    # The python client storage API uses 'content_type' via kwargs or directly.
    response = supabase.storage.from_("faces").upload(
        file=file_bytes,
        path=unique_filename,
        file_options={"content-type": "image/jpeg"}
    )
    
    # Get public URL
    public_url = supabase.storage.from_("faces").get_public_url(unique_filename)
    return public_url

def add_user(name):
    query = "INSERT INTO users (name) VALUES (%s) RETURNING id;"
    result = execute_query(query, (name,), fetch=True)
    return result[0]['id']

def add_face(user_id, image_url):
    query = "INSERT INTO faces (user_id, image_path) VALUES (%s, %s) RETURNING id;"
    result = execute_query(query, (user_id, image_url), fetch=True)
    return result[0]['id']

def add_embedding(face_id, embedding):
    query = "INSERT INTO face_embeddings (face_id, embedding) VALUES (%s, %s);"
    execute_query(query, (face_id, json.dumps(embedding)))

def search_face(embedding, threshold=0.6, limit=1):
    query = "SELECT * FROM match_faces(%s::vector, %s, %s);"
    return execute_query(query, (json.dumps(embedding), threshold, limit), fetch=True)
