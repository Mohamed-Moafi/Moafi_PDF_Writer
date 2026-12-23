"""Reusable themed, RTL/LTR-aware widgets for Moafi_PDF_Writer."""

from __future__ import annotations

from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Callable

from PIL import Image, ImageTk

from app.i18n import Translator
from app.pdf_engine import (
    PasswordRequiredError,
    get_page_count,
    render_page_image,
)
from app.theme import ui_font


def make_button(
    parent: tk.Widget,
    text: str,
    command: Callable[[], None],
    palette: dict[str, str],
    *,
    variant: str = "primary",
    size: int = 10,
    padx: int = 14,
    pady: int = 7,
) -> tk.Button:
    """Create a flat styled Navy & Gold button with hover effect."""
    if variant == "gold":
        bg, hover, fg, active_fg = palette["gold"], palette["gold_hover"], "#071326", "#071326"
    elif variant == "danger":
        bg, hover, fg, active_fg = palette["danger"], palette["danger_hover"], "#FFFFFF", "#FFFFFF"
    elif variant == "secondary":
        bg, hover, fg, active_fg = palette["surface_alt"], palette["border"], palette["fg"], palette["fg"]
    elif variant == "header":
        bg, hover, fg, active_fg = "#16305C", "#21447E", "#FFFFFF", "#FFFFFF"
    else:  # primary navy
        bg, hover, fg, active_fg = palette["navy"], palette["navy_hover"], "#FFFFFF", "#FFFFFF"

    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=hover,
        activeforeground=active_fg,
        disabledforeground="#8B98AC",
        relief="flat",
        bd=0,
        cursor="hand2",
        font=ui_font(size, "bold"),
        padx=padx,
        pady=pady,
        highlightthickness=1 if variant == "secondary" else 0,
        highlightbackground=palette["border"],
    )

    def on_enter(_e: tk.Event) -> None:
        if str(btn["state"]) != "disabled":
            btn.configure(bg=hover)

    def on_leave(_e: tk.Event) -> None:
        if str(btn["state"]) != "disabled":
            btn.configure(bg=bg)

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn


class ScrollableFrame(tk.Frame):
    """Vertically scrollable container supporting mousewheel on Windows & Linux."""

    def __init__(self, parent: tk.Widget, bg: str) -> None:
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview, style="App.Vertical.TScrollbar"
        )
        self.inner = tk.Frame(self.canvas, bg=bg)
        self._window_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.inner.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Enter>", self._bind_wheel)
        self.canvas.bind("<Leave>", self._unbind_wheel)

    def _on_inner_configure(self, _e: tk.Event) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self.canvas.itemconfigure(self._window_id, width=event.width)

    def _on_wheel(self, event: tk.Event) -> None:
        if event.num == 4:
            self.canvas.yview_scroll(-3, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(3, "units")
        elif event.delta:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)) * 2, "units")

    def _bind_wheel(self, _e: tk.Event) -> None:
        self.canvas.bind_all("<MouseWheel>", self._on_wheel)
        self.canvas.bind_all("<Button-4>", self._on_wheel)
        self.canvas.bind_all("<Button-5>", self._on_wheel)

    def _unbind_wheel(self, _e: tk.Event) -> None:
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")


class ToolCard(tk.Frame):
    """Clickable Navy & Gold card representing one PDF tool on the Home screen."""

    def __init__(
        self,
        parent: tk.Widget,
        icon_text: str,
        title: str,
        description: str,
        palette: dict[str, str],
        translator: Translator,
        on_click: Callable[[], None],
    ) -> None:
        super().__init__(
            parent,
            bg=palette["surface"],
            highlightbackground=palette["border"],
            highlightthickness=1,
            cursor="hand2",
            padx=14,
            pady=12,
        )
        self._palette = palette
        self._on_click = on_click

        header = tk.Frame(self, bg=palette["surface"])
        header.pack(fill="x", pady=(0, 6))

        badge = tk.Label(
            header,
            text=icon_text,
            bg=palette["badge_bg"],
            fg=palette["badge_fg"],
            font=ui_font(13, "bold"),
            width=3,
            pady=4,
        )
        badge.pack(side=translator.side_start(), padx=(8, 0) if translator.is_rtl else (0, 8))

        title_lbl = tk.Label(
            header,
            text=title,
            bg=palette["surface"],
            fg=palette["fg"],
            font=ui_font(11, "bold"),
            anchor=translator.anchor(),
            justify=translator.justify(),
            wraplength=175,
        )
        title_lbl.pack(side=translator.side_start(), fill="x", expand=True)

        desc_lbl = tk.Label(
            self,
            text=description,
            bg=palette["surface"],
            fg=palette["fg_muted"],
            font=ui_font(9),
            anchor=translator.anchor(),
            justify=translator.justify(),
            wraplength=220,
        )
        desc_lbl.pack(fill="x", anchor=translator.anchor())

        for w in (self, header, badge, title_lbl, desc_lbl):
            w.bind("<Button-1>", self._handle_click)
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)

    def _handle_click(self, _e: tk.Event) -> None:
        self._on_click()

    def _on_enter(self, _e: tk.Event) -> None:
        self.configure(highlightbackground=self._palette["card_hover_border"], highlightthickness=2)

    def _on_leave(self, _e: tk.Event) -> None:
        self.configure(highlightbackground=self._palette["border"], highlightthickness=1)


class FileDropBanner(tk.Frame):
    """Visual drop zone with browse button."""

    def __init__(
        self,
        parent: tk.Widget,
        hint_text: str,
        button_text: str,
        on_browse: Callable[[], None],
        palette: dict[str, str],
        translator: Translator,
    ) -> None:
        super().__init__(
            parent,
            bg=palette["drop_bg"],
            highlightbackground=palette["drop_border"],
            highlightthickness=2,
            padx=14,
            pady=10,
        )
        lbl = tk.Label(
            self,
            text=f"⇪  {hint_text}",
            bg=palette["drop_bg"],
            fg=palette["fg"],
            font=ui_font(10, "bold"),
            anchor=translator.anchor(),
            justify=translator.justify(),
        )
        lbl.pack(side=translator.side_start(), fill="x", expand=True, padx=6)

        btn = make_button(self, button_text, on_browse, palette, variant="gold", size=9, padx=12, pady=5)
        btn.pack(side=translator.side_end(), padx=4)


class OutputFolderBar(tk.Frame):
    """Selector showing output destination (default: source folder, never overwrites)."""

    def __init__(
        self,
        parent: tk.Widget,
        palette: dict[str, str],
        translator: Translator,
        initial_dir: str = "",
    ) -> None:
        super().__init__(parent, bg=palette["surface"], padx=10, pady=8, highlightbackground=palette["border"], highlightthickness=1)
        self._tr = translator
        self._palette = palette
        self._output_dir = initial_dir

        title = tk.Label(
            self,
            text=translator.t("lbl_output_folder"),
            bg=palette["surface"],
            fg=palette["fg"],
            font=ui_font(9, "bold"),
        )
        title.pack(side=translator.side_start(), padx=6)

        self._path_var = tk.StringVar()
        self._update_label()
        path_lbl = tk.Label(
            self,
            textvariable=self._path_var,
            bg=palette["surface"],
            fg=palette["fg_muted"],
            font=ui_font(9),
            anchor=translator.anchor(),
            justify=translator.justify(),
        )
        path_lbl.pack(side=translator.side_start(), fill="x", expand=True, padx=6)

        reset_btn = make_button(
            self,
            translator.t("btn_reset_folder"),
            self.reset_to_default,
            palette,
            variant="secondary",
            size=8,
            padx=8,
            pady=4,
        )
        reset_btn.pack(side=translator.side_end(), padx=3)

        choose_btn = make_button(
            self,
            translator.t("btn_change_folder"),
            self._choose_folder,
            palette,
            variant="secondary",
            size=8,
            padx=8,
            pady=4,
        )
        choose_btn.pack(side=translator.side_end(), padx=3)

    def _update_label(self) -> None:
        if self._output_dir:
            self._path_var.set(self._output_dir)
        else:
            self._path_var.set(self._tr.t("lbl_output_default"))

    def _choose_folder(self) -> None:
        chosen = filedialog.askdirectory(
            title=self._tr.t("dlg_pick_folder"),
            initialdir=self._output_dir or str(Path.home()),
        )
        if chosen:
            self._output_dir = chosen
            self._update_label()

    def reset_to_default(self) -> None:
        self._output_dir = ""
        self._update_label()

    def get_output_dir(self) -> str | None:
        return self._output_dir.strip() or None

    def set_output_dir(self, path: str) -> None:
        self._output_dir = path
        self._update_label()


class ProgressBarPanel(tk.Frame):
    """Progress bar, live status text, and Cancel button."""

    def __init__(
        self,
        parent: tk.Widget,
        palette: dict[str, str],
        translator: Translator,
        on_cancel: Callable[[], None],
    ) -> None:
        super().__init__(parent, bg=palette["surface"], padx=10, pady=8, highlightbackground=palette["border"], highlightthickness=1)
        self._tr = translator

        top = tk.Frame(self, bg=palette["surface"])
        top.pack(fill="x", pady=(0, 5))

        self._status_var = tk.StringVar(value=translator.t("lbl_ready"))
        status_lbl = tk.Label(
            top,
            textvariable=self._status_var,
            bg=palette["surface"],
            fg=palette["fg"],
            font=ui_font(9, "bold"),
            anchor=translator.anchor(),
        )
        status_lbl.pack(side=translator.side_start(), fill="x", expand=True)

        self._pct_var = tk.StringVar(value="0%")
        pct_lbl = tk.Label(
            top,
            textvariable=self._pct_var,
            bg=palette["surface"],
            fg=palette["gold_ink"],
            font=ui_font(9, "bold"),
        )
        pct_lbl.pack(side=translator.side_end(), padx=6)

        bar_row = tk.Frame(self, bg=palette["surface"])
        bar_row.pack(fill="x")

        self._progress = ttk.Progressbar(
            bar_row,
            orient="horizontal",
            mode="determinate",
            maximum=100.0,
            style="App.Horizontal.TProgressbar",
        )
        self._progress.pack(side=translator.side_start(), fill="x", expand=True, padx=(8, 0) if translator.is_rtl else (0, 8))

        self._cancel_btn = make_button(
            bar_row,
            translator.t("btn_cancel"),
            on_cancel,
            palette,
            variant="danger",
            size=9,
            padx=12,
            pady=4,
        )
        self._cancel_btn.configure(state="disabled")
        self._cancel_btn.pack(side=translator.side_end())

    def set_busy(self, busy: bool, message: str = "") -> None:
        self._cancel_btn.configure(state="normal" if busy else "disabled")
        if busy:
            self._status_var.set(message or self._tr.t("lbl_processing"))
        elif message:
            self._status_var.set(message)

    def update_progress(self, percent: float, message: str = "") -> None:
        clamped = max(0.0, min(100.0, percent))
        self._progress["value"] = clamped
        self._pct_var.set(f"{int(round(clamped))}%")
        if message:
            self._status_var.set(message)

    def reset(self, message: str = "") -> None:
        self._progress["value"] = 0.0
        self._pct_var.set("0%")
        self._status_var.set(message or self._tr.t("lbl_ready"))
        self._cancel_btn.configure(state="disabled")


class ReorderableFileList(tk.Frame):
    """File list supporting drag-to-reorder with the mouse plus Up/Down/Remove/Clear buttons."""

    def __init__(
        self,
        parent: tk.Widget,
        palette: dict[str, str],
        translator: Translator,
        *,
        is_pdf: bool = True,
        height: int = 10,
        on_change: Callable[[list[str]], None] | None = None,
    ) -> None:
        super().__init__(parent, bg=palette["surface"], highlightbackground=palette["border"], highlightthickness=1)
        self._palette = palette
        self._tr = translator
        self._is_pdf = is_pdf
        self._on_change = on_change
        self._paths: list[str] = []
        self._page_counts: dict[str, int | None] = {}
        self._drag_index: int | None = None

        hint = tk.Label(
            self,
            text=translator.t("lbl_drag_reorder_hint"),
            bg=palette["surface_alt"],
            fg=palette["fg_muted"],
            font=ui_font(8),
            anchor=translator.anchor(),
            padx=8,
            pady=4,
        )
        hint.pack(fill="x")

        body = tk.Frame(self, bg=palette["surface"])
        body.pack(fill="both", expand=True, padx=6, pady=6)

        list_wrap = tk.Frame(body, bg=palette["surface"])
        list_wrap.pack(side=translator.side_start(), fill="both", expand=True)

        self.listbox = tk.Listbox(
            list_wrap,
            height=height,
            bg=palette["input_bg"],
            fg=palette["input_fg"],
            selectbackground=palette["select_bg"],
            selectforeground=palette["select_fg"],
            relief="flat",
            bd=1,
            highlightbackground=palette["border"],
            highlightthickness=1,
            font=ui_font(9),
            activestyle="none",
        )
        sb = ttk.Scrollbar(list_wrap, orient="vertical", command=self.listbox.yview, style="App.Vertical.TScrollbar")
        self.listbox.configure(yscrollcommand=sb.set)
        self.listbox.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.listbox.bind("<ButtonPress-1>", self._on_drag_start)
        self.listbox.bind("<B1-Motion>", self._on_drag_motion)
        self.listbox.bind("<ButtonRelease-1>", self._on_drag_end)

        ctrl = tk.Frame(body, bg=palette["surface"])
        ctrl.pack(side=translator.side_end(), fill="y", padx=6)

        for key, cmd, var in (
            ("btn_move_up", self.move_up, "secondary"),
            ("btn_move_down", self.move_down, "secondary"),
            ("btn_remove", self.remove_selected, "secondary"),
            ("btn_clear", self.clear, "danger"),
        ):
            b = make_button(ctrl, translator.t(key), cmd, palette, variant=var, size=8, padx=8, pady=4)
            b.pack(fill="x", pady=3)

    def _format_entry(self, path: str) -> str:
        name = Path(path).name
        if self._is_pdf:
            count = self._page_counts.get(path)
            if count is None:
                return name
            if count == -1:
                return f"{name}  [🔒]"
            return f"{name}  ({self._tr.t('lbl_pages_count', count=count)})"
        return name

    def _refresh_list(self, select_idx: int | None = None) -> None:
        self.listbox.delete(0, "end")
        for p in self._paths:
            self.listbox.insert("end", self._format_entry(p))
        if select_idx is not None and 0 <= select_idx < len(self._paths):
            self.listbox.selection_set(select_idx)
            self.listbox.activate(select_idx)
            self.listbox.see(select_idx)
        if self._on_change:
            self._on_change(list(self._paths))

    def add_files(self, paths: list[str]) -> None:
        for p in paths:
            norm = str(Path(p))
            if self._is_pdf and norm not in self._page_counts:
                try:
                    c = get_page_count(norm, allow_encrypted=True)
                    self._page_counts[norm] = -1 if c == 0 else c
                except Exception:
                    self._page_counts[norm] = None
            self._paths.append(norm)
        self._refresh_list(len(self._paths) - 1 if self._paths else None)

    def set_files(self, paths: list[str]) -> None:
        self._paths = []
        self.add_files(paths)

    def get_files(self) -> list[str]:
        return list(self._paths)

    def clear(self) -> None:
        self._paths.clear()
        self._refresh_list()

    def remove_selected(self) -> None:
        sel = list(self.listbox.curselection())
        if not sel:
            return
        idx = sel[0]
        del self._paths[idx]
        next_idx = min(idx, len(self._paths) - 1) if self._paths else None
        self._refresh_list(next_idx)

    def move_up(self) -> None:
        sel = list(self.listbox.curselection())
        if not sel or sel[0] <= 0:
            return
        i = sel[0]
        self._paths[i - 1], self._paths[i] = self._paths[i], self._paths[i - 1]
        self._refresh_list(i - 1)

    def move_down(self) -> None:
        sel = list(self.listbox.curselection())
        if not sel or sel[0] >= len(self._paths) - 1:
            return
        i = sel[0]
        self._paths[i + 1], self._paths[i] = self._paths[i], self._paths[i + 1]
        self._refresh_list(i + 1)

    def _on_drag_start(self, event: tk.Event) -> None:
        if not self._paths:
            self._drag_index = None
            return
        self._drag_index = self.listbox.nearest(event.y)

    def _on_drag_motion(self, event: tk.Event) -> None:
        if self._drag_index is None or not self._paths:
            return
        target = self.listbox.nearest(event.y)
        if target != self._drag_index and 0 <= target < len(self._paths):
            item = self._paths.pop(self._drag_index)
            self._paths.insert(target, item)
            self._drag_index = target
            self._refresh_list(target)

    def _on_drag_end(self, _event: tk.Event) -> None:
        self._drag_index = None


class PagePreviewWidget(tk.Frame):
    """Live single-page PDF preview with page navigation and optional click coordinate picker."""

    def __init__(
        self,
        parent: tk.Widget,
        palette: dict[str, str],
        translator: Translator,
        *,
        on_pick_position: Callable[[float, float], None] | None = None,
        on_page_changed: Callable[[int], None] | None = None,
    ) -> None:
        super().__init__(parent, bg=palette["surface"], highlightbackground=palette["border"], highlightthickness=1)
        self._palette = palette
        self._tr = translator
        self._on_pick = on_pick_position
        self._on_page_changed = on_page_changed

        self._pdf_path: str | None = None
        self._page_count = 0
        self._current_page = 0
        self._rotation_delta = 0
        self._photo: ImageTk.PhotoImage | None = None
        self._marker_ratio: tuple[float, float] | None = None
        self._img_box: tuple[int, int, int, int] = (0, 0, 1, 1)

        header = tk.Frame(self, bg=palette["surface_alt"], padx=8, pady=5)
        header.pack(fill="x")

        tk.Label(
            header,
            text=translator.t("lbl_preview"),
            bg=palette["surface_alt"],
            fg=palette["fg"],
            font=ui_font(9, "bold"),
        ).pack(side=translator.side_start())

        self._page_var = tk.StringVar(value="-")
        tk.Label(
            header,
            textvariable=self._page_var,
            bg=palette["surface_alt"],
            fg=palette["fg_muted"],
            font=ui_font(9),
        ).pack(side=translator.side_end(), padx=6)

        self.canvas = tk.Canvas(self, bg=palette["bg"], highlightthickness=0, cursor="crosshair" if on_pick_position else "arrow")
        self.canvas.pack(fill="both", expand=True, padx=6, pady=6)
        self.canvas.bind("<Configure>", lambda _e: self._draw_current())
        if on_pick_position:
            self.canvas.bind("<Button-1>", self._handle_canvas_click)

        nav = tk.Frame(self, bg=palette["surface"], pady=5)
        nav.pack(fill="x", padx=6)

        self._prev_btn = make_button(nav, translator.t("btn_prev"), self.prev_page, palette, variant="secondary", size=8, padx=10, pady=3)
        self._prev_btn.pack(side=translator.side_start())

        self._next_btn = make_button(nav, translator.t("btn_next"), self.next_page, palette, variant="secondary", size=8, padx=10, pady=3)
        self._next_btn.pack(side=translator.side_end())

        self._draw_empty()

    def load_pdf(self, pdf_path: str | None, page_index: int = 0, rotation_delta: int = 0) -> None:
        self._pdf_path = pdf_path
        self._rotation_delta = rotation_delta
        if not pdf_path:
            self._page_count = 0
            self._current_page = 0
            self._draw_empty()
            return
        try:
            self._page_count = get_page_count(pdf_path, allow_encrypted=True)
            if self._page_count <= 0:
                self._draw_empty(self._tr.t("lbl_encrypted_badge"))
                return
            self._current_page = max(0, min(page_index, self._page_count - 1))
            self._draw_current()
        except Exception:
            self._page_count = 0
            self._draw_empty()

    def set_rotation_delta(self, delta: int) -> None:
        self._rotation_delta = delta
        self._draw_current()

    def set_marker_ratio(self, x_ratio: float, y_ratio: float) -> None:
        self._marker_ratio = (x_ratio, y_ratio)
        self._draw_current()

    def set_page(self, page_index: int) -> None:
        if self._page_count <= 0:
            return
        self._current_page = max(0, min(page_index, self._page_count - 1))
        self._draw_current()
        if self._on_page_changed:
            self._on_page_changed(self._current_page)

    def get_current_page(self) -> int:
        return self._current_page

    def prev_page(self) -> None:
        if self._current_page > 0:
            self.set_page(self._current_page - 1)

    def next_page(self) -> None:
        if self._current_page < self._page_count - 1:
            self.set_page(self._current_page + 1)

    def _draw_empty(self, text: str | None = None) -> None:
        self.canvas.delete("all")
        self._page_var.set("-")
        cw = max(120, self.canvas.winfo_width())
        ch = max(120, self.canvas.winfo_height())
        self.canvas.create_text(
            cw // 2,
            ch // 2,
            text=text or self._tr.t("lbl_no_preview"),
            fill=self._palette["fg_muted"],
            font=ui_font(9),
            justify="center",
            width=max(100, cw - 20),
        )

    def _draw_current(self) -> None:
        if not self._pdf_path or self._page_count <= 0:
            return
        cw = max(140, self.canvas.winfo_width() - 16)
        ch = max(160, self.canvas.winfo_height() - 16)
        try:
            img = render_page_image(
                self._pdf_path,
                page_index=self._current_page,
                max_width=cw,
                max_height=ch,
                rotation_delta=self._rotation_delta,
            )
        except Exception:
            self._draw_empty()
            return

        self._photo = ImageTk.PhotoImage(img)
        self.canvas.delete("all")
        canvas_w = max(cw, self.canvas.winfo_width())
        canvas_h = max(ch, self.canvas.winfo_height())
        x = (canvas_w - img.width) // 2
        y = (canvas_h - img.height) // 2
        self._img_box = (x, y, img.width, img.height)
        self.canvas.create_rectangle(x - 1, y - 1, x + img.width + 1, y + img.height + 1, outline=self._palette["border_strong"])
        self.canvas.create_image(x, y, image=self._photo, anchor="nw")

        if self._marker_ratio is not None:
            mx = x + self._marker_ratio[0] * img.width
            my = y + self._marker_ratio[1] * img.height
            self.canvas.create_rectangle(mx - 36, my - 14, mx + 36, my + 14, outline=self._palette["gold"], width=2, dash=(4, 2))
            self.canvas.create_oval(mx - 4, my - 4, mx + 4, my + 4, fill=self._palette["gold"], outline=self._palette["navy"])

        self._page_var.set(self._tr.t("lbl_page_of", current=self._current_page + 1, total=self._page_count))

    def _handle_canvas_click(self, event: tk.Event) -> None:
        if not self._on_pick or not self._pdf_path or self._page_count <= 0:
            return
        x0, y0, iw, ih = self._img_box
        if iw <= 1 or ih <= 1:
            return
        rx = max(0.05, min(0.95, (event.x - x0) / float(iw)))
        ry = max(0.05, min(0.95, (event.y - y0) / float(ih)))
        self._marker_ratio = (rx, ry)
        self._draw_current()
        self._on_pick(rx, ry)


class ThumbnailGridWidget(tk.Frame):
    """Lazy, paginated page thumbnail grid supporting click-select and drag-to-reorder."""

    BATCH_SIZE = 24

    def __init__(
        self,
        parent: tk.Widget,
        palette: dict[str, str],
        translator: Translator,
        *,
        allow_reorder: bool = False,
        on_selection_change: Callable[[list[int]], None] | None = None,
        on_order_change: Callable[[list[int]], None] | None = None,
    ) -> None:
        super().__init__(parent, bg=palette["surface"], highlightbackground=palette["border"], highlightthickness=1)
        self._palette = palette
        self._tr = translator
        self._allow_reorder = allow_reorder
        self._on_selection_change = on_selection_change
        self._on_order_change = on_order_change

        self._pdf_path: str | None = None
        self._total_pages = 0
        self._loaded_count = 0
        self._order: list[int] = []  # original 0-based page indices in current display order
        self._deleted: set[int] = set()
        self._selected: set[int] = set()
        self._active_orig_idx: int | None = None
        self._photos: dict[int, ImageTk.PhotoImage] = {}
        self._cards: dict[int, tk.Frame] = {}
        self._drag_orig: int | None = None
        self._thumb_queue: queue.Queue[tuple[int, int, Image.Image]] = queue.Queue()
        self._gen_id = 0
        self._poll_id: str | None = None

        header = tk.Frame(self, bg=palette["surface_alt"], padx=8, pady=5)
        header.pack(fill="x")
        tk.Label(
            header,
            text=translator.t("lbl_thumbnails"),
            bg=palette["surface_alt"],
            fg=palette["fg"],
            font=ui_font(9, "bold"),
        ).pack(side=translator.side_start())

        self._count_var = tk.StringVar(value="")
        tk.Label(
            header,
            textvariable=self._count_var,
            bg=palette["surface_alt"],
            fg=palette["fg_muted"],
            font=ui_font(8),
        ).pack(side=translator.side_end())

        self._scroll = ScrollableFrame(self, bg=palette["bg"])
        self._scroll.pack(fill="both", expand=True, padx=4, pady=4)

        self._load_more_btn = make_button(
            self,
            translator.t("btn_load_more"),
            self.load_more,
            palette,
            variant="secondary",
            size=9,
            pady=4,
        )

    def load_pdf(self, pdf_path: str | None) -> None:
        self._gen_id += 1
        self._pdf_path = pdf_path
        self._photos.clear()
        self._cards.clear()
        self._deleted.clear()
        self._selected.clear()
        self._active_orig_idx = None
        self._loaded_count = 0
        self._load_more_btn.pack_forget()

        for child in self._scroll.inner.winfo_children():
            child.destroy()

        if not pdf_path:
            self._total_pages = 0
            self._order = []
            self._count_var.set("")
            return

        try:
            self._total_pages = get_page_count(pdf_path, allow_encrypted=True)
        except Exception:
            self._total_pages = 0
            return

        if self._total_pages <= 0:
            self._order = []
            self._count_var.set(self._tr.t("lbl_encrypted_badge"))
            return

        self._order = list(range(self._total_pages))
        self._count_var.set(self._tr.t("lbl_pages_count", count=self._total_pages))
        self.load_more()
        self._notify_order()

    def load_more(self) -> None:
        if not self._pdf_path or self._loaded_count >= self._total_pages:
            return
        start = self._loaded_count
        end = min(self._total_pages, start + self.BATCH_SIZE)
        self._loaded_count = end
        self._render_grid()

        if self._loaded_count < self._total_pages:
            self._load_more_btn.pack(fill="x", padx=6, pady=4)
        else:
            self._load_more_btn.pack_forget()

        gen = self._gen_id
        pdf_path = self._pdf_path
        indices = list(range(start, end))

        def worker() -> None:
            for idx in indices:
                if gen != self._gen_id:
                    return
                try:
                    img = render_page_image(pdf_path, page_index=idx, max_width=108, max_height=140)
                    self._thumb_queue.put((gen, idx, img))
                except Exception:
                    continue

        threading.Thread(target=worker, daemon=True).start()
        self._schedule_poll()

    def _schedule_poll(self) -> None:
        if self._poll_id is not None:
            return
        try:
            self._poll_id = self.after(60, self._poll_thumbs)
        except tk.TclError:
            pass

    def _poll_thumbs(self) -> None:
        self._poll_id = None
        updated = False
        try:
            while True:
                gen, idx, img = self._thumb_queue.get_nowait()
                if gen != self._gen_id:
                    continue
                self._photos[idx] = ImageTk.PhotoImage(img)
                updated = True
        except queue.Empty:
            pass
        if updated:
            self._render_grid()
        if len(self._photos) < self._loaded_count and self._pdf_path:
            self._schedule_poll()

    def _render_grid(self) -> None:
        for child in self._scroll.inner.winfo_children():
            child.destroy()
        self._cards.clear()

        visible_order = [idx for idx in self._order if idx < self._loaded_count]
        cols = 3
        p = self._palette

        for pos, orig_idx in enumerate(visible_order):
            row = pos // cols
            col = pos % cols
            if self._tr.is_rtl:
                col = (cols - 1) - col

            is_sel = orig_idx in self._selected or orig_idx == self._active_orig_idx
            is_del = orig_idx in self._deleted
            border_color = p["danger"] if is_del else (p["gold"] if is_sel else p["border"])
            card_bg = p["danger_bg"] if is_del else (p["gold_soft"] if is_sel else p["surface"])

            card = tk.Frame(
                self._scroll.inner,
                bg=card_bg,
                highlightbackground=border_color,
                highlightthickness=2 if (is_sel or is_del) else 1,
                padx=4,
                pady=4,
                cursor="fleur" if self._allow_reorder else "hand2",
            )
            card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            self._scroll.inner.columnconfigure(col, weight=1)
            self._cards[orig_idx] = card

            photo = self._photos.get(orig_idx)
            if photo is not None:
                img_lbl = tk.Label(card, image=photo, bg=card_bg)
            else:
                img_lbl = tk.Label(card, text=f"{orig_idx + 1}", width=10, height=6, bg=p["surface_alt"], fg=p["fg_muted"], font=ui_font(12, "bold"))
            img_lbl.pack()

            caption = f"{orig_idx + 1}"
            if is_del:
                caption = f"{orig_idx + 1} ({self._tr.t('tool_organize_deleted_tag')})"
            cap_lbl = tk.Label(
                card,
                text=caption,
                bg=card_bg,
                fg=p["danger"] if is_del else p["fg"],
                font=ui_font(8, "bold"),
            )
            cap_lbl.pack(pady=(3, 0))

            for w in (card, img_lbl, cap_lbl):
                w.bind("<ButtonPress-1>", lambda e, oi=orig_idx: self._on_card_press(e, oi))
                if self._allow_reorder:
                    w.bind("<ButtonRelease-1>", lambda e, oi=orig_idx: self._on_card_release(e, oi))

    def _on_card_press(self, _event: tk.Event, orig_idx: int) -> None:
        if self._allow_reorder:
            self._active_orig_idx = orig_idx
            self._drag_orig = orig_idx
        else:
            if orig_idx in self._selected:
                self._selected.remove(orig_idx)
            else:
                self._selected.add(orig_idx)
            if self._on_selection_change:
                self._on_selection_change(sorted(self._selected))
        self._render_grid()

    def _on_card_release(self, event: tk.Event, _orig_idx: int) -> None:
        if not self._allow_reorder or self._drag_orig is None:
            return
        src_orig = self._drag_orig
        self._drag_orig = None
        target_widget = self.winfo_containing(event.x_root, event.y_root)
        target_orig: int | None = None
        for oi, card in self._cards.items():
            if target_widget is card or (target_widget is not None and str(target_widget).startswith(str(card) + ".")):
                target_orig = oi
                break
        if target_orig is not None and target_orig != src_orig:
            src_pos = self._order.index(src_orig)
            dst_pos = self._order.index(target_orig)
            self._order.pop(src_pos)
            self._order.insert(dst_pos, src_orig)
            self._render_grid()
            self._notify_order()

    def toggle_delete_active(self) -> None:
        if self._active_orig_idx is None:
            return
        if self._active_orig_idx in self._deleted:
            self._deleted.remove(self._active_orig_idx)
        else:
            self._deleted.add(self._active_orig_idx)
        self._render_grid()
        self._notify_order()

    def reset_order(self) -> None:
        self._order = list(range(self._total_pages))
        self._deleted.clear()
        self._render_grid()
        self._notify_order()

    def select_all(self) -> None:
        self._selected = set(range(self._total_pages))
        self._render_grid()
        if self._on_selection_change:
            self._on_selection_change(sorted(self._selected))

    def deselect_all(self) -> None:
        self._selected.clear()
        self._render_grid()
        if self._on_selection_change:
            self._on_selection_change([])

    def get_selected_pages(self) -> list[int]:
        return sorted(self._selected)

    def get_kept_ordered_pages(self) -> list[int]:
        return [idx for idx in self._order if idx not in self._deleted]

    def get_deleted_count(self) -> int:
        return len(self._deleted)

    def _notify_order(self) -> None:
        if self._on_order_change:
            self._on_order_change(self.get_kept_ordered_pages())


def show_friendly_error(
    parent: tk.Widget,
    exc: BaseException,
    translator: Translator,
    on_open_unlock: Callable[[str], None] | None = None,
) -> None:
    """Display a friendly Arabic/English error dialog with suggested fix."""
    msg, fix = translator.format_friendly_error(exc)
    if isinstance(exc, PasswordRequiredError) and on_open_unlock and exc.path:
        body = f"{msg}\n\n{translator.t('lbl_fix_hint')}\n{fix}"
        go_unlock = messagebox.askyesno(
            translator.t("lbl_error_title"),
            f"{body}\n\n{translator.t('home_open_unlock')}?",
            parent=parent,
        )
        if go_unlock:
            on_open_unlock(exc.path)
        return

    body = f"{msg}\n\n{translator.t('lbl_fix_hint')}\n{fix}"
    messagebox.showerror(translator.t("lbl_error_title"), body, parent=parent)


def format_indices_as_ranges(indices_0based: list[int]) -> str:
    """Convert [0, 1, 2, 4, 6, 7] -> '1-3, 5, 7-8'."""
    if not indices_0based:
        return ""
    sorted_nums = sorted({i + 1 for i in indices_0based})
    ranges: list[str] = []
    start = prev = sorted_nums[0]
    for n in sorted_nums[1:]:
        if n == prev + 1:
            prev = n
        else:
            ranges.append(f"{start}-{prev}" if start != prev else str(start))
            start = prev = n
    ranges.append(f"{start}-{prev}" if start != prev else str(start))
    return ", ".join(ranges)
