"""Tool 8: Password protect (AES-256 + permissions) and remove password."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from app.pdf_engine import EmptyInputError, get_pdf_info, protect_pdf, unlock_pdf
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import FileDropBanner, make_button, show_friendly_error


class SecurityToolScreen(BaseToolScreen):
    tool_id = "security"
    icon_text = "🔒"
    title_key = "tool_security_title"
    desc_key = "tool_security_desc"

    def build_ui(self) -> None:
        self._pdf_path: str | None = None
        card = self.make_card(self.body)
        card.pack(fill="both", expand=True)

        FileDropBanner(
            card,
            self.tr.t("lbl_drop_pdf_hint"),
            self.tr.t("btn_browse_pdf"),
            self._browse,
            self.p,
            self.tr,
        ).pack(fill="x", pady=(0, 8))

        self._file_var = tk.StringVar(value=self.tr.t("lbl_no_file"))
        tk.Label(
            card,
            textvariable=self._file_var,
            bg=self.p["surface_alt"],
            fg=self.p["fg"],
            font=ui_font(10, "bold"),
            anchor=self.tr.anchor(),
            padx=10,
            pady=7,
        ).pack(fill="x", pady=(0, 12))

        self._notebook = ttk.Notebook(card, style="App.TNotebook")
        self._notebook.pack(fill="both", expand=True)

        # Tab 1: Protect
        protect_tab = tk.Frame(self._notebook, bg=self.p["surface"], padx=16, pady=14)
        self._notebook.add(protect_tab, text=self.tr.t("tool_sec_tab_protect"))

        tk.Label(protect_tab, text=self.tr.t("tool_sec_user_pw"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._user_pw_var = tk.StringVar()
        tk.Entry(protect_tab, textvariable=self._user_pw_var, show="•", bg=self.p["input_bg"], fg=self.p["input_fg"], insertbackground=self.p["input_fg"], relief="flat", highlightbackground=self.p["border"], highlightthickness=1, font=ui_font(11)).pack(fill="x", pady=(2, 10), ipady=4)

        tk.Label(protect_tab, text=self.tr.t("tool_sec_owner_pw"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._owner_pw_var = tk.StringVar()
        tk.Entry(protect_tab, textvariable=self._owner_pw_var, show="•", bg=self.p["input_bg"], fg=self.p["input_fg"], insertbackground=self.p["input_fg"], relief="flat", highlightbackground=self.p["border"], highlightthickness=1, font=ui_font(11)).pack(fill="x", pady=(2, 12), ipady=4)

        tk.Label(protect_tab, text=self.tr.t("tool_sec_perm_heading"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(10, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(0, 4))
        self._perm_print = tk.BooleanVar(value=True)
        self._perm_copy = tk.BooleanVar(value=False)
        self._perm_modify = tk.BooleanVar(value=False)
        self._perm_annotate = tk.BooleanVar(value=False)

        perms_grid = tk.Frame(protect_tab, bg=self.p["surface"])
        perms_grid.pack(fill="x", pady=(0, 14))
        for i, (key, var) in enumerate((
            ("tool_sec_allow_print", self._perm_print),
            ("tool_sec_allow_copy", self._perm_copy),
            ("tool_sec_allow_modify", self._perm_modify),
            ("tool_sec_allow_annotate", self._perm_annotate),
        )):
            ttk.Checkbutton(perms_grid, text=self.tr.t(key), variable=var, style="App.TCheckbutton").grid(row=i // 2, column=i % 2, sticky="e" if self.tr.is_rtl else "w", padx=12, pady=4)
        perms_grid.columnconfigure(0, weight=1)
        perms_grid.columnconfigure(1, weight=1)

        self._protect_btn = make_button(protect_tab, self.tr.t("tool_sec_protect_action"), self._run_protect, self.p, variant="gold", size=11, pady=8)
        self._protect_btn.pack(fill="x", side="bottom")

        # Tab 2: Unlock
        unlock_tab = tk.Frame(self._notebook, bg=self.p["surface"], padx=16, pady=14)
        self._notebook.add(unlock_tab, text=self.tr.t("tool_sec_tab_unlock"))

        tk.Label(unlock_tab, text=self.tr.t("tool_sec_unlock_pw"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(10, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._unlock_pw_var = tk.StringVar()
        tk.Entry(unlock_tab, textvariable=self._unlock_pw_var, show="•", bg=self.p["input_bg"], fg=self.p["input_fg"], insertbackground=self.p["input_fg"], relief="flat", highlightbackground=self.p["border"], highlightthickness=1, font=ui_font(12)).pack(fill="x", pady=(4, 16), ipady=5)

        self._unlock_btn = make_button(unlock_tab, self.tr.t("tool_sec_unlock_action"), self._run_unlock, self.p, variant="primary", size=11, pady=8)
        self._unlock_btn.pack(fill="x", side="bottom")

    def _browse(self) -> None:
        path = filedialog.askopenfilename(title=self.tr.t("dlg_pick_pdf"), filetypes=[(self.tr.t("filetype_pdf"), "*.pdf"), (self.tr.t("filetype_all"), "*.*")])
        if path:
            self.on_files_dropped([path])

    def on_files_dropped(self, paths: list[str]) -> None:
        pdfs = [p for p in paths if Path(p).suffix.lower() == ".pdf"]
        if not pdfs:
            return
        self._pdf_path = pdfs[0]
        self.app.record_recent(self._pdf_path)
        try:
            info = get_pdf_info(self._pdf_path)
            if info.encrypted:
                self._file_var.set(f"{Path(self._pdf_path).name}  [🔒 {self.tr.t('lbl_encrypted_badge')}]")
                self._notebook.select(1)
            else:
                self._file_var.set(f"{Path(self._pdf_path).name}  ({self.tr.t('lbl_pages_count', count=info.page_count)})")
        except Exception as exc:
            self._file_var.set(Path(self._pdf_path).name)
            show_friendly_error(self, exc, self.tr)

    def _run_protect(self) -> None:
        if not self._pdf_path:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return
        user_pw = self._user_pw_var.get()
        owner_pw = self._owner_pw_var.get()
        if not user_pw and not owner_pw:
            show_friendly_error(self, EmptyInputError(self.tr.t("tool_sec_need_pw")), self.tr)
            return
        src = self._pdf_path
        out_dir = self.get_output_dir()
        allow_print = self._perm_print.get()
        allow_copy = self._perm_copy.get()
        allow_modify = self._perm_modify.get()
        allow_annotate = self._perm_annotate.get()
        self._protect_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return protect_pdf(
                src,
                user_password=user_pw,
                owner_password=owner_pw,
                allow_print=allow_print,
                allow_copy=allow_copy,
                allow_modify=allow_modify,
                allow_annotate=allow_annotate,
                output_dir=out_dir,
                progress_cb=progress_cb,
                cancel_event=cancel_event,
            )

        def on_ok(dest: Path) -> None:
            self.app.record_recent(str(dest))
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._protect_btn.configure(state="normal"))

    def _run_unlock(self) -> None:
        if not self._pdf_path:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return
        try:
            info = get_pdf_info(self._pdf_path)
            if not info.encrypted:
                messagebox.showinfo(self.tr.t("lbl_error_title"), self.tr.t("tool_sec_not_encrypted"), parent=self)
                return
        except Exception as exc:
            show_friendly_error(self, exc, self.tr)
            return

        src = self._pdf_path
        pw = self._unlock_pw_var.get()
        out_dir = self.get_output_dir()
        self._unlock_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return unlock_pdf(src, password=pw, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(dest: Path) -> None:
            self.app.record_recent(str(dest))
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._unlock_btn.configure(state="normal"))
