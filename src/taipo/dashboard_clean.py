"""Dashboard — Tkinter control center window.

Opened from tray icon, never steals typing focus.
Shows logo, hotkey binding, language selection.
Styled with colorful Neubrutalism per ui-context.md.
"""

import tkinter as tk
from typing import Callable, Optional

# ── Colorful Neubrutalism Design Tokens ─────────────────────────────
_BG_CREAM = "#FDF7F0"        # warm cream background
_SIDEBAR_DARK = "#1A3A32"    # deep pine teal sidebar
_CARD_WHITE = "#FFFFFF"      # card fill
_TEXT_NAVY = "#1A1A2E"       # near-black text (navy tint)
_TEXT_SECONDARY = "#4A4A5A"  # secondary text

_PRIMARY_CORAL = "#EF476F"   # coral pink — primary actions
_SECONDARY_GOLD = "#FFD166"  # golden yellow — secondary
_ACCENT_TEAL = "#06D6A0"     # teal — success/active
_INFO_BLUE = "#118AB2"       # ocean blue — info

_BORDER_NAVY = "#1A1A2E"
_BORDER_WIDTH = 3
_SHADOW_OFFSET = 6
_SHADOW_PRESS = 3

_FONT_FAMILY = "Helvetica"

_WINDOW_WIDTH = 520
_WINDOW_HEIGHT = 480

# ── Neubrutalism Widget Builders ─────────────────────────────────────

def _make_shadow_card(
    parent: tk.Misc,
    *,
    bg: str = _CARD_WHITE,
    offset: int = _SHADOW_OFFSET,
) -> tuple[tk.Frame, tk.Frame]:
    """Build a card frame with offset hard shadow."""
    shadow = tk.Frame(parent, bg=_BORDER_NAVY, highlightthickness=0)
    content = tk.Frame(
        shadow,
        bg=bg,
        highlightbackground=_BORDER_NAVY,
        highlightcolor=_BORDER_NAVY,
        highlightthickness=_BORDER_WIDTH,
    )
    content.grid(row=0, column=0, padx=(0, offset), pady=(0, offset))
    return content, shadow


def _make_neu_button(
    parent: tk.Misc,
    *,
    text: str,
    command: Callable[[], None],
    bg: str = _PRIMARY_CORAL,
    fg: str = "#FFFFFF",
    font_size: int = 14,
    padx_val: int = 24,
    pady_val: int = 10,
) -> tk.Frame:
    """Build a Neubrutalism button with press feedback."""
    outer = tk.Frame(parent, bg=_BORDER_NAVY, highlightthickness=0)
    btn_frame = tk.Frame(
        outer,
        bg=bg,
        highlightbackground=_BORDER_NAVY,
        highlightcolor=_BORDER_NAVY,
        highlightthickness=_BORDER_WIDTH,
    )
    label = tk.Label(
        btn_frame,
        text=text,
        font=(_FONT_FAMILY, font_size, "bold"),
        bg=bg,
        fg=fg,
        padx=padx_val,
        pady=pady_val,
    )
    label.pack(fill="both", expand=True)
    btn_frame.grid(row=0, column=0, padx=(0, _SHADOW_OFFSET), pady=(0, _SHADOW_OFFSET))

    def _fix_outer_size() -> None:
        try:
            outer.update_idletasks()
            w = outer.winfo_width() or (btn_frame.winfo_reqwidth() + _SHADOW_OFFSET)
            h = outer.winfo_height() or (btn_frame.winfo_reqheight() + _SHADOW_OFFSET)
            outer.config(width=w, height=h)
            outer.grid_propagate(False)
        except tk.TclError:
            pass

    outer.after(10, _fix_outer_size)

    def _on_press(_event: tk.Event) -> None:
        btn_frame.grid_configure(padx=(0, _SHADOW_PRESS), pady=(0, _SHADOW_PRESS))

    def _on_release(_event: tk.Event) -> None:
        btn_frame.grid_configure(padx=(0, _SHADOW_OFFSET), pady=(0, _SHADOW_OFFSET))

    label.bind("<ButtonPress-1>", _on_press)
    label.bind("<ButtonRelease-1>", _on_release)
    return outer


def _make_section_label(parent: tk.Misc, text: str) -> tk.Label:
    """Build a bold section header label."""
    return tk.Label(
        parent,
        text=text.upper(),
        font=(_FONT_FAMILY, 10, "bold"),
        bg=_BG_CREAM,
        fg=_TEXT_SECONDARY,
        anchor="w",
        padx=4,
        pady=(0, 6),
    )


class _TopHeader:
    """Centered logo area."""

    def __init__(self, parent: tk.Misc) -> None:
        logo = tk.Label(
            parent,
            text="TAIPO",
            font=(_FONT_FAMILY, 28, "bold"),
            bg=_SIDEBAR_DARK,
            fg=_PRIMARY_CORAL,
            pady=16,
        )
        logo.grid(row=0, column=0)
        tagline = tk.Label(
            parent,
            text="voice typing, hold to talk",
            font=(_FONT_FAMILY, 11, "bold"),
            bg=_SIDEBAR_DARK,
            fg=_SECONDARY_GOLD,
            pady=(0, 12),
        )
        tagline.grid(row=1, column=0)


class Dashboard:
    """Tkinter control center with colorful Neubrutalism styling."""

    def __init__(self, settings=None, service=None) -> None:
        self._window: Optional[tk.Tk] = None
        self._hotkey_var: Optional[tk.StringVar] = None
        self._language_var: Optional[tk.StringVar] = None
        self._status_var: Optional[tk.StringVar] = None
        if service is not None:
            self._settings = service.settings
            self._service = service
        elif settings is not None:
            self._settings = settings
            self._service = None
        else:
            from taipo.settings import Settings
            self._settings = Settings()
            self._service = None

    def open(self) -> None:
        """Open (or lift) the dashboard window."""
        if self._window is not None and self._window.winfo_exists():
            self._window.lift()
            return

        self._window = tk.Tk()
        self._window.title("Taipo")
        self._window.configure(bg=_BORDER_NAVY)
        self._window.resizable(False, False)

        current_hotkey = self._settings.hotkey_display_name()
        self._hotkey_var = tk.StringVar(self._window, value=current_hotkey)
        self._language_var = tk.StringVar(self._window, value="English")
        self._status_var = tk.StringVar(self._window, value="ready")

        self._window.attributes("-topmost", True)
        self._window.after(50, lambda: self._window.attributes("-topmost", False))

        screen_w = self._window.winfo_screenwidth()
        screen_h = self._window.winfo_screenheight()
        x = (screen_w - _WINDOW_WIDTH) // 2
        y = (screen_h - _WINDOW_HEIGHT) // 2
        self._window.geometry(f"{_WINDOW_WIDTH}x{_WINDOW_HEIGHT}+{x}+{y}")

        self._build_ui()
        self._window.mainloop()

    def _build_ui(self) -> None:
        """Build the top header + main content layout."""
        main_container = tk.Frame(self._window, bg=_BG_CREAM)
        main_container.grid(
            row=0, column=0,
            padx=(0, _SHADOW_OFFSET), pady=(0, _SHADOW_OFFSET),
            sticky="nsew",
        )
        self._window.grid_columnconfigure(0, weight=1)
        self._window.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=1)

        header = _TopHeader(main_container)
        header.grid(row=0, column=0, sticky="ew")

        divider = tk.Frame(main_container, bg=_SECONDARY_GOLD, height=3)
        divider.grid(row=1, column=0, sticky="ew")

        content = tk.Frame(main_container, bg=_BG_CREAM, padx=24, pady=20)
        content.grid(row=2, column=0, sticky="nsew")
        main_container.grid_rowconfigure(2, weight=1)

        hotkey_header = _make_section_label(content, "Quick Hotkey")
        hotkey_header.grid(row=0, column=0, sticky="w", pady=(0, 6))

        card_content, card_shadow = _make_shadow_card(content, offset=_SHADOW_OFFSET)
        card_content.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        card_content.grid_columnconfigure(1, weight=1)
        card_shadow.grid(row=1, column=0, sticky="ew", pady=(0, 20))

        hotkey_display = tk.Label(
            card_content,
            textvariable=self._hotkey_var,
            font=(_FONT_FAMILY, 18, "bold"),
            bg=_CARD_WHITE,
            fg=_TEXT_NAVY,
            anchor="w",
            padx=16,
            pady=14,
        )
        hotkey_display.grid(row=0, column=0, sticky="w")

        change_btn = _make_neu_button(
            card_content,
            text="Change",
            command=self._on_change_hotkey,
            bg=_SECONDARY_GOLD,
            fg=_TEXT_NAVY,
            font_size=12,
            padx_val=16,
            pady_val=8,
        )
        change_btn.grid(row=0, column=1, padx=(0, 8), sticky="e")

        lang_header = _make_section_label(content, "Language")
        lang_header.grid(row=2, column=0, sticky="w", pady=(0, 6))

        lang_card, lang_shadow = _make_shadow_card(content, offset=_SHADOW_OFFSET)
        lang_card.grid(row=3, column=0, sticky="ew", pady=(0, 20))
        lang_card.grid_columnconfigure(0, weight=1)
        lang_shadow.grid(row=3, column=0, sticky="ew", pady=(0, 20))

        lang_inner = tk.Frame(lang_card, bg=_CARD_WHITE, padx=16, pady=12)
        lang_inner.grid(row=0, column=0, sticky="ew")
        lang_inner.grid_columnconfigure(0, weight=1)

        dropdown = tk.OptionMenu(
            lang_inner,
            self._language_var,
            "English",
            "Bangla",
        )
        dropdown.configure(
            font=(_FONT_FAMILY, 14, "bold"),
            bg=_CARD_WHITE,
            fg=_TEXT_NAVY,
            activebackground=_CARD_WHITE,
            activeforeground=_TEXT_NAVY,
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=8,
            pady=6,
            indicatoron=True,
        )
        menu = dropdown["menu"]
        menu.configure(
            font=(_FONT_FAMILY, 13, "bold"),
            bg=_CARD_WHITE,
            fg=_TEXT_NAVY,
            activebackground=_ACCENT_TEAL,
            activeforeground=_TEXT_NAVY,
            bd=2,
            relief="solid",
        )
        dropdown.grid(row=0, column=0, sticky="ew")

        save_container = tk.Frame(content, bg=_BG_CREAM)
        save_container.grid(row=4, column=0, pady=(12, 0), sticky="ew")
        save_container.grid_columnconfigure(0, weight=1)

        save_btn = _make_neu_button(
            save_container,
            text="Save Settings",
            command=self._on_save,
            bg=_PRIMARY_CORAL,
            fg="#FFFFFF",
            font_size=15,
            padx_val=32,
            pady_val=12,
        )
        save_btn.grid(row=0, column=0)

        status_bar = tk.Label(
            content,
            textvariable=self._status_var,
            font=(_FONT_FAMILY, 9, "bold"),
            bg=_BG_CREAM,
            fg=_TEXT_SECONDARY,
            anchor="w",
            padx=4,
            pady=4,
        )
        status_bar.grid(row=5, column=0, sticky="sw", pady=(16, 0))

    # ── Hotkey Change Popup ─────────────────────────────────────────────

    def _on_change_hotkey(self) -> None:
        """Open a Neubrutalism popup to capture a new hold-to-talk key."""
        if self._window is None:
            return

        dialog = tk.Toplevel(self._window)
        dialog.title("Change Hotkey")
        dialog.configure(bg=_BORDER_NAVY)
        dialog.resizable(False, False)
        dialog.attributes("-topmost", True)

        inner = tk.Frame(dialog, bg=_BG_CREAM)
        inner.grid(
            row=0, column=0,
            padx=(0, _SHADOW_OFFSET), pady=(0, _SHADOW_OFFSET),
            sticky="nsew",
        )
        inner.grid_columnconfigure(0, weight=1)

        captured_var = tk.StringVar(dialog, value="(press a key...)")

        prompt_label = tk.Label(
            inner,
            text="Press your hold-to-talk key",
            font=(_FONT_FAMILY, 14, "bold"),
            bg=_BG_CREAM,
            fg=_TEXT_NAVY,
            pady=16,
        )
        prompt_label.grid(row=0, column=0, pady=(16, 4))

        key_card, key_shadow = _make_shadow_card(inner, offset=_SHADOW_OFFSET)
        key_card.grid(row=1, column=0, padx=24, pady=(0, 16))
        key_shadow.grid(row=1, column=0, padx=24, pady=(0, 16))

        key_label = tk.Label(
            key_card,
            textvariable=captured_var,
            font=(_FONT_FAMILY, 24, "bold"),

        status_bar = tk.Label(
            content,
            textvariable=self._status_var,
            font=(_FONT_FAMILY, 9, "bold"),
            bg=_BG_CREAM,
            fg=_TEXT_SECONDARY,
            anchor="w",
            padx=4,
            pady=4,
        )
        status_bar.grid(row=5, column=0, sticky="sw", pady=(16, 0))

    # ── Hotkey Change Popup ─────────────────────────────────────────────

    def _on_change_hotkey(self) -> None:
        """Open a Neubrutalism popup to capture a new hold-to-talk key."""
        if self._window is None:
            return

        dialog = tk.Toplevel(self._window)
        dialog.title("Change Hotkey")
        dialog.configure(bg=_BORDER_NAVY)
        dialog.resizable(False, False)
        dialog.attributes("-topmost", True)

        inner = tk.Frame(dialog, bg=_BG_CREAM)
        inner.grid(
            row=0, column=0,
            padx=(0, _SHADOW_OFFSET), pady=(0, _SHADOW_OFFSET),
            sticky="nsew",
        )
        inner.grid_columnconfigure(0, weight=1)

        captured_var = tk.StringVar(dialog, value="(press a key...)")

        prompt_label = tk.Label(
            inner,
            text="Press your hold-to-talk key",
            font=(_FONT_FAMILY, 14, "bold"),
            bg=_BG_CREAM,
            fg=_TEXT_NAVY,
            pady=16,
        )
        prompt_label.grid(row=0, column=0, pady=(16, 4))

        key_card, key_shadow = _make_shadow_card(inner, offset=_SHADOW_OFFSET)
        key_card.grid(row=1, column=0, padx=24, pady=(0, 16))
        key_shadow.grid(row=1, column=0, padx=24, pady=(0, 16))

        key_label = tk.Label(
            key_card,
            textvariable=captured_var,
            font=(_FONT_FAMILY, 24, "bold"),
            bg=_CARD_WHITE,
            fg=_TEXT_NAVY,
            anchor="center",
            padx=48,
            pady=20,
        )
        key_label.grid(row=0, column=0)

        info_label = tk.Label(
            inner,
            text="Single key only (e.g. Right Ctrl, Caps Lock, Insert)",
            font=(_FONT_FAMILY, 10, "bold"),
            bg=_BG_CREAM,
            fg=_TEXT_SECONDARY,
            pady=4,
        )
        info_label.grid(row=2, column=0, pady=(0, 12))

        btn_row = tk.Frame(inner, bg=_BG_CREAM)
        btn_row.grid(row=3, column=0, pady=(0, 16))

        captured_key: list[str] = [""]

        def _on_keypress(event: tk.Event) -> str:
            keysym: str = event.keysym
            hotkey_str = _keysym_to_hotkey(keysym)
            captured_key[0] = hotkey_str
            from taipo.settings import Settings
            temp = Settings()
            temp.hotkey = hotkey_str
            captured_var.set(temp.hotkey_display_name())
            return "break"

        dialog.bind("<KeyPress>", _on_keypress, add=True)
        inner.bind("<KeyPress>", _on_keypress, add=True)
        key_label.bind("<KeyPress>", _on_keypress, add=True)

        def _on_save_hotkey() -> None:
            new_key = captured_key[0]
            if new_key:
                self._settings.hotkey = new_key
                if self._service is not None:
                    self._service.update_hotkey(new_key)
                self._hotkey_var.set(self._settings.hotkey_display_name())
                self._set_status(
                    f"Hotkey changed to {self._settings.hotkey_display_name()}"
                )
            dialog.destroy()

        def _on_cancel() -> None:
            dialog.destroy()

        save_btn = _make_neu_button(
            btn_row,
            text="Save",
            command=_on_save_hotkey,
            bg=_ACCENT_TEAL,
            fg=_TEXT_NAVY,
            font_size=13,
            padx_val=20,
            pady_val=8,
        )
        save_btn.grid(row=0, column=0, padx=(0, 6))

        cancel_btn = _make_neu_button(
            btn_row,
            text="Cancel",
            command=_on_cancel,
            bg=_PRIMARY_CORAL,
            fg="#FFFFFF",
            font_size=13,
            padx_val=16,
            pady_val=8,
        )
        cancel_btn.grid(row=0, column=1, padx=(6, 0))

        dialog.update_idletasks()
        dw = dialog.winfo_reqwidth() + _SHADOW_OFFSET
        dh = dialog.winfo_reqheight() + _SHADOW_OFFSET
        sw = dialog.winfo_screenwidth()
        sh = dialog.winfo_screenheight()
        dialog.geometry(f"{dw}x{dh}+{(sw - dw)//2}+{(sh - dh)//2}")

        dialog.focus_set()
        key_label.focus_set()

    def _on_save(self) -> None:
        lang_map = {"English": "en", "Bangla": "bn"}
        selected_lang = (
            self._language_var.get() if self._language_var else "English"
        )
        self._settings.language = lang_map.get(selected_lang, "en")
        self._set_status("Settings saved")

    def _set_status(self, message: str) -> None:
        if self._status_var is not None:
            self._status_var.set(message)
            if self._window is not None:
                self._window.after(
                    3000, lambda: self._status_var.set("ready")
                )


def _keysym_to_hotkey(keysym: str) -> str:
    mapping: dict[str, str] = {
        "Control_L": "<ctrl_l>",
        "Control_R": "<ctrl_r>",
        "Shift_L": "<shift_l>",
        "Shift_R": "<shift_r>",
        "Alt_L": "<alt_l>",
        "Alt_R": "<alt_r>",
        "Caps_Lock": "<caps_lock>",
        "Insert": "<insert>",
        "Delete": "<delete>",
        "Home": "<home>",
        "End": "<end>",
        "Page_Up": "<page_up>",
        "Page_Down": "<page_down>",
        "Escape": "<esc>",
        "Tab": "<tab>",
        "Return": "<enter>",
        "BackSpace": "<backspace>",
        "space": "<space>",
        "F1": "<f1>",
        "F2": "<f2>",
        "F3": "<f3>",
        "F4": "<f4>",
        "F5": "<f5>",
        "F6": "<f6>",
        "F7": "<f7>",
        "F8": "<f8>",
        "F9": "<f9>",
        "F10": "<f10>",
        "F11": "<f11>",
        "F12": "<f12>",
        "Left": "<left>",
        "Right": "<right>",
        "Up": "<up>",
        "Down": "<down>",
        "Print": "<print_screen>",
        "Scroll_Lock": "<scroll_lock>",
        "Pause": "<pause>",
        "Menu": "<menu>",
        "Num_Lock": "<num_lock>",
        "Prior": "<page_up>",
        "Next": "<page_down>",
    }
    if keysym in mapping:
        return mapping[keysym]
    if len(keysym) == 1:
        return keysym.lower()
    return keysym.lower()
