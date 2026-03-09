# 법률 지식 GPTs 연계 MVP 기술설계서

## 1) 목표 및 범위
- **목표**: 팀 내부에서 판례(하급심 포함), 법제처 유권해석, 개인정보보호위원회 자료집을 검색/인용 기반으로 활용 가능한 지식 파이프라인 구축.
- **MVP 원칙**:
  - GPTs를 최종 질의 인터페이스로 사용.
  - 데이터 수집/정제/버전관리는 별도 파이프라인으로 운영.
  - 정확도 우선(근거 없는 답변 방지, 출처 강제).

---

## 2) 시스템 아키텍처 (MVP)

```text
[원천 사이트]
  - 대법원/법원 판결문 공개 페이지
  - 법제처 유권해석 공개 페이지
  - 개인정보보호위원회 자료집/가이드
        |
        v
[수집 크롤러]
  - 소스별 수집기
  - 변경 감지(신규/수정)
        |
        v
[원문 저장소(raw)]  -----> [파서/정제기]
                               - PDF/HTML 파싱
                               - OCR(필요시)
                               - 문단 chunking
                               - 메타데이터 정규화
                                      |
                                      v
                             [PostgreSQL]
                             - documents
                             - document_versions
                             - chunks
                             - citations
                                      |
                                      v
                         [Exporter for GPTs]
                         - 업로드용 병합 파일 생성
                         - 문서명/출처 규칙 강제
```

> MVP에서는 벡터DB 없이 시작 가능. 정확도 개선 필요 시 Phase 2에서 하이브리드 검색(BM25+Vector) 추가.

---

## 3) 권장 폴더 구조

```text
legal-rag-mvp/
├─ README.md
├─ .env.example
├─ pyproject.toml
├─ src/
│  ├─ app/
│  │  ├─ main.py                      # FastAPI entrypoint
│  │  ├─ config.py
│  │  ├─ db.py
│  │  ├─ models/                      # SQLAlchemy models
│  │  │  ├─ document.py
│  │  │  ├─ chunk.py
│  │  │  └─ crawl_job.py
│  │  ├─ schemas/                     # Pydantic schemas
│  │  ├─ api/
│  │  │  ├─ documents.py
│  │  │  ├─ crawl.py
│  │  │  └─ export.py
│  │  ├─ services/
│  │  │  ├─ crawler/
│  │  │  │  ├─ base.py
│  │  │  │  ├─ cases_crawler.py       # 판례
│  │  │  │  ├─ moj_interp_crawler.py  # 법제처 유권해석
│  │  │  │  └─ pipc_crawler.py        # 개인정보위 자료
│  │  │  ├─ parser/
│  │  │  │  ├─ html_parser.py
│  │  │  │  ├─ pdf_parser.py
│  │  │  │  └─ chunker.py
│  │  │  └─ exporter/
│  │  │     └─ gpts_exporter.py
│  │  └─ utils/
│  └─ scripts/
│     ├─ run_daily_ingestion.py
│     └─ rebuild_exports.py
├─ migrations/                        # Alembic
├─ data/
│  ├─ raw/                            # 원문 파일 저장
│  ├─ parsed/                         # 정제 텍스트 산출물
│  └─ exports/                        # GPTs 업로드 산출물
├─ tests/
│  ├─ test_chunker.py
│  ├─ test_parser_pdf.py
│  └─ test_exporter.py
└─ docs/
   └─ mvp-tech-design.md
```

---

## 4) DB 스키마 (PostgreSQL)

## 4.1 documents
원천 문서의 논리적 엔티티.

```sql
CREATE TABLE documents (
  id BIGSERIAL PRIMARY KEY,
  source_type VARCHAR(30) NOT NULL,      -- CASE | MOLEG_INTERP | PIPC_GUIDE
  source_org VARCHAR(50) NOT NULL,       -- COURT | MOLEG | PIPC
  source_doc_id VARCHAR(200) NOT NULL,   -- 원천 사이트 식별자
  title TEXT NOT NULL,
  publication_date DATE,
  decision_date DATE,
  case_number VARCHAR(100),              -- 판례 사건번호
  court_level VARCHAR(30),               -- SUPREME | HIGH | DISTRICT | ETC
  url TEXT NOT NULL,
  topic_tags TEXT[] DEFAULT '{}',
  language VARCHAR(10) DEFAULT 'ko',
  status VARCHAR(20) DEFAULT 'active',   -- active | deprecated | superseded
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(source_org, source_doc_id)
);

CREATE INDEX idx_documents_source_type ON documents(source_type);
CREATE INDEX idx_documents_publication_date ON documents(publication_date);
CREATE INDEX idx_documents_case_number ON documents(case_number);
```

## 4.2 document_versions
문서 변경 추적(정정본/개정본/사이트 업데이트 대응).

```sql
CREATE TABLE document_versions (
  id BIGSERIAL PRIMARY KEY,
  document_id BIGINT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  version_no INT NOT NULL,
  content_hash VARCHAR(128) NOT NULL,
  raw_file_path TEXT,
  parsed_text_path TEXT,
  is_latest BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(document_id, version_no)
);

CREATE UNIQUE INDEX ux_document_versions_latest
  ON document_versions(document_id)
  WHERE is_latest = TRUE;
```

## 4.3 chunks
GPT 인용 가능한 최소 단위 텍스트.

```sql
CREATE TABLE chunks (
  id BIGSERIAL PRIMARY KEY,
  document_version_id BIGINT NOT NULL REFERENCES document_versions(id) ON DELETE CASCADE,
  chunk_no INT NOT NULL,
  section_title TEXT,
  page_from INT,
  page_to INT,
  paragraph_from INT,
  paragraph_to INT,
  text TEXT NOT NULL,
  token_count INT,
  citation_label TEXT,                  -- 예: "p.12-13, para 4-6"
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(document_version_id, chunk_no)
);

CREATE INDEX idx_chunks_document_version_id ON chunks(document_version_id);
```

## 4.4 crawl_jobs
수집 실행 이력/장애 추적.

```sql
CREATE TABLE crawl_jobs (
  id BIGSERIAL PRIMARY KEY,
  source_org VARCHAR(50) NOT NULL,
  started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  finished_at TIMESTAMPTZ,
  status VARCHAR(20) NOT NULL,          -- running | success | failed | partial
  fetched_count INT DEFAULT 0,
  created_count INT DEFAULT 0,
  updated_count INT DEFAULT 0,
  failed_count INT DEFAULT 0,
  log TEXT
);
```

---

## 5) 크롤러/파서 전략

## 5.1 공통 원칙
1. **합법적 수집**: robots.txt, 이용약관, 저작권/재배포 제한 검토.
2. **증분 수집**: 마지막 수집시각/문서ID 기준 신규·변경 문서만 수집.
3. **재현성**: 원문(raw) 보관 + 해시 저장(content_hash).
4. **품질 제어**: 파싱 실패 문서 retry 큐 운영.

## 5.2 소스별 수집 전략
- **판례(하급심 포함)**
  - 사건번호, 선고일, 법원급, 사건명 메타 우선 확보.
  - 원문 포맷이 다양하면 HTML 우선, PDF 보조.
  - 동일 사건의 정정/재게시를 version 처리.

- **법제처 유권해석**
  - 해석번호, 회신일, 질의요지/회답요지 분리 저장.
  - 관련 법령 조문 링크를 topic_tags로 추가.

- **개인정보보호위원회 자료집**
  - 자료집/가이드/FAQ류를 문서유형으로 분류.
  - 개정판이 자주 나오는 문서는 title+발간일 기준 최신판 식별.

## 5.3 파싱/정제 전략
- **PDF 파서**: 페이지별 텍스트 추출, 표/머리말/꼬리말 제거 규칙 적용.
- **HTML 파서**: 본문 DOM 셀렉터 화이트리스트로 노이즈 제거.
- **Chunking 규칙**:
  - 1차: 목차/제목 단위 분리
  - 2차: 800~1,200자 기준 세분화
  - 3차: 인용 가능성을 위해 페이지/문단 위치 보존
- **정확도 중심 후처리**:
  - 판례 주문/이유/판단 부분 태깅
  - 유권해석 질의/회답 구획 태깅
  - 불명확 OCR 텍스트 confidence < 임계치 시 검수 대상 표시

---

## 6) GPTs 업로드 데이터 생성 전략

## 6.1 출력 포맷
MVP에선 아래 2가지 동시 생성:
1. **문서별 txt/md**: 사람이 읽고 검수 가능
2. **통합 JSONL**: 구조화된 질의/검색 실험용

예시(JSONL):
```json
{"doc_id":"COURT-2022DA12345","title":"...","source_org":"COURT","date":"2022-10-14","chunk_no":12,"citation":"p.4 para 2-3","text":"..."}
```

## 6.2 파일명 규칙
`[기관]_[유형]_[연도]_[제목축약]_[문서ID]_v[버전].md`

예)
- `COURT_CASE_2022_개인정보자기결정권_2022DA12345_v1.md`
- `MOLEG_INTERP_2021_주민번호처리_21-0123_v2.md`

## 6.3 인용 강제 블록
모든 chunk 상단에 메타데이터 헤더 삽입:
```text
[출처기관] COURT
[문서명] ...
[선고/발간일] 2022-10-14
[참조위치] p.4 para 2-3
[원문URL] https://...
```

---

## 7) API 명세 (FastAPI, 내부용)

Base URL: `/api/v1`

## 7.1 Crawl
### POST `/crawl/run`
- 설명: 소스별 수집 잡 실행
- Request
```json
{
  "source_org": "COURT",
  "full": false,
  "from_date": "2024-01-01"
}
```
- Response
```json
{
  "job_id": 123,
  "status": "running"
}
```

### GET `/crawl/jobs/{job_id}`
- 설명: 수집 상태 조회
- Response
```json
{
  "id": 123,
  "status": "success",
  "fetched_count": 240,
  "created_count": 72,
  "updated_count": 18,
  "failed_count": 3
}
```

## 7.2 Documents
### GET `/documents`
- 설명: 문서 목록/필터 조회
- Query
  - `source_org`, `source_type`, `court_level`, `from_date`, `to_date`, `q`, `page`, `size`

### GET `/documents/{id}`
- 설명: 문서 메타 + 최신 버전 + chunk 요약

### GET `/documents/{id}/chunks`
- 설명: chunk 전문 조회
- Query: `page`, `size`

## 7.3 Export
### POST `/export/gpts`
- 설명: GPTs 업로드용 파일 생성
- Request
```json
{
  "source_orgs": ["COURT", "MOLEG", "PIPC"],
  "from_date": "2020-01-01",
  "to_date": "2025-12-31",
  "format": "md"
}
```
- Response
```json
{
  "export_id": "exp_20250101_001",
  "files": 1240,
  "path": "data/exports/exp_20250101_001"
}
```

### GET `/export/{export_id}`
- 설명: 생성 결과 조회

---

## 8) 운영 배치 계획

- 매일 02:00: 증분 크롤링(`run_daily_ingestion.py`)
- 매일 04:00: 파싱 실패 재처리
- 매주 1회: GPTs 재업로드 패키지 생성
- 매월 1회: 랜덤 샘플 100건 인용 정확도 점검

---

## 9) 품질 지표 (정확도 우선)

1. **Citation Coverage**: 답변 근거가 명시된 비율 (목표 95%+)
2. **Citation Correctness**: 인용 위치/문서 일치율 (목표 98%+)
3. **Freshness Lag**: 원문 공개 후 반영까지 걸린 시간 (목표 7일 이내)
4. **Parser Success Rate**: 파싱 성공률 (목표 97%+)

---

## 10) MVP 이후 확장(Phase 2)

- 벡터DB + BM25 하이브리드 검색 추가
- 재랭커 도입(질문-근거 정합도 향상)
- 쟁점별 taxonomy 자동분류
- GPTs 외 내부 웹 검색 UI 병행 제공

---

## 11) 즉시 실행 체크리스트

- [ ] 소스별 수집 가능 범위(정책/약관) 확인
- [ ] PostgreSQL 스키마 생성 및 Alembic 초기화
- [ ] 크롤러 3종 최소 기능 구현
- [ ] PDF/HTML 파서 + chunker 구현
- [ ] GPTs export 파일 생성기 구현
- [ ] 주간 검수 프로세스(인용 정확도 점검표) 수립

