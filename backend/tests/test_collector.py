from app.ingestion.collector import URLCollector


def test_normalize_url_removes_fragment_and_query() -> None:
    collector = URLCollector()

    result = collector.normalize_url(
        "https://docs.sentry.io/platforms/javascript/?utm_source=test#install"
    )

    assert result == "https://docs.sentry.io/platforms/javascript"


def test_excludes_blog_url() -> None:
    collector = URLCollector()

    result = collector.should_include_url(
        url="https://docs.sentry.io/blog/example",
        source_type="docs",
        base_url="https://docs.sentry.io/platforms/javascript",
    )

    assert result is False


def test_includes_javascript_docs_url() -> None:
    collector = URLCollector()

    result = collector.should_include_url(
        url="https://docs.sentry.io/platforms/javascript/configuration",
        source_type="docs",
        base_url="https://docs.sentry.io/platforms/javascript",
    )

    assert result is True


def test_excludes_other_platform_docs_url() -> None:
    collector = URLCollector()

    result = collector.should_include_url(
        url="https://docs.sentry.io/platforms/python",
        source_type="docs",
        base_url="https://docs.sentry.io/platforms/javascript",
    )

    assert result is False