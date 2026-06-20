from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone

import httpx


USER_AGENT = "DocsOpsAI-PortfolioBot/0.1"


@dataclass(frozen=True)
class FetchResult:
    url: str
    final_url: str | None
    status_code: int | None
    content_type: str | None
    html: str | None
    fetched_at: str
    error: str | None

    @property
    def is_success(self) -> bool:
        if self.status_code is None:
            return False

        if self.status_code < 200 or self.status_code >= 300:
            return False

        if self.content_type is None:
            return False

        return "text/html" in self.content_type.lower()

    def to_dict(self, include_html: bool = False) -> dict:
        data = asdict(self)

        if not include_html:
            data.pop("html", None)

        return data


class HTMLFetcher:
    """
    HTML fetcher.

    3주차 4일차 기준 책임:
    - URL에서 HTML 가져오기
    - status_code / content_type / fetched_at 기록
    - timeout / retry / user-agent 적용

    하지 않는 일:
    - HTML parsing
    - normalized_text 생성
    - content_hash 생성
    - DB 저장
    """

    def __init__(
        self,
        timeout_seconds: float = 10.0,
        max_retries: int = 2,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    def fetch(self, url: str) -> FetchResult:
        fetched_at = datetime.now(timezone.utc).isoformat()

        headers = {
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml",
        }

        last_error: str | None = None

        for attempt in range(self.max_retries + 1):
            try:
                with httpx.Client(
                    timeout=self.timeout_seconds,
                    follow_redirects=True,
                    headers=headers,
                ) as client:
                    response = client.get(url)

                return FetchResult(
                    url=url,
                    final_url=str(response.url),
                    status_code=response.status_code,
                    content_type=response.headers.get("content-type"),
                    html=response.text,
                    fetched_at=fetched_at,
                    error=None,
                )

            except httpx.TimeoutException as exc:
                last_error = f"timeout: {exc}"

            except httpx.RequestError as exc:
                last_error = f"request_error: {exc}"

            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"

            if attempt >= self.max_retries:
                break

        return FetchResult(
            url=url,
            final_url=None,
            status_code=None,
            content_type=None,
            html=None,
            fetched_at=fetched_at,
            error=last_error,
        )