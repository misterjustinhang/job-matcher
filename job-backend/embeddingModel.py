import hashlib
from typing import Any, Callable

from psycopg2.extras import RealDictCursor

from database import get_db_connection
from interfaces import EmbeddingGenerator, JobRepository

DEFAULT_MODEL_NAME = "all-MiniLM-L6-v2"


class SentenceTransformerEmbeddingGenerator(EmbeddingGenerator):
    def __init__(self, model_name: str = DEFAULT_MODEL_NAME, model: Any = None):
        self.model_name = model_name
        self._model = model

    def _get_model(self) -> Any:
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed(self, text: str) -> list[float]:
        if not text or not text.strip():
            raise ValueError("Cannot generate embedding from empty text.")

        model = self._get_model()
        embedding = model.encode(text, normalize_embeddings=True)
        return embedding.tolist()


def create_job_text(job: dict[str, Any]) -> str:
    title = job.get("job_title", "")
    city = job.get("job_city", "")
    state = job.get("job_state", "")
    country = job.get("job_country", "")
    description = job.get("job_description", "")

    location_parts = [part for part in [city, state, country] if part]
    location_str = ", ".join(location_parts) if location_parts else job.get("job_location", "")

    return "\n".join([
        f"Job Title: {title}",
        f"Location: {location_str}",
        f"Description: {description}",
    ]).strip()


def create_content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class PgVectorJobRepository(JobRepository):
    def __init__(self, connection_factory: Callable[[], Any] = get_db_connection):
        self._connection_factory = connection_factory

    def save_jobs(self, jobs: list[dict[str, Any]], embedding_generator: EmbeddingGenerator) -> int:
        if not jobs:
            print("No jobs to save.")
            return 0

        if not isinstance(jobs, list):
            raise TypeError("Expected jobs to be a list.")

        seen_hashes: set[str] = set()
        unique_batch: list[tuple[dict[str, Any], str, str, str]] = []

        for job in jobs:
            if not isinstance(job, dict):
                continue

            job_id = job.get("job_id")
            title = job.get("job_title")
            description = job.get("job_description")

            if not job_id or not title or not description:
                continue

            embedding_text = create_job_text(job)
            content_hash = create_content_hash(embedding_text)

            if content_hash not in seen_hashes:
                seen_hashes.add(content_hash)
                city = job.get("job_city")
                state = job.get("job_state")
                country = job.get("job_country")
                location = ", ".join(v for v in [city, state, country] if v)
                unique_batch.append((job, embedding_text, content_hash, location))

        conn = self._connection_factory()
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
            for job, embedding_text, content_hash, location in unique_batch:
                embedding = embedding_generator.embed(embedding_text)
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
                        job.get("job_city"),
                        job.get("job_state"),
                        job.get("job_country"),
                        location,
                        job.get("job_min_salary"),
                        job.get("job_max_salary"),
                        job.get("job_salary_currency"),
                        job.get("job_salary_period"),
                        job.get("job_apply_link"),
                        job.get("job_google_link"),
                        job.get("job_posted_at_datetime_utc"),
                        embedding,
                        content_hash,
                    ),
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

    def search_matching_jobs(
        self,
        query_text: str,
        embedding_generator: EmbeddingGenerator,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        if not query_text or not query_text.strip():
            raise ValueError("Resume text cannot be empty.")

        resume_vector = embedding_generator.embed(query_text)
        vector_str = "[" + ",".join(map(str, resume_vector)) + "]"

        conn = self._connection_factory()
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
            cursor.execute(query, (vector_str, vector_str, limit))
            results = cursor.fetchall()

            matched_jobs: list[dict[str, Any]] = []
            for row in results:
                job_dict = dict(row)
                similarity = job_dict.pop("similarity", 0.0)
                job_dict["match_score"] = round(float(similarity) * 100, 1)
                matched_jobs.append(job_dict)

            return matched_jobs
        finally:
            cursor.close()
            conn.close()