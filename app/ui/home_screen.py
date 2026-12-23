"""Home screen displaying the 15-tool card grid, hero drop zone, and recent files."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog
from typing import Any

from app.theme import ui_font
from app.tools import TOOL_CLASSES
from app.ui.widgets import ScrollableFrame, ToolCard, make_button

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}


class HomeScreen(tk.Frame):
    """Landing screen with responsive Navy & Gold tool grid and Recent Files panel."""

    def __init__(self, parent: tk.Widget, app: Any) -> None:
        self.app = app
        self.tr = app.translator
        self.p = app.palette
        super().__init__(parent, bg=self.p["bg"])

        self._scroll = ScrollableFrame(self, bg=self.p["bg"])
        self._scroll.pack(fill="both", expand=True)
        container = self._scroll.inner

        # Hero drop banner
        hero = tk.Frame(
            container,
            bg=self.p["drop_bg"],
            highlightbackground=self.p["gold"],
            highlightthickness=2,
            padx=22,
            pady=14,
        )
        hero.pack(fill="x", padx=20, pady=(14, 12))

        text_box = tk.Frame(hero, bg=self.p["drop_bg"])
        text_box.pack(side=self.tr.side_start(), fill="x", expand=True)

        tk.Label(
            text_box,
            text=self.tr.t("home_hero_title"),
            bg=self.p["drop_bg"],
            fg=self.p["fg"],
            font=ui_font(15, "bold"),
            anchor=self.tr.anchor(),
        ).pack(fill="x")

        tk.Label(
            text_box,
            text=self.tr.t("home_hero_sub"),
            bg=self.p["drop_bg"],
            fg=self.p["fg_muted"],
            font=ui_font(10),
            anchor=self.tr.anchor(),
        ).pack(fill="x", pady=(2, 0))

        make_button(
            hero,
            self.tr.t("btn_browse_pdfs"),
            self._quick_browse,
            self.p,
            variant="gold",
            size=10,
            padx=16,
            pady=7,
        ).pack(side=self.tr.side_end(), padx=6)

        # Tools grid section
        tk.Label(
            container,
            text=self.tr.t("home_tools_heading"),
            bg=self.p["bg"],
            fg=self.p["fg"],
            font=ui_font(12, "bold"),
            anchor=self.tr.anchor(),
        ).pack(fill="x", padx=22, pady=(4, 6))

        self._grid_frame = tk.Frame(container, bg=self.p["bg"])
        self._grid_frame.pack(fill="x", padx=16, pady=(0, 14))
        self._cols = 0
        self._build_grid(3)
        self._grid_frame.bind("<Configure>", self._on_grid_resize)

        # Recent files panel
        recent_card = tk.Frame(
            container,
            bg=self.p["surface"],
            highlightbackground=self.p["border"],
            highlightthickness=1,
            padx=16,
            pady=12,
        )
        recent_card.pack(fill="x", padx=20, pady=(0, 20))

        rec_header = tk.Frame(recent_card, bg=self.p["surface"])
        rec_header.pack(fill="x", pady=(0, 8))

        tk.Label(
            rec_header,
            text=self.tr.t("home_recent_heading"),
            bg=self.p["surface"],
            fg=self.p["fg"],
            font=ui_font(11, "bold"),
            anchor=self.tr.anchor(),
        ).pack(side=self.tr.side_start())

        recent_files = self.app.settings.get_existing_recent_files()
        if recent_files:
            make_button(
                rec_header,
                self.tr.t("home_clear_recent"),
                self._clear_recent,
                self.p,
                variant="secondary",
                size=8,
                padx=10,
                pady=3,
            ).pack(side=self.tr.side_end())

            for fpath in recent_files[:8]:
                row = tk.Frame(
                    recent_card,
                    bg=self.p["surface_alt"],
                    padx=10,
                    pady=6,
                    cursor="hand2",
                )
                row.pack(fill="x", pady=2)
                name_lbl = tk.Label(
                    row,
                    text=Path(fpath).name,
                    bg=self.p["surface_alt"],
                    fg=self.p["fg"],
                    font=ui_font(9, "bold"),
                    anchor=self.tr.anchor(),
                )
                name_lbl.pack(side=self.tr.side_start(), padx=6)
                dir_lbl = tk.Label(
                    row,
                    text=str(Path(fpath).parent),
                    bg=self.p["surface_alt"],
                    fg=self.p["fg_muted"],
                    font=ui_font(8),
                    anchor=self.tr.anchor(),
                )
                dir_lbl.pack(side=self.tr.side_start(), fill="x", expand=True, padx=6)
                for w in (row, name_lbl, dir_lbl):
                    w.bind("<Button-1>", lambda _e, fp=fpath: self.app.open_tool("info", [fp]))
        else:
            tk.Label(
                recent_card,
                text=self.tr.t("home_recent_empty"),
                bg=self.p["surface"],
                fg=self.p["fg_muted"],
                font=ui_font(9),
                anchor=self.tr.anchor(),
            ).pack(fill="x", pady=4)

    def _build_grid(self, cols: int) -> None:
        if cols == self._cols:
            return
        self._cols = cols
        for child in self._grid_frame.winfo_children():
            child.destroy()

        for c in range(5):
            self._grid_frame.columnconfigure(c, weight=1 if c < cols else 0, uniform="tools" if c < cols else "")

        for idx, tool_cls in enumerate(TOOL_CLASSES):
            row = idx // cols
            col = idx % cols
            if self.tr.is_rtl:
                col = (cols - 1) - col
            card = ToolCard(
                self._grid_frame,
                icon_text=tool_cls.icon_text,
                title=self.tr.t(tool_cls.title_key),
                description=self.tr.t(tool_cls.desc_key),
                palette=self.p,
                translator=self.tr,
                on_click=lambda tid=tool_cls.tool_id: self.app.open_tool(tid),
            )
            card.grid(row=row, column=col, sticky="nsew", padx=6, pady=6)

    def _on_grid_resize(self, event: tk.Event) -> None:
        width = event.width
        if width >= 1120:
            target = 4
        elif width >= 820:
            target = 3
        else:
            target = 2
        self._build_grid(target)

    def _quick_browse(self) -> None:
        paths = filedialog.askopenfilenames(
            title=self.tr.t("dlg_pick_pdfs"),
            filetypes=[
                (self.tr.t("filetype_pdf"), "*.pdf"),
                (self.tr.t("filetype_images"), "*.jpg *.jpeg *.png *.bmp *.webp"),
                (self.tr.t("filetype_all"), "*.*"),
            ],
        )
        if paths:
            self.on_files_dropped(list(paths))

    def _clear_recent(self) -> None:
        self.app.clear_recent()

    def on_files_dropped(self, paths: list[str]) -> None:
        pdfs = [p for p in paths if Path(p).suffix.lower() == ".pdf"]
        imgs = [p for p in paths if Path(p).suffix.lower() in IMAGE_EXTS]

        if imgs and not pdfs:
            self.app.open_tool("images_to_pdf", imgs)
            return
        if len(pdfs) == 1:
            self._show_drop_chooser(pdfs, single=True)
        elif len(pdfs) > 1:
            self._show_drop_chooser(pdfs, single=False)

    def _show_drop_chooser(self, pdfs: list[str], single: bool) -> None:
        dlg = tk.Toplevel(self)
        dlg.title(self.tr.t("home_drop_choose_title"))
        dlg.configure(bg=self.p["bg"])
        dlg.transient(self.winfo_toplevel())
        dlg.grab_set()
        dlg.resizable(False, False)

        msg = (
            self.tr.t("home_drop_single_pdf", name=Path(pdfs[0]).name)
            if single
            else self.tr.t("home_drop_multi_pdf", count=len(pdfs))
        )
        tk.Label(
            dlg,
            text=msg,
            bg=self.p["bg"],
            fg=self.p["fg"],
            font=ui_font(10, "bold"),
            wraplength=360,
            justify="center",
            padx=20,
            pady=16,
        ).pack()

        btn_frame = tk.Frame(dlg, bg=self.p["bg"], padx=20, pady=8)
        btn_frame.pack(fill="x")

        def choose(tool_id: str) -> None:
            dlg.destroy()
            self.app.open_tool(tool_id, pdfs)

        if single:
            options = [
                ("info", "home_open_info", "gold"),
                ("compress", "tool_compress_title", "primary"),
                ("split", "tool_split_title", "primary"),
                ("security", "home_open_unlock", "secondary"),
            ]
        else:
            options = [
                ("merge", "home_open_merge", "gold"),
                ("batch", "home_open_batch", "primary"),
            ]

        for tid, key, variant in options:
            make_button(btn_frame, self.tr.t(key), lambda t=tid: choose(t), self.p, variant=variant, size=10, pady=6).pack(fill="x", pady=4)

        make_button(btn_frame, self.tr.t("btn_cancel"), dlg.destroy, self.p, variant="secondary", size=9, pady=4).pack(fill="x", pady=(8, 10))
