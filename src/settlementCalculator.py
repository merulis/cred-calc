from decimal import Decimal
from collections import deque

from src.models import CashFlow
from src.matchedPayment import MatchedPayment, DayCount


class SettlementCalculator:
    def __init__(
        self,
        deadline_days: DayCount,
        base_penalty_rate: Decimal,
        bank_rate: Decimal,
    ):
        self.deadline_days = deadline_days
        self.base_penalty_rate = base_penalty_rate
        self.bank_rate = bank_rate

    def make_settlement(
        self,
        debits: deque[CashFlow],
        credits: list[CashFlow],
    ) -> list[MatchedPayment]:
        # FIXME: in work
        settlement = []
        for credit in credits:
            while credit.amount > 0 and debits:
                debit = debits[0]

                payment = MatchedPayment()

                settlement.append(payment)

                if debit.amount == 0:
                    debits.popleft()

        return settlement
