import pandas

from decimal import Decimal

from src.views.mainView import MainView
from src.views.resultView import ResultView

from src.actValidator import ActValidator
from src.settlementMaker import SettlementMaker

from src.exporter.xlsExporter import XlsExporter
from src.extractors.actExtractorFactory import ActExtractorFactory


class Controller:
    def __init__(self, root):
        self.main_view = MainView(root)
        self.main_view.set_on_load = self.load_data
        self.main_view.set_on_calculate = self.run_calculations

        self.act_validator = ActValidator()
        self.extractor_factory = ActExtractorFactory()

        self.calc = SettlementMaker()

        self.debits = None
        self.credits = None

    def clean_controller(self) -> None:
        if self.debits:
            self.debits = None
        if self.credits:
            self.credits = None

    def load_data(self) -> None:
        self.clean_controller()
        filename = self.main_view.ask_load_path()
        df = pandas.read_excel(filename)

        act_type = self.act_validator.validate(df)
        extractor = self.extractor_factory.create_extractor(act_type)

        self.debits, self.credits = extractor.extract(df)
        self.rerender_table()

    def rerender_table(self) -> None:
        self.main_view.clean_tables()

        for d in self.debits:
            self.main_view.insert_debit(
                (d.date.strftime("%d.%m.%Y"), d.name, str(d.amount))
            )
        for c in self.credits:
            self.main_view.insert_credit(
                (c.date.strftime("%d.%m.%Y"), c.name, str(c.amount))
            )

    def run_calculations(
        self,
        bank_rate: Decimal,
        base_penalty_rate: Decimal,
        deadline: int,
    ) -> None:
        if not (self.debits and self.credits):
            self.main_view.show_message("Нет данных для расчёта")
            return

        act = self.calc.make(
            self.debits,
            self.credits,
            deadline,
            bank_rate,
            base_penalty_rate,
        )

        self.result_view = ResultView(self.main_view)
        for r in act.rows:
            self.result_view.insert_row(r.to_list())

        self.result_view.set_summary(act.summary)
        self.result_view.on_save = lambda: self.save_results(act)

    def save_results(self, act):
        filepath = self.result_view.ask_save_path()
        if filepath:
            XlsExporter.to_xls(act, filepath)

        self.main_view.show_message(f"Файл сохранен: {filepath}")
