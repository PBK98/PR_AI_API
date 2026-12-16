# Claude 모델로 실행하기

기존 `python -m app` 실행 방식에 더해 Claude 기본 모델을 사용하는 별도 진입점을 제공합니다. `app/cli_claude.py`가 Claude 전용 환경변수를 선택하고 기존 처리 흐름을 재사용합니다.

## 실행

프로젝트 폴더에서 가상환경의 Python으로 실행합니다.

```bash
# 커밋 메시지 생성
.venv/bin/python -m app.cli_claude commit --safe-mode

# 파일별 생성 후 확인하고 실제 로컬 커밋
.venv/bin/python -m app.cli_claude commit --safe-mode --per-file --apply

# 저장소의 Markdown 템플릿을 사용하는 PR 초안
.venv/bin/python -m app.cli_claude pr --safe-mode

# 모델을 직접 선택하는 경우
.venv/bin/python -m app.cli_claude commit --safe-mode --model claude-haiku-4

# 도움말
.venv/bin/python -m app.cli_claude --help
```

기본 모델 ID는 `CLAUDE_MODEL`로 설정하며, 생략하면 `claude-sonnet-4`입니다. `--model`을 직접 지정하면 그 값이 우선합니다. 모델명은 교육기관이 제공하는 ID를 사용하며, 제공 여부와 권한은 해당 서비스 설정에 따릅니다.

## API 설정과 처리 방식

프로젝트 루트 `.env`에 다음 항목을 설정합니다. 기존 `AI_API_KEY`, `AI_BASE_URL`과 분리되어 있으므로 실행 모듈을 바꾸면 사용할 키도 바뀝니다.

```dotenv
CLAUDE_API_KEY="발급받은 Claude 호환 키"
CLAUDE_BASE_URL=https://copa.codyssey.kr/v1
CLAUDE_MODEL=claude-sonnet-4
```

Claude용 설정이 비어 있으면 일반 API 키로 자동 대체하지 않습니다. 내부에서는 실행 중에만 전용 값을 공통 코드의 `AI_API_KEY`·`AI_BASE_URL`에 연결하고 종료 시 원래 환경을 복원합니다.

 교육기관의 **OpenAI 호환 Chat Completions** 경로로 Claude 모델을 요청하는 방식입니다. Anthropic 전용 키나 `/v1/messages`를 사용하는 별도 클라이언트가 아닙니다. 추가 패키지는 필요하지 않습니다.

```text
app.cli_claude: 기본 모델 인자 추가
→ runner.main(): 기존 명령 검증·Git 조회
→ generation.py: 기존 커밋·PR 생성 흐름
→ ai_client.py: Claude 모델 ID로 호환 API 요청
→ 기존 응답 검증·출력·선택적 커밋
```

안전 모드, API 키·서버 주소 마스킹, 파일별 최대 10개씩 자동 분할, 전체 메시지 생성 후 사용자 확인 절차를 재사용합니다. `--apply`가 없으면 메시지만 출력합니다. `pr`은 초안을 출력하며 원격 PR을 게시하지 않습니다.

기존 VS Code·Antigravity 단축키는 기존 실행 스크립트를 호출하므로 해당 단축키의 모델은 변경되지 않습니다. 이 Claude 진입점은 위 명령으로 별도 실행합니다.

현재 셸의 `CLAUDE_*` 환경변수가 도구 프로젝트 루트의 `.env`보다 우선합니다.

일반 모델은 `python -m app`, Claude는 `python -m app.cli_claude`로 실행합니다. `.py` 파일명을 수동으로 계속 바꾸지 않고 진입 모듈 이름을 선택하면 됩니다.
