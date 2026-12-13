from unittest.mock import MagicMock, patch
import requests

from jobCall import JSearchJobFetcher


def test_fetch_jobs_missing_api_key_returns_empty():
    fetcher = JSearchJobFetcher(api_key="")
    assert fetcher.fetch_jobs("Software Engineer") == []


def test_fetch_jobs_success_filters_valid_jobs():
    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {
        "data": {
            "jobs": [
                {"job_id": "101", "job_title": "Backend Dev"},
                {"job_title": "Missing ID Job"},
                "not-a-dict",
            ]
        }
    }

    with patch("jobCall.requests.get", return_value=mock_response) as mock_get:
        fetcher = JSearchJobFetcher(api_key="test-key")
        jobs = fetcher.fetch_jobs("Python Developer", "United States")

    assert len(jobs) == 1
    assert jobs[0]["job_id"] == "101"
    assert mock_get.call_args.kwargs["params"]["query"] == "Python Developer in United States"


def test_fetch_jobs_http_error_returns_empty():
    mock_response = MagicMock()
    http_err = requests.exceptions.HTTPError("429 Too Many Requests", response=mock_response)
    mock_response.raise_for_status.side_effect = http_err

    with patch("jobCall.requests.get", return_value=mock_response):
        fetcher = JSearchJobFetcher(api_key="test-key")
        assert fetcher.fetch_jobs("Data Analyst") == []


def test_fetch_jobs_request_exception_returns_empty():
    with patch("jobCall.requests.get", side_effect=requests.exceptions.RequestException("Timeout")):
        fetcher = JSearchJobFetcher(api_key="test-key")
        assert fetcher.fetch_jobs("Data Analyst") == []


def test_fetch_jobs_unexpected_payload_returns_empty():
    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {"data": ["unexpected-list"]}

    with patch("jobCall.requests.get", return_value=mock_response):
        fetcher = JSearchJobFetcher(api_key="test-key")
        assert fetcher.fetch_jobs("Data Analyst") == []