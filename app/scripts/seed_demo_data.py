"""Seed a small set of real Palestinian villages for demos and manual testing.

    docker compose exec api python -m app.scripts.seed_demo_data
    docker compose exec api python -m app.scripts.seed_demo_data --clean   # remove demo data only

Design notes
- Demo rows are identifiable: villages.slug LIKE 'demo-village-%' and
  sources.title LIKE '[DEMO]%'. Performance seed data and real data are never touched.
- Idempotent: every run removes the previous demo data first.
- Population values are ILLUSTRATIVE and clearly labelled as such in the source title
  and in the notes column. Replace them with official PCBS figures before presenting
  them as statistics.
- Coordinates are approximate.
"""

import argparse

from sqlalchemy import text

from app.db.session import SessionLocal

GOVERNORATES = [
    ("جنين", "Jenin"),
    ("نابلس", "Nablus"),
    ("سلفيت", "Salfit"),
    ("رام الله والبيرة", "Ramallah and al-Bireh"),
    ("بيت لحم", "Bethlehem"),
]

DEMO_SOURCES = [
    ("[DEMO] Illustrative census values (not official)", "census"),
    ("[DEMO] Illustrative municipal estimate (not official)", "official"),
]

# slug, name_ar, name_en, latitude, longitude, governorate name_ar, illustrative base population
VILLAGES = [
    ("demo-village-sebastia", "سبسطية", "Sebastia", 32.2755, 35.1925, "نابلس", 2500),
    ("demo-village-beita", "بيتا", "Beita", 32.1500, 35.2900, "نابلس", 8000),
    ("demo-village-burqin", "برقين", "Burqin", 32.4600, 35.2700, "جنين", 5000),
    ("demo-village-bilin", "بلعين", "Bil'in", 31.9330, 35.0640, "رام الله والبيرة", 1500),
    ("demo-village-taybeh", "الطيبة", "Taybeh", 31.9500, 35.2800, "رام الله والبيرة", 1400),
    ("demo-village-battir", "بتير", "Battir", 31.7230, 35.1370, "بيت لحم", 3500),
    ("demo-village-artas", "ارطاس", "Artas", 31.6900, 35.1900, "بيت لحم", 3000),
    ("demo-village-deir-istiya", "دير استيا", "Deir Istiya", 32.1700, 35.1100, "سلفيت", 3000),
]

# Illustrative growth factor per reference year (relative to the base value).
YEAR_FACTORS = [(1997, 0.7), (2007, 0.85), (2017, 1.0)]

CLEAN_POPULATION = text(
    "DELETE FROM population_records WHERE village_id IN "
    "(SELECT id FROM villages WHERE slug LIKE 'demo-village-%')"
)
CLEAN_VILLAGES = text("DELETE FROM villages WHERE slug LIKE 'demo-village-%'")
CLEAN_SOURCES = text("DELETE FROM sources WHERE title LIKE '[DEMO]%'")

INSERT_GOVERNORATE = text(
    "INSERT INTO governorates (name_ar, name_en) VALUES (:ar, :en) "
    "ON CONFLICT (name_ar) DO NOTHING"
)

INSERT_SOURCE = text(
    "INSERT INTO sources (title, source_type) "
    "SELECT CAST(:title AS VARCHAR), CAST(:stype AS VARCHAR) "
    "WHERE NOT EXISTS (SELECT 1 FROM sources WHERE title = CAST(:title AS VARCHAR))"
)

INSERT_VILLAGE = text(
    """
    INSERT INTO villages (slug, name_ar, name_en, latitude, longitude, governorate_id)
    SELECT :slug, :name_ar, :name_en, :lat, :lon, g.id
    FROM governorates g WHERE g.name_ar = :gov
    """
)

INSERT_POPULATION = text(
    """
    INSERT INTO population_records
        (village_id, population, reference_year, source_id, verification_status, notes)
    SELECT v.id, :pop, :year, s.id, :status, :notes
    FROM villages v, sources s
    WHERE v.slug = :slug AND s.title = :source_title
    """
)


def clean(db) -> None:
    db.execute(CLEAN_POPULATION)
    db.execute(CLEAN_VILLAGES)
    db.execute(CLEAN_SOURCES)


def seed(db) -> None:
    clean(db)

    for ar, en in GOVERNORATES:
        db.execute(INSERT_GOVERNORATE, {"ar": ar, "en": en})
    for title, stype in DEMO_SOURCES:
        db.execute(INSERT_SOURCE, {"title": title, "stype": stype})

    census_title = DEMO_SOURCES[0][0]
    municipal_title = DEMO_SOURCES[1][0]

    for slug, name_ar, name_en, lat, lon, gov, base in VILLAGES:
        db.execute(
            INSERT_VILLAGE,
            {
                "slug": slug,
                "name_ar": name_ar,
                "name_en": name_en,
                "lat": lat,
                "lon": lon,
                "gov": gov,
            },
        )
        for year, factor in YEAR_FACTORS:
            db.execute(
                INSERT_POPULATION,
                {
                    "slug": slug,
                    "pop": round(base * factor),
                    "year": year,
                    "source_title": census_title,
                    "status": "verified",
                    "notes": "demo: illustrative value, not an official statistic",
                },
            )

    # One deliberate conflict (same village and year, different source) to demonstrate
    # the conflict-handling strategy: both values are kept and flagged, not overwritten.
    db.execute(
        INSERT_POPULATION,
        {
            "slug": "demo-village-beita",
            "pop": round(8000 * 1.06),
            "year": 2017,
            "source_title": municipal_title,
            "status": "disputed",
            "notes": "demo: conflicting illustrative value from another source",
        },
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--clean", action="store_true", help="only remove previously seeded demo data"
    )
    args = parser.parse_args()

    with SessionLocal() as db:
        if args.clean:
            clean(db)
            db.commit()
            print("Demo data removed")
            return 0

        seed(db)
        db.commit()

        v = db.execute(
            text("SELECT COUNT(*) FROM villages WHERE slug LIKE 'demo-village-%'")
        ).scalar()
        p = db.execute(
            text(
                "SELECT COUNT(*) FROM population_records pr "
                "JOIN villages v ON v.id = pr.village_id "
                "WHERE v.slug LIKE 'demo-village-%'"
            )
        ).scalar()
        print(f"Seeded {v} demo villages and {p} population records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
