import pandas as pd

from src.matchedPayment import MatchedPayment
from src.settlementMaker import SettlementAct


class XlsExporter:
    @staticmethod
    def to_xls(result, filepath: str):
        act: SettlementAct | None = (
            result if isinstance(result, SettlementAct) else None
        )
        rows = act.rows if act else list(result)

        df_rows = pd.DataFrame(
            [row.to_list() for row in rows],
            columns=MatchedPayment.headers(),
        )

        if act is None:
            df_rows.to_excel(filepath, index=False)
            return

        summary = act.summary
        df_summary = pd.DataFrame(
            [
                {
                    "Базовая неустойка": f"{summary.base_penalty:.2f}",
                    "Штрафная неустойка": f"{summary.additional_penalty:.2f}",
                    "Проценты": f"{summary.percent_penalty:.2f}",
                    "Всего": f"{summary.total_penalty:.2f}",
                }
            ]
        )

        with pd.ExcelWriter(filepath) as writer:
            df_rows.to_excel(writer, index=False, sheet_name="Расчёт")
            df_summary.to_excel(writer, index=False, sheet_name="Итоги")
