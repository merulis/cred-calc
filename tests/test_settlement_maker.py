import pytest
from datetime import datetime
from decimal import Decimal
from src.settlementMaker import (
    SettlementMaker,
    SettlementAct,
    SettlementRow,
)
from src.models import CashFlow

import logging

log = logging.getLogger(__name__)


@pytest.fixture
def sample_flows():
    """Create simple debit/credit test data"""
    outflow = [
        CashFlow(date=datetime(2024, 1, 1), name="Invoice #1", amount=Decimal("1000")),
        CashFlow(date=datetime(2024, 1, 10), name="Invoice #2", amount=Decimal("500")),
    ]
    inflow = [
        CashFlow(date=datetime(2024, 1, 15), name="Payment #1", amount=Decimal("700")),
        CashFlow(date=datetime(2024, 1, 20), name="Payment #2", amount=Decimal("800")),
    ]
    return outflow, inflow


def test_make_settlement_basic(sample_flows):
    outflow, inflow = sample_flows
    maker = SettlementMaker(base_additional_rate=Decimal("10"))

    act = maker.make(
        outflow=outflow,
        inflow=inflow,
        deadline_days=7,
        base_penalty_rate=Decimal("0.5"),
        bank_rate=Decimal("16"),
    )

    assert isinstance(act, SettlementAct)
    assert len(act.rows) > 0
    assert all(isinstance(r, SettlementRow) for r in act.rows)

    first_row = act.rows[0]
    assert first_row.outflow.name.startswith("Invoice")
    assert first_row.inflow.name.startswith("Payment")
    assert first_row.matched_payment.paid_amount > 0


def test_total_penalty_calculation(sample_flows):
    outflow, inflow = sample_flows
    maker = SettlementMaker(base_additional_rate=Decimal("10"))

    act = maker.make(
        outflow=outflow,
        inflow=inflow,
        deadline_days=7,
        base_penalty_rate=Decimal("0.5"),
        bank_rate=Decimal("16"),
    )

    summary = act.summary
    assert isinstance(summary.total_penalty, Decimal)
    assert summary.total_penalty >= Decimal("0.00")


def test_zero_inflow_results_empty():
    outflow = [
        CashFlow(date=datetime(2024, 1, 1), name="Invoice #1", amount=Decimal("500")),
    ]
    inflow = []

    maker = SettlementMaker()
    act = maker.make(
        outflow=outflow,
        inflow=inflow,
        deadline_days=7,
        base_penalty_rate=Decimal("0.5"),
        bank_rate=Decimal("16"),
    )

    assert isinstance(act, SettlementAct)
    assert len(act.rows) == 0


def test_partial_payment_behavior(sample_flows):
    outflow, inflow = sample_flows
    inflow[0].amount = Decimal("300")
    inflow[1].amount = Decimal("200")

    maker = SettlementMaker()
    act = maker.make(
        outflow=outflow,
        inflow=inflow,
        deadline_days=7,
        base_penalty_rate=Decimal("0.5"),
        bank_rate=Decimal("16"),
    )

    total_paid = sum(r.matched_payment.paid_amount for r in act.rows)
    assert total_paid == Decimal("500")
    assert act.rows[-1].outflow.remaining > 0


def test_to_tuple_and_iteration(sample_flows):
    outflow, inflow = sample_flows
    maker = SettlementMaker()

    act = maker.make(
        outflow=outflow,
        inflow=inflow,
        deadline_days=7,
        base_penalty_rate=Decimal("0.5"),
        bank_rate=Decimal("16"),
    )

    first_row = act.rows[0]
    t = first_row.to_tuple()
    log.debug(t)
    assert isinstance(t, tuple)
    assert len(t) > 5

    for row in act.rows:
        assert isinstance(row, SettlementRow)
