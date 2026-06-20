from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass
from urllib.parse import urlparse

from bs4 import BeautifulSoup


MIN_NORMALIZED_TEXT_LENGTH = 300


@dataclass(frozen=True)
class ParsedDocument:
    url: str
    title: str
    raw_text: str
    normalized_text: str
    content_hash: str
    char_count: int
    is_low_quality: bool
    parsing_status: str
    failure_reason: str | None

    def to_dict(self, include_text: bool = True) -> dict:
        data = asdict(self)

        if not include_text:
            data.pop("raw_text", None)
            data.pop("normalized_text", None)

        return data


class DocumentParser:
    """
    HTML parser / normalizer.

    3주차 4일차 기준 책임:
    - title 추출
    - raw_text 추출
    - normalized_text 생성
    - content_hash 생성
    - low_quality 여부 판단

    하지 않는 일:
    - URL discovery
    - HTML fetch
    - DB 저장
    - version 비교
    - chunking
    """

    def parse(self, url: str, html: str) -> ParsedDocument:
        soup = BeautifulSoup(html, "lxml")

        self.remove_noise_elements(soup)

        title = self.extract_title(soup=soup, url=url)
        raw_text = self.extract_raw_text(soup)
        normalized_text = self.normalize_text(raw_text)
        content_hash = self.create_content_hash(normalized_text)

        char_count = len(normalized_text)
        is_low_quality = char_count < MIN_NORMALIZED_TEXT_LENGTH

        parsing_status = "success"
        failure_reason = None

        if is_low_quality:
            parsing_status = "low_quality"
            failure_reason = "normalized_text_too_short"

        return ParsedDocument(
            url=url,
            title=title,
            raw_text=raw_text,
            normalized_text=normalized_text,
            content_hash=content_hash,
            char_count=char_count,
            is_low_quality=is_low_quality,
            parsing_status=parsing_status,
            failure_reason=failure_reason,
        )

    def remove_noise_elements(self, soup: BeautifulSoup) -> None:
        remove_selectors = [
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "noscript",
            "form",
            "button",
            "svg",
        ]

        for selector in remove_selectors:
            for tag in soup.select(selector):
                tag.decompose()

    def extract_title(self, soup: BeautifulSoup, url: str) -> str:
        # 1. h1
        h1 = soup.find("h1")
        if h1:
            text = h1.get_text(" ", strip=True)
            if text:
                return text

        # 2. title tag
        title_tag = soup.find("title")
        if title_tag:
            text = title_tag.get_text(" ", strip=True)
            if text:
                return text

        # 3. og:title
        og_title = soup.find("meta", attrs={"property": "og:title"})
        if og_title:
            content = str(og_title.get("content", "")).strip()
            if content:
                return content

        # 4. URL path fallback
        return self.title_from_url(url)

    def title_from_url(self, url: str) -> str:
        parsed = urlparse(url)
        path = parsed.path.strip("/")

        if not path:
            return parsed.netloc

        last_part = path.split("/")[-1]
        return last_part.replace("-", " ").replace("_", " ").title()

    def extract_raw_text(self, soup: BeautifulSoup) -> str:
        content_node = self.select_content_node(soup)
        return content_node.get_text("\n", strip=True)

    def select_content_node(self, soup: BeautifulSoup):
        selectors = [
            "main",
            "article",
            "[role='main']",
            ".docs-content",
            ".documentation",
            ".content",
            "body",
        ]

        for selector in selectors:
            node = soup.select_one(selector)
            if node:
                return node

        return soup

    def normalize_text(self, text: str) -> str:
        lines = text.splitlines()

        normalized_lines: list[str] = []
        previous_line: str | None = None

        for line in lines:
            cleaned = re.sub(r"\s+", " ", line).strip()

            if not cleaned:
                continue

            # 연속 중복 라인 제거
            if previous_line == cleaned:
                continue

            normalized_lines.append(cleaned)
            previous_line = cleaned

        normalized_text = "\n".join(normalized_lines).strip()

        # 빈 줄 과다 방어
        normalized_text = re.sub(r"\n{3,}", "\n\n", normalized_text)

        return normalized_text

    def create_content_hash(self, normalized_text: str) -> str:
        return hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()