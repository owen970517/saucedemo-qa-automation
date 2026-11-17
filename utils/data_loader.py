"""testdata/ 폴더의 JSON 테스트 데이터를 읽는다.

테스트 데이터를 코드와 분리해 두면, 데이터만 바꿔서 케이스를 늘릴 수 있고
웹과 모바일 테스트가 같은 데이터를 공유할 수 있다.
"""
import json
from pathlib import Path
from typing import Any

TESTDATA_DIR = Path(__file__).resolve().parent.parent / "testdata"


def load_json(filename: str) -> Any:
    """예: load_json("users.json")"""
    path = TESTDATA_DIR / filename
    with path.open(encoding="utf-8") as f:
        return json.load(f)
