from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./job_finder.db"
    resend_api_key: str = ""
    resend_from_email: str = "Job Finder <onboarding@resend.dev>"
    notify_to_email: str = "yuvasyuvarajan@gmail.com"
    anthropic_api_key: str = ""
    cron_secret: str = ""
    app_shared_secret: str = ""

    scraper_user_agent: str = (
        "job-finder-bot/1.0 (personal use; contact: yuvasyuvarajan@gmail.com)"
    )
    scraper_request_delay_seconds: float = 1.5
    scraper_hubs: list[str] = [
        "backend-developer-jobs-in-bangalore",
        "full-stack-developer-jobs-in-bangalore",
        "ai-ml-jobs-in-bangalore",
        "cyber-security-jobs-in-bangalore",
        "devops-jobs-in-bangalore",
        "software-engineer-jobs-in-bangalore",
    ]
    scraper_page_size: int = 20


settings = Settings()
