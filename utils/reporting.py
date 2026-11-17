"""Allure 리포트 관련 도우미: 단계(step) 표시, 실패 증거 첨부."""
import functools
import inspect

import allure
from selenium.common.exceptions import NoAlertPresentException, WebDriverException

from utils.logger import get_logger

logger = get_logger(__name__)


def step(title: str):
    """Page Object 메서드를 Allure 리포트의 한 단계로 표시하는 decorator.

    사용: @step("상품 담기: {name}")  → 리포트에 "상품 담기: Sauce Labs Backpack"

    allure.step을 decorator로 직접 쓰면 메서드의 모든 인자가 리포트에 기록되어
    비밀번호까지 남는다. 이 decorator는 제목에 쓴 인자만 표시한다.
    """
    def decorator(func):
        signature = inspect.signature(func)

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            bound = signature.bind(*args, **kwargs)
            bound.apply_defaults()
            with allure.step(title.format(**bound.arguments)):
                return func(*args, **kwargs)

        return wrapper

    return decorator


def attach_failure_evidence(driver, browser: str) -> None:
    """실패 시점의 화면 상태를 Allure 리포트에 첨부한다.

    증거 수집 중 오류가 나도 테스트 결과를 바꾸면 안 되므로, 항목마다 예외를 잡고 넘어간다.
    """
    # 알림창이 떠 있으면 스크린샷을 찍을 수 없다. 문구를 기록하고 닫는다.
    try:
        alert = driver.switch_to.alert
        allure.attach(alert.text, name="브라우저 알림창 문구", attachment_type=allure.attachment_type.TEXT)
        alert.accept()
    except NoAlertPresentException:
        pass
    except WebDriverException as error:
        logger.warning("알림창 확인 실패: %s", error.msg)

    evidence = [
        ("스크린샷", allure.attachment_type.PNG, driver.get_screenshot_as_png),
        ("현재 URL", allure.attachment_type.TEXT, lambda: driver.current_url),
        ("페이지 소스", allure.attachment_type.HTML, lambda: driver.page_source),
    ]
    # 브라우저 콘솔 로그 조회는 Chrome 계열 드라이버만 지원한다.
    if browser == "chrome":
        evidence.append(("브라우저 콘솔 로그", allure.attachment_type.TEXT, lambda: _console_log(driver)))

    for name, attachment_type, collect in evidence:
        try:
            allure.attach(collect(), name=name, attachment_type=attachment_type)
        except WebDriverException as error:
            logger.warning("증거 첨부 실패 (%s): %s", name, error.msg)


def _console_log(driver) -> str:
    entries = driver.get_log("browser")
    if not entries:
        return "(콘솔 로그 없음)"
    return "\n".join(f"[{entry['level']}] {entry['message']}" for entry in entries)
