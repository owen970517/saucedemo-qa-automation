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

# TC 표의 열: ID | 제목 | 절차 | 기대결과 | 우선순위 | 설계 기법 | 구분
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


@lru_cache(maxsize=1)
def load_tc_catalog() -> dict[str, TcInfo]:
    """모든 TC 문서를 읽어 {TC ID: TcInfo}로 반환한다."""
    catalog: dict[str, TcInfo] = {}
    for doc in sorted(TC_DOCS_DIR.glob("*.md")):
        for line in doc.read_text(encoding="utf-8").splitlines():
            if not line.startswith("| TC-"):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            # 같은 문서의 "발견한 결함" 표도 TC ID로 시작하지만 열 개수가 달라 걸러진다.
            if len(cells) != COLUMN_COUNT:
                continue
            info = TcInfo(*cells)
            if info.id in catalog:
                raise ValueError(f"TC ID가 중복됩니다: {info.id} ({doc.name})")
            catalog[info.id] = info
    return catalog
