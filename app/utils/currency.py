from decimal import Decimal
from typing import Dict

# 기본 환율 (KRW 기준)
DEFAULT_RATES: Dict[str, Decimal] = {
    "KRW": Decimal("1.0"),
    "USD": Decimal("1350.0"),
    "JPY": Decimal("9.0"),
    "EUR": Decimal("1450.0"),
    "CNY": Decimal("185.0"),
}

def convert_currency(
    amount: Decimal,
    from_currency: str,
    to_currency: str,
    rates: Dict[str, Decimal] = None
) -> Decimal:
    """통화 변환

    Args:
        amount: 변환할 금액
        from_currency: 원본 통화 코드
        to_currency: 대상 통화 코드
        rates: 환율 딕셔너리 (KRW 기준)

    Returns:
        변환된 금액
    """
    if rates is None:
        rates = DEFAULT_RATES

    if from_currency == to_currency:
        return amount

    # from_currency -> KRW -> to_currency
    krw_amount = amount * rates.get(from_currency, Decimal("1.0"))
    result = krw_amount / rates.get(to_currency, Decimal("1.0"))
    return result.quantize(Decimal("0.01"))

def get_total_in_base_currency(
    amounts: list[tuple[Decimal, str]],
    base_currency: str,
    rates: Dict[str, Decimal] = None
) -> Decimal:
    """여러 통화의 금액을 기준 통화로 합산

    Args:
        amounts: [(금액, 통화코드), ...] 리스트
        base_currency: 기준 통화 코드
        rates: 환율 딕셔너리

    Returns:
        기준 통화로 환산된 총액
    """
    total = Decimal("0")
    for amount, currency in amounts:
        converted = convert_currency(amount, currency, base_currency, rates)
        total += converted
    return total
