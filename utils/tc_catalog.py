"""docs/test-cases/*.md의 테스트 케이스 표를 읽어 온다.

TC의 제목·절차·기대결과·우선순위는 TC 문서에만 적고, 리포트는 그 값을 읽어서 표시한다.
같은 내용을 테스트 코드에 다시 적지 않으므로 문서와 리포트가 어긋나지 않는다.
"""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

TC_DOCS_DIR = Path(__file__).resolve().parent.parent / "docs" / "test-cases"

# TC ID의 가운데 부분 → 기능 이름. 예: TC-LOGIN-001 → "로그인"
FEATURES = {
    "LOGIN": "로그인",
    "INV": "상품 목록·정렬",
    "CART": "장바구니",
    "CHK": "결제",
}
PRIORITIES = ("P1", "P2", "P3")

# TC 표의 열: ID | 제목 | 절차 | 기대결과 | 우선순위 | 설계 기법 | 구분
# 이 머리글로 시작하는 표의 행만 TC로 읽는다. 다른 표(결함 목록, 설계 표)에도 TC ID가 나오기 때문이다.
TC_TABLE_HEADER = "| ID | 제목 |"
COLUMN_COUNT = 7


@dataclass(frozen=True)
class TcInfo:
    id: str
    title: str
    steps: str
    expected: str
    priority: str   # P1 / P2 / P3
    technique: str  # 적용한 설계 기법
    kind: str       # 긍정 / 부정 / 경계

    @property
    def feature(self) -> str:
        return FEATURES[self.id.split("-")[1]]


@lru_cache(maxsize=None)
def load_tc_catalog(docs_dir: Path = TC_DOCS_DIR) -> dict[str, TcInfo]:
    """모든 TC 문서를 읽어 {TC ID: TcInfo}로 반환한다.

    TC 표의 행이 잘못 적혀 있으면 문서 이름·줄 번호와 함께 ValueError를 던진다.
    그냥 넘어가면 테스트가 "문서에 없는 ID"나 KeyError로 실패해 원인을 찾기 어렵다.
    """
    catalog: dict[str, TcInfo] = {}
    for doc in sorted(docs_dir.glob("*.md")):
        in_tc_table = False
        for line_no, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), start=1):
            if line.startswith(TC_TABLE_HEADER):
                in_tc_table = True
                continue
            if not line.startswith("|"):
                in_tc_table = False
            if not (in_tc_table and line.startswith("| TC-")):
                continue

            where = f"{doc.name}:{line_no}"
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) != COLUMN_COUNT:
                raise ValueError(
                    f"{where}: TC 표의 열은 {COLUMN_COUNT}개여야 하는데 {len(cells)}개입니다. "
                    "칸 안에 '|'를 썼는지 확인하세요."
                )
            info = TcInfo(*cells)
            parts = info.id.split("-")
            if len(parts) != 3 or parts[1] not in FEATURES:
                raise ValueError(f"{where}: 알 수 없는 TC ID '{info.id}' (가능한 기능: {', '.join(FEATURES)})")
            if info.priority not in PRIORITIES:
                raise ValueError(f"{where}: 알 수 없는 우선순위 '{info.priority}' (가능: {', '.join(PRIORITIES)})")
            if info.id in catalog:
                raise ValueError(f"{where}: TC ID가 중복됩니다: {info.id}")
            catalog[info.id] = info
    return catalog
