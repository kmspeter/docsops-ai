from app.db.models.source import Source
from app.db.session import SessionLocal


SOURCES = [
    {
        "name": "Sentry JavaScript Docs",
        "type": "docs",
        "base_url": "https://docs.sentry.io/platforms/javascript/",
    },
    {
        "name": "Sentry JavaScript Troubleshooting",
        "type": "troubleshooting",
        "base_url": "https://docs.sentry.io/platforms/javascript/troubleshooting/",
    },
    {
        "name": "Sentry JavaScript Migration",
        "type": "migration",
        "base_url": "https://docs.sentry.io/platforms/javascript/migration/",
    },
    {
        "name": "Sentry JavaScript Changelog",
        "type": "changelog",
        "base_url": "https://github.com/getsentry/sentry-javascript/releases",
    },
]


def seed_sources() -> None:
    with SessionLocal() as db:
        for item in SOURCES:
            exists = (
                db.query(Source)
                .filter(Source.type == item["type"])
                .filter(Source.base_url == item["base_url"])
                .first()
            )

            if exists:
                continue

            db.add(Source(**item))

        db.commit()


if __name__ == "__main__":
    seed_sources()
    print("Seeded sources.")