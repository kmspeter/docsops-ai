import json

from app.ingestion.fetcher import HTMLFetcher
from app.ingestion.parser import DocumentParser


SAMPLE_URLS = [
    "https://docs.sentry.io/platforms/javascript/install",
    "https://docs.sentry.io/platforms/javascript/configuration",
    "https://docs.sentry.io/platforms/javascript/sourcemaps",
    "https://docs.sentry.io/platforms/javascript/sourcemaps/uploading",
    "https://docs.sentry.io/platforms/javascript/migration/v8-to-v9",
    "https://docs.sentry.io/platforms/javascript/troubleshooting",
]


def main() -> None:
    fetcher = HTMLFetcher()
    parser = DocumentParser()

    results = []

    for url in SAMPLE_URLS:
        fetch_result = fetcher.fetch(url)

        if not fetch_result.is_success or fetch_result.html is None:
            results.append(
                {
                    "url": url,
                    "status": "fetch_failed",
                    "fetch": fetch_result.to_dict(include_html=False),
                    "parsed": None,
                }
            )
            continue

        parsed = parser.parse(
            url=fetch_result.final_url or url,
            html=fetch_result.html,
        )

        results.append(
            {
                "url": url,
                "status": "success" if not parsed.is_low_quality else "low_quality",
                "fetch": fetch_result.to_dict(include_html=False),
                "parsed": parsed.to_dict(include_text=False),
                "text_preview": parsed.normalized_text[:500],
            }
        )

    output = {
        "status": "success",
        "sample_count": len(SAMPLE_URLS),
        "results": results,
    }

    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()