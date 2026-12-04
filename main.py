"""进制转换步骤演示器：运行 python main.py 打开窗口。"""

import tkinter as tk
from tkinter import font, ttk

from converter import MAX_DIGITS, Conversion, convert

BG = "#EDF2F6"
WHITE = "#FFFFFF"
NAVY = "#12253A"
INK = "#172B40"
MUTED = "#496075"
LINE = "#D7E2EA"
TEAL = "#067365"
TEAL_LIGHT = "#E7F5F1"
ERROR = "#A21C29"
FONT = "Microsoft YaHei UI"
MONO = "Consolas"
BASE_LABELS = {2: "二进制 (2)", 8: "八进制 (8)", 10: "十进制 (10)", 16: "十六进制 (16)"}
LABEL_TO_BASE = {name: base for base, name in BASE_LABELS.items()}


class ConverterApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("进制转换步骤演示器")
        # 在较小的屏幕上收缩初始窗口，避免遮住课堂演示按钮。
        width = min(1060, root.winfo_screenwidth() - 50)
        height = min(748, root.winfo_screenheight() - 92)
        root.geometry(f"{width}x{height}")
        root.minsize(750, 600)
        root.configure(bg=BG)
        self.conversion: Conversion | None = None
        self.index = 0
        self.raw = tk.StringVar()
        self.source = tk.StringVar(value=BASE_LABELS[10])
        self.target = tk.StringVar(value=BASE_LABELS[2])
        self.result = tk.StringVar()
        self.notice = tk.StringVar()
        self.progress = tk.StringVar()
        self.phase = tk.StringVar()
        self.table_font = font.Font(root=root, family=FONT, size=10)
        self.result_caption = tk.StringVar()
        self._configure_style()
        self._build()
        self._clear()
        for variable in (self.raw, self.source, self.target):
            variable.trace_add("write", self._on_input_changed)
        root.bind("<Return>", lambda _: self.start())
        self.entry.focus_set()

    def _configure_style(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TButton", font=(FONT, 10), padding=(12, 6), foreground=INK,
                        background=WHITE, bordercolor=LINE, lightcolor=LINE, darkcolor=LINE)
        style.map("TButton", background=[("active", "#EFF5F8")],
                  foreground=[("disabled", "#8494A2")])
        style.configure("Accent.TButton", background=TEAL, foreground=WHITE, bordercolor=TEAL,
                        lightcolor=TEAL, darkcolor=TEAL)
        style.map("Accent.TButton", background=[("disabled", "#DFE8EB"), ("active", "#095D52")],
                  foreground=[("disabled", "#677A87"), ("!disabled", WHITE)])
        style.configure("TCombobox", padding=(6, 5), font=(FONT, 10), bordercolor=LINE)
        style.map("TCombobox", fieldbackground=[("readonly", WHITE)],
                  selectbackground=[("readonly", WHITE)], selectforeground=[("readonly", INK)])
        style.configure("TEntry", padding=(7, 6), bordercolor=LINE, foreground=INK)
        style.configure("Treeview", background=WHITE, fieldbackground=WHITE, foreground=INK,
                        rowheight=max(29, self.table_font.metrics("linespace") + 9),
                        font=self.table_font, borderwidth=0)
        style.configure("Treeview.Heading", background=BG, foreground=INK, font=(FONT, 9, "bold"))
        style.configure("Horizontal.TProgressbar", background=TEAL, troughcolor=BG, bordercolor=BG,
                        lightcolor=TEAL, darkcolor=TEAL, thickness=7)
        self.root.option_add("*TCombobox*Listbox.font", (FONT, 10))

    @staticmethod
    def _label(parent: tk.Widget, *, text: str = "", size: int = 10, color: str = INK,
               bg: str = WHITE, bold: bool = False, **kwargs) -> tk.Label:
        return tk.Label(parent, text=text, font=(FONT, size, "bold" if bold else "normal"),
                        fg=color, bg=bg, anchor="w", justify="left", **kwargs)

    def _build(self) -> None:
        header = tk.Frame(self.root, bg=NAVY, padx=24, pady=13)
        header.pack(fill="x")
        self._label(header, text="计算机基础  /  进位制", size=9, color="#82DCCE", bg=NAVY,
                    bold=True).pack(fill="x")
        self._label(header, text="进制转换步骤演示器", size=22, color=WHITE, bg=NAVY, bold=True).pack(fill="x")
        self._label(header, text="选择进制，跟着每一步看懂结果是怎么算出来的。",
                    color="#C5D6E6", bg=NAVY).pack(fill="x", pady=(3, 0))

        body = tk.Frame(self.root, bg=BG, padx=20, pady=12)
        body.pack(fill="both", expand=True)
        form = tk.Frame(body, bg=WHITE, padx=14, pady=10, highlightthickness=1,
                        highlightbackground=LINE)
        form.pack(fill="x", pady=(0, 10))
        form.columnconfigure(0, weight=1)
        self._label(form, text=f"输入数值  ·  非负整数，最多 {MAX_DIGITS} 位", bold=True).grid(row=0, column=0, sticky="w")
        self._label(form, text="源进制", bold=True).grid(row=0, column=1, sticky="w", padx=(12, 0))
        self._label(form, text="目标进制", bold=True).grid(row=0, column=2, sticky="w", padx=(12, 0))
        self.entry = ttk.Entry(form, textvariable=self.raw, font=(MONO, 12), width=18)
        self.entry.grid(row=1, column=0, sticky="ew", pady=(3, 0))
        for column, variable in ((1, self.source), (2, self.target)):
            ttk.Combobox(form, textvariable=variable, state="readonly", width=13, font=(FONT, 10),
                         values=tuple(BASE_LABELS.values())).grid(row=1, column=column, sticky="ew", padx=(12, 0), pady=(3, 0))
        ttk.Button(form, text="开始演示", style="Accent.TButton", command=self.start).grid(row=1, column=3, padx=(12, 0), pady=(3, 0), sticky="ew")
        examples = tk.Frame(form, bg=WHITE)
        examples.grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))
        self._label(examples, text="试一试", color=MUTED).pack(side="left", padx=(0, 7))
        for raw, src, dst, text in (
            ("45", 10, 2, "45（十）→ 二"), ("2D", 16, 10, "2D（十六）→ 十"),
            ("101101", 2, 8, "101101（二）→ 八"),
        ):
            ttk.Button(examples, text=text, command=lambda a=raw, b=src, c=dst: self.load_example(a, b, c)).pack(side="left", padx=(0, 6))

        # 先固定底部控制区，再把其余空间留给日志和详情。
        footer = tk.Frame(body, bg=BG)
        footer.pack(side="bottom", fill="x", pady=(10, 0))
        self.notice_label = self._label(footer, textvariable=self.notice, color=MUTED, bg=BG)
        self.next_button = ttk.Button(footer, text="下一步 →", style="Accent.TButton", command=lambda: self.move(1))
        self.next_button.pack(side="right")
        self.prev_button = ttk.Button(footer, text="← 上一步", command=lambda: self.move(-1))
        self.prev_button.pack(side="right", padx=7)
        ttk.Button(footer, text="重置", command=self.reset).pack(side="right")
        self.notice_label.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.notice_label.bind("<Configure>", lambda event: self.notice_label.configure(wraplength=max(1, event.width)))

        work = tk.Frame(body, bg=BG)
        work.pack(fill="both", expand=True)
        work.columnconfigure(0, weight=6, minsize=360)
        work.columnconfigure(1, weight=5, minsize=270)
        work.rowconfigure(0, weight=1)
        left = tk.Frame(work, bg=WHITE, padx=13, pady=10, highlightthickness=1, highlightbackground=LINE)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        right = tk.Frame(work, bg=WHITE, padx=13, pady=10, highlightthickness=1, highlightbackground=LINE)
        right.grid(row=0, column=1, sticky="nsew")

        self._label(left, text="计算记录", size=13, bold=True).pack(fill="x")
        table = tk.Frame(left, bg=WHITE)
        table.pack(fill="both", expand=True, pady=(7, 0))
        table.rowconfigure(0, weight=1)
        table.columnconfigure(0, weight=1)
        self.tree = ttk.Treeview(table, columns=("number", "phase", "calculation"), show="headings",
                                 selectmode="none", takefocus=False, height=5)
        for col, title, width, stretch, align in (
            ("number", "序号", 52, False, "center"), ("phase", "阶段", 105, False, "center"),
            ("calculation", "算式", 272, True, "w"),
        ):
            self.tree.heading(col, text=title, anchor=align)
            self.tree.column(col, width=width, minwidth=width, stretch=stretch, anchor=align)
        # Tk 的列宽可随公式增长，并用水平滚动条查看极长的准确算式。
        self.tree.grid(row=0, column=0, sticky="nsew")
        sy = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        sx = ttk.Scrollbar(table, orient="horizontal", command=self.tree.xview)
        sy.grid(row=0, column=1, sticky="ns")
        sx.grid(row=1, column=0, sticky="ew")
        self.tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        self.tree.tag_configure("active", background=TEAL_LIGHT, foreground=TEAL)

        heading = tk.Frame(right, bg=WHITE)
        heading.pack(fill="x")
        self._label(heading, text="当前步骤", size=13, bold=True).pack(side="left")
        self._label(heading, textvariable=self.progress, color=MUTED, bold=True).pack(side="right")
        self.bar = ttk.Progressbar(right, orient="horizontal", mode="determinate", maximum=1)
        self.bar.pack(fill="x", pady=(7, 9))

        result_frame = tk.Frame(right, bg=TEAL_LIGHT, padx=9, pady=6)
        result_frame.pack(side="bottom", fill="x", pady=(6, 0))
        result_top = tk.Frame(result_frame, bg=TEAL_LIGHT)
        result_top.pack(fill="x")
        self._label(result_top, textvariable=self.result_caption, color=TEAL, bg=TEAL_LIGHT, bold=True).pack(side="left")
        self.copy_button = ttk.Button(result_top, text="复制", command=self.copy_result)
        self.copy_button.pack(side="right")
        ttk.Entry(result_frame, textvariable=self.result, state="readonly", font=(MONO, 12),
                  width=10).pack(fill="x", pady=(3, 0))

        detail = tk.Frame(right, bg=WHITE)
        detail.pack(fill="both", expand=True)
        self._label(detail, textvariable=self.phase, color=TEAL, bold=True).pack(fill="x")
        # 详情可滚动：长数值或较小的窗口也不会裁掉说明或结果区。
        detail_text = tk.Text(detail, height=3, width=1, wrap="char", bg=WHITE, fg=INK, relief="flat",
                              borderwidth=0, highlightthickness=0, font=(FONT, 10), padx=0, pady=4)
        detail_scroll = ttk.Scrollbar(detail, orient="vertical", command=detail_text.yview)
        detail_scroll.pack(side="right", fill="y")
        detail_text.pack(side="left", fill="both", expand=True)
        detail_text.configure(yscrollcommand=detail_scroll.set, state="disabled")
        detail_text.tag_configure("formula", font=(FONT, 12, "bold"), spacing3=6)
        detail_text.tag_configure("explanation", foreground=MUTED, spacing1=2)
        self.detail_text = detail_text

    def _set_detail(self, formula: str, explanation: str) -> None:
        self.detail_text.configure(state="normal")
        self.detail_text.delete("1.0", "end")
        self.detail_text.insert("end", formula + "\n", "formula")
        self.detail_text.insert("end", explanation, "explanation")
        self.detail_text.configure(state="disabled")
        self.detail_text.yview_moveto(0)

    def _set_notice(self, text: str, *, error: bool = False) -> None:
        self.notice.set(text)
        self.notice_label.configure(fg=ERROR if error else MUTED)

    def _show_result(self, value: str | None = None, target_base: int | None = None) -> None:
        self.result_caption.set("转换结果" if value is None else f"转换结果  /  {BASE_LABELS[target_base]}")
        self.result.set("" if value is None else value)
        self.copy_button.configure(state="disabled" if value is None else "normal")

    def _clear(self) -> None:
        self.conversion = None
        self.index = 0
        self.tree.delete(*self.tree.get_children())
        self.tree.column("calculation", width=272, minwidth=272)
        self.tree.xview_moveto(0)
        self.progress.set("未开始")
        self.bar.configure(maximum=1, value=0)
        self.phase.set("准备")
        self._set_detail("等待输入", "输入数值、选择源进制和目标进制，然后点击「开始演示」。也可以先试试上方的示例。")
        self._set_notice("每次点击「下一步」，展开一条计算记录。")
        self._show_result()
        self.prev_button.configure(state="disabled")
        self.next_button.configure(state="disabled")

    def _on_input_changed(self, *_args) -> None:
        if self.conversion is not None or self.notice_label.cget("fg") == ERROR:
            self._clear()

    def load_example(self, raw: str, source: int, target: int) -> None:
        self.raw.set(raw)
        self.source.set(BASE_LABELS[source])
        self.target.set(BASE_LABELS[target])
        self.start()

    def start(self) -> None:
        self._clear()
        try:
            self.conversion = convert(self.raw.get(), LABEL_TO_BASE[self.source.get()], LABEL_TO_BASE[self.target.get()])
        except ValueError as exc:
            self._set_notice(str(exc), error=True)
            self.entry.focus_set()
            return
        self._render()

    def move(self, offset: int) -> None:
        if self.conversion is None:
            return
        next_index = self.index + offset
        if 0 <= next_index < len(self.conversion.steps):
            self.index = next_index
            self._render()

    def _render(self) -> None:
        conversion = self.conversion
        if conversion is None:
            return
        total = len(conversion.steps)
        current = conversion.steps[self.index]
        completed = self.index == total - 1
        self.progress.set(f"{self.index + 1} / {total}")
        self.bar.configure(maximum=total, value=self.index + 1)
        self.phase.set(current.phase)
        self._set_detail(current.expression, current.explanation)
        self.tree.delete(*self.tree.get_children())
        row = ""
        max_width = 0
        for index, step in enumerate(conversion.steps[: self.index + 1]):
            row = self.tree.insert("", "end", values=(f"{index + 1:02}", step.phase, step.expression),
                                   tags=("active",) if index == self.index else ())
            max_width = max(max_width, self.table_font.measure(step.expression))
        col_min = max(272, max_width + 12)
        col_width = max(col_min, self.tree.winfo_width() - 157)
        self.tree.column("calculation", width=col_width, minwidth=col_min)
        self.tree.see(row)
        self.tree.xview_moveto(0)
        self.prev_button.configure(state="normal" if self.index else "disabled")
        self.next_button.configure(state="disabled" if completed else "normal")
        if completed:
            self._show_result(conversion.result, conversion.target_base)
        else:
            self._show_result()
        self._set_notice("转换完成，可以复制结果或回看步骤。" if completed else "继续查看下一步，或回看已演示的步骤。")

    def copy_result(self) -> None:
        if self.result.get():
            self.root.clipboard_clear()
            self.root.clipboard_append(self.result.get())
            self._set_notice("转换结果已复制。")

    def reset(self) -> None:
        self.raw.set("")
        self.source.set(BASE_LABELS[10])
        self.target.set(BASE_LABELS[2])
        self._clear()
        self.entry.focus_set()


def main() -> None:
    root = tk.Tk()
    ConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
