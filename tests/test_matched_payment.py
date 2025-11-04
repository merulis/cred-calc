from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
import pytest

from src.matchedPayment import MatchedPayment


def mk_mp(
    *,
    overdue_days: int,
    paid: str,
    base_rate: str = "0",
    bank_rate: str = "0",
    base_additional_rate: str = "10",
    start_after: int = 60,
    outflow_day: date = date(2024, 1, 1),  # по умолчанию високосный год
):
    paid_amount = Decimal(paid)
    deadline = 0  # так проще контролировать overdue = inflow - outflow
    outflow_date = outflow_day
    inflow_date = outflow_date + timedelta(days=overdue_days)
    return MatchedPayment(
        outflow_date=outflow_date,
        inflow_date=inflow_date,
        paid_amount=paid_amount,
        deadline=deadline,
        bank_rate=Decimal(bank_rate),
        base_rate=Decimal(base_rate),
        base_additional_rate=Decimal(base_additional_rate),
        additional_penalty_start_after=start_after,
    )


def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# ---------- БАЗОВАЯ НЕУСТОЙКА (ежедневная ставка в %) ----------


def test_base_penalty_basic():
    mp = mk_mp(overdue_days=10, paid="100.00", base_rate="0.1")
    # 100 * 0.1% * 10 = 1.0
    assert mp.base_penalty == Decimal("1.00")


def test_base_penalty_round_half_up_to_cent():
    mp = mk_mp(overdue_days=1, paid="0.50", base_rate="1")
    # 0.5 * 1% * 1 = 0.005 -> 0.01
    assert mp.base_penalty == Decimal("0.01")


def test_base_penalty_zero_when_no_overdue_or_zero_sum():
    assert mk_mp(overdue_days=0, paid="100", base_rate="5").base_penalty == Decimal(
        "0.00"
    )
    assert mk_mp(overdue_days=10, paid="0.00", base_rate="5").base_penalty == Decimal(
        "0.00"
    )


# ---------- ПРОЦЕНТЫ ПО ЗАКОНУ (годовая ставка %) ----------


def test_percent_penalty_non_leap_year_365():
    # due_date.year возьмем невисокосный: 2023
    mp = mk_mp(
        overdue_days=365, paid="1000.00", bank_rate="12", outflow_day=date(2023, 1, 1)
    )
    # 1000 * 12% * 365/365 = 120
    assert mp.percent_penalty == Decimal("120.00")


def test_percent_penalty_leap_year_366():
    # due_date.year = 2024 (високосный)
    mp = mk_mp(
        overdue_days=366, paid="1000.00", bank_rate="12", outflow_day=date(2024, 1, 1)
    )
    # 1000 * 12% * 366/366 = 120
    assert mp.percent_penalty == Decimal("120.00")


def test_percent_penalty_rounding_to_cent():
    # Подберем небольшую сумму/дни, чтобы проверить округление до копеек
    mp = mk_mp(overdue_days=1, paid="0.50", bank_rate="1", outflow_day=date(2023, 1, 1))
    # raw = 0.5 * 1% * 1/365 ~= 0.0001369 -> 0.00
    assert mp.percent_penalty == Decimal("0.00")


# ---------- ДОП. НЕУСТОЙКА (после 60 дней, за каждый начатый месяц от ВСЕЙ просрочки) ----------


@pytest.mark.parametrize(
    "days, months",
    [
        (60, 0),  # ровно порог — не берем
        (61, 3),  # ceil(61/30)=3
        (75, 3),
        (89, 3),
        (90, 3),
        (91, 4),
    ],
)
def test_additional_penalty_months_from_total_overdue(days, months):
    mp = mk_mp(
        overdue_days=days, paid="100.00", base_additional_rate="10", start_after=60
    )
    expected = q2(Decimal("100.00") * Decimal("0.10") * Decimal(months))
    assert mp.additional_penalty == expected


def test_additional_penalty_zero_when_paid_zero_or_under_threshold():
    assert mk_mp(overdue_days=45, paid="100.00").additional_penalty == Decimal("0.00")
    assert mk_mp(overdue_days=120, paid="0.00").additional_penalty == Decimal("0.00")


# ---------- СУММЫ БОЛЬШОГО ПОРЯДКА И ОТСУТСТВИЕ ПОТЕРЬ КОПЕЕК ----------


def test_large_amount_precision_base_only():
    # Только базовая: bank_rate=0, доп.=0 (порог высокий)
    mp = mk_mp(
        overdue_days=45,
        paid="1234567890.12",
        base_rate="0.05",  # 0.05% в день
        bank_rate="0",
        base_additional_rate="10",
        start_after=9999,  # чтобы доп. неустойка не применялась
    )
    # expected = amount * 0.0005 * 45
    expected_raw = Decimal("1234567890.12") * Decimal("0.0005") * Decimal("45")
    assert mp.base_penalty == q2(expected_raw)
    assert mp.percent_penalty == Decimal("0.00")
    assert mp.additional_penalty == Decimal("0.00")


def test_penalties_breakdown_matches_properties():
    mp = MatchedPayment(
        outflow_date=date(2024, 1, 1),
        inflow_date=date(2024, 1, 20),
        paid_amount=Decimal("100.00"),
        deadline=5,
        bank_rate=Decimal("10"),
        base_rate=Decimal("2"),
    )

    breakdown = mp.penalties
    assert breakdown.base == mp.base_penalty
    assert breakdown.additional == mp.additional_penalty
    assert breakdown.percent == mp.percent_penalty
