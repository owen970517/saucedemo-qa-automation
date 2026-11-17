"""실행 설정.

우선순위: CLI 옵션 > 환경변수 > 여기의 기본값.
- 환경변수는 이 모듈이 import될 때 읽는다.
- CLI 옵션은 conftest.py의 pytest_configure에서 `settings` 객체에 덮어쓴다.

모든 코드가 `settings` 객체 하나만 읽으므로, 값이 어디서 왔는지 신경 쓸 필요가 없다.
"""
import os
from dataclasses import dataclass

SUPPORTED_PLATFORMS = ("web",)  # 추후 "mobile" 추가
SUPPORTED_BROWSERS = ("chrome", "firefox")


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


@dataclass
class Settings:
    base_url: str
    platform: str
    browser: str
    headless: bool
    explicit_wait: float      # 요소를 기다리는 최대 시간(초)
    page_load_timeout: float  # 페이지 로딩을 기다리는 최대 시간(초)
    window_width: int
    window_height: int
    valid_password: str       # 테스트 계정 공통 비밀번호


def load_settings() -> Settings:
    return Settings(
        # 이 비밀번호는 SauceDemo 로그인 화면에 공개된 데모용 값이라 기본값으로 둔다.
        # 실제 서비스라면 기본값 없이 환경변수(CI에서는 secret)로만 주입해야 한다.
        valid_password=os.getenv("SAUCE_PASSWORD", "secret_sauce"),
        base_url=os.getenv("BASE_URL", "https://www.saucedemo.com").rstrip("/"),
        platform=os.getenv("PLATFORM", "web").lower(),
        browser=os.getenv("BROWSER", "chrome").lower(),
        headless=_env_bool("HEADLESS", False),
        explicit_wait=float(os.getenv("EXPLICIT_WAIT", "10")),
        page_load_timeout=float(os.getenv("PAGE_LOAD_TIMEOUT", "30")),
        window_width=int(os.getenv("WINDOW_WIDTH", "1920")),
        window_height=int(os.getenv("WINDOW_HEIGHT", "1080")),
    )


settings = load_settings()
