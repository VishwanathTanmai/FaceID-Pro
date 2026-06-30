-- Enable the pgvector extension to work with embedding vectors
CREATE EXTENSION IF NOT EXISTS vector;

-- Table to store user identities
CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table to link user identities to their uploaded face images
CREATE TABLE IF NOT EXISTS faces (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(id) ON DELETE CASCADE,
    image_path VARCHAR(500) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table to store face embeddings
CREATE TABLE IF NOT EXISTS face_embeddings (
    id BIGSERIAL PRIMARY KEY,
    face_id BIGINT REFERENCES faces(id) ON DELETE CASCADE,
    embedding VECTOR(512),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Function to search for a matching face using Cosine Similarity
-- Cosine distance in pgvector is denoted by <=>
-- similarity = 1 - distance
CREATE OR REPLACE FUNCTION match_faces(query_embedding VECTOR(512), match_threshold FLOAT, match_count INT)
RETURNS TABLE (
    user_name VARCHAR,
    similarity FLOAT
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        u.name AS user_name,
        1 - (fe.embedding <=> query_embedding) AS similarity
    FROM
        face_embeddings fe
    JOIN
        faces f ON fe.face_id = f.id
    JOIN
        users u ON f.user_id = u.id
    WHERE
        1 - (fe.embedding <=> query_embedding) > match_threshold
    ORDER BY
        fe.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;
