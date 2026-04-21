# Contributing Guide

> 이 문서는 DocsOps AI 프로젝트의 Git 사용 규칙, 브랜치 전략, 커밋 메시지 규칙, 병합 방식, PR 및 이슈 작성 기준을 정의합니다.  
> 현재 프로젝트는 초기 구현 단계이므로, 복잡한 협업 규칙보다 **일관성, 추적 가능성, 그리고 엔지니어링 의사결정 기록**을 우선합니다.

---

## 1. 문서 목적

이 문서는 다음을 명확히 하기 위해 작성되었습니다.

- 어떤 브랜치에서 작업할지
- 커밋 메시지를 어떻게 작성할지
- 기능 개발 후 어떤 방식으로 병합할지
- PR과 이슈를 만들 때 무엇을 고민하고 기록할지
- AI 파이프라인(수집, 검색, 라우팅, 평가 등)의 변경 이력을 어떻게 관리할지

이러한 규칙을 통해 프로젝트가 커져도 변경 내역을 쉽게 추적하고, 개발 과정의 **Why**와 **How**를 명확히 남겨 시스템의 신뢰도를 높입니다.

---

## 2. Git Workflow

DocsOps AI는 단순한 GitHub Flow 기반으로 관리합니다.

```text
main
  └── feature/*
  └── fix/*
  └── docs/*
  └── refactor/*
  └── test/*
  └── chore/*
```

기본 원칙은 다음과 같습니다.

1. `main` 브랜치는 항상 안정적인 상태를 유지합니다.
2. 모든 작업은 별도 브랜치에서 진행합니다.
3. 작업이 끝나면 Pull Request를 통해 `main`에 병합합니다.
4. 직접 `main`에 커밋하지 않습니다.

---

## 3. Branch Naming Convention

브랜치 이름은 다음 형식을 따릅니다.

```text
<type>/<short-description>
```

예시:

```text
feature/document-collector
feature/hybrid-retrieval
feature/query-router
fix/session-memory-bug
docs/update-readme
refactor/confidence-scoring
test/retrieval-evaluation
chore/add-docker-compose
```

### Branch Type

| Type | Description |
| --- | --- |
| `feature` | 새로운 기능 개발 |
| `fix` | 버그 수정 |
| `docs` | 문서 수정 |
| `refactor` | 기능 변화 없는 코드 구조 개선 |
| `test` | 테스트 코드 추가 또는 수정 |
| `chore` | 설정, 빌드, 의존성 등 기타 작업 |

---

## 4. Commit Message Convention

커밋 메시지는 Conventional Commits 스타일에 **모듈 범위(scope)**를 더해 작성합니다.

```text
<type>(<scope>): <summary>
```

예시:

```text
feat(router): implement query type classifier
refactor(retriever): update confidence scoring logic
test(eval): add ground truth for troubleshooting queries
docs(readme): update database schema section
chore(infra): add docker compose config
```

브랜치 이름에는 `feature/*`를 사용하지만, 커밋 타입은 Conventional Commits에 맞춰 `feat`를 사용합니다.

예시:

```text
branch: feature/query-router
commit: feat(router): implement query type classifier
```

### Commit Type

| Type | Description |
| --- | --- |
| `feat` | 새로운 기능 추가 |
| `fix` | 버그 수정 |
| `docs` | 문서 추가 또는 수정 |
| `refactor` | 기능 변경 없는 리팩토링 |
| `test` | 테스트 추가 또는 수정 |
| `chore` | 빌드, 설정, 패키지 관리 등 |
| `style` | 코드 포맷팅, 공백, import 정리 등 |
| `perf` | 성능 개선 |

---

## 5. Recommended Scopes

DocsOps AI의 시스템 아키텍처에 따라 아래의 scope를 활용하여 변경 영역을 명확히 합니다.

| Scope | Description |
| --- | --- |
| `collector` | 문서 수집, source fetch, content hash 관리 |
| `processor` | 문서 정규화, chunking, embedding 전처리 |
| `retriever` | keyword search, vector search, hybrid merge |
| `router` | query classification, routing policy, fallback decision |
| `chat` | session, message, streaming, answer generation |
| `review` | review queue, human-in-the-loop workflow |
| `eval` | ground truth, evaluation script, scoring logic |
| `infra` | PostgreSQL, pgvector, Docker, deployment, environment config |
| `api` | FastAPI endpoint, request/response schema |
| `model` | SQLAlchemy model, DB schema, migration |
| `prompt` | prompt template, system instruction, response policy |
| `docs` | README, CONTRIBUTING, architecture docs, ADR |

scope는 변경의 중심이 되는 영역을 기준으로 선택합니다.

예시:

```text
feat(collector): add changelog document fetcher
feat(processor): add content hash utility
feat(router): classify troubleshooting queries
feat(review): create low confidence review item
test(eval): add routing ground truth cases
chore(infra): add postgres service to docker compose
```

---

## 6. Commit Message Rules

커밋 메시지는 다음 질문에 답할 수 있어야 합니다.

> 이 커밋이 무엇을 변경했는가?

### Good

```text
feat(retriever): add hybrid retrieval interface
docs(readme): document planned API endpoints
fix(router): prevent unsupported answer generation
refactor(chat): separate session service from response generator
test(eval): add fallback behavior test cases
```

### Bad

```text
update
fix bug
final
asdf
working
feature: implement everything
```

---

## 7. Commit Granularity

커밋은 **하나의 목적** 단위로 나눕니다.

권장 기준:

- 하나의 커밋은 하나의 목적만 가집니다.
- 기능 구현과 문서 수정을 가능하면 분리합니다.
- 리팩토링과 기능 변경을 같은 커밋에 섞지 않습니다.
- AI 파이프라인 변경은 평가 기준 또는 검증 방법을 함께 남기는 것을 권장합니다.

### Good

```text
feat(model): add document version model
feat(processor): add content hash utility
docs(readme): update database schema section
test(eval): add document versioning test cases
```

### Bad

```text
feat(processor): implement document processor and update docs
```

---

## 8. Issue Convention

이슈는 작업 단위를 추적하고, 개발 전 목표와 평가 기준을 명확히 하기 위해 사용합니다.

### Issue Title 예시

```text
[Feature] Implement document collector for changelogs
[Eval] Design ground truth schema for routing
[Refactor] Separate confidence scoring logic
[Docs] Update architecture overview
```

### Issue Template

```markdown
## Goal

- 이 이슈가 해결하고자 하는 핵심 목표를 작성합니다.

## Tasks

- [ ] 작업 1
- [ ] 작업 2
- [ ] 작업 3

## Evaluation

- [ ] 어떤 Ground Truth 셋을 통과해야 하는가? (해당하는 경우)
- [ ] 예상되는 시스템 동작 변화는 무엇인가?
- [ ] Confidence score, routing result, retrieval result 등 확인해야 할 항목은 무엇인가?

## Notes

- 사전 조사 내용이나 추가 고려사항을 작성합니다.
```

---

## 9. Pull Request Rules

작업 브랜치에서 기능 구현이 끝나면 Pull Request를 생성합니다.

PR은 코드 리뷰뿐만 아니라 **엔지니어링 의사결정을 기록하는 공간**으로 사용합니다.

### PR Title 예시

```text
feat(router): add rule-based query classifier
fix(retriever): handle empty retrieval results
docs(readme): update MVP development plan
chore(infra): add docker compose config
```

### PR Template

```markdown
## Summary

- 어떤 문제를 해결하거나 기능을 추가했는지 요약합니다.

## Design Decisions

- **Why:** 왜 이 기술/방식/구조를 선택했는가?
- **How:** 어떻게 구현하고 구조를 설계했는가?

## Changes

- 주요 변경 사항
- 추가된 파일 또는 모듈
- 수정된 동작

## Test & Evaluation

- 실행한 테스트 명령어
- 평가셋 또는 Ground Truth 통과 여부
- 수동으로 확인한 프롬프트/응답 결과
- 확인한 API endpoint 또는 DB 동작

## Checklist

- [ ] 커밋 메시지가 규칙을 따릅니다.
- [ ] 불필요한 파일이 포함되지 않았습니다.
- [ ] 로컬에서 실행 또는 테스트를 확인했습니다.
- [ ] README 또는 관련 문서를 업데이트했습니다. (필요한 경우)
- [ ] AI 파이프라인 변경 시 평가 기준을 기록했습니다. (필요한 경우)

## Notes

- 아직 남은 작업
- 개선 여지가 있는 부분
- 후속 이슈로 분리할 내용
```

---

## 10. Test & Evaluation Guidelines

DocsOps AI는 단순히 기능이 실행되는지만 보는 것이 아니라, 검색·라우팅·응답 정책이 기대한 대로 동작하는지 확인하는 것을 중요하게 봅니다.

가능하면 PR에 다음 중 하나 이상을 기록합니다.

- 실행한 테스트 명령어
- 수동으로 호출한 API endpoint
- 사용한 질문 예시
- 기대한 query type
- 실제 query type
- retrieval 결과의 적절성
- confidence score 변화
- fallback 또는 review queue 생성 여부

예시:

```markdown
## Test & Evaluation

- Run `pytest`
- Run `uvicorn app.main:app --reload`
- Checked `POST /search` with troubleshooting query
- Expected query type: `troubleshooting`
- Actual query type: `troubleshooting`
- Confirmed fallback is triggered when retrieval result is empty
```

---

## 11. Merge Policy

기본 병합 방식은 다음을 권장합니다.

```text
Squash and merge
```

이유:

- 작은 커밋들이 하나의 의미 있는 변경 단위로 `main`에 정리됩니다.
- `main` 브랜치의 히스토리가 깔끔하게 유지됩니다.
- 포트폴리오 관점에서 변경 흐름과 의사결정 단위(PR)를 읽기 쉽습니다.

단, 기능 개발 과정을 세부 커밋으로 남기고 싶을 때는 일반 merge commit을 사용할 수 있습니다.

### 권장 기준

| Situation | Merge Method |
| --- | --- |
| 작은 기능 추가 | Squash and merge |
| 문서 수정 | Squash and merge |
| 버그 수정 | Squash and merge |
| 여러 단계의 큰 기능 | Merge commit 가능 |
| 실험적 작업 | main 병합 전 정리 후 squash |

---

## 12. Main Branch Protection

`main` 브랜치의 안정성을 위해 가능하면 아래 브랜치 보호 규칙을 설정합니다.

- Require a pull request before merging
- Require status checks to pass before merging
- Do not allow force push
- Do not allow direct push to `main`

초기 개인 프로젝트에서는 필수는 아니지만, 포트폴리오 관점에서는 브랜치 보호 설정을 해두면 협업 습관과 운영 안정성을 보여주기 좋습니다.

---

## 13. Labels

이슈와 PR의 성격을 명확히 하기 위해 다음 라벨을 사용합니다.

| Label | Description |
| --- | --- |
| `feature` | 기능 개발 |
| `bug` | 버그 수정 |
| `docs` | 문서 작업 |
| `refactor` | 구조 개선 |
| `test` | 단위/통합 테스트 |
| `infra` | Docker, DB, 환경 설정 |
| `eval` | 평가셋, Ground Truth, 채점 스크립트 |
| `research` | 아키텍처 설계 조사 또는 기술 검토 |
| `prompt` | 프롬프트 엔지니어링 및 템플릿 수정 |
| `data` | 문서 수집, 파싱, 정규화 파이프라인 |

---

## 14. Security Rules

민감 정보와 로컬 개발 산출물은 Git에 포함하지 않습니다.

- `.env` 파일은 커밋하지 않습니다.
- API key, DB password, token 등 민감 정보는 커밋하지 않습니다.
- 필요한 환경 변수는 `.env.example`에 이름만 기록합니다.
- `.venv/`, `__pycache__/`, `.pytest_cache/` 등 로컬 생성 파일은 커밋하지 않습니다.
- 실수로 민감 정보를 커밋했다면 즉시 키를 폐기하고 새 키로 교체합니다.

예시:

```text
.env
.venv/
__pycache__/
.pytest_cache/
```

---

## 15. Recommended Development Flow

권장 작업 흐름은 다음과 같습니다.

1. 이슈 생성: 작업 목표와 평가 기준을 정의합니다.
2. 브랜치 생성: 이슈에 맞는 브랜치를 생성합니다.
3. 작업 및 커밋: scope를 명시하여 작은 단위로 커밋합니다.
4. PR 생성: 변경 내용과 의사결정 배경을 기록합니다.
5. 테스트 및 평가: 실행 결과와 검증 내용을 PR에 남깁니다.
6. 병합: 검토 완료 후 Squash and merge로 `main`에 반영합니다.

예시:

```bash
git checkout main
git pull origin main

git checkout -b feature/document-collector

# 작업 진행
git add app/collector
git commit -m "feat(collector): add document collector skeleton"

git add app/processor/hash.py
git commit -m "feat(processor): add content hash utility"

git push origin feature/document-collector
```

그 후 GitHub에서 Pull Request를 생성합니다.

---

## 16. Example Workflow

문서 수집기 기능을 개발하는 경우:

```bash
git checkout main
git pull origin main
git checkout -b feature/document-collector
```

커밋 예시:

```bash
git add app/collector
git commit -m "feat(collector): add document collector skeleton"

git add app/processor/hash.py
git commit -m "feat(processor): add content hash utility"

git add README.md
git commit -m "docs(readme): update collector design section"
```

PR 제목:

```text
feat(collector): add document collector skeleton
```

PR 설명에는 다음을 포함합니다.

```markdown
## Summary

- Add initial document collector skeleton.

## Design Decisions

- **Why:** Document collection is the first step of the RAG pipeline.
- **How:** Start with a simple collector interface before adding product-specific crawlers.

## Changes

- Add collector package
- Add collector interface
- Add content hash utility

## Test & Evaluation

- Run import check
- Confirm collector skeleton can be initialized

## Notes

- Product-specific fetchers will be added in later issues.
```

병합 방식:

```text
Squash and merge
```

---

## 17. Rules Summary

이 프로젝트의 Git 규칙 요약:

```text
- main에는 직접 커밋하지 않습니다.
- 작업은 별도 브랜치에서 진행합니다.
- 브랜치 이름은 <type>/<short-description> 형식을 따릅니다.
- 커밋 메시지는 <type>(<scope>): <summary> 형식을 따릅니다.
- feature 브랜치를 사용하되 커밋 타입은 feat를 사용합니다.
- 하나의 커밋은 하나의 목적만 가집니다.
- 구현, 문서, 리팩토링 커밋을 가능하면 분리합니다.
- PR에는 변경 내용뿐 아니라 의사결정 배경을 기록합니다.
- AI 파이프라인 변경은 가능한 경우 평가 기준을 함께 남깁니다.
- 기본 병합 방식은 Squash and merge를 사용합니다.
- 민감 정보와 로컬 개발 산출물은 커밋하지 않습니다.
```

---

## 18. Current Project Note

DocsOps AI는 현재 구현 전 또는 초기 구현 단계입니다.

따라서 이 문서의 규칙은 프로젝트 진행 상황에 따라 변경될 수 있습니다.

초기에는 단순한 규칙을 유지하고, 프로젝트 규모가 커질수록 테스트, 리뷰, 배포 관련 규칙을 점진적으로 추가합니다.
