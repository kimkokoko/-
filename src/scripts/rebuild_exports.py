from app.db import SessionLocal
from app.services.exporter.gpts_exporter import export_for_gpts


def main():
    with SessionLocal() as db:
        result = export_for_gpts(db, source_orgs=["COURT", "MOLEG", "PIPC"])
        print(result)


if __name__ == "__main__":
    main()
