from dataclasses import dataclass, replace

from decimal import Decimal, InvalidOperation
from datetime import datetime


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
    date: datetime
    amount: Decimal

    def __post_init__(self):
        self.amount = self._ensure_decimal(self.amount)
        self.date = self._ensure_datetime(self.date)

    def copy(self, **kwargs) -> "CashFlow":
        return replace(self, **kwargs)

    def __str__(self) -> str:
        return f"{self.name} | {self.date.strftime('%d.%m.%Y')} | {self.amount:.2f}"

    def __repr__(self) -> str:
        return f"CashFlow(name={self.name}, date={self.date.strftime('%d.%m.%Y')}, amount={self.amount:.2f})"

    @staticmethod
    def _ensure_decimal(value) -> Decimal:
        if isinstance(value, Decimal):
            return value
        try:
            return Decimal(str(value))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise ValueError(f"Invalid amount for CashFlow: {value!r}") from exc

    @staticmethod
    def _ensure_datetime(value) -> datetime:
        if isinstance(value, datetime):
            return value

        to_datetime = getattr(value, "to_pydatetime", None)
        if callable(to_datetime):
            return to_datetime()

        if isinstance(value, str):
            for fmt in ("%d.%m.%Y", "%d.%m.%y"):
                try:
                    return datetime.strptime(value, fmt)
                except ValueError:
                    continue

        raise ValueError(f"Invalid date for CashFlow: {value!r}")
