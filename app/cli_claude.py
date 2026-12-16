"""Claude 전용 설정으로 실행하는 진입점: python -m app.cli_claude."""

from contextlib import contextmanager
import os
from pathlib import Path
import sys

from .runner import main as run_app


DEFAULT_CLAUDE_MODEL = "claude-sonnet-4"


@contextmanager
def claude_environment():
    """Claude 설정을 공통 요청 코드에 연결하고 실행 후 기존 설정을 복구한다."""
    # 도구의 .env를 읽어 다른 작업 디렉터리에서도 같은 Claude 설정을 사용한다.
    from dotenv import dotenv_values

    settings = dotenv_values(Path(__file__).resolve().parent.parent / ".env", interpolate=False)
    claude_key = os.environ.get("CLAUDE_API_KEY", settings.get("CLAUDE_API_KEY") or "").strip()
    claude_url = os.environ.get("CLAUDE_BASE_URL", settings.get("CLAUDE_BASE_URL") or "").strip()
    claude_model = os.environ.get("CLAUDE_MODEL", settings.get("CLAUDE_MODEL") or "").strip()

    # 일반 AI 키로 조용히 대체하지 않고 Claude 전용 값만 사용한다.
    previous = {name: os.environ.get(name) for name in ("AI_API_KEY", "AI_BASE_URL")}
    os.environ["AI_API_KEY"] = claude_key
    os.environ["AI_BASE_URL"] = claude_url
    try:
        yield claude_model or DEFAULT_CLAUDE_MODEL
    finally:
        for name, value in previous.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def main() -> int:
    """Claude 설정을 적용하고 기존 CLI·안전 모드·확인 절차를 실행한다."""
    original_arguments = sys.argv
    # 도움말에는 AI 설정이나 외부 패키지가 필요하지 않다.
    if "--help" in original_arguments[1:] or "-h" in original_arguments[1:]:
        return run_app()
    try:
        with claude_environment() as model:
            # 사용자가 뒤에 지정한 --model이 환경변수보다 우선한다.
            sys.argv = [original_arguments[0], "--model", model, *original_arguments[1:]]
            return run_app()
    except ImportError:
        print("[ERROR] python -m pip install -r requirements.txt 를 먼저 실행하세요.", file=sys.stderr)
        return 1
    finally:
        # 테스트나 다른 Python 코드에서 호출해도 원래 인자를 보존한다.
        sys.argv = original_arguments


if __name__ == "__main__":
    raise SystemExit(main())
