"""TC 문서 표 읽기(utils/tc_catalog.py) 단위 테스트. 브라우저 없이 돈다."""
import pytest

from utils.tc_catalog import load_tc_catalog

pytestmark = pytest.mark.unit

HEADER = "| ID | 제목 | 절차 | 기대결과 | 우선순위 | 설계 기법 | 구분 |\n|---|---|---|---|---|---|---|\n"
VALID_ROW = "| TC-CART-001 | 제목 | 절차 | 기대 | P1 | 경계값 | 긍정 |\n"


def _load(tmp_path, text: str):
    (tmp_path / "doc.md").write_text(text, encoding="utf-8")
    return load_tc_catalog(tmp_path)


def test_reads_rows_only_from_tc_table(tmp_path):
    # 결함 목록처럼 다른 표에 나온 TC ID는 무시한다
    text = HEADER + VALID_ROW + "\n| TC | 결함 | 요약 |\n|---|---|---|\n| TC-CART-001, 002 | BUG-1 | 요약 |\n"
    catalog = _load(tmp_path, text)

    assert list(catalog) == ["TC-CART-001"]
    assert catalog["TC-CART-001"].feature == "장바구니"


@pytest.mark.parametrize(
    "row, message",
    [
        ("| TC-CART-002 | 제목 | 절차 a | b | 기대 | P1 | 경계값 | 긍정 |\n", "열은 7개"),
        ("| TC-ORDER-001 | 제목 | 절차 | 기대 | P1 | 경계값 | 긍정 |\n", "알 수 없는 TC ID"),
        ("| TC-CART-002 | 제목 | 절차 | 기대 | P0 | 경계값 | 긍정 |\n", "알 수 없는 우선순위"),
        (VALID_ROW, "중복"),
    ],
    ids=["column-count", "unknown-feature", "unknown-priority", "duplicate"],
)
def test_invalid_row_reports_file_and_line(tmp_path, row, message):
    with pytest.raises(ValueError, match=message) as error:
        _load(tmp_path, HEADER + VALID_ROW + row)

    assert "doc.md:4" in str(error.value)
