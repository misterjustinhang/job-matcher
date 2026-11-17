import hashlib
from sentence_transformers import SentenceTransformer
from psycopg2.extras import Json

from database import get_db_connection

MODEL_NAME = "all-MiniLM-L6-v2"

# Load model 
model = SentenceTransformer(MODEL_NAME)


def generate_embedding(text: str) -> list[float]:
    if not text or not text.strip():
        raise ValueError("Cannot generate embedding from empty text.")

    embedding = model.encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()


def create_job_text(job: dict) -> str:
    # Combine relevant job information into one string to generate vectors with.
    title = job.get('job_title', '')
    city = job.get('job_city', '')
    state = job.get('job_state', '')
    country = job.get('job_country', '')
    description = job.get('job_description', '')

    # Build a clean location string if available
    location_parts = [part for part in [city, state, country] if part]
    location_str = ", ".join(location_parts) if location_parts else job.get('job_location', '')

    return "\n".join([ # return text in a organized manner
        f"Job Title: {title}",
        f"Location: {location_str}",
        f"Description: {description}"
    ]).strip()


# Create hash to prevent unnecessary database updates (does not stop generating more of the same vectors tho)
def create_content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def save_jobs_to_db(jobs_list: list[dict]):
    if not jobs_list:
        print("No jobs to save.")
        return 0

    if not isinstance(jobs_list, list):
        raise TypeError("Expected jobs_list to be a list.")

    # Deduplicate the incoming batch by content hash / job_id first
    seen_hashes = set() # will ensure that jobs from API call are unique
    unique_batch = []
    
    for job in jobs_list:
        if not isinstance(job, dict):
            continue
            
        job_id = job.get("job_id")
        title = job.get("job_title")
        description = job.get("job_description")

        if not job_id or not title or not description:
            continue

        # Generate the hash to catch duplicates from the current API call
        embedding_text = create_job_text(job)
        content_hash = create_content_hash(embedding_text)

        if content_hash not in seen_hashes:
            seen_hashes.add(content_hash)
            # Store the pre-calculated hash and text on the job dict to avoid recalculating
            job["_computed_hash"] = content_hash
            job["_computed_text"] = embedding_text
            unique_batch.append(job)

    conn = get_db_connection()
    cursor = conn.cursor()

    insert_query = """
        INSERT INTO jobs (
            job_id, employer_name, employer_website, job_publisher, 
            job_title, job_description, job_employment_type,
            job_is_remote, job_city, job_state, job_country, job_location,
            job_min_salary, job_max_salary, job_salary_currency, job_salary_period,
            job_apply_link, job_google_link, job_posted_at, embedding,
            embedding_hash
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
        ON CONFLICT (embedding_hash)
        DO UPDATE SET
            job_id = EXCLUDED.job_id,
            employer_name = EXCLUDED.employer_name,
            job_title = EXCLUDED.job_title,
            job_description = EXCLUDED.job_description,
            job_location = EXCLUDED.job_location,
            job_apply_link = EXCLUDED.job_apply_link,
            embedding = EXCLUDED.embedding,
            updated_at = NOW();
    """

    saved_count = 0

    try:
        for job in unique_batch:
            embedding_text = create_job_text(job)
            content_hash = create_content_hash(embedding_text)
            embedding = generate_embedding(embedding_text)

            city = job.get("job_city")
            state = job.get("job_state")
            country = job.get("job_country")
            location = ", ".join(v for v in [city, state, country] if v)

            cursor.execute(
                insert_query,
                (
                    job.get("job_id"),
                    job.get("employer_name"),
                    job.get("employer_website"),
                    job.get("job_publisher"),
                    job.get("job_title"),
                    job.get("job_description"),
                    job.get("job_employment_type"),
                    job.get("job_is_remote", False),
                    city,
                    state,
                    country,
                    location,
                    job.get("job_min_salary"),
                    job.get("job_max_salary"),
                    job.get("job_salary_currency"),
                    job.get("job_salary_period"),
                    job.get("job_apply_link"),
                    job.get("job_google_link"),
                    job.get("job_posted_at_datetime_utc"),
                    embedding,
                    content_hash
                )
            )
            saved_count += cursor.rowcount

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    print(f"Successfully inserted or updated {saved_count} unique jobs.")
    return saved_count


from psycopg2.extras import RealDictCursor

def search_matching_jobs(resume_text: str, limit: int = 5):
    """
    Generates a resume embedding and searches PostgreSQL
    using pgvector cosine distance, returning all fields required by the frontend.
    """
    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    # Generate the resume embedding
    resume_vector = generate_embedding(resume_text)

    # Convert Python list into PostgreSQL vector format
    vector_str = "[" + ",".join(map(str, resume_vector)) + "]"

    conn = get_db_connection()
    # Use RealDictCursor so rows are returned as dictionaries automatically
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    try:
        query = """
            SELECT
                job_id,
                job_title,
                employer_name,
                job_description,
                job_location,
                job_publisher,
                job_min_salary,
                job_max_salary,
                job_salary_currency,
                job_salary_period,
                job_apply_link,
                1 - (embedding <=> %s::vector) AS similarity
            FROM jobs
            WHERE embedding IS NOT NULL
            ORDER BY embedding <=> %s::vector ASC
            LIMIT %s;
        """

        cursor.execute(
            query,
            (vector_str, vector_str, limit)
        )

        results = cursor.fetchall()
        matched_jobs = []

        for row in results:
            job_dict = dict(row)
            # Convert similarity decimal to a 0-100 percentage score
            similarity = job_dict.pop("similarity", 0.0)
            job_dict["match_score"] = round(float(similarity) * 100, 1)
            matched_jobs.append(job_dict)

        return matched_jobs

    finally:
        cursor.close()
        conn.close()
