"""Print new jobs at your target companies with the hosted Company Jobs Tracker.

The first run for a company returns everything. Later runs return only new postings.
Usage:  export APIFY_TOKEN=apify_api_...
        python run_on_apify.py
"""
from apify_run import run_actor

ACTOR = "kelpline~company-jobs-tracker"

RUN_INPUT = {
    # Careers page URLs, or the short form "system:company".
    "companies": [
        "https://boards.greenhouse.io/stripe",
        "https://jobs.lever.co/palantir",
        "https://jobs.ashbyhq.com/ramp",
    ],
    "onlyNewSinceLastRun": True,
    "keywords": ["data", "analytics"],  # title or department contains any of these
    "includeDescription": False,
    "maxJobsPerCompany": 50,
}


def main():
    for job in run_actor(ACTOR, RUN_INPUT, max_charge_usd=1.00):
        salary = (job.get("salary") or {}).get("text") or ""
        print(job["company"], "|", job["title"], "|", job["location"], "|", salary, "|", job["url"])


if __name__ == "__main__":
    main()
