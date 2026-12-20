"""Print jobs that are new since the last run, for a list of companies.

Reads the public job board feeds of Greenhouse, Lever and Ashby.
Usage:  python new_jobs.py
Needs:  pip install requests
"""
import json
import pathlib

import requests

COMPANIES = [
    ("greenhouse", "stripe"),
    ("lever", "palantir"),
    ("ashby", "ramp"),
]
FEEDS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{slug}/jobs",
    "lever": "https://api.lever.co/v0/postings/{slug}?mode=json",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{slug}",
}
STATE = pathlib.Path("seen_jobs.json")


def fetch_jobs(ats, slug):
    resp = requests.get(FEEDS[ats].format(slug=slug), timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if ats == "greenhouse":
        return [{"id": str(j["id"]), "title": j["title"],
                 "location": (j.get("location") or {}).get("name"),
                 "url": j["absolute_url"]} for j in data["jobs"]]
    if ats == "lever":
        return [{"id": j["id"], "title": j["text"],
                 "location": (j.get("categories") or {}).get("location"),
                 "url": j["hostedUrl"]} for j in data]
    return [{"id": j["id"], "title": j["title"], "location": j.get("location"),
             "url": j["jobUrl"]} for j in data["jobs"] if j.get("isListed", True)]


def main():
    seen = json.loads(STATE.read_text()) if STATE.exists() else {}
    for ats, slug in COMPANIES:
        key = f"{ats}:{slug}"
        try:
            jobs = fetch_jobs(ats, slug)
        except requests.RequestException as exc:
            print(f"{key}: failed ({exc}); keeping the old state")
            continue
        open_ids = {j["id"] for j in jobs}
        if key not in seen:
            print(f"{key}: first run, {len(jobs)} open jobs recorded")
        else:
            known = set(seen[key])
            for job in jobs:
                if job["id"] not in known:
                    print(f"NEW  {key}  {job['title']}  ({job['location']})  {job['url']}")
        # Store only jobs that are open now, so closed jobs do not pile up
        # and a job that closes and reopens counts as new again.
        seen[key] = sorted(open_ids)
    STATE.write_text(json.dumps(seen))


if __name__ == "__main__":
    main()
