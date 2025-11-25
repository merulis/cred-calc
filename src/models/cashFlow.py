from dataclasses import dataclass, replace

from decimal import Decimal
from datetime import date


@dataclass
class CashFlow:
    """
    Структура описываюшая поток денежных средств (outflow и inflow).

    Атрибуты:
        name (str): Имя документа, описывающий поток;
        date (datetime): Дата в физическом документе;
        amount (Decimal): Сумма средств указанная в документе;
    """

    name: str
    date: date
    amount: Decimal

    def copy(self, **kwargs) -> "CashFlow":
        return replace(self, **kwargs)

    def __str__(self) -> str:
        return f"{self.name} | {self.date.strftime('%d.%m.%Y')} | {self.amount:.2f}"

    def __repr__(self) -> str:
        return f"CashFlow(name={self.name}, date={self.date.strftime('%d.%m.%Y')}, amount={self.amount:.2f})"
