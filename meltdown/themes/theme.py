from __future__ import annotations

# Standard
import sys
from tkinter import ttk
from typing import Any, ClassVar

# Libraries
from PIL import Image, ImageDraw, ImageTk

# Modules
from ..config import config


class Theme:
    # Arrow images used by the comboboxes, kept here so they aren't garbage collected
    arrow_images: ClassVar[dict[str, ImageTk.PhotoImage]] = {}

    def __init__(self) -> None:
        self.width = 880
        self.height = 920
        self.serif_family = "serif"
        self.font_family = "sans-serif"
        self.monospace_family = "monospace"
        self.font_size = 14
        self.font_entry_size = 14
        self.font_menu_size = 13
        self.font_textbox_size = 13
        self.font_combobox_size = 13
        self.font_tab_size = 12
        self.font_tab_highlight_size = 12
        self.font_button_size = 12
        self.font_tooltips_size = 12
        self.user_color = "#87CEEB"
        self.ai_color = "#98FB98"
        self.syntax_style = "monokai"
        self.background_color = "#212121"
        self.fallback_background = "#212121"
        self.foreground_color = "white"
        self.system_normal = "#44B3A1"
        self.system_heavy = "#FF6B6B"
        self.button_background = "#446CA1"
        self.button_foreground = "white"
        self.button_alt_background = "#3D4555"
        self.button_highlight_background = "#3F9687"
        self.button_active_background = "#3F9687"
        self.button_disabled_background = "#2B303B"
        self.button_padx = 10
        self.button_pady = 2
        self.button_width = 8
        self.entry_background = "#2B303B"
        self.entry_foreground = "white"
        self.entry_placeholder_color = "#494D62"
        self.entry_insert = "white"
        self.entry_selection_background = "#C3C3C3"
        self.entry_selection_foreground = "black"
        self.entry_width = 10
        self.entry_width_small = 6
        self.entry_border_width = 0
        self.entry_background_dialog = "white"
        self.entry_foreground_dialog = "black"
        self.entry_insert_dialog = "black"
        self.entry_selection_background_dialog = "#C3C3C3"
        self.entry_selection_foreground_dialog = "black"
        self.entry_border_width_dialog = 0
        self.separator_color = "#2B303B"
        self.output_background = "#2B303B"
        self.output_foreground = "white"
        self.output_selection_background = "#C3C3C3"
        self.output_selection_foreground = "black"
        self.combobox_background = "#2B303B"
        self.combobox_foreground = "white"
        self.combobox_border_width = 0
        self.dialog_background = "white"
        self.dialog_foreground = "black"
        self.dialog_border = "#4cc2af"
        self.dialog_border_width = 2
        self.dialog_border_width_dock = 2
        self.dialog_padx = 14
        self.dialog_pady = 8
        self.dialog_top_frame = "#F5F5F5"
        self.dialog_title_pady = 5
        self.snippet_background = "#3D4555"
        self.snippet_foreground = "white"
        self.snippet_header_background = "#A9C3CA"
        self.snippet_header_foreground = "#2B303B"
        self.snippet_selection_background = "#C3C3C3"
        self.snippet_selection_foreground = "black"
        self.smaller_font = 1
        self.highlight_background = "#6693C3"
        self.highlight_foreground = "white"
        self.menu_background = "white"
        self.menu_foreground = "black"
        self.menu_hover_background = "#6693C3"
        self.menu_hover_foreground = "white"
        self.menu_disabled_background = "#E0E0E0"
        self.menu_disabled_foreground = "#7a7a7a"
        self.menu_border = "#4cc2af"
        self.menu_border_width = 2
        self.menu_item_padx = 10
        self.menu_item_pady = 4
        self.menu_max_height = 600
        self.menu_canvas_background = "white"
        self.menu_wrap_length = 480
        self.tab_normal_background = "#2B303B"
        self.tab_normal_foreground = "#C9C9C9"
        self.tab_selected_background = "#494D62"
        self.tab_selected_foreground = "white"
        self.tab_border = "#6A7B83"
        self.tabs_container_color = "#2B303B"
        self.tab_picked_border = "#4cc2af"
        self.tab_border_width = 1
        self.tab_padx = 10
        self.tab_pady = 0
        self.scrollbar_1 = "#333B4B"
        self.scrollbar_2 = "#98A1A3"
        self.scrollbar_dialog_2 = "#949494"
        self.scrollbar_dialog_1 = "#B0B0B0"
        self.scrollbar_width = 12
        self.tooltip_background = "white"
        self.tooltip_foreground = "black"
        self.tooltip_padding = 4
        self.tooltip_border = "#959595"
        self.tooltip_border_width = 3
        self.padx = 4
        self.pady = 4
        self.frame_padx = 0
        self.frame_pady = 0
        self.combobox_width = 11
        self.combobox_width_small = 7
        self.find_background = "#6A7B83"
        self.find_match_background = "#C3C3C3"
        self.find_match_foreground = "black"
        self.find_entry_width = 12
        self.textbox_background = "white"
        self.textbox_foreground = "black"
        self.textbox_insert = "black"
        self.textbox_border_width = 2
        self.textbox_padx = 6
        self.textbox_pady = 4
        self.textbox_border_color = "#6a7b83"
        self.textbox_border_focus_color = "#4cc2af"
        self.textbox_width = 42
        self.textbox_height = 10
        self.input_width = 25
        self.input_padx = 6
        self.input_pady = 3
        self.effect_color = "#0adeff"
        self.msgbox_width = 38
        self.msgbox_height = 10
        self.spellcheck_error = "red"
        self.box_width = 400
        self.box_height = 300

    def get_monospace_family(self) -> str:
        if sys.platform == "darwin":
            return "Menlo"

        return self.monospace_family

    def get_serif_family(self) -> str:
        if sys.platform == "darwin":
            return "Times New Roman"

        return self.serif_family

    def get_sans_family(self) -> str:
        if sys.platform == "darwin":
            return "Helvetica"

        return self.font_family

    def get_font_family(self) -> str:
        from ..args import args

        if config.font_family == "monospace":
            font = args.font_family_mono or self.get_monospace_family()
        elif config.font_family == "serif":
            font = args.font_family_serif or self.get_serif_family()
        else:
            font = args.font_family_sans or self.get_sans_family()

        return font

    def get_output_font(
        self, smaller: bool = False, underline: bool = False
    ) -> tuple[str, int, str]:
        ff = self.get_font_family()
        size = config.font_size

        if smaller:
            size -= self.smaller_font

        if underline:
            return (ff, size, "underline")

        return (ff, size, "normal")

    def get_snippet_font(self) -> tuple[str, int]:
        from ..args import args

        return (args.snippets_font, config.font_size)

    def get_custom_font(
        self, font_family: str = "normal", effects: str = "", size: int | None = None
    ) -> tuple[str, int, str]:
        outfont = self.get_output_font()

        if font_family == "monospace":
            ff = self.get_monospace_family()
        else:
            ff = outfont[0]

        f_size = size if size else outfont[1]
        return (ff, f_size, effects)

    def get_header_size(self, num: int) -> int:
        if num > 4:
            num = 4

        return config.font_size + (4 - num)

    def get_separator_font(self) -> tuple[str, int]:
        ff = self.get_monospace_family()
        return (ff, config.font_size)

    def font(self, name: str = "font") -> tuple[str, int, str]:
        from ..args import args

        diff = args.font_diff
        fam = self.font_family

        if name == "font":
            return (fam, self.font_size + diff, "normal")

        if name == "entry":
            return (fam, self.font_entry_size + diff, "normal")

        if name == "input":
            return (fam, config.font_size_input + diff, "normal")

        if name == "write":
            return (fam, config.font_size_write + diff, "normal")

        if name == "button":
            return (fam, self.font_button_size + diff, "normal")

        if name == "button_highlight":
            return (fam, self.font_button_size + diff, "underline")

        if name == "combobox":
            return (fam, self.font_combobox_size + diff, "normal")

        if name == "tab":
            return (fam, self.font_tab_size + diff, "normal")

        if name == "tab_alt":
            return (fam, self.font_tab_size + diff, "italic")

        if name == "tab_highlight":
            return (fam, self.font_tab_highlight_size + diff, "underline")

        if name == "menu":
            return (fam, self.font_menu_size + diff + args.menu_font_diff, "normal")

        if name == "menu_underline":
            return (fam, self.font_menu_size + diff + args.menu_font_diff, "underline")

        if name == "dialog_title":
            return (fam, self.font_size + diff + args.dialog_title_font_diff, "bold")

        if name == "tooltips":
            return (fam, self.font_tooltips_size + diff, "normal")

        if name == "textbox":
            return (fam, self.font_textbox_size + diff, "normal")

        return (fam, self.font_size + diff, "normal")

    def setup_scrollbar(
        self, style: ttk.Style, name: str, thumb_color: str, trough_color: str
    ) -> None:
        """Make a scrollbar style flat and slim, with a thumb that reacts to the mouse."""
        from ..utils import utils

        hover = utils.get_hover_color(thumb_color)
        pressed = utils.get_hover_color(hover)

        # The native macOS scrollbars don't have these elements
        if sys.platform != "darwin":
            orient = "Vertical" if "Vertical" in name else "Horizontal"
            sticky = "ns" if orient == "Vertical" else "we"
            thumb = (f"{orient}.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})
            options = {"sticky": sticky, "children": [thumb]}

            # Only the trough and the thumb, no arrow buttons
            layout: list[Any] = [(f"{orient}.Scrollbar.trough", options)]

            style.layout(name, layout)

        style.configure(
            name,
            gripcount=0,
            background=thumb_color,
            troughcolor=trough_color,
            borderwidth=0,
            relief="flat",
            troughrelief="flat",
            width=self.scrollbar_width,
        )

        style.map(
            name,
            background=[
                ("disabled", trough_color),
                ("pressed", pressed),
                ("active", hover),
            ],
            troughcolor=[("disabled", trough_color)],
            borderwidth=[("disabled", 0)],
            relief=[("pressed", "flat"), ("!pressed", "flat")],
        )

    def get_arrow_element(self, style: ttk.Style, color: str) -> str:
        """Create the small down arrow shown in the comboboxes, in the given color."""
        from ..app import app

        r, g, b = (value >> 8 for value in app.root.winfo_rgb(color))
        name = f"Arrow{r:02x}{g:02x}{b:02x}.downarrow"

        if name in Theme.arrow_images:
            return name

        # Draw it big and scale it down to get smooth edges
        scale = 4
        width, height, margin = 9, 5, 7
        size = ((width + margin) * scale, (height + 2) * scale)
        image = Image.new("RGBA", size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        left, top = scale // 2, scale + (scale // 2)
        right, bottom = (width * scale) - (scale // 2), (height * scale) + (scale // 2)
        middle = (left + right) // 2
        points = [(left, top), (middle, bottom), (right, top)]
        draw.line(points, fill=(r, g, b, 255), width=int(scale * 1.5), joint="curve")
        small = image.resize((width + margin, height + 2), Image.Resampling.LANCZOS)
        Theme.arrow_images[name] = ImageTk.PhotoImage(small, master=app.root)
        style.element_create(name, "image", Theme.arrow_images[name], sticky="")
        return name

    def get_combobox_layout(self, style: ttk.Style) -> list[Any]:
        """The text area of a combobox plus an arrow hinting that it opens a list."""
        textarea = ("Combobox.textarea", {"sticky": "nswe"})
        padding = ("Combobox.padding", {"sticky": "nswe", "children": [textarea]})
        children: list[Any] = [padding]

        # Image elements are not reliable with the native macOS theme
        if sys.platform != "darwin":
            arrow = self.get_arrow_element(style, self.combobox_foreground)
            children.insert(0, (arrow, {"side": "right", "sticky": ""}))

        return [("Combobox.field", {"sticky": "nswe", "children": children})]

    def setup(self) -> None:
        from ..args import args
        from ..app import app

        style = ttk.Style()

        abc = args.border_color
        bc = abc if abc else self.background_color
        app.root.configure(background=bc)
        app.main_frame.configure(background=self.background_color)
        app.root.option_add("*background", self.fallback_background)

        # padding=[left, top, right, bottom])

        style.configure("Normal.TCombobox", foreground=self.combobox_foreground)

        style.map(
            "Normal.TCombobox",
            fieldbackground=[
                ("active", self.combobox_background),
                ("disabled", self.combobox_background),
                ("focus", self.combobox_background),
                ("readonly", self.combobox_background),
                ("!focus", self.combobox_background),
            ],
            fieldforeground=[
                ("active", self.combobox_foreground),
                ("disabled", self.combobox_foreground),
                ("focus", self.combobox_foreground),
                ("readonly", self.combobox_foreground),
                ("!focus", self.combobox_foreground),
            ],
            foreground=[
                ("active", self.combobox_foreground),
                ("disabled", self.combobox_foreground),
                ("focus", self.combobox_foreground),
                ("readonly", self.combobox_foreground),
                ("!focus", self.combobox_foreground),
            ],
            selectbackground=[
                ("active", "transparent"),
                ("disabled", "transparent"),
                ("focus", "transparent"),
                ("readonly", "transparent"),
                ("!focus", "transparent"),
            ],
            selectforeground=[
                ("active", self.combobox_foreground),
                ("disabled", self.combobox_foreground),
                ("focus", self.combobox_foreground),
                ("readonly", self.combobox_foreground),
                ("!focus", self.combobox_foreground),
            ],
        )

        combobox_layout = self.get_combobox_layout(style)
        style.layout("Normal.TCombobox", combobox_layout)
        style.layout("Disabled.TCombobox", combobox_layout)
        style.configure("Normal.TCombobox", borderwidth=self.combobox_border_width)
        style.configure("Normal.TCombobox.Listbox", padding=0)
        style.configure("Normal.TCombobox", padding=[6, 0, 0, 0])
        app.root.option_add("*TCombobox*Listbox.font", ("sans-serif", 13))

        # Flat dropdown list with a thin border in the same color as the menus
        app.root.option_add("*TCombobox*Listbox.borderWidth", 0)
        app.root.option_add("*TCombobox*Listbox.highlightThickness", 0)
        app.root.option_add("*TCombobox*Listbox.relief", "flat")
        app.root.option_add("*TCombobox*Listbox.activeStyle", "none")

        style.configure(
            "ComboboxPopdownFrame",
            relief="flat",
            borderwidth=1,
            background=self.menu_border,
        )

        # Ensure visible hover/active highlights in classic Tk widgets.
        # This avoids platform-specific branches by setting option database values globally.
        # Menus (classic Tk "Menu")
        app.root.option_add("*Menu.activeBackground", self.menu_hover_background)
        app.root.option_add("*Menu.activeForeground", self.menu_hover_foreground)

        # Listbox (used by some dropdowns/popups)
        app.root.option_add("*Listbox.selectBackground", self.highlight_background)
        app.root.option_add("*Listbox.selectForeground", self.highlight_foreground)

        # Combobox dropdown Listbox specifically
        app.root.option_add("*TCombobox*Listbox.background", self.combobox_background)
        app.root.option_add("*TCombobox*Listbox.foreground", self.combobox_foreground)

        app.root.option_add(
            "*TCombobox*Listbox.selectBackground", self.highlight_background
        )

        app.root.option_add(
            "*TCombobox*Listbox.selectForeground", self.highlight_foreground
        )

        style.map(
            "Disabled.TCombobox",
            fieldbackground=[
                ("active", self.combobox_background),
                ("disabled", self.combobox_background),
                ("focus", self.combobox_background),
                ("readonly", self.combobox_background),
                ("!focus", self.combobox_background),
            ],
            fieldforeground=[
                ("active", self.combobox_foreground),
                ("disabled", self.combobox_foreground),
                ("focus", self.combobox_foreground),
                ("readonly", self.combobox_foreground),
                ("!focus", self.combobox_foreground),
            ],
            foreground=[
                ("active", self.combobox_foreground),
                ("disabled", self.combobox_foreground),
                ("focus", self.combobox_foreground),
                ("readonly", self.combobox_foreground),
                ("!focus", self.combobox_foreground),
            ],
            selectbackground=[
                ("active", "transparent"),
                ("disabled", "transparent"),
                ("focus", "transparent"),
                ("readonly", "transparent"),
                ("!focus", "transparent"),
            ],
            selectforeground=[
                ("active", self.combobox_foreground),
                ("disabled", self.combobox_foreground),
                ("focus", self.combobox_foreground),
                ("readonly", self.combobox_foreground),
                ("!focus", self.combobox_foreground),
            ],
        )

        style.configure("Disabled.TCombobox", padding=[6, 2, 0, 2])
        style.configure("Disabled.TCombobox", borderwidth=self.combobox_border_width)

        # Normal Entry - keep dark background
        style.configure("Normal.TEntry", fieldbackground=self.entry_background)
        style.configure("Normal.TEntry", foreground=self.entry_foreground)
        style.configure("Normal.TEntry", borderwidth=self.entry_border_width)
        style.configure("Normal.TEntry", padding=[6, 0, 2, 0])
        style.configure("Normal.TEntry", insertcolor=self.entry_insert)

        style.configure(
            "Normal.TEntry", selectbackground=self.entry_selection_background
        )

        style.configure(
            "Normal.TEntry", selectforeground=self.entry_selection_foreground
        )

        style.map(
            "Normal.TEntry",
            fieldbackground=[
                ("active", self.entry_background),
                ("disabled", self.entry_background),
                ("focus", self.entry_background),
                ("readonly", self.entry_background),
                ("!focus", self.entry_background),
            ],
            foreground=[
                ("active", self.entry_foreground),
                ("disabled", self.entry_foreground),
                ("focus", self.entry_foreground),
                ("readonly", self.entry_foreground),
                ("!focus", self.entry_foreground),
            ],
            readonlybackground=[
                ("!focus", self.entry_background),
                ("focus", self.entry_background),
            ],
        )

        # Dialog Entry - keep white background
        style.configure("Dialog.TEntry", fieldbackground=self.entry_background_dialog)
        style.configure("Dialog.TEntry", foreground=self.entry_foreground_dialog)
        style.configure("Dialog.TEntry", borderwidth=self.entry_border_width_dialog)
        style.configure("Dialog.TEntry", padding=[6, 0, 2, 0])
        style.configure("Dialog.TEntry", insertcolor=self.entry_insert_dialog)

        style.configure(
            "Dialog.TEntry", selectbackground=self.entry_selection_background_dialog
        )

        style.configure(
            "Dialog.TEntry", selectforeground=self.entry_selection_foreground_dialog
        )

        style.map(
            "Dialog.TEntry",
            fieldbackground=[
                ("active", self.entry_background_dialog),
                ("disabled", self.entry_background_dialog),
                ("focus", self.entry_background_dialog),
                ("readonly", self.entry_background_dialog),
                ("!focus", self.entry_background_dialog),
            ],
            foreground=[
                ("active", self.entry_foreground_dialog),
                ("disabled", self.entry_foreground_dialog),
                ("focus", self.entry_foreground_dialog),
                ("readonly", self.entry_foreground_dialog),
                ("!focus", self.entry_foreground_dialog),
            ],
            readonlybackground=[
                ("!focus", self.entry_background_dialog),
                ("focus", self.entry_background_dialog),
            ],
        )

        nsb = (self.scrollbar_2, self.scrollbar_1)
        dsb = (self.scrollbar_dialog_2, self.scrollbar_dialog_1)
        self.setup_scrollbar(style, "Normal.Vertical.TScrollbar", *nsb)
        self.setup_scrollbar(style, "Normal.Horizontal.TScrollbar", *nsb)
        self.setup_scrollbar(style, "Dialog.Vertical.TScrollbar", *dsb)
        self.setup_scrollbar(style, "Dialog.Horizontal.TScrollbar", *dsb)

        # Snippets and tables use their own background as the trough,
        # so the space reserved for a scrollbar they don't need doesn't show as a gap
        ssb = (self.scrollbar_2, self.snippet_background)
        self.setup_scrollbar(style, "Snippet.Vertical.TScrollbar", *ssb)
        self.setup_scrollbar(style, "Snippet.Horizontal.TScrollbar", *ssb)

        # Scrollbars without an explicit style, like the one in the combobox dropdowns
        self.setup_scrollbar(style, "Vertical.TScrollbar", *nsb)
        self.setup_scrollbar(style, "Horizontal.TScrollbar", *nsb)

        # macOS-specific fixes for Tk styling issues
        if sys.platform == "darwin":
            # Combobox on macOS needs explicit styling on TCombobox (not just Normal.TCombobox)
            style.configure("TCombobox", fieldbackground=self.combobox_background)
            style.configure("TCombobox", background=self.combobox_background)

            style.configure("TCombobox", foreground=self.combobox_foreground)
            style.map(
                "TCombobox",
                fieldbackground=[
                    ("active", self.combobox_background),
                    ("disabled", self.combobox_background),
                    ("focus", self.combobox_background),
                    ("readonly", self.combobox_background),
                    ("!focus", self.combobox_background),
                ],
                fieldforeground=[
                    ("active", self.combobox_foreground),
                    ("disabled", self.combobox_foreground),
                    ("focus", self.combobox_foreground),
                    ("readonly", self.combobox_foreground),
                    ("!focus", self.combobox_foreground),
                ],
                foreground=[
                    ("active", self.combobox_foreground),
                    ("disabled", self.combobox_foreground),
                    ("focus", self.combobox_foreground),
                    ("readonly", self.combobox_foreground),
                    ("!focus", self.combobox_foreground),
                ],
                background=[
                    ("active", self.combobox_background),
                    ("disabled", self.combobox_background),
                    ("focus", self.combobox_background),
                    ("readonly", self.combobox_background),
                    ("!focus", self.combobox_background),
                ],
                selectbackground=[
                    ("active", "transparent"),
                    ("disabled", "transparent"),
                    ("focus", "transparent"),
                    ("readonly", "transparent"),
                    ("!focus", "transparent"),
                ],
                selectforeground=[
                    ("active", self.combobox_foreground),
                    ("disabled", self.combobox_foreground),
                    ("focus", self.combobox_foreground),
                    ("readonly", self.combobox_foreground),
                    ("!focus", self.combobox_foreground),
                ],
            )
