import os
from typing import Any

import requests
from dotenv import load_dotenv

from interfaces import JobFetcher

load_dotenv()


class JSearchJobFetcher(JobFetcher):
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = "https://jsearch.p.rapidapi.com/search-v2",
        num_pages: int = 5,
        timeout: int = 30,
    ):
        self.api_key = api_key if api_key is not None else os.getenv("RAPID_API_KEY")
        self.base_url = base_url
        self.num_pages = num_pages
        self.timeout = timeout

    def fetch_jobs(self, query: str, location: str = "United States") -> list[dict[str, Any]]:
        if not self.api_key:
            print("ERROR: RAPID_API_KEY is missing.")
            return []

        full_query = f"{query} in {location}"
        querystring = {
            "query": full_query,
            "page": "1",
            "num_pages": str(self.num_pages),
            "country": "us",
        }
        headers = {
            "x-rapidapi-host": "jsearch.p.rapidapi.com",
            "x-rapidapi-key": self.api_key,
        }

        try:
            response = requests.get(
                self.base_url,
                headers=headers,
                params=querystring,
                timeout=self.timeout,
            )
            response.raise_for_status()
            response_data = response.json()

            data = response_data.get("data", {})
            if not isinstance(data, dict):
                print("Unexpected JSearch data structure:", type(data))
                return []

            jobs = data.get("jobs", [])
            if not isinstance(jobs, list):
                print("JSearch jobs field is not a list.")
                return []

            valid_jobs = [job for job in jobs if isinstance(job, dict) and job.get("job_id")]
            print(f"Successfully fetched {len(valid_jobs)} jobs from JSearch.")
            return valid_jobs

        except requests.exceptions.HTTPError as e:
            print(f"JSearch HTTP error: {e}")
            return []
        except requests.exceptions.RequestException as e:
            print(f"JSearch request error: {e}")
            return []
        except ValueError as e:
            print(f"JSearch JSON parsing error: {e}")
            return []