from collections import deque
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Iterable

from src.models import CashFlow
from src.matchedPayment import (
    MatchedPayment,
    DayCount,
    MatchingFlow,
)


@dataclass
class SettlementSummary:
    base_penalty: Decimal = field(default_factory=lambda: Decimal("0.00"))
    additional_penalty: Decimal = field(default_factory=lambda: Decimal("0.00"))
    percent_penalty: Decimal = field(default_factory=lambda: Decimal("0.00"))

    def add(self, payment: MatchedPayment) -> None:
        penalties = payment.penalties
        self.base_penalty += penalties.base
        self.additional_penalty += penalties.additional
        self.percent_penalty += penalties.percent

    @property
    def total_penalty(self) -> Decimal:
        return self.base_penalty + self.additional_penalty + self.percent_penalty

    def to_dict(self) -> dict[str, str]:
        return {
            "base_penalty": f"{self.base_penalty:.2f}",
            "additional_penalty": f"{self.additional_penalty:.2f}",
            "percent_penalty": f"{self.percent_penalty:.2f}",
            "total_penalty": f"{self.total_penalty:.2f}",
        }


@dataclass
class SettlementAct:
    rows: list[MatchedPayment] = field(default_factory=list)
    summary: SettlementSummary = field(default_factory=SettlementSummary)

    def __iter__(self):
        return iter(self.rows)

    def __len__(self) -> int:
        return len(self.rows)

    def to_list(self) -> list[MatchedPayment]:
        return list(self.rows)

@dataclass
class SettlementRow:
    pass


class SettlementMaker:
    def __init__(
        self,
        *,
        base_additional_rate: Decimal = Decimal("10"),
        additional_penalty_start_after: DayCount = 60,
    ):
        self.base_additional_rate = base_additional_rate
        self.additional_penalty_start_after = additional_penalty_start_after

    def make(
        self,
        outflow: Iterable[CashFlow],
        inflow: Iterable[CashFlow],
        deadline_days: DayCount,
        base_penalty_rate: Decimal,
        bank_rate: Decimal,
    ) -> SettlementAct:
        out_q = self._prepare_deque(outflow)
        in_q = self._prepare_deque(inflow)

        settlement = SettlementAct()
        zero = Decimal("0.00")

        while in_q:
            credit = in_q.popleft()
            if credit.remaining <= zero:
                continue

            while credit.remaining > zero and out_q:
                debit = out_q[0]

                if debit.remaining <= zero:
                    out_q.popleft()
                    continue

                paid_amount = min(credit.remaining, debit.remaining)
                credit.remaining -= paid_amount
                debit.remaining -= paid_amount

                matched_payment = MatchedPayment(
                    outflow_date=debit.date,
                    inflow_date=credit.date,
                    paid_amount=paid_amount,
                    deadline=deadline_days,
                    bank_rate=bank_rate,
                    base_rate=base_penalty_rate,
                    base_additional_rate=self.base_additional_rate,
                    additional_penalty_start_after=self.additional_penalty_start_after,
                )

                settlement.rows.append(matched_payment)
                settlement.summary.add(matched_payment)

                if debit.remaining <= zero:
                    out_q.popleft()

        return settlement

    @staticmethod
    def _prepare_deque(iterable: Iterable[CashFlow]) -> deque[MatchingFlow]:
        flows = sorted((item.copy() for item in iterable), key=lambda c: c.date)
        return deque(
            MatchingFlow(
                date=f.date.date(),
                original=f.amount,
                remaining=f.amount,
            )
            for f in flows
        )
