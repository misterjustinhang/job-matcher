import os
import requests
from dotenv import load_dotenv

load_dotenv()

def fetch_jobs_from_jsearch(query: str, location: str = "United States"):
    url = "https://jsearch.p.rapidapi.com/search-v2"

    rapid_api_key = os.getenv("RAPID_API_KEY")

    if not rapid_api_key:
        print("ERROR: RAPID_API_KEY is missing.")
        return []

    full_query = f"{query} in {location}" # constructed from what is given in main.py

    querystring = {
        "query": full_query,
        "page": "1",
        "num_pages": 5, # Get 50 jobs
        "country": "us"
    }

    headers = {
        "x-rapidapi-host": "jsearch.p.rapidapi.com",
        "x-rapidapi-key": rapid_api_key
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            params=querystring,
            timeout=30
        )

        response.raise_for_status()

        response_data = response.json()

        # Extract nested jobs array
        data = response_data.get("data", {})

        if not isinstance(data, dict):
            print("Unexpected JSearch data structure:", type(data))
            return []

        jobs = data.get("jobs", [])

        if not isinstance(jobs, list):
            print("JSearch jobs field is not a list.")
            return []

        # Keep valid job dictionaries
        jobs = [
            job for job in jobs
            if isinstance(job, dict) and job.get("job_id")
        ]

        print(f"Successfully fetched {len(jobs)} jobs from JSearch.")

        return jobs

    except requests.exceptions.HTTPError as e:
        print(f"JSearch HTTP error: {e}")
        print(response.text)
        return []

    except requests.exceptions.RequestException as e:
        print(f"JSearch request error: {e}")
        return []

    except ValueError as e:
        print(f"JSearch JSON parsing error: {e}")
        return []

