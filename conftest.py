"""전체 테스트 공통 설정: CLI 옵션, driver fixture, Allure 리포트 연동."""
import platform
import shutil
from pathlib import Path

import allure
import pytest
import selenium

from config.settings import SUPPORTED_BROWSERS, SUPPORTED_PLATFORMS, settings
from utils.driver_factory import create_driver
from utils.reporting import attach_failure_evidence
from utils.tc_catalog import load_tc_catalog

ROOT_DIR = Path(__file__).resolve().parent

# TC 문서의 우선순위 → Allure severity
SEVERITY_BY_PRIORITY = {
    "P1": allure.severity_level.CRITICAL,
    "P2": allure.severity_level.NORMAL,
    "P3": allure.severity_level.MINOR,
}


# ---------- CLI 옵션 ----------

def pytest_addoption(parser):
    group = parser.getgroup("qa-automation")
    group.addoption("--platform", choices=SUPPORTED_PLATFORMS, default=None,
                    help="실행 플랫폼 (기본: 환경변수 PLATFORM 또는 web)")
    group.addoption("--browser", choices=SUPPORTED_BROWSERS, default=None,
                    help="브라우저 (기본: 환경변수 BROWSER 또는 chrome)")
    group.addoption("--headless", action="store_true", default=None,
                    help="브라우저 창을 띄우지 않고 실행")
    group.addoption("--base-url", default=None,
                    help="테스트 대상 URL (기본: 환경변수 BASE_URL)")


def pytest_configure(config):
    """CLI 옵션이 주어진 경우에만 settings 값을 덮어쓴다 (CLI > 환경변수 > 기본값)."""
    if config.getoption("--platform"):
        settings.platform = config.getoption("--platform")
    if config.getoption("--browser"):
        settings.browser = config.getoption("--browser")
    if config.getoption("--headless"):
        settings.headless = True
    if config.getoption("--base-url"):
        settings.base_url = config.getoption("--base-url").rstrip("/")


# ---------- fixture ----------

@pytest.fixture
def driver():
    """테스트마다 새 브라우저를 열고, 테스트가 끝나면(실패해도) 닫는다.

    function scope라서 쿠키·장바구니 같은 상태가 다음 테스트로 넘어가지 않는다.
    속도보다 테스트 독립성을 우선한 선택이다.
    """
    driver = create_driver(settings.platform, settings.browser, settings.headless)
    yield driver
    driver.quit()


@pytest.fixture(autouse=True)
def _tc_metadata(request):
    """테스트의 tc marker를 TC 문서와 연결해 Allure 리포트에 표시한다.

    제목·절차·기대결과·우선순위를 TC 문서에서 읽어 오므로, 문서가 단일 기준이 된다.
    TC ID가 없거나 문서에 없는 ID면 테스트를 실패시켜 문서와 코드가 어긋나는 것을 막는다.
    자동화 코드 자체의 단위 테스트(unit marker)는 TC 문서 대상이 아니므로 제외한다.
    """
    if request.node.get_closest_marker("unit"):
        return
    marker = request.node.get_closest_marker("tc")
    if marker is None:
        pytest.fail("tc marker가 없습니다. 모든 테스트는 TC 문서의 ID와 연결되어야 합니다.")
    tc_id = marker.args[0]
    info = load_tc_catalog().get(tc_id)
    if info is None:
        pytest.fail(f"{tc_id}가 docs/test-cases/ 문서에 없습니다.")

    allure.dynamic.feature(info.feature)
    allure.dynamic.story(f"{info.kind} 케이스")
    allure.dynamic.severity(SEVERITY_BY_PRIORITY[info.priority])
    allure.dynamic.tag(info.id, info.priority)
    allure.dynamic.description_html(
        f"<p><b>절차</b><br>{info.steps}</p>"
        f"<p><b>기대결과</b><br>{info.expected}</p>"
        f"<p><b>설계 기법</b>: {info.technique}</p>"
    )


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_call(item):
    """리포트의 테스트 제목을 "[TC ID] TC 제목"으로 바꾼다.

    제목만 fixture가 아닌 이 hook에서 설정한다. allure-pytest가 fixture 준비가 끝난 뒤
    테스트 이름을 함수 이름으로 다시 덮어쓰기 때문에, 그 뒤(본문 실행 직전)에 설정해야 남는다.
    """
    marker = item.get_closest_marker("tc")
    info = load_tc_catalog().get(marker.args[0]) if marker else None
    if info is not None:
        allure.dynamic.title(f"[{info.id}] {info.title}")


# ---------- 실패 증거 첨부 ----------

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """테스트가 실패하면 그 시점의 스크린샷·URL·페이지 소스·콘솔 로그를 리포트에 첨부한다.

    이 hook은 fixture 정리(브라우저 종료) 전에 실행되므로 실패 직후의 화면을 남길 수 있다.
    알려진 결함(xfail)도 결함 증상이 화면에 남도록 같이 첨부한다.
    """
    outcome = yield
    report = outcome.get_result()

    failed = report.failed
    xfailed = report.skipped and hasattr(report, "wasxfail")
    if report.when not in ("setup", "call") or not (failed or xfailed):
        return

    driver = item.funcargs.get("driver")
    if driver is not None:
        attach_failure_evidence(driver, settings.browser)


# ---------- 리포트 부가 정보 ----------

def pytest_sessionfinish(session):
    """Allure 리포트의 Environment·Categories 영역에 쓸 파일을 결과 폴더에 만든다."""
    results_dir = session.config.getoption("--alluredir", default=None)
    # 병렬 실행(xdist)에서는 worker가 아닌 메인 프로세스에서 한 번만 쓴다.
    if not results_dir or hasattr(session.config, "workerinput"):
        return

    results_path = Path(results_dir)
    results_path.mkdir(parents=True, exist_ok=True)
    environment = {
        "Base.URL": settings.base_url,
        "Platform": settings.platform,
        "Browser": settings.browser,
        "Headless": settings.headless,
        "OS": f"{platform.system()} {platform.release()}",
        "Python": platform.python_version(),
        "Selenium": selenium.__version__,
        "pytest": pytest.__version__,
    }
    lines = [f"{key}={value}" for key, value in environment.items()]
    (results_path / "environment.properties").write_text("\n".join(lines), encoding="utf-8")
    shutil.copy(ROOT_DIR / "config" / "allure" / "categories.json", results_path / "categories.json")
