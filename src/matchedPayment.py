import calendar
import math

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

type DayCount = int


@dataclass
class PenaltyBreakdown:
    base: Decimal = Decimal("0.00")
    additional: Decimal = Decimal("0.00")
    percent: Decimal = Decimal("0.00")

    def total(self) -> Decimal:
        return self.base + self.additional + self.percent

    def accumulate(self, other: "PenaltyBreakdown") -> None:
        self.base += other.base
        self.additional += other.additional
        self.percent += other.percent

    def to_dict(self) -> dict[str, str]:
        return {
            "base_penalty": f"{self.base:.2f}",
            "additional_penalty": f"{self.additional:.2f}",
            "percent_penalty": f"{self.percent:.2f}",
            "total_penalty": f"{self.total():.2f}",
        }

    def to_tuple(self) -> tuple:
        return (self.base, self.additional, self.percent)


class MatchedPayment:
    def __init__(
        self,
        outflow_date: date,
        inflow_date: date,
        paid_amount: Decimal,
        deadline: DayCount,
        bank_rate: Decimal,
        base_rate: Decimal,
        base_additional_rate: Decimal = Decimal("10"),
        additional_penalty_start_after: DayCount = 60,
    ):
        self.outflow_date = outflow_date
        self.inflow_date = inflow_date
        self.deadline = deadline

        self.bank_rate = self._as_decimal(bank_rate)
        self.base_rate = self._as_decimal(base_rate)
        self.base_additional_rate = self._as_decimal(base_additional_rate)
        self.additional_penalty_start_after = additional_penalty_start_after

        self.paid_amount = self._q(self._as_decimal(paid_amount))

    @property
    def due_date(self) -> date:
        return self.outflow_date + timedelta(days=int(self.deadline))

    @property
    def overdue_days(self) -> DayCount:
        return max((self.inflow_date - self.due_date).days, 0)

    @property
    def penalties(self) -> PenaltyBreakdown:
        return PenaltyBreakdown(
            base=self.base_penalty,
            additional=self.additional_penalty,
            percent=self.percent_penalty,
        )

    @property
    def base_penalty(self) -> Decimal:
        if self.overdue_days <= 0 or self.paid_amount <= 0:
            return Decimal("0.00")

        daily_rate = self.base_rate / Decimal("100")
        raw_amount = self.paid_amount * daily_rate * Decimal(self.overdue_days)
        return self._q(raw_amount)

    @property
    def additional_penalty(self) -> Decimal:
        start_after = self.additional_penalty_start_after
        if self.overdue_days <= start_after or self.paid_amount <= 0:
            return Decimal("0.00")

        started_months = math.ceil(self.overdue_days / 30)
        month_rate = self.base_additional_rate / Decimal("100")
        raw_amount = self.paid_amount * month_rate * Decimal(started_months)
        return self._q(raw_amount)

    @property
    def percent_penalty(self) -> Decimal:
        if self.overdue_days <= 0 or self.paid_amount <= 0:
            return Decimal("0.00")

        annual_rate = self.bank_rate / Decimal("100")
        raw_amount = (
            self.paid_amount
            * annual_rate
            * (Decimal(self.overdue_days) / self._days_in_year())
        )
        return self._q(raw_amount)

    def _days_in_year(self) -> Decimal:
        year = self.due_date.year
        return Decimal(366 if calendar.isleap(year) else 365)

    @staticmethod
    def _q(amount: Decimal) -> Decimal:
        """Округление до копеек."""
        return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @staticmethod
    def _format_decimal(value: Decimal) -> str:
        return f"{value:.2f}"

    @staticmethod
    def _as_decimal(value) -> Decimal:
        if isinstance(value, Decimal):
            return value
        return Decimal(str(value))

    def to_tuple(self) -> tuple:
        return (
            self.due_date,
            self.overdue_days,
            self.paid_amount,
        ) + self.penalties.to_tuple()
