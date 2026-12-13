from app.scraper import client

API_BASE = "/api/v1/jobs"


def list_hub_jobs(hub: str, page: int = 1, limit: int = 20) -> dict:
    """GET /api/v1/jobs/hubs/{hub}/jobs — paginated job listing for a category+city hub.

    Deliberate choice (confirmed with the user) to use jobsinblr.in's internal
    API despite robots.txt disallowing /api/, because the public HTML pages do
    not expose real employer apply links or career-site URLs that this endpoint
    provides. Kept to read-only GETs with the same throttling as HTML requests.
    """
    response = client.get(f"{API_BASE}/hubs/{hub}/jobs?page={page}&limit={limit}")
    return response.json()


def get_job_detail(job_id: str) -> dict | None:
    """GET /api/v1/jobs/{id}/public — full job detail including applyLinks + company."""
    response = client.get(f"{API_BASE}/{job_id}/public")
    if response.status_code in (404, 410):
        return None
    data = response.json()
    job = data.get("job") or {}
    if job.get("softDeleted"):
        return None
    return data
