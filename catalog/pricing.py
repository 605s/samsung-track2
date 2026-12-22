"""회원가 계산 — 할인율 설정을 읽고 회원가를 계산하는 유일한 곳(업무 규칙 2의 P2 · 제약 1 · 2).

목록 · 상세 · 장바구니 · 주문 · 헤더 배너가 모두 이 모듈을 쓴다. 할인율은 운영 설정 한 곳에서 온다.
"""

from django.conf import settings

ROUNDING_UNIT = 10  # 회원가는 이 단위 미만을 버린다


def discount_rate(tier):
    """회원 등급의 할인율(%)."""
    return settings.MEMBER_DISCOUNT_RATES.get(tier, 0)


def member_price(price, tier):
    """정가 × (100 − 할인율) ÷ 100, 단위 미만 버림 — 정수로만 계산한다. 할인이 없는 등급은 정가 그대로(P1)."""
    rate = discount_rate(tier)
    if not rate:
        return price
    discounted = price * (100 - rate) // 100
    return discounted - discounted % ROUNDING_UNIT
