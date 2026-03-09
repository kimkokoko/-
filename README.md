# legal-rag-mvp
코덱스 테스트

## 문서
- MVP 기술설계서: `docs/mvp-tech-design.md`
- 초보자용 작동/기능 가이드(한글): `docs/beginner-guide-ko.md`

## 빠른 실행
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn app.main:app --app-dir src --reload
```

## 주요 API
- `POST /api/v1/crawl/run`
- `GET /api/v1/crawl/jobs/{job_id}`
- `GET /api/v1/documents`
- `GET /api/v1/documents/{id}`
- `GET /api/v1/documents/{id}/chunks`
- `POST /api/v1/export/gpts`
