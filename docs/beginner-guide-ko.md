# 초보자용 사용 가이드 (Legal RAG MVP)

이 문서는 **개발을 처음 해보는 분**도 따라할 수 있게, 이 프로젝트의 기능과 실행 방법을 단계별로 설명합니다.

---

## 1. 이 프로그램이 하는 일

이 프로젝트는 아래 작업을 위한 **백엔드 서버**입니다.

1. 판례/유권해석/개인정보위 자료를 수집(현재는 스텁)
2. 문서를 DB에 저장
3. 문서를 조각(chunk)으로 나눠 관리
4. GPTs 업로드용 파일로 내보내기(export)

즉, GPTs에 넣을 법률 지식 데이터를 준비하는 파이프라인의 시작점입니다.

---

## 2. 현재 구현된 기능 요약

### API 기능
- `POST /api/v1/crawl/run`: 수집 작업 실행
- `GET /api/v1/crawl/jobs/{job_id}`: 수집 작업 상태 확인
- `GET /api/v1/documents`: 문서 목록 조회
- `GET /api/v1/documents/{id}`: 문서 상세 조회
- `GET /api/v1/documents/{id}/chunks`: 문서 조각 조회
- `POST /api/v1/export/gpts`: GPTs 업로드 파일 생성

### 내부 구성
- DB: SQLAlchemy + SQLite(기본)
- 웹서버: FastAPI
- 수집기: COURT/MOLEG/PIPC 3종 클래스(현재 MVP 스텁)
- 파서: HTML/PDF 파서 초안 + 청킹 함수
- 내보내기: DB 문서를 파일로 export

---

## 3. 폴더를 쉽게 이해하기

- `src/app/main.py`: 서버 시작점
- `src/app/api/`: API 주소별 로직
- `src/app/models/`: DB 테이블 구조
- `src/app/services/crawler/`: 기관별 수집 로직
- `src/app/services/parser/`: 문서 파싱/청킹
- `src/app/services/exporter/`: GPTs용 export
- `data/`: raw/parsed/export 결과물이 쌓이는 폴더
- `tests/`: 테스트 코드

---

## 4. 진짜로 실행해보기 (가장 쉬운 순서)

## 4-1) 가상환경 만들기
```bash
python -m venv .venv
source .venv/bin/activate
```

## 4-2) 라이브러리 설치
```bash
pip install -e .[dev]
```

> 회사/환경 프록시 제한이 있으면 설치가 실패할 수 있습니다. 이 경우 네트워크 설정이 먼저 필요합니다.

## 4-3) 서버 실행
```bash
uvicorn app.main:app --app-dir src --reload
```

실행 후 브라우저에서:
- Swagger 문서: `http://127.0.0.1:8000/docs`
- 헬스체크: `http://127.0.0.1:8000/health`

---

## 5. API를 직접 호출해보기 (복붙용)

아래 명령은 서버 실행 상태에서 터미널에서 바로 테스트 가능합니다.

## 5-1) 헬스체크
```bash
curl http://127.0.0.1:8000/health
```

예상 결과:
```json
{"status":"ok"}
```

## 5-2) 수집 작업 시작
```bash
curl -X POST http://127.0.0.1:8000/api/v1/crawl/run \
  -H "Content-Type: application/json" \
  -d '{"source_org":"COURT","full":false}'
```

예상 결과(예시):
```json
{
  "id": 1,
  "source_org": "COURT",
  "status": "success",
  "fetched_count": 0,
  "created_count": 0,
  "updated_count": 0,
  "failed_count": 0,
  "started_at": "...",
  "finished_at": "..."
}
```

## 5-3) 수집 작업 조회
```bash
curl http://127.0.0.1:8000/api/v1/crawl/jobs/1
```

## 5-4) 문서 목록 조회
```bash
curl http://127.0.0.1:8000/api/v1/documents
```

처음에는 빈 배열(`[]`)일 수 있습니다. (아직 실제 크롤링 저장 구현 전)

## 5-5) GPTs export 실행
```bash
curl -X POST http://127.0.0.1:8000/api/v1/export/gpts \
  -H "Content-Type: application/json" \
  -d '{"source_orgs":["COURT","MOLEG","PIPC"],"format":"md"}'
```

결과로 export 폴더 경로가 반환됩니다.

---

## 6. 환경설정(.env.example) 이해

기본 환경 변수:
- `DATABASE_URL`: 기본 DB 경로 (기본: sqlite)
- `DATA_ROOT`: 데이터 파일 저장 루트
- `API_PREFIX`: API 기본 prefix

예:
```env
DATABASE_URL=sqlite:///./legal_rag.db
DATA_ROOT=./data
API_PREFIX=/api/v1
```

---

## 7. 테스트 실행법

```bash
pytest -q
```

현재 테스트는 2개:
- 청킹 함수 테스트
- 헬스 엔드포인트 테스트

---

## 8. 지금 단계에서 꼭 알아야 할 제한점

1. 크롤러는 **스텁**입니다. (실제 사이트 수집 로직 추가 필요)
2. PDF 파서는 **임시 구현**입니다. (실무용 파서로 교체 필요)
3. DB 마이그레이션(Alembic)은 아직 미구현입니다.
4. GPTs 품질을 높이려면 실제 문서 적재 + citation metadata 강화가 필요합니다.

---

## 9. 다음 개발 순서 추천 (초보자 버전)

1. `cases_crawler.py`에서 샘플 1건 DB 저장 먼저 구현
2. `documents` API에서 저장 결과 확인
3. parser/chunker를 실제 텍스트 기준으로 개선
4. exporter 파일에 출처 메타데이터 헤더 추가
5. 테스트 케이스를 문서 1건 기준으로 확장

