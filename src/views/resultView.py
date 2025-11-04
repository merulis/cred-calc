import tkinter as tk
from tkinter import ttk, filedialog

from src.matchedPayment import MatchedPayment


class ResultView(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Результаты расчета")
        self.geometry("600x400")

        self.on_save = None

        self._create_table()
        self._create_summary_section()
        self._create_save_button()

    def _create_table(self):
        map = MatchedPayment.fields_map()

        self.table = ttk.Treeview(
            self,
            columns=list(map.keys()),
            show="headings",
        )

        for key, title in map.items():
            self.table.heading(key, text=title)
            self.table.column(key, width=120, anchor="center")

        self.table.pack(fill="both", expand=True, pady=10)

        self.table.tag_configure("oddrow", background="#e0e0e0")  # светло-серый
        self.table.tag_configure("evenrow", background="#ffffff")  # белый

    def _create_save_button(self):
        self.save_button = tk.Button(
            self, text="Сохранить в файл", command=self._handle_save
        )
        self.save_button.pack(pady=10)

    def _handle_save(self):
        if self.on_save:
            self.on_save()

    def ask_save_path(self) -> str:
        return filedialog.asksaveasfilename(
            defaultextension=".xlsx", filetypes=[("Excel files", "*.xls *.xlsx")]
        )

    def insert_row(self, values: list | tuple):
        index = len(self.table.get_children())
        tag = "evenrow" if index % 2 == 0 else "oddrow"
        self.table.insert("", "end", values=values, tags=(tag,))

    def _create_summary_section(self):
        self.summary_label = tk.Label(self, text="", justify="left", anchor="w")
        self.summary_label.pack(fill="x", padx=10, pady=(0, 10))

    def set_summary(self, summary) -> None:
        summary_text = (
            "Итоговые санкции:\n"
            f"  • Базовая неустойка: {summary.base_penalty:.2f}\n"
            f"  • Штрафная неустойка: {summary.additional_penalty:.2f}\n"
            f"  • Проценты: {summary.percent_penalty:.2f}\n"
            f"  • Всего: {summary.total_penalty:.2f}"
        )
        self.summary_label.config(text=summary_text)
