# DocsOps AI

> 🚧 **Work in Progress**  
> 공개 제품 문서를 수집·버전관리하고, 질문 유형에 따라 검색 전략과 응답 정책을 라우팅하는 **Agentic Support Workflow Assistant**를 구현하기 위한 프로젝트입니다.

DocsOps AI는 현재 **기획 및 초기 설계 단계**에 있는 프로젝트입니다.  
아직 모든 기능이 구현된 상태는 아니며, README에 적힌 기능들은 프로젝트의 목표 아키텍처와 개발 예정 범위를 설명합니다.

이 저장소는 단순한 문서 챗봇이 아니라, 변경되는 제품 문서를 운영 흐름에 반영하고, 확신이 낮은 답변은 무리하게 생성하지 않으며, 필요한 경우 human review queue로 넘기는 **운영형 RAG 백엔드**를 만드는 것을 목표로 합니다.

---

## 현재 상태

```text
Status: Planning / Pre-implementation
```

현재 진행 상황은 다음과 같습니다.

- 프로젝트 아이디어 및 문제 정의 완료
- 핵심 기능 범위 정의 완료
- 시스템 아키텍처 초안 작성 완료
- API 구조 초안 작성 완료
- DB 스키마 초안 작성 완료
- 12주 개발 계획 수립 완료
- 실제 백엔드 구현은 아직 진행 전 또는 초기 단계

> 이 README는 현재 구현 완료 문서가 아니라, 앞으로 구현할 시스템의 방향과 설계 의도를 설명하는 문서입니다.

---

## 프로젝트 목표

DocsOps AI의 목표는 공개 제품 문서를 기반으로 한 지원 업무용 AI 시스템을 구현하는 것입니다.

일반적인 RAG 챗봇은 사용자의 질문에 대해 관련 문서를 검색하고 답변을 생성합니다.  
하지만 실제 기술지원 환경에서는 다음과 같은 문제가 있습니다.

- 문서가 docs, FAQ, troubleshooting, changelog 등 여러 위치에 흩어져 있음
- 질문 유형에 따라 참고해야 하는 문서가 달라짐
- changelog가 기존 docs보다 더 최신 정보를 담고 있을 수 있음
- 문서 변경으로 인해 기존 답변이 stale해질 수 있음
- 후속 질문은 이전 대화 맥락 없이는 정확도가 낮아짐
- 근거가 부족한 질문에 AI가 단정적으로 답변하면 위험함
- 낮은 확신도, 문서 충돌, 애매한 질문은 사람이 검토할 수 있어야 함

DocsOps AI는 이러한 문제를 해결하기 위해 다음 흐름을 목표로 합니다.

```text
Question
  → Query Classification
  → Routing Policy
  → Hybrid Retrieval
  → Grounded Answer Generation
  → Confidence Check
  → Answer / Clarify / Fallback / Review Queue
```

---

## 핵심 아이디어

이 프로젝트의 핵심은 “문서를 넣고 질문하는 챗봇”이 아닙니다.

목표는 다음에 가깝습니다.

> 변경되는 문서를 지속적으로 반영하면서, 질문 유형에 따라 시스템이 다르게 행동하고, 확신이 낮으면 답변을 멈추고 검토 흐름으로 넘기는 Support Workflow Backend

즉, 단순히 LLM을 붙이는 것이 아니라 다음 요소를 함께 설계합니다.

- RAG
- Query Routing
- Multi-turn Session
- SSE Streaming
- Confidence-based Fallback
- Review Queue
- Document Change Detection
- Ground Truth 기반 평가

---

## 구현 예정 기능

아래 기능들은 현재 구현 완료 상태가 아니라, MVP에서 구현할 예정인 기능입니다.

### 1. Document Collection

공개 제품 문서를 수집하고 저장합니다.

예정 기능:

- 공식 docs 수집
- FAQ 수집
- troubleshooting 문서 수집
- changelog / release notes 수집
- 원문 저장
- 정규화 텍스트 저장
- content hash 기반 변경 감지

---

### 2. Document Versioning

문서가 변경될 때마다 버전을 관리합니다.

예정 기능:

- 문서별 최신 버전 관리
- 이전 버전 보존
- 변경 diff 생성
- 변경된 문서 기반 stale-answer 후보 생성

---

### 3. Hybrid Retrieval

질문에 맞는 문서를 검색합니다.

예정 기능:

- keyword search
- vector search
- hybrid merge
- source type별 가중치
- version metadata filter
- docs / FAQ / changelog / troubleshooting 우선순위 조정

---

### 4. Query Classification

사용자 질문의 유형을 분류합니다.

예정 query type:

```text
fact_lookup
how_to
troubleshooting
version_specific
change_log
ambiguous
out_of_scope
```

---

### 5. Routing Policy

질문 유형에 따라 검색 전략과 응답 정책을 다르게 적용합니다.

| Query Type | Planned Behavior |
| --- | --- |
| `fact_lookup` | 공식 docs 우선 검색, 짧은 factual answer |
| `how_to` | docs + FAQ 중심 검색, 단계별 답변 |
| `troubleshooting` | troubleshooting / known issues / FAQ 우선 검색 |
| `version_specific` | version metadata filter 적용 |
| `change_log` | changelog / release notes 우선 검색 |
| `ambiguous` | 답변보다 clarifying question 우선 |
| `out_of_scope` | retrieval 없이 fallback |

---

### 6. Multi-turn Chat Session

후속 질문에서 이전 대화 맥락을 활용합니다.

예정 기능:

- session 생성
- message 저장
- 최근 대화 turn 활용
- session summary 기반 memory
- context drift 감지 시 clarifying question 반환

---

### 7. SSE Streaming

응답 생성 과정을 단계별 이벤트로 스트리밍합니다.

예정 이벤트:

```text
classification_started
classified_query_type
retrieval_started
retrieval_candidates
draft_started
token
citations_ready
fallback_triggered
final_answer
```

목표는 단순 token streaming이 아니라, 사용자가 시스템이 어떤 단계를 거쳐 답변하는지 볼 수 있게 하는 것입니다.

---

### 8. Confidence Heuristic

검색 결과와 생성 답변의 신뢰도를 계산해 응답 정책을 결정합니다.

예정 구성 요소:

- retrieval quality
- source agreement
- version freshness
- answer completeness

예시 점수식:

```text
confidence =
  0.35 * retrieval_quality
+ 0.25 * source_agreement
+ 0.20 * version_freshness
+ 0.20 * answer_completeness
```

예정 정책:

| Confidence | Planned Behavior |
| --- | --- |
| `>= 0.75` | normal answer |
| `0.45 ~ 0.75` | cautious answer + citation 강조 |
| `< 0.45` | fallback 또는 review queue 생성 |

---

### 9. Review Queue

AI가 확신하기 어려운 상황을 사람이 검토할 수 있도록 review item을 생성합니다.

예정 review item type:

```text
low_confidence
changed_doc
conflict
ambiguous_query
repeated_negative_feedback
```

예정 트리거:

- retrieval score가 낮음
- 상위 문서 간 내용 충돌
- docs와 changelog가 불일치
- cited document가 변경됨
- 사용자의 negative feedback이 반복됨
- 질문이 모호하거나 범위 밖임

---

## 시스템 아키텍처 초안

```text
                  ┌──────────────────┐
                  │   Public Docs     │
                  │ Docs / FAQ / Log  │
                  └─────────┬────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────┐
│                    Collector                     │
│  fetch docs / normalize / hash / detect changes  │
└───────────────────────┬──────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────┐
│                    Processor                     │
│  parse / clean / chunk / embed / diff / metadata │
└───────────────────────┬──────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────┐
│                PostgreSQL + pgvector             │
│ documents / versions / chunks / embeddings       │
└───────────────────────┬──────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────┐
│                    Retriever                     │
│ keyword search + vector search + hybrid merge    │
└───────────────────────┬──────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────┐
│                      Router                      │
│ query classifier + routing policy + fallback     │
└───────────────────────┬──────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────┐
│                  Chat Service                    │
│ sessions / memory / answer / citation / SSE      │
└───────────────────────┬──────────────────────────┘
                        │
                        ▼
┌──────────────────────────────────────────────────┐
│                 Review Manager                   │
│ low confidence / changed docs / conflicts        │
└──────────────────────────────────────────────────┘
```

---

## 기술 스택 예정

### Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy

### Database

- PostgreSQL
- pgvector

### Crawling & Parsing

- httpx
- BeautifulSoup
- lxml
- trafilatura

### Search & AI

- Embedding model
- Generation model
- Hybrid retrieval
- Rule-based router
- Lightweight LLM classifier

### Scheduling

- APScheduler 또는 cron

### Infra

- Docker
- Docker Compose

### Frontend

- Minimal chat UI
- Citation panel
- Review queue page

---

## API 설계 초안

> 아래 API는 현재 구현 완료된 엔드포인트가 아니라, 구현 예정인 API 설계안입니다.

### Sessions & Chat

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/sessions` | 새 대화 세션 생성 |
| `GET` | `/sessions/{id}` | 세션 상세 조회 |
| `GET` | `/sessions/{id}/messages` | 세션 메시지 목록 조회 |
| `POST` | `/sessions/{id}/messages` | 메시지 전송 |
| `POST` | `/sessions/{id}/messages/stream` | SSE 스트리밍 응답 |

### Search

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/search` | 검색 요청 |
| `POST` | `/retrieve/debug` | retrieval 디버깅 |

### Documents

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/documents` | 문서 목록 조회 |
| `GET` | `/documents/{id}` | 문서 상세 조회 |
| `GET` | `/documents/{id}/versions` | 문서 버전 목록 조회 |
| `GET` | `/documents/{id}/diff` | 문서 변경 diff 조회 |

### Review

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/review-items` | 리뷰 큐 목록 조회 |
| `PATCH` | `/review-items/{id}` | 리뷰 상태 변경 |
| `POST` | `/feedback` | 사용자 피드백 저장 |

### Operations

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/ingest/run` | 문서 수집 작업 실행 |
| `GET` | `/jobs` | 작업 로그 조회 |
| `GET` | `/health` | 헬스 체크 |

---

## DB 스키마 초안

> 현재 확정된 스키마가 아니라, MVP 구현을 위한 초기 설계안입니다.

```text
sources
- id
- name
- type
- base_url

documents
- id
- source_id
- title
- url
- category
- latest_version_id
- updated_at

document_versions
- id
- document_id
- content_hash
- raw_text
- normalized_text
- created_at

chunks
- id
- document_version_id
- chunk_text
- metadata_json
- embedding

chat_sessions
- id
- title
- session_summary
- created_at

messages
- id
- session_id
- role
- content
- query_type
- confidence
- cited_document_ids
- created_at

review_items
- id
- type
- related_document_id
- related_message_id
- trigger_reason
- status
- note

feedback
- id
- session_id
- message_id
- rating
- comment

job_logs
- id
- job_type
- status
- started_at
- finished_at
- message
```

---

## 예상 프로젝트 구조

```text
docsops-ai/
├── app/
│   ├── api/
│   ├── core/
│   ├── collector/
│   ├── processor/
│   ├── retrieval/
│   ├── router/
│   ├── chat/
│   ├── review/
│   ├── models/
│   └── main.py
├── evals/
│   ├── ground_truth.jsonl
│   └── run_eval.py
├── frontend/
├── migrations/
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
└── README.md
```

---

## 실행 방법

아직 실행 가능한 애플리케이션이 준비되지 않았습니다.

향후 MVP 구현 후 아래 실행 방법을 제공할 예정입니다.

```bash
git clone https://github.com/your-username/docsops-ai.git
cd docsops-ai

cp .env.example .env
docker compose up --build
```

예정 health check:

```bash
curl http://localhost:8000/health
```

---

## 평가 계획

DocsOps AI는 단순히 “답변이 그럴듯한지”가 아니라, 재현 가능한 평가를 목표로 합니다.

평가 예정 항목:

1. Query classification accuracy
2. Retrieval quality
3. Grounded answer ratio
4. Multi-turn context retention
5. Fallback correctness
6. Stale-answer detection accuracy

### Ground Truth 예시

```json
{
  "question_id": "q_001",
  "question": "1.2 버전에서 API 키 발급은 어떻게 해?",
  "expected_intent": "how_to",
  "expected_behavior": "answer",
  "gold_document_ids": ["doc_auth_v1_2"],
  "allowed_document_ids": ["doc_auth_v1_2", "doc_auth_latest"],
  "required_keywords": ["Dashboard", "Settings", "Generate Key"],
  "required_facts": [
    "API key is generated from Settings",
    "The flow changed in version 1.2"
  ],
  "forbidden_claims": [
    "API key can be generated from the legacy admin page"
  ],
  "expected_version": "1.2",
  "multi_turn_context": null
}
```

---

## MVP 개발 계획

| Phase | Goal |
| --- | --- |
| 1 | 대상 제품 선정, source 3종 확정, DB/API 설계 |
| 2 | collector 구현, docs/FAQ/changelog 수집, hash 저장 |
| 3 | chunking, embedding, hybrid retrieval |
| 4 | query classifier, routing policy, search API |
| 5 | session, follow-up memory, message API |
| 6 | SSE stream endpoint, 단계별 이벤트 스트리밍 |
| 7 | confidence heuristic, fallback, review queue |
| 8 | 문서 버전관리, diff, stale-answer candidate 처리 |
| 9 | 평가셋 구축 및 evaluation script 작성 |
| 10 | Docker Compose, demo guide, portfolio 정리 |

---

## 구현 우선순위

### 1차 MVP

- 문서 수집
- 문서 저장 및 버전관리
- chunking
- embedding
- hybrid retrieval
- query classification
- routing policy
- citation 포함 답변
- FastAPI 기반 API

### 2차 MVP

- multi-turn session
- SSE streaming
- confidence heuristic
- fallback
- review queue
- feedback 저장

### 3차 개선

- stale-answer detection
- evaluation report
- minimal frontend
- demo video
- portfolio PDF

---

## 포트폴리오에서 보여주려는 역량

이 프로젝트는 다음 역량을 보여주기 위해 설계 중입니다.

- FastAPI 기반 API 서버 설계
- PostgreSQL + pgvector 기반 검색 시스템
- 문서 수집, 정규화, 인덱싱 파이프라인
- RAG 품질 개선을 위한 hybrid retrieval
- query classification과 routing policy 설계
- SSE 기반 스트리밍 응답
- 멀티턴 대화와 session memory
- confidence 기반 fallback
- human-in-the-loop review queue
- ground truth 기반 평가셋 설계
- Docker Compose 기반 재현 가능한 실행 환경

---

## 이 프로젝트가 일반 RAG 데모와 다른 점

일반적인 RAG 프로젝트는 다음 흐름에 집중합니다.

```text
retrieve → generate
```

DocsOps AI는 다음 흐름을 목표로 합니다.

```text
classify → route → retrieve → verify confidence → answer or fallback → review
```

즉, 핵심은 답변 생성 자체보다 **지원 업무에 안전하게 들어갈 수 있는 운영 흐름**입니다.

---

## License

This project is planned to be released under the MIT License.

---

## Notes

이 저장소는 현재 구현 전 또는 초기 구현 단계의 프로젝트입니다.  
따라서 README의 일부 내용은 구현 과정에서 변경될 수 있습니다.

구현이 진행되면 다음 문서를 추가할 예정입니다.

- API specification
- Architecture Decision Records
- Evaluation report
- Demo guide
- Deployment guide
