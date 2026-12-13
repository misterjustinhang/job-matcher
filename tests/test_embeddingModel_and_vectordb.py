from unittest.mock import MagicMock
import pytest

from embeddingModel import (
    PgVectorJobRepository,
    SentenceTransformerEmbeddingGenerator,
    create_content_hash,
    create_job_text,
)
from tests.conftest import FakeEmbeddingGenerator


def test_create_job_text_formats_fields():
    job = {
        "job_title": "ML Engineer",
        "job_city": "Austin",
        "job_state": "TX",
        "job_country": "US",
        "job_description": "Build ranking models",
    }
    text = create_job_text(job)
    assert "Job Title: ML Engineer" in text
    assert "Location: Austin, TX, US" in text
    assert "Description: Build ranking models" in text


def test_create_content_hash_is_deterministic():
    h1 = create_content_hash("Software Engineer")
    h2 = create_content_hash("Software Engineer")
    h3 = create_content_hash("Data Engineer")
    assert h1 == h2
    assert h1 != h3


def test_embedding_generator_rejects_empty_text():
    fake_model = MagicMock()
    gen = SentenceTransformerEmbeddingGenerator(model=fake_model)
    with pytest.raises(ValueError):
        gen.embed("   ")
    fake_model.encode.assert_not_called()


def test_embedding_generator_uses_injected_model():
    vec_obj = MagicMock()
    vec_obj.tolist.return_value = [0.5, 0.5]
    fake_model = MagicMock()
    fake_model.encode.return_value = vec_obj

    gen = SentenceTransformerEmbeddingGenerator(model=fake_model)
    result = gen.embed("Python developer")

    assert result == [0.5, 0.5]
    fake_model.encode.assert_called_once_with("Python developer", normalize_embeddings=True)


def test_pgvector_repository_save_jobs_commits_and_closes(sample_jobs):
    cursor = MagicMock()
    cursor.rowcount = 1
    conn = MagicMock()
    conn.cursor.return_value = cursor

    repo = PgVectorJobRepository(connection_factory=lambda: conn)
    embedder = FakeEmbeddingGenerator(vector=[0.1, 0.2])

    saved = repo.save_jobs(sample_jobs, embedder)

    assert saved == 2
    assert cursor.execute.call_count == 2
    conn.commit.assert_called_once()
    cursor.close.assert_called_once()
    conn.close.assert_called_once()


def test_pgvector_repository_search_formats_match_score():
    cursor = MagicMock()
    cursor.fetchall.return_value = [
        {
            "job_id": "job-1",
            "job_title": "Backend Engineer",
            "employer_name": "Acme",
            "job_description": "Python",
            "job_location": "Remote",
            "job_publisher": "LinkedIn",
            "job_min_salary": 90000,
            "job_max_salary": 110000,
            "job_salary_currency": "USD",
            "job_salary_period": "YEAR",
            "job_apply_link": "https://example.com",
            "similarity": 0.8765,
        }
    ]
    conn = MagicMock()
    conn.cursor.return_value = cursor

    repo = PgVectorJobRepository(connection_factory=lambda: conn)
    embedder = FakeEmbeddingGenerator(vector=[0.25, 0.75])

    matches = repo.search_matching_jobs("Python backend resume", embedder, limit=3)

    assert len(matches) == 1
    assert matches[0]["match_score"] == 87.6 or matches[0]["match_score"] == 87.7
    assert "similarity" not in matches[0]