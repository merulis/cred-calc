from collections import deque
from decimal import Decimal

from src.models import CashFlow
from src.settlementMaker import SettlementMaker, SettlementAct


def cf(name: str, date: str, amount: str) -> CashFlow:
    return CashFlow(name=name, date=date, amount=Decimal(amount))


def test_make_settlement_handles_partial_payments_and_summary():
    debits = deque(
        [
            cf("Invoice 1", "01.01.2024", "1000"),
            cf("Invoice 2", "05.01.2024", "500"),
        ]
    )
    credits = [
        cf("Payment A", "03.01.2024", "300"),
        cf("Payment B", "10.01.2024", "800"),
        cf("Payment C", "25.01.2024", "400"),
    ]

    maker = SettlementMaker()
    act = maker.make(
        outflow=debits,
        inflow=credits,
        deadline_days=5,
        base_penalty_rate=Decimal("2"),
        bank_rate=Decimal("10"),
    )

    assert isinstance(act, SettlementAct)
    assert len(act) == 4

    row1, row2, row3, row4 = act.rows

    assert row1.debit_name == "Invoice 1"
    assert row1.credit_name == "Payment A"
    assert row1.paid_amount == Decimal("300.00")
    assert row1.remaining_debit == Decimal("700.00")
    assert row1.overdue_days == 0

    assert row2.debit_name == "Invoice 1"
    assert row2.credit_name == "Payment B"
    assert row2.paid_amount == Decimal("700.00")
    assert row2.remaining_debit == Decimal("0.00")
    assert row2.overdue_days == 4
    assert row2.base_penalty == Decimal("56.00")
    assert row2.percent_penalty == Decimal("0.77")

    assert row3.debit_name == "Invoice 2"
    assert row3.credit_name == "Payment B"
    assert row3.paid_amount == Decimal("100.00")
    assert row3.remaining_debit == Decimal("400.00")
    assert row3.overdue_days == 0

    assert row4.debit_name == "Invoice 2"
    assert row4.credit_name == "Payment C"
    assert row4.paid_amount == Decimal("400.00")
    assert row4.remaining_debit == Decimal("0.00")
    assert row4.overdue_days == 15
    assert row4.base_penalty == Decimal("120.00")
    assert row4.percent_penalty == Decimal("1.64")

    summary = act.summary
    assert summary.base_penalty == Decimal("176.00")
    assert summary.additional_penalty == Decimal("0.00")
    assert summary.percent_penalty == Decimal("2.41")
    assert summary.total_penalty == Decimal("178.41")
    assert summary.to_dict()["total_penalty"] == "178.41"

    # Original debits should remain untouched (копии используются в расчёте)
    assert debits[0].amount == Decimal("1000")
    assert debits[1].amount == Decimal("500")


def test_make_settlement_returns_empty_act_for_empty_inputs():
    maker = SettlementMaker()
    act = maker.make(
        outflow=[],
        inflow=[],
        deadline_days=10,
        base_penalty_rate=Decimal("1"),
        bank_rate=Decimal("5"),
    )

    assert isinstance(act, SettlementAct)
    assert len(act) == 0
    assert act.summary.base_penalty == Decimal("0.00")
    assert act.summary.percent_penalty == Decimal("0.00")
