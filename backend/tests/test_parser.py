from app.ingestion.parser import DocumentParser


def test_extract_title_from_h1() -> None:
    parser = DocumentParser()

    html = """
    <html>
      <body>
        <main>
          <h1>JavaScript SDK Install</h1>
          <p>This is a test document body with enough content.</p>
        </main>
      </body>
    </html>
    """

    parsed = parser.parse(
        url="https://docs.sentry.io/platforms/javascript/install",
        html=html,
    )

    assert parsed.title == "JavaScript SDK Install"


def test_remove_script_and_nav_text() -> None:
    parser = DocumentParser()

    html = """
    <html>
      <body>
        <nav>Navigation Menu</nav>
        <main>
          <h1>Install</h1>
          <p>This is the actual body text.</p>
        </main>
        <script>console.log("ignore")</script>
      </body>
    </html>
    """

    parsed = parser.parse(
        url="https://docs.sentry.io/platforms/javascript/install",
        html=html,
    )

    assert "Navigation Menu" not in parsed.normalized_text
    assert "console.log" not in parsed.normalized_text
    assert "actual body text" in parsed.normalized_text


def test_content_hash_is_stable_for_same_normalized_text() -> None:
    parser = DocumentParser()

    text = "Hello world"
    hash_1 = parser.create_content_hash(text)
    hash_2 = parser.create_content_hash(text)

    assert hash_1 == hash_2