import cv2
import numpy as np
from insightface.app import FaceAnalysis

# Initialize InsightFace model
# Note: 'buffalo_l' is the default model pack which provides 512-d embeddings
app = FaceAnalysis(name='buffalo_l')
# Use CPU (ctx_id=0) or GPU (ctx_id>0)
app.prepare(ctx_id=0, det_size=(640, 640))

def get_embedding(image_path_or_bytes):
    """
    Extracts face embedding from an image.
    Supports either a file path or a byte stream from Flask's request.files
    """
    try:
        if isinstance(image_path_or_bytes, str):
            # It's a file path
            img = cv2.imread(image_path_or_bytes)
            if img is None:
                raise ValueError(f"Could not read image at {image_path_or_bytes}")
        else:
            # It's a byte stream (from Flask upload)
            file_bytes = np.frombuffer(image_path_or_bytes.read(), np.uint8)
            img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        # InsightFace expects BGR image (OpenCV default)
        faces = app.get(img)

        if not faces:
            return None # No face detected

        # Return the embedding of the most prominent face (assuming one person per image for enrollment)
        # Sort faces by bounding box area to get the largest face
        faces = sorted(faces, key=lambda f: (f.bbox[2]-f.bbox[0]) * (f.bbox[3]-f.bbox[1]), reverse=True)
        return faces[0].embedding.tolist()

    except Exception as e:
        print(f"Error extracting embedding: {e}")
        return None
