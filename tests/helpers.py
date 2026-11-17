"""테스트 코드에서 공통으로 쓰는 도우미."""
import pytest


def known_bug(report_file: str):
    """결함 리포트가 있는 테스트에 붙이는 xfail marker.

    - 결함이 남아 있는 동안: 테스트가 실패해도 전체 결과는 깨지지 않고 XFAIL로 표시된다.
    - 결함이 고쳐지면: strict=True라서 "예상과 달리 통과"가 실패로 보고된다.
      이때 xfail을 제거하고 결함 리포트를 닫으면 된다.
    """
    return pytest.mark.xfail(
        reason=f"알려진 결함: docs/bug-reports/{report_file}",
        strict=True,
    )
