"""
app.py – Main tkinter application for the PALS ID Card Generator.
"""

from __future__ import annotations

import csv
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Optional

from PIL import Image, ImageTk

import card_renderer as cr
import printer_utils as pu

# ── Preview dimensions (≈ 55 % of 300 DPI card) ───────────────
PREVIEW_W = 557   # round(1013 * 0.55)
PREVIEW_H = 351   # round(638  * 0.55)

# Default logo bundled with the project (use "Change Logo" to pick another)
_DEFAULT_LOGO = str(Path(__file__).parent / "assets" / "logo.png")

# ── Colour palette ─────────────────────────────────────────────
BG     = "#1c1c2e"
PANEL  = "#16213e"
ACCENT = "#c0392b"
FG     = "#ecf0f1"
MUTED  = "#95a5a6"


class IDCardApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("PALS ID Card Generator")
        self.root.configure(bg=BG)
        self.root.minsize(900, 580)

        self.members:      list[dict]             = []
        self.current_idx:  int                    = 0
        self.show_front:   bool                   = True
        self.logo:         Optional[Image.Image]  = None

        self.border_var     = tk.IntVar(value=10)
        self.logo_scale_var = tk.IntVar(value=100)
        self.landscape_var  = tk.BooleanVar(value=True)
        self.printer_var    = tk.StringVar()
        self._photo:    Optional[ImageTk.PhotoImage] = None
        self._debounce: Optional[str]                = None

        self._configure_styles()
        self._build_ui()
        self._refresh_printers()
        self._load_logo(_DEFAULT_LOGO)
        self._update_preview()

    # ── Styles ─────────────────────────────────────────────────────

    def _configure_styles(self) -> None:
        s = ttk.Style()
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass

        s.configure(".",
                    background=BG, foreground=FG, font=("Segoe UI", 10))
        s.configure("TFrame",      background=BG)
        s.configure("TLabel",      background=BG,    foreground=FG)
        s.configure("TButton",     background=PANEL,  foreground=FG, padding=(8, 5))
        s.map("TButton",           background=[("active", "#2c3e50")])
        s.configure("Accent.TButton",
                    background=ACCENT, foreground="white", padding=(12, 6))
        s.map("Accent.TButton",
              background=[("active", "#922b21"), ("disabled", "#4a4a4a")])
        s.configure("TCombobox",
                    fieldbackground=PANEL, background=PANEL, foreground=FG,
                    selectbackground=ACCENT, selectforeground="white")
        s.configure("TSpinbox",
                    fieldbackground=PANEL, background=PANEL, foreground=FG)
        s.configure("Treeview",
                    background=PANEL, foreground=FG,
                    fieldbackground=PANEL, rowheight=26)
        s.configure("Treeview.Heading",
                    background=ACCENT, foreground="white",
                    font=("Segoe UI", 9, "bold"))
        s.map("Treeview",
              background=[("selected", ACCENT)],
              foreground=[("selected", "white")])

    # ── UI construction ────────────────────────────────────────────

    def _build_ui(self) -> None:
        self._build_toolbar()
        ttk.Separator(self.root, orient=tk.HORIZONTAL).pack(fill=tk.X)
        self._build_main()
        ttk.Separator(self.root, orient=tk.HORIZONTAL).pack(fill=tk.X)
        self._build_bottom()

    def _build_toolbar(self) -> None:
        bar = ttk.Frame(self.root)
        bar.pack(fill=tk.X, padx=10, pady=8)

        ttk.Button(bar, text="Load CSV",    command=self._load_csv).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(bar, text="Change Logo", command=self._browse_logo).pack(side=tk.LEFT, padx=(0, 18))

        ttk.Label(bar, text="Printer:").pack(side=tk.LEFT)
        self.printer_combo = ttk.Combobox(
            bar, textvariable=self.printer_var, state="readonly", width=34,
        )
        self.printer_combo.pack(side=tk.LEFT, padx=(4, 4))
        ttk.Button(bar, text="↻", width=3, command=self._refresh_printers).pack(side=tk.LEFT)

        self.status_lbl = ttk.Label(bar, text="No CSV loaded.", foreground=MUTED)
        self.status_lbl.pack(side=tk.RIGHT)

    def _build_main(self) -> None:
        main = ttk.Frame(self.root)
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        # ── Left: member list ──────────────────────────────────
        left = ttk.Frame(main, width=265)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left.pack_propagate(False)

        ttk.Label(left, text="Members",
                  font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 4))

        tree_wrap = ttk.Frame(left)
        tree_wrap.pack(fill=tk.BOTH, expand=True)

        sb = ttk.Scrollbar(tree_wrap, orient=tk.VERTICAL)
        self.tree = ttk.Treeview(
            tree_wrap,
            columns=("id", "name", "year"),
            show="headings",
            selectmode="browse",
            yscrollcommand=sb.set,
        )
        sb.configure(command=self.tree.yview)
        self.tree.heading("id",   text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("year", text="Year")
        self.tree.column("id",   width=55,  anchor="center", stretch=False)
        self.tree.column("name", width=145)
        self.tree.column("year", width=50,  anchor="center", stretch=False)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self._on_member_select)

        # Border control
        bf = ttk.Frame(left)
        bf.pack(fill=tk.X, pady=(10, 0))
        ttk.Label(bf, text="Border (px):").pack(side=tk.LEFT)
        ttk.Spinbox(
            bf, from_=0, to=30, width=5, textvariable=self.border_var,
        ).pack(side=tk.LEFT, padx=(4, 0))
        self.border_var.trace_add("write", self._on_border_change)

        # Logo size control
        lf = ttk.Frame(left)
        lf.pack(fill=tk.X, pady=(6, 0))
        ttk.Label(lf, text="Logo size (%):").pack(side=tk.LEFT)
        ttk.Spinbox(
            lf, from_=10, to=200, width=5, textvariable=self.logo_scale_var,
        ).pack(side=tk.LEFT, padx=(4, 0))
        self.logo_scale_var.trace_add("write", self._on_border_change)

        # Orientation control
        of = ttk.Frame(left)
        of.pack(fill=tk.X, pady=(8, 0))
        ttk.Checkbutton(
            of, text="Landscape orientation",
            variable=self.landscape_var,
        ).pack(side=tk.LEFT)

        # ── Right: preview ─────────────────────────────────────
        right = ttk.Frame(main)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        toggle = ttk.Frame(right)
        toggle.pack(anchor="center", pady=(0, 8))
        ttk.Button(toggle, text="◄ Front", command=self._show_front).pack(side=tk.LEFT, padx=3)
        ttk.Button(toggle, text="Back ►",  command=self._show_back ).pack(side=tk.LEFT, padx=3)

        canvas_wrap = tk.Frame(right, bg="#0a0a0a", bd=1, relief="solid")
        canvas_wrap.pack(anchor="center")
        self.canvas = tk.Canvas(
            canvas_wrap,
            width=PREVIEW_W, height=PREVIEW_H,
            bg="black", highlightthickness=0,
        )
        self.canvas.pack(padx=3, pady=3)

        self.side_lbl = ttk.Label(right, text="FRONT", foreground=MUTED,
                                  font=("Segoe UI", 9))
        self.side_lbl.pack(pady=(4, 0))

    def _build_bottom(self) -> None:
        bar = ttk.Frame(self.root)
        bar.pack(fill=tk.X, padx=10, pady=8)

        self.btn_print_one = ttk.Button(
            bar, text="Print This ID", style="Accent.TButton",
            command=self._print_one, state=tk.DISABLED,
        )
        self.btn_print_one.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_print_all = ttk.Button(
            bar, text="Print All IDs", style="Accent.TButton",
            command=self._print_all, state=tk.DISABLED,
        )
        self.btn_print_all.pack(side=tk.LEFT)

        self.progress_lbl = ttk.Label(bar, text="", foreground=MUTED)
        self.progress_lbl.pack(side=tk.LEFT, padx=14)

    # ── Data ────────────────────────────────────────────────────────

    def _load_csv(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Member CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            rows: list[dict] = []
            with open(path, newline="", encoding="utf-8-sig") as f:
                for row in csv.reader(f):
                    if len(row) >= 3:
                        mid, name, year = row[0].strip(), row[1].strip(), row[2].strip()
                        if mid and name and year:
                            rows.append({"id": mid, "name": name, "year": year})
            if not rows:
                messagebox.showwarning("Empty", "No valid rows found in that CSV.")
                return
            self.members    = rows
            self.current_idx = 0
            self._populate_tree()
            kids = self.tree.get_children()
            if kids:
                self.tree.selection_set(kids[0])
                self.tree.focus(kids[0])
            self._set_buttons(True)
            self._update_preview()
            self.status_lbl.config(text=f"{len(rows)} member(s) loaded.")
        except Exception as exc:
            messagebox.showerror("Error", f"Could not read CSV:\n{exc}")

    def _populate_tree(self) -> None:
        self.tree.delete(*self.tree.get_children())
        for m in self.members:
            self.tree.insert("", tk.END, values=(m["id"], m["name"], m["year"]))

    def _on_member_select(self, _=None) -> None:
        sel = self.tree.selection()
        if sel:
            self.current_idx = self.tree.index(sel[0])
            self._update_preview()

    def _set_buttons(self, enabled: bool) -> None:
        state = tk.NORMAL if enabled else tk.DISABLED
        self.btn_print_one.configure(state=state)
        self.btn_print_all.configure(state=state)

    # ── Logo ────────────────────────────────────────────────────────

    def _browse_logo(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Logo Image",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.gif"), ("All", "*.*")],
        )
        if path:
            self._load_logo(path)
            self._update_preview()

    def _load_logo(self, path: str) -> None:
        try:
            self.logo = cr.load_logo(path)
        except Exception:
            self.logo = None

    # ── Preview ─────────────────────────────────────────────────────

    def _show_front(self) -> None:
        self.show_front = True
        self._update_preview()

    def _show_back(self) -> None:
        self.show_front = False
        self._update_preview()

    def _on_border_change(self, *_) -> None:
        if self._debounce:
            self.root.after_cancel(self._debounce)
        self._debounce = self.root.after(120, self._update_preview)

    def _get_border(self) -> int:
        try:
            return max(0, min(30, int(self.border_var.get())))
        except (ValueError, tk.TclError):
            return 10

    def _get_logo_scale(self) -> int:
        try:
            return max(10, min(200, int(self.logo_scale_var.get())))
        except (ValueError, tk.TclError):
            return 100

    def _current_member(self) -> dict:
        if self.members:
            return self.members[self.current_idx]
        return {"id": "00000", "name": "Member Name", "year": "2024"}

    def _update_preview(self) -> None:
        border = self._get_border()
        scale  = self._get_logo_scale()
        member = self._current_member()
        try:
            img = (
                cr.render_front(member, self.logo, border, scale)
                if self.show_front
                else cr.render_back(member, border)
            )
        except Exception:
            return
        thumb = img.resize((PREVIEW_W, PREVIEW_H), Image.LANCZOS)
        self._photo = ImageTk.PhotoImage(thumb)
        self.canvas.delete("all")
        self.canvas.create_image(PREVIEW_W // 2, PREVIEW_H // 2, image=self._photo)
        self.side_lbl.config(text="FRONT" if self.show_front else "BACK")

    # ── Printing ────────────────────────────────────────────────────

    def _get_printer(self) -> str | None:
        p = self.printer_var.get().strip()
        if not p:
            messagebox.showwarning("No Printer", "Please select a printer first.")
            return None
        return p

    def _print_one(self) -> None:
        printer = self._get_printer()
        if not printer or not self.members:
            return
        m = self._current_member()
        b = self._get_border()
        s = self._get_logo_scale()
        pages = [cr.render_front(m, self.logo, b, s), cr.render_back(m, b)]
        self._dispatch_print(pages, printer, self.landscape_var.get(),
                             f"Printing {m['name']}…")

    def _print_all(self) -> None:
        printer = self._get_printer()
        if not printer or not self.members:
            return
        count = len(self.members)
        if not messagebox.askyesno("Confirm Print", f"Send all {count} ID card(s) to printer?"):
            return
        b = self._get_border()
        s = self._get_logo_scale()
        pages: list[Image.Image] = []
        for m in self.members:
            pages.append(cr.render_front(m, self.logo, b, s))
            pages.append(cr.render_back(m, b))
        self._dispatch_print(pages, printer, self.landscape_var.get(),
                             f"Printing {count} card(s)…")

    def _dispatch_print(self, pages: list[Image.Image], printer: str,
                        landscape: bool, msg: str) -> None:
        self._set_buttons(False)
        self.progress_lbl.config(text=msg)

        def worker() -> None:
            try:
                pu.print_images(pages, printer, landscape)
                self.root.after(0, lambda: self.progress_lbl.config(text="Print job sent."))
            except Exception as exc:
                err = str(exc)
                self.root.after(0, lambda: messagebox.showerror("Print Error", err))
                self.root.after(0, lambda: self.progress_lbl.config(text="Print failed."))
            finally:
                self.root.after(0, lambda: self._set_buttons(bool(self.members)))

        threading.Thread(target=worker, daemon=True).start()

    def _refresh_printers(self) -> None:
        printers = pu.list_printers()
        self.printer_combo["values"] = printers
        if printers and not self.printer_var.get():
            self.printer_var.set(printers[0])
