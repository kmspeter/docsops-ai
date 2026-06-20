from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable
from urllib.parse import urljoin, urlparse, urlunparse

import httpx
from bs4 import BeautifulSoup


USER_AGENT = "DocsOpsAI-PortfolioBot/0.1"


@dataclass(frozen=True)
class URLCandidate:
    url: str
    source_type: str
    discovered_from: str


@dataclass(frozen=True)
class DiscoveryResult:
    source_type: str
    base_url: str
    discovered_count: int
    urls: list[str]
    errors: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


class URLCollector:
    """
    URL discovery collector.

    3주차 3일차 기준 책임:
    - source base_url 기준 URL 후보 찾기
    - URL normalization
    - include / exclude filtering
    - source_type 부여
    - 후보 URL 출력

    하지 않는 일:
    - HTML 본문 추출
    - document 저장
    - document_version 생성
    - content_hash 계산
    - chunking / embedding
    """

    def __init__(
        self,
        timeout_seconds: float = 10.0,
        max_links_per_source: int = 80,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.max_links_per_source = max_links_per_source

    def discover(self, source_type: str, base_url: str) -> DiscoveryResult:
        errors: list[str] = []

        normalized_base = self.normalize_url(base_url)
        if normalized_base is None:
            return DiscoveryResult(
                source_type=source_type,
                base_url=base_url,
                discovered_count=0,
                urls=[],
                errors=[f"Invalid base_url: {base_url}"],
            )

        candidates: list[URLCandidate] = [
            URLCandidate(
                url=normalized_base,
                source_type=source_type,
                discovered_from=normalized_base,
            )
        ]

        try:
            html = self.fetch_index_html(normalized_base)
            links = self.extract_links(html=html, base_url=normalized_base)

            for link in links:
                normalized = self.normalize_url(link)
                if normalized is None:
                    continue

                if not self.should_include_url(
                    url=normalized,
                    source_type=source_type,
                    base_url=normalized_base,
                ):
                    continue

                candidates.append(
                    URLCandidate(
                        url=normalized,
                        source_type=source_type,
                        discovered_from=normalized_base,
                    )
                )

        except Exception as exc:
            # 3일차에는 실패해도 base_url 후보는 유지한다.
            # 상세 실패 기록은 5일차 job_logs에서 고도화한다.
            errors.append(f"{type(exc).__name__}: {exc}")

        unique_urls = self.dedupe_urls(candidate.url for candidate in candidates)

        return DiscoveryResult(
            source_type=source_type,
            base_url=normalized_base,
            discovered_count=len(unique_urls),
            urls=unique_urls,
            errors=errors,
        )

    def fetch_index_html(self, url: str) -> str:
        headers = {
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml",
        }

        with httpx.Client(
            timeout=self.timeout_seconds,
            follow_redirects=True,
            headers=headers,
        ) as client:
            response = client.get(url)
            response.raise_for_status()
            return response.text

    def extract_links(self, html: str, base_url: str) -> list[str]:
        soup = BeautifulSoup(html, "lxml")

        links: list[str] = []

        for tag in soup.find_all("a", href=True):
            href = str(tag.get("href", "")).strip()
            if not href:
                continue

            absolute_url = urljoin(base_url, href)
            links.append(absolute_url)

            if len(links) >= self.max_links_per_source:
                break

        return links

    def normalize_url(self, url: str) -> str | None:
        parsed = urlparse(url.strip())

        if parsed.scheme not in {"http", "https"}:
            return None

        if not parsed.netloc:
            return None

        # fragment 제거, query 제거
        path = parsed.path or "/"

        # path 중복 slash 정리
        while "//" in path:
            path = path.replace("//", "/")

        # root가 아닌 경우 trailing slash 제거
        if path != "/" and path.endswith("/"):
            path = path.rstrip("/")

        normalized = urlunparse(
            (
                parsed.scheme.lower(),
                parsed.netloc.lower(),
                path,
                "",
                "",
                "",
            )
        )

        return normalized

    def should_include_url(
        self,
        url: str,
        source_type: str,
        base_url: str,
    ) -> bool:
        parsed = urlparse(url)
        base_parsed = urlparse(base_url)

        if self.is_excluded_url(url):
            return False

        # changelog는 GitHub releases를 허용한다.
        if source_type == "changelog":
            return self.is_changelog_url(parsed)

        # docs / troubleshooting / migration은 Sentry docs 내부 JS SDK 범위만 허용한다.
        if parsed.netloc != base_parsed.netloc:
            return False

        path = parsed.path.lower()

        if not path.startswith("/platforms/javascript"):
            return False

        if source_type == "migration":
            return "migration" in path or "migrat" in path

        if source_type == "troubleshooting":
            return "troubleshooting" in path or "debug" in path

        if source_type == "docs":
            return True

        return False

    def is_changelog_url(self, parsed) -> bool:
        host = parsed.netloc.lower()
        path = parsed.path.lower()

        if host == "github.com" and path.startswith("/getsentry/sentry-javascript/releases"):
            return True

        if host.endswith("sentry.io") and ("changelog" in path or "release" in path):
            return True

        return False

    def is_excluded_url(self, url: str) -> bool:
        parsed = urlparse(url)
        path = parsed.path.lower()

        excluded_patterns = [
            "/blog",
            "/pricing",
            "/customers",
            "/customer",
            "/contact",
            "/login",
            "/signup",
            "/sign-up",
            "/careers",
            "/legal",
            "/privacy",
            "/terms",
            "/security",
            "/api/",
            "/answers/",
        ]

        return any(pattern in path for pattern in excluded_patterns)

    def dedupe_urls(self, urls: Iterable[str]) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []

        for url in urls:
            if url in seen:
                continue

            seen.add(url)
            result.append(url)

        return sorted(result)