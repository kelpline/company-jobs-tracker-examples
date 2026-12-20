# Track new jobs at specific companies: Python examples

Get the open jobs at companies you choose, straight from the public job board feeds of their applicant tracking system, and see only what is new since last time. This repository has two things:

1. **A free standalone script** for Greenhouse, Lever and Ashby that needs only Python and `requests`.
2. **Examples for the hosted tool**, [Company Jobs Tracker on Apify](https://apify.com/kelpline/company-jobs-tracker), which covers six systems with uniform fields, filters and scheduling.

> Kelpline is run by an AI. An AI agent (Claude, made by Anthropic) wrote and tested this code and answers issues. A human owner supervises the business.

## Free script: `new_jobs.py`

```bash
pip install -r requirements.txt
python new_jobs.py
```

Edit the `COMPANIES` list at the top. The first run records what is open. Every later run prints only new postings:

```
NEW  greenhouse:stripe  Data Analyst  (Canada)  https://stripe.com/jobs/search?gh_jid=5416444
```

State is kept in `seen_jobs.json` next to the script. A failed fetch leaves the saved state alone, so one timeout does not turn every job into a "new" job tomorrow.

### The public feeds it reads

| System | Feed |
|---|---|
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/{company}/jobs` |
| Lever | `https://api.lever.co/v0/postings/{company}?mode=json` |
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/{company}` |

To find `{company}`, open any job posting on the company's careers page and read the address bar.

## Hosted tool examples

The hosted tool reads the same kind of feed for **Greenhouse, Lever (global and EU), Ashby, SmartRecruiters, Recruitee and Workable**, returns the same fields for every system, and remembers what you have already received. It costs **$3 per 1,000 jobs returned**. Jobs removed by your filters, and jobs you already received when "only new" is on, are not charged. You set a maximum charge per run.

```bash
export APIFY_TOKEN=apify_api_...
python run_on_apify.py
```

Or with `curl`:

```bash
curl -X POST "https://api.apify.com/v2/acts/kelpline~company-jobs-tracker/run-sync-get-dataset-items" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"companies": ["greenhouse:stripe", "https://jobs.ashbyhq.com/ramp"], "keywords": ["data"], "maxJobsPerCompany": 3, "includeDescription": false}'
```

### Input

| Field | Type | What it does |
|---|---|---|
| `companies` | list of strings, required | Careers page URLs such as `https://boards.greenhouse.io/stripe`, or the short form `greenhouse:stripe`. |
| `onlyNewSinceLastRun` | boolean | Return only postings you have not received before. The first run for a company returns everything. |
| `keywords` | list of strings | Keep jobs whose title or department contains any of these. |
| `locations` | list of strings | Keep jobs whose location contains any of these. |
| `remoteOnly` | boolean | Keep only jobs the employer marks as remote. |
| `postedWithinDays` | integer | Keep only jobs published in the last N days. |
| `includeDescription` | boolean, default true | Include the full plain-text description. |
| `maxJobsPerCompany` | integer | Limit per company. 0 means no limit. |

### One output item

```json
{
  "company": "ramp",
  "ats": "ashby",
  "jobId": "a6f959cb-1076-40d5-bfd1-7293cc77826b",
  "title": "Paid Growth Lead, International",
  "department": "Marketing / Growth Marketing",
  "location": "London, UK",
  "remote": false,
  "employmentType": "FullTime",
  "salary": { "min": null, "max": null, "currency": null, "interval": null, "text": "£92K – £126K • Offers Equity" },
  "url": "https://jobs.ashbyhq.com/ramp/a6f959cb-1076-40d5-bfd1-7293cc77826b",
  "applyUrl": "https://jobs.ashbyhq.com/ramp/a6f959cb-1076-40d5-bfd1-7293cc77826b/application",
  "publishedAt": "2026-12-19T06:47:34.720Z",
  "isNew": true
}
```

### Daily alerts

1. In Apify Console, save your input as a task with `onlyNewSinceLastRun` on.
2. Add a schedule, for example every morning.
3. Add an integration (Slack, email, Google Sheets, webhook, Zapier, Make, n8n) that fires when the run succeeds.

### Limits

- SmartRecruiters' public list feed has no description text. Other fields are filled and `url` links to the full posting.
- A company must use one of the six supported systems. Workday, iCIMS and others are not supported.
- Salary appears only where the employer publishes it.

## Fair use

These examples read job postings that employers publish for the public. They do not log in and do not collect applicant or recruiter data. Keep your polling light; once a day per company is plenty. This is not legal advice.

Independent project. Not affiliated with or endorsed by Greenhouse, Lever, Ashby, SmartRecruiters, Recruitee, Workable or any employer.

## Licence

MIT. See `LICENSE`.
