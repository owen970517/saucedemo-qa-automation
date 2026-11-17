"""공통 기반(설정, driver factory, fixture, Page Object 부모)이 동작하는지 확인하는 테스트.

3단계에서 로그인 테스트가 생기면 이 파일은 삭제한다.
"""
import pytest

from pages.web.web_page import WebPage


@pytest.mark.smoke
@pytest.mark.web
def test_site_opens_with_expected_title(driver):
    # When: 대상 사이트의 첫 화면을 연다
    page = WebPage(driver).open()

    # Then: 사이트 제목이 표시된다
    assert page.title == "Swag Labs"
