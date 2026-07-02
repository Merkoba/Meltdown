# Standard
import tkinter as tk
from typing import Any
from pathlib import Path

# Modules
from .app import app
from .config import config
from .menus import Menu
from .paths import paths
from .system_prompt import system_prompt
from .parameters_prompt import parameters_prompt
from .fragments_prompt import fragments_prompt
from .filecontrol import filecontrol
from .modelcontrol import modelcontrol


class MenuManager:
    def __init__(self) -> None:
        self.main_menu: Any = None
        self.models_menu: Any = None
        self.llamacpp_menu: Any = None
        self.openai_menu: Any = None
        self.google_menu: Any = None
        self.anthropic_menu: Any = None
        self.moonshot_menu: Any = None
        self.openrouter_menu: Any = None
        self.more_menu: Any = None
        self.tab_menu: Any = None
        self.font_menu: Any = None
        self.item_menu: Any = None
        self.word_menu: Any = None
        self.selection_menu: Any = None
        self.email_menu: Any = None
        self.url_menu: Any = None
        self.link_menu: Any = None
        self.custom_menu: Any = None
        self.script_menu: Any = None

    @staticmethod
    def get_main_button() -> tk.Widget:
        from .widgets import widgets

        return widgets.main_menu_button

    @staticmethod
    def get_model_button() -> tk.Widget:
        from .widgets import widgets

        return widgets.models_menu_button

    @staticmethod
    def get_more_button() -> tk.Widget:
        from .widgets import widgets

        return widgets.more_menu_button


class MainMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .session import session
        from .logs import logs
        from .commands import commands

        self.parent = parent
        self.menu = Menu()
        self.menu.add(app.lang("menu_system"), lambda e: system_prompt.write())
        self.menu.add(app.lang("menu_fragments"), lambda e: fragments_prompt.write())
        self.menu.add(app.lang("menu_parameters"), lambda e: parameters_prompt.write())
        self.menu.separator()
        self.menu.add(app.lang("menu_logs"), lambda e: logs.menu())
        self.menu.add(app.lang("menu_configs"), lambda e: config.menu())
        self.menu.add(app.lang("menu_sessions"), lambda e: session.menu())
        self.menu.separator()
        self.menu.add(app.lang("menu_profile"), lambda e: app.open_profile())
        self.menu.add(app.lang("menu_commands"), lambda e: commands.show_palette())
        self.menu.add(app.lang("menu_information_full"), lambda e: app.show_info())
        self.menu.separator()
        self.menu.add(app.lang("menu_font"), lambda e: self.parent.font_menu.show(e))
        self.menu.add(app.lang("menu_theme"), lambda e: app.pick_theme())
        self.menu.separator()
        self.menu.add(app.lang("menu_about"), lambda e: app.show_about())
        self.menu.add(app.lang("menu_compact"), lambda e: app.toggle_compact())
        self.menu.add(app.lang("menu_resize"), lambda e: app.resize())
        self.menu.separator()
        self.menu.add(app.lang("menu_exit"), lambda e: app.exit())

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            widget = MenuManager.get_main_button()
            self.menu.show(widget=widget)


class ModelMenu:
    def __init__(self, parent: MenuManager) -> None:
        self.parent = parent
        self.menu = Menu()

    def make(self, event: Any = None) -> None:
        self.menu.clear()
        self.menu.add("Llama", lambda e: self.parent.llamacpp_menu.show(event))
        self.menu.add("OpenAI", lambda e: self.parent.openai_menu.show(event))
        self.menu.add("Google", lambda e: self.parent.google_menu.show(event))
        self.menu.add("Anthropic", lambda e: self.parent.anthropic_menu.show(event))
        self.menu.add("Moonshot", lambda e: self.parent.moonshot_menu.show(event))
        self.menu.add("OpenRouter", lambda e: self.parent.openrouter_menu.show(event))

    def show(self, event: Any = None) -> None:
        self.make(event)

        if event:
            self.menu.show(event)
        else:
            widget = MenuManager.get_model_button()
            self.menu.show(widget=widget)


class LlamaCppMenu:
    def __init__(self, parent: MenuManager) -> None:

        self.parent = parent
        self.menu = Menu()

    def show(self, event: Any = None) -> None:
        modelcontrol.show_llama_models(event)


class OpenAIMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .models import models
        from .widgets import widgets

        self.parent = parent
        self.menu = Menu()
        self.menu.add("API Key", lambda e: models.set_openai_key())
        self.menu.separator()

        for m in models.gpts:
            self.menu.add(m[1], lambda e, m=m: widgets.use_model(m[0]))

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            widget = MenuManager.get_model_button()
            self.menu.show(widget=widget)


class GoogleMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .models import models
        from .widgets import widgets

        self.parent = parent
        self.menu = Menu()
        self.menu.add("API Key", lambda e: models.set_google_key())
        self.menu.separator()

        for m in models.geminis:
            self.menu.add(m[1], lambda e, m=m: widgets.use_model(m[0]))

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            widget = MenuManager.get_model_button()
            self.menu.show(widget=widget)


class AnthropicMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .models import models
        from .widgets import widgets

        self.parent = parent
        self.menu = Menu()
        self.menu.add("API Key", lambda e: models.set_anthropic_key())
        self.menu.separator()

        for m in models.claudes:
            self.menu.add(m[1], lambda e, m=m: widgets.use_model(m[0]))

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            widget = MenuManager.get_model_button()
            self.menu.show(widget=widget)


class MoonshotMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .models import models
        from .widgets import widgets

        self.parent = parent
        self.menu = Menu()
        self.menu.add("API Key", lambda e: models.set_moonshot_key())
        self.menu.separator()

        for m in models.kimis:
            self.menu.add(m[1], lambda e, m=m: widgets.use_model(m[0]))

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            widget = MenuManager.get_model_button()
            self.menu.show(widget=widget)


class OpenRouterMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .models import models
        from .widgets import widgets

        self.parent = parent
        self.menu = Menu()
        self.menu.add("API Key", lambda e: models.set_openrouter_key())
        self.menu.separator()

        for m in models.openrouters:
            self.menu.add(m[1], lambda e, m=m: widgets.use_model(m[0]))

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            widget = MenuManager.get_model_button()
            self.menu.show(widget=widget)


class MoreMenu:
    def __init__(self, parent: MenuManager) -> None:
        self.parent = parent
        self.menu = Menu()

    def make(self) -> None:
        from .display import display
        from .findmanager import findmanager
        from .formats import formats
        from .logs import logs

        self.menu.clear()
        num_tabs = display.num_tabs()
        messages = display.has_messages()
        nomsg = not messages
        single = num_tabs == 1

        self.menu.add(app.lang("menu_find"), lambda e: findmanager.toggle())

        self.menu.add(
            app.lang("menu_find_all"), lambda e: findmanager.find_all(), disabled=single
        )

        self.menu.separator()

        self.menu.add(
            app.lang("menu_use_text"), lambda e: formats.do_use("text"), disabled=nomsg
        )

        self.menu.add(
            app.lang("menu_use_json"), lambda e: formats.do_use("json"), disabled=nomsg
        )

        self.menu.add(
            app.lang("menu_use_markdown"),
            lambda e: formats.do_use("markdown"),
            disabled=nomsg,
        )

        self.menu.add(app.lang("make_pdf"), lambda e: logs.make_pdf(), disabled=nomsg)

    def show(self, event: Any = None) -> None:
        self.make()

        if event:
            self.menu.show(event)
        else:
            widget = MenuManager.get_more_button()
            self.menu.show(widget=widget)


class TabMenu:
    def __init__(self, parent: MenuManager) -> None:
        self.parent = parent
        self.menu = Menu()

    def make(self) -> None:
        from .display import display
        from .logs import logs
        from .summarize import summarize

        self.menu.clear()
        num_tabs = display.num_tabs()
        messages = display.has_messages(display.tab_menu_id)
        ignored = display.is_ignored(display.tab_menu_id)
        unmod = (not messages) or ignored
        single = num_tabs == 1
        num_pins = display.num_pins()

        self.menu.add(
            app.lang("menu_tab_list"),
            lambda e: display.show_tab_list(e),
            disabled=single,
        )

        if (num_tabs > 1) and (num_pins > 0):
            self.menu.add(
                app.lang("menu_pin_list"),
                lambda e: display.show_tab_list(e, mode="pins"),
            )

        self.menu.separator()

        self.menu.add(
            app.lang("menu_first_tab"),
            lambda e: display.select_first_tab(),
            disabled=single,
        )

        self.menu.add(
            app.lang("menu_last_tab"),
            lambda e: display.select_last_tab(),
            disabled=single,
        )

        self.menu.separator()

        self.menu.add(
            app.lang("menu_copy_all"),
            lambda e: display.copy_items_or_all(),
        )

        self.menu.add(
            app.lang("menu_save_log"),
            lambda e: logs.save_menu(full=False, tab_id=display.tab_menu_id),
            disabled=unmod,
        )

        self.menu.add(
            app.lang("menu_summarize"),
            lambda e: summarize.summarize(tab_id=display.tab_menu_id),
            disabled=unmod,
        )

        self.menu.separator()
        is_pin = display.is_pin(tab_id=display.tab_menu_id)
        pin_str = app.lang("menu_unpin") if is_pin else app.lang("menu_pin")

        self.menu.add(
            pin_str,
            lambda e: display.toggle_pin(tab_id=display.tab_menu_id),
        )

        self.menu.add(
            app.lang("menu_rename"),
            lambda e: display.rename_tab(tab_id=display.tab_menu_id),
        )

        self.menu.add(
            app.lang("menu_move"),
            lambda e: display.move_tab(tab_id=display.tab_menu_id),
            disabled=single,
        )

        self.menu.add(
            app.lang("menu_clear"),
            lambda e: display.clear(tab_id=display.tab_menu_id),
            disabled=unmod,
        )

        self.menu.add(
            app.lang("menu_use"),
            lambda e: filecontrol.tab_picked(display.tab_menu_id),
            disabled=unmod,
        )

        self.menu.separator()

        self.menu.add(
            app.lang("menu_close"), lambda e: display.tab_menu_close(), disabled=single
        )

    def show(self, event: Any = None, mode: str = "normal") -> None:
        from .display import display

        if event:
            if mode == "normal":
                display.tab_menu_id = display.current_tab

            self.make()
            self.menu.show(event)
        else:
            page = display.book.current_page

            if not page:
                return

            widget = page.tab.frame

            if widget:
                if mode == "normal":
                    display.tab_menu_id = page.id

                self.make()
                self.menu.show(widget=widget)


class FontMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .display import display
        from .dialogs import Dialog

        self.parent = parent

        def action(text: str) -> None:
            display.set_font_size(text)

        def set_font() -> None:
            Dialog.show_input(
                app.lang("title_set_font"),
                lambda a: action(a),
                value=str(config.font_size),
            )

        self.menu = Menu()
        self.menu.add(app.lang("menu_set_font"), lambda e: set_font())
        self.menu.add(app.lang("menu_bigger_font"), lambda e: display.increase_font())
        self.menu.add(app.lang("menu_smaller_font"), lambda e: display.decrease_font())

        self.menu.add(
            app.lang("menu_font_family"), lambda e: display.pick_font_family()
        )

        self.menu.separator()
        self.menu.add(app.lang("menu_reset_font"), lambda e: display.reset_font())

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            widget = MenuManager.get_main_button()
            self.menu.show(widget=widget)


class ItemMenu:
    def __init__(self, parent: MenuManager) -> None:
        self.parent = parent
        self.menu = Menu()

    def make(self) -> None:
        from .display import display
        from .output import Output

        self.menu.clear()
        num_items = display.get_num_items()
        self.menu.add(text=app.lang("menu_copy"), command=lambda e: Output.copy_item())

        self.menu.add(
            text=app.lang("menu_select"), command=lambda e: Output.select_item()
        )

        self.menu.add(
            text=app.lang("menu_information_full"), command=lambda e: Output.show_info()
        )

        self.menu.add(text=app.lang("menu_edit"), command=lambda e: Output.edit_item())
        self.menu.add(text=app.lang("menu_use"), command=lambda e: Output.use_item())
        self.menu.separator()

        self.menu.add(
            text=app.lang("menu_delete"), command=lambda e: Output.delete_items()
        )

        if num_items > 1:
            if Output.clicked_number > 1:
                self.menu.add(
                    text=app.lang("menu_delete_above"),
                    command=lambda e: Output.delete_items("above"),
                )

            if Output.clicked_number < num_items:
                self.menu.add(
                    text=app.lang("menu_delete_below"),
                    command=lambda e: Output.delete_items("below"),
                )

            self.menu.add(
                text=app.lang("menu_delete_others"),
                command=lambda e: Output.delete_items("others"),
            )

        self.menu.separator()

        self.menu.add(
            text=app.lang("menu_repeat_prompt"),
            command=lambda e: Output.repeat_prompt(),
        )

        self.menu.add(
            text=app.lang("menu_repeat_prompt_no_history"),
            command=lambda e: Output.repeat_prompt("no_history"),
        )

        self.menu.add(
            text=app.lang("menu_repeat_prompt_all_history"),
            command=lambda e: Output.repeat_prompt("all_history"),
        )

    def show(self, event: Any = None) -> None:
        self.make()

        if event:
            self.menu.show(event)
        else:
            return


class WordMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .args import args
        from .output import Output

        self.parent = parent
        self.menu = Menu()
        self.menu.add(text=app.lang("menu_copy"), command=lambda e: Output.copy_words())

        self.menu.add(
            text=app.lang("menu_explain"), command=lambda e: Output.explain_words()
        )

        self.menu.add(
            text=app.lang("menu_elaborate"), command=lambda e: Output.elaborate_words()
        )

        self.menu.add(
            text=app.lang("menu_prompt"), command=lambda e: Output.prompt_words()
        )

        self.menu.add(
            text=app.lang("menu_search"), command=lambda e: Output.search_words()
        )

        self.menu.add(
            text=app.lang("menu_highlight"), command=lambda e: Output.highlight_words()
        )

        self.menu.add(text=app.lang("menu_new"), command=lambda e: Output.new_tab())
        self.menu.add(text=app.lang("menu_use"), command=lambda e: Output.use_words())

        if args.custom_prompts:
            self.menu.separator()

            self.menu.add(
                text=app.lang("menu_custom"), command=lambda e: Output.custom_menu(e)
            )

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            return


class SelectionMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .output import Output

        self.parent = parent
        self.menu = Menu()

        self.menu.add(text="Copy", command=lambda e: Output.copy_selection())

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            return


class CustomMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .args import args
        from .utils import utils
        from .output import Output

        self.parent = parent
        self.menu = Menu()

        def add(item: str) -> None:
            word, prompt = utils.cmd_value(item, "=")

            if (not word) or (not prompt):
                return

            self.menu.add(text=word, command=lambda e: Output.custom_prompt(prompt))

        for item in args.custom_prompts:
            add(item)

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            return


class ScriptMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .output import Output

        self.parent = parent
        self.menu = Menu()
        self.menu.add(text=app.lang("menu_run"), command=lambda e: Output.run_script())

        self.menu.add(
            text=app.lang("menu_open"), command=lambda e: Output.open_script()
        )

        self.menu.add(
            text=app.lang("menu_copy"), command=lambda e: Output.copy_script()
        )

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            return


class EmailMenu:
    def __init__(self, parent: MenuManager) -> None:
        self.parent = parent
        self.menu = Menu()

    def make(self) -> None:
        from .output import Output

        self.menu.clear()
        self.menu.add(text=app.lang("menu_email"), command=lambda e: Output.open_email())
        self.menu.add(text=app.lang("menu_copy"), command=lambda e: Output.copy_email())

    def show(self, event: Any = None) -> None:
        self.make()

        if event:
            self.menu.show(event)
        else:
            return


class UrlMenu:
    def __init__(self, parent: MenuManager) -> None:
        self.parent = parent
        self.menu = Menu()

    def make(self) -> None:
        from .output import Output

        self.menu.clear()
        self.menu.add(text=app.lang("menu_open"), command=lambda e: Output.open_url())
        self.menu.add(text=app.lang("menu_copy"), command=lambda e: Output.copy_url())
        self.menu.add(text=app.lang("menu_use"), command=lambda e: Output.use_url())

        self.menu.add(
            text=app.lang("menu_add"), command=lambda e: Output.use_url("add")
        )

        url = Output.get_url()

        if url:
            path = Path(url)

            if path.suffix.lower() == ".py":
                is_script = False

                try:
                    path.relative_to(paths.scripts)
                    is_script = True
                except ValueError:
                    pass

                try:
                    path.relative_to(Path(app.here, "scripts"))
                    is_script = True
                except ValueError:
                    pass

                if is_script:
                    self.menu.add(
                        text=app.lang("menu_run"),
                        command=lambda e: Output.run_url_script(),
                    )

    def show(self, event: Any = None) -> None:
        self.make()

        if event:
            self.menu.show(event)
        else:
            return


class LinkMenu:
    def __init__(self, parent: MenuManager) -> None:
        from .output import Output

        self.parent = parent
        self.menu = Menu()
        self.menu.add(text=app.lang("menu_open"), command=lambda e: Output.open_url())
        self.menu.add(text=app.lang("menu_copy"), command=lambda e: Output.copy_url())
        self.menu.add(text=app.lang("menu_use"), command=lambda e: Output.use_url())

        self.menu.add(
            text=app.lang("menu_add"), command=lambda e: Output.use_url("add")
        )

        self.menu.separator()
        self.menu.add(text=app.lang("menu_copy"), command=lambda e: Output.copy_words())

        self.menu.add(
            text=app.lang("menu_explain"), command=lambda e: Output.explain_words()
        )

        self.menu.add(
            text=app.lang("menu_elaborate"), command=lambda e: Output.elaborate_words()
        )

        self.menu.add(
            text=app.lang("menu_prompt"), command=lambda e: Output.prompt_words()
        )

        self.menu.add(
            text=app.lang("menu_search"), command=lambda e: Output.search_words()
        )

        self.menu.add(
            text=app.lang("menu_highlight"), command=lambda e: Output.new_tab()
        )

        self.menu.add(text=app.lang("menu_new"), command=lambda e: Output.use_words())

    def show(self, event: Any = None) -> None:
        if event:
            self.menu.show(event)
        else:
            return

    def last_item(self) -> None:
        from .output import Output

        Output.clicked_number = 0
        self.show()


menumanager = MenuManager()
menumanager.main_menu = MainMenu(menumanager)
menumanager.models_menu = ModelMenu(menumanager)
menumanager.llamacpp_menu = LlamaCppMenu(menumanager)
menumanager.openai_menu = OpenAIMenu(menumanager)
menumanager.google_menu = GoogleMenu(menumanager)
menumanager.anthropic_menu = AnthropicMenu(menumanager)
menumanager.moonshot_menu = MoonshotMenu(menumanager)
menumanager.openrouter_menu = OpenRouterMenu(menumanager)
menumanager.more_menu = MoreMenu(menumanager)
menumanager.tab_menu = TabMenu(menumanager)
menumanager.font_menu = FontMenu(menumanager)
menumanager.item_menu = ItemMenu(menumanager)
menumanager.word_menu = WordMenu(menumanager)
menumanager.selection_menu = SelectionMenu(menumanager)
menumanager.email_menu = EmailMenu(menumanager)
menumanager.url_menu = UrlMenu(menumanager)
menumanager.link_menu = LinkMenu(menumanager)
menumanager.custom_menu = CustomMenu(menumanager)
menumanager.script_menu = ScriptMenu(menumanager)
