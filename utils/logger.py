"""로거.

출력 형식과 레벨은 pytest.ini(log_level, log_format)에서 관리한다.
pytest가 테스트별로 로그를 수집해 실패한 테스트의 로그만 보여주므로,
여기서는 handler를 직접 붙이지 않고 이름 규칙만 통일한다.
"""
import logging


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(f"qa.{name}")
