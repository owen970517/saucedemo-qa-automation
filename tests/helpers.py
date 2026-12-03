"""테스트 코드에서 공통으로 쓰는 도우미."""
import pytest


def known_bug(report_file: str, raises=AssertionError):
    """결함 리포트가 있는 테스트에 붙이는 xfail marker.

    - 결함이 남아 있는 동안: 테스트가 실패해도 전체 결과는 깨지지 않고 XFAIL로 표시된다.
    - 결함이 고쳐지면: strict=True라서 "예상과 달리 통과"가 실패로 보고된다.
      이때 xfail을 제거하고 결함 리포트를 닫으면 된다.
    - raises: 결함 때문에 발생하는 예외만 XFAIL로 인정한다. 기본은 검증 실패(AssertionError).
      네트워크 오류나 요소를 못 찾는 문제처럼 결함과 무관한 실패는 그대로 실패로 보고된다.
      이 제한이 없으면 환경 문제까지 "알려진 결함"으로 가려진다.
    """
    return pytest.mark.xfail(
        reason=f"알려진 결함: docs/bug-reports/{report_file}",
        raises=raises,
        strict=True,
    )


def tc_case(tc_id: str, *values, bug: str | None = None, raises=AssertionError):
    """parametrize 케이스 하나 = TC 하나. bug를 주면 알려진 결함(xfail)으로 표시한다.

    사용: tc_case("TC-CART-013", "problem", bug="BUG-008-some-items-cannot-be-added.md")
    """
    marks = [pytest.mark.tc(tc_id)]
    if bug:
        marks.append(known_bug(bug, raises=raises))
    return pytest.param(*values, id=tc_id, marks=marks)
