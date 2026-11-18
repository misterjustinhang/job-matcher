-- Enable the pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create the jobs table matching the lean 21-column schema
CREATE TABLE IF NOT EXISTS jobs (
    job_id TEXT PRIMARY KEY,
    employer_name TEXT,
    employer_website TEXT,
    job_publisher TEXT,
    job_title TEXT NOT NULL,
    job_description TEXT NOT NULL,
    job_employment_type TEXT,
    job_is_remote BOOLEAN DEFAULT FALSE,
    job_city TEXT,
    job_state TEXT,
    job_country TEXT,
    job_location TEXT,
    job_min_salary NUMERIC,
    job_max_salary NUMERIC,
    job_salary_currency TEXT,
    job_salary_period TEXT,
    job_apply_link TEXT,
    job_google_link TEXT,
    job_posted_at TIMESTAMP WITH TIME ZONE,
    embedding vector(384),
    embedding_hash TEXT UNIQUE,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create HNSW index for fast cosine similarity search
CREATE INDEX IF NOT EXISTS jobs_embedding_hnsw_idx
ON jobs USING hnsw (embedding vector_cosine_ops);
