"""화면에서 읽은 상품 정보를 담는 값 객체.

목록·상세·장바구니 화면이 모두 같은 형태로 상품 정보를 반환하므로,
테스트에서 화면 간 값을 필드 단위로 비교할 수 있다.
"""
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Product:
    name: str
    description: str
    price: str   # 화면에 표시된 그대로. 예: "$29.99"
    image: str = ""  # 이미지 주소 (이미지가 없는 화면에서는 빈 값)


def parse_price(text: str) -> Decimal:
    """"$29.99" → Decimal("29.99"), "Item total: $39.98" → Decimal("39.98").

    "$" 뒤의 숫자만 읽는다.
    float는 0.1 + 0.2 != 0.3 같은 오차가 있어서 금액 계산에는 Decimal을 쓴다.
    """
    return Decimal(text.rsplit("$", 1)[-1].strip())
