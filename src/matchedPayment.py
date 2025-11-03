import math
import calendar

from decimal import Decimal, ROUND_HALF_UP
from datetime import timedelta, date

type DayCount = int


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

        self.bank_rate = bank_rate
        self.base_rate = base_rate
        self.base_additional_rate = base_additional_rate
        self.additional_penalty_start_after = additional_penalty_start_after

        self.paid_amount = paid_amount

    @property
    def due_date(self) -> date:
        return self.outflow_date + timedelta(days=int(self.deadline))

    @property
    def overdue_days(self) -> DayCount:
        return max((self.inflow_date - self.due_date).days, 0)

    @property
    def base_penalty(self) -> Decimal:
        if self.overdue_days <= 0 or self.paid_amount <= 0:
            return Decimal("0.00")

        daily_rate = self.base_rate / Decimal("100")
        raw = self.paid_amount * daily_rate * Decimal(self.overdue_days)
        return self._q(raw)

    @property
    def additional_penalty(self) -> Decimal:
        start_after = self.additional_penalty_start_after
        if self.overdue_days <= start_after or self.paid_amount <= 0:
            return Decimal("0.00")

        started_months = math.ceil(self.overdue_days / 30)
        month_rate = self.base_additional_rate / Decimal("100")
        raw = self.paid_amount * month_rate * Decimal(started_months)
        return self._q(raw)

    @property
    def percent_penalty(self) -> Decimal:
        if self.overdue_days <= 0 or self.paid_amount <= 0:
            return Decimal("0.00")

        annual_rate = self.bank_rate / Decimal("100")
        raw = (
            self.paid_amount
            * annual_rate
            * (Decimal(self.overdue_days) / self._days_in_year())
        )
        return self._q(raw)

    def _days_in_year(self) -> Decimal:
        year = self.due_date.year
        return Decimal(366 if calendar.isleap(year) else 365)

    @staticmethod
    def _q(amount: Decimal) -> Decimal:
        """Округление до копеек"""
        return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
