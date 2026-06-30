import os
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from services.embedding import get_embedding
from database.supabase import add_user, add_face, add_embedding, search_face

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'image' not in request.files:
        return jsonify({"status": "error", "message": "No image file provided"}), 400
    if 'name' not in request.form:
        return jsonify({"status": "error", "message": "No name provided"}), 400

    image = request.files['image']
    name = request.form['name']
    
    if image.filename == '':
        return jsonify({"status": "error", "message": "No selected file"}), 400

    filename = secure_filename(image.filename)
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    try:
        # Save image locally
        image.save(path)
        
        # Read bytes for Supabase upload
        with open(path, "rb") as f:
            file_bytes = f.read()
            
        # Upload to Supabase Storage
        from database.supabase import upload_image_to_storage
        public_url = upload_image_to_storage(file_bytes, filename)
        
        # Generate embedding
        embedding = get_embedding(path)
        if embedding is None:
            return jsonify({"status": "error", "message": "No face detected in the image"}), 400
            
        # Store in database
        user_id = add_user(name)
        face_id = add_face(user_id, public_url)
        add_embedding(face_id, embedding)
        
        return jsonify({"status": "success", "message": f"Successfully enrolled {name}"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/search', methods=['POST'])
def search():
    if 'image' not in request.files:
        return jsonify({"status": "error", "message": "No image file provided"}), 400
        
    image = request.files['image']
    if image.filename == '':
        return jsonify({"status": "error", "message": "No selected file"}), 400
        
    try:
        # Generate embedding directly from stream
        embedding = get_embedding(image)
        if embedding is None:
            return jsonify({"status": "error", "message": "No face detected in the image"}), 400
            
        # Vector similarity search (threshold 0.5)
        results = search_face(embedding, threshold=0.5, limit=5)
        
        if not results:
            return jsonify({"status": "success", "message": "No match found", "data": []})
            
        return jsonify({
            "status": "success", 
            "message": "Match found", 
            "data": results
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=500)
