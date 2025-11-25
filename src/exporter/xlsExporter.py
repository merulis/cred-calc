import pandas as pd

from src.settlementMaker import SettlementAct


class XlsExporter:
    @staticmethod
    def to_xls(data: SettlementAct, filepath: str):
        df_rows = pd.DataFrame(
            [row.to_tuple() for row in data.rows],
            columns=SettlementAct.localized_headers(),
        )

        if data is None:
            df_rows.to_excel(filepath, index=False)
            return

        with pd.ExcelWriter(filepath) as writer:
            df_rows.to_excel(writer, index=False, sheet_name="Расчёт")
