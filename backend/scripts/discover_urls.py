import json

from app.db.models.source import Source
from app.db.session import SessionLocal
from app.ingestion.collector import URLCollector


def main() -> None:
    collector = URLCollector()

    with SessionLocal() as db:
        sources = db.query(Source).order_by(Source.type.asc()).all()

        if not sources:
            print(
                json.dumps(
                    {
                        "status": "no_sources",
                        "message": "No sources found. Run python -m scripts.seed_sources first.",
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return

        results = []

        for source in sources:
            result = collector.discover(
                source_type=source.type,
                base_url=source.base_url,
            )
            results.append(result.to_dict())

        output = {
            "status": "success",
            "source_count": len(sources),
            "sources": results,
        }

        print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()