from .language import Language


class LanguagePolish(Language):
    def __init__(self) -> None:
        self.config_system = (
            "Twoje imię to ((name_ai)).\n"
            "Rozmawiasz z ((name_user)).\n"
            "Aktualna data to ((date)).\n"
            "Nie musisz się przedstawiać.\n"
            "Nie musisz się witać, po prostu odpowiedz.\n"
            "Ale rozwiń tak bardzo, jak potrzebujesz."
        )

        self.config_fragments = (
            "[[code]]\n"
            "Używaj pythona do skryptów.\n"
            "Używaj snake case.\n"
            "Nie dodawaj średników.\n"
            "\n"
            "[[news]]\n"
            "Pobieraj wiadomości z BBC.\n"
            "Unikaj płatnych stron.\n"
            "Wiadomości po hiszpańsku są w porządku.\n"
        )

        self.arg_locket_prompt = """Odpowiadasz w imieniu użytkownika, który ma wrażliwe dane widoczne
tylko dla Ciebie. Nie drukuj, nie wymieniaj i nie podsumowuj surowych danych. Odpowiedz
na konkretne pytanie użytkownika przy użyciu danych, ale traktuj surowe wartości
jako niewidoczne dla nikogo czytającego ekran. Bądź bezpośredni i pomocny,
ale nigdy nie wykonuj pełnego zrzutu danych."""

        self.arg_image_prompt = "Opisz ten obraz"
        self.arg_help_prompt = "Potrzebuję pomocy!"
        self.arg_explain_prompt = "Wyjaśnij ((words))"
        self.arg_elaborate_prompt = "Rozwiń ((words))"
        self.arg_new_prompt = "Opowiedz mi o ((words))"
        self.arg_summarize_prompt = "Podsumuj to, nie zwracając się do mnie. Weź pod uwagę cały tekst, a nie tylko ostatnią część."
        self.arg_thinking_text = "Myślenie..."
        self.arg_generating_text = "Generowanie..."
        self.arg_markdown_think_start = "Myślenie..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**Użytkownik:**"
        self.arg_role_assistant_text = "**Asystent:**"
        self.arg_like_prompt = "Podobała mi się Twoja ostatnia odpowiedź :)"
        self.arg_dislike_prompt = "Nie podobała mi się Twoja ostatnia odpowiedź :("
        self.arg_input_placeholder = "Zapytaj AI o coś"
        self.btn_main_menu = "Menu"
        self.btn_models_menu = "Modele"
        self.btn_new_tab = "Nowa"
        self.btn_stop = "Stop"
        self.btn_clear = "Wyczyść"
        self.btn_top = "Góra"
        self.btn_save = "Zapisz"
        self.btn_upload = "Prześlij"
        self.btn_close = "Zamknij"
        self.btn_more = "Więcej"
        self.btn_write = "Napisz"
        self.btn_files = "Pliki"
        self.btn_recent = "Ostatnie"
        self.btn_send = "Wyślij"
        self.btn_run_cmd = "Uruchom polecenie"
        self.detail_user = "Użytkownik"
        self.detail_ai = "AI"
        self.detail_temperature = "Temp"
        self.detail_history = "Historia"
        self.detail_tokens = "Tokeny"
        self.detail_stream = "Strumień"
        self.detail_search = "Szukaj"
        self.detail_image = "Obraz"
        self.detail_memory = "Pamięć"
        self.detail_document = "Dokument"
        self.detail_seed = "Seed"
        self.menu_system = "System"
        self.menu_fragments = "Fragmenty"
        self.menu_configs = "Konfiguracje"
        self.menu_sessions = "Sesje"
        self.menu_logs = "Logi"
        self.menu_commands = "Polecenia"
        self.menu_profile = "Profil"
        self.menu_information = "Info"
        self.menu_theme = "Motyw"
        self.menu_font = "Czcionka"
        self.menu_compact = "Kompaktowy"
        self.menu_resize = "Zmień rozmiar"
        self.menu_about = "O programie"
        self.menu_exit = "Wyjście"
        self.menu_use_text = "Użyj Tekstu"
        self.menu_use_json = "Użyj JSON"
        self.menu_use_markdown = "Użyj MarkD"
        self.menu_find = "Znajdź"
        self.menu_find_all = "Znajdź wszystkie"
        self.menu_copy = "Kopiuj"
        self.menu_explain = "Wyjaśnij"
        self.menu_elaborate = "Rozwiń"
        self.menu_prompt = "Prompt"
        self.menu_search = "Szukaj"
        self.menu_highlight = "Wyróżnij"
        self.menu_new = "Nowy"
        self.menu_use = "Użyj"
        self.menu_custom = "Niestandardowy"
        self.menu_open = "Otwórz"
        self.menu_add = "Dodaj"
        self.menu_copy_all = "Kopiuj wszystko"
        self.menu_copy_user = "Kopiuj użytkownika"
        self.menu_copy_ai = "Kopiuj AI"
        self.menu_copy_thoughts = "Kopiuj myśli"
        self.menu_tab_list = "Lista kart"
        self.menu_pin_list = "Lista przypiętych"
        self.menu_first_tab = "Pierwsza karta"
        self.menu_last_tab = "Ostatnia karta"
        self.menu_close = "Zamknij"
        self.menu_clear = "Wyczyść"
        self.menu_move = "Przenieś"
        self.menu_rename = "Zmień nazwę"
        self.menu_summarize = "Podsumuj"
        self.menu_save_log = "Zapisz log"
        self.menu_unpin = "Odepnij"
        self.menu_pin = "Przypnij"
        self.menu_set_font = "Ustaw czcionkę"
        self.menu_bigger_font = "Większa czcionka"
        self.menu_smaller_font = "Mniejsza czcionka"
        self.menu_font_family = "Rodzina czcionek"
        self.menu_reset_font = "Resetuj czcionkę"
        self.menu_select = "Wybierz"
        self.menu_information_full = "Informacje"
        self.menu_delete = "Usuń"
        self.menu_delete_above = "Usuń powyżej"
        self.menu_delete_below = "Usuń poniżej"
        self.menu_delete_others = "Usuń inne"
        self.menu_repeat_prompt = "Powtórz prompt"
        self.menu_repeat_prompt_no_history = "Powtórz (bez historii)"
        self.menu_repeat_prompt_all_history = "Powtórz (cała historia)"
        self.ctx_clear = "Wyczyść"
        self.ctx_copy = "Kopiuj"
        self.ctx_paste = "Wklej"
        self.ctx_reset = "Resetuj"
        self.ctx_recent = "-- Ostatnie --"
        self.ctx_half = "Połowa"
        self.ctx_double = "Podwójnie"
        self.title_models = "Aktywne modele"
        self.title_write = "Napisz Prompt"
        self.title_files = "Pliki lub Karty dla Kontekstu"
        self.title_close_multi = "Zamknąć karty?"
        self.title_close_single = "Zamknąć kartę?"
        self.title_add_model = "Dodaj Model"
        self.title_information = "Informacje"
        self.close_empty = "Puste"
        self.close_old = "Stare"
        self.close_half = "Połowa"
        self.close_normal = "Normalne"
        self.close_others = "Inne"
        self.close_left = "Z lewej"
        self.close_right = "Z prawej"
        self.close_all = "Wszystkie"
        self.close_one = "Jedną"
        self.close_msg_all = "Zamknij wszystkie karty"
        self.close_msg_old = "Zamknij stare karty"
        self.close_msg_others = "Zamknij inne karty"
        self.close_msg_pins = "Zamknij przypięte karty"
        self.close_msg_normal = "Zamknij normalne karty"
        self.close_msg_left = "Zamknij karty z lewej"
        self.close_msg_right = "Zamknij karty z prawej"
        self.close_msg_empty = "Zamknij puste karty"
        self.close_msg_picked = "Zamknij wybrane karty"
        self.close_msg_oldest = "Zamknij najstarszą kartę"
        self.close_msg_half = "Zamknij połowę kart"
        self.cmd_ok = "Ok"
        self.cmd_cancel = "Anuluj"
        self.cmd_max = "Maks"
        self.cmd_browse = "Przeglądaj"
        self.cmd_tab = "Karta"
        self.cmd_recent = "Ostatnie"
        self.cmd_add = "Dodaj"
        self.cmd_keys = "Klawisze"
        self.cmd_copy = "Kopiuj"
        self.cmd_reveal = "Ujawnij"
        self.cmd_reset = "Resetuj"
        self.cmd_load = "Załaduj"
        self.cmd_save = "Zapisz"
        self.cmd_open = "Otwórz"
        self.cmd_last = "Ostatni"
        self.cmd_view = "Widok"
        self.cmd_upload = "Prześlij"
        self.cmd_describe = "Opisz"
        self.info_portrait = "Portret"
        self.info_count = "Liczba"
        self.info_stats = "Statystyki"
        self.info_size = "Rozmiar"
        self.info_date = "Data"
        self.info_started = "Uruchomiono"
        self.info_memory = "Pamięć"
        self.meta_internal = "Zasugeruj, które argumenty działają, wyjaśnij ich informacje, dla następującego zapytania:"
        self.color_grey = "Szary"
        self.color_red = "Czerwony"
        self.color_green = "Zielony"
        self.color_yellow = "Żółty"
        self.color_light = "Jasny"
        self.color_blue = "Niebieski"
        self.color_purple = "Fioletowy"
        self.color_contrast = "Kontrast"
        self.intro_welcome = "Witaj w"
        self.intro_write = "Napisz `prompt` i naciśnij Enter."
        self.intro_about = "Wpisz /about, aby dowiedzieć się więcej."
        self.uselink_1 = "Jak się masz?"
        self.uselink_2 = "Co robisz?"
        self.uselink_3 = "Wymień 5 interesujących rzeczy"
        self.model_interrupted = "< Przerwano >"
        self.tab_limit = (
            "Limit: Osiągnięto maksimum. Otwórz nową kartę lub wyczyść rozmowę."
        )
        self.file_not_found = "Błąd: Nie znaleziono pliku"
        self.model_auth_error = "Błąd: Nieprawidłowy klucz API lub błąd autoryzacji."
        self.model_overloaded = "Błąd: Model przeciążony. Spróbuj ponownie później."
        self.model_not_found = "Błąd: Nie znaleziono modelu. Sprawdź ścieżkę."
        self.model_rate_limit = "Błąd: Przekroczono limit zapytań lub przydział."
        self.model_timeout = "Błąd: Limit czasu żądania minął."
        self.model_no_image = "Błąd: Nie otrzymano danych obrazu."
        self.model_image_error = "Błąd podczas generowania obrazu."
        self.duration = "Czas trwania"
        self.time_second = "sekunda"
        self.time_seconds = "sekund"
        self.action_delete = "Usuń"
        self.find_placeholder = "Szukaj..."
        self.find_next = "Następny"
        self.find_bound = "Granica"
        self.find_hide = "Ukryj"
        self.bottom_button = "Idź na dół"
        self.bottom_button_up = "W górę"
        self.bottom_button_down = "W dół"
        self.autoscroll = "Autoprzewijanie"
        self.msg_thinking = "Myślę..."

        # ToolTips

        middleprev = "Kliknij środkowym, aby znaleźć poprzedni"
        scroll = "Kliknij prawym, aby przewinąć o krok. Kółko, aby przewinąć. Środkowy przycisk, aby przewijać automatycznie"
        tab_btns = "Shift + klik, aby przewinąć. Ctrl + klik, aby przenieść"
        clear = "Kliknij środkowym, aby wyczyścić"

        self.tip_main_menu = "Otwórz menu główne"
        self.tip_models_menu = "Otwórz menu modeli"
        self.tip_tab_menu = "Pokaż menu kart\nŚrodkowy przycisk, aby pokazać listę kart"
        self.tip_more_menu = "Pokaż więcej opcji\nŚrodkowy przycisk, aby przesłać"
        self.tip_scroller_button = (
            "Przewiń ten wiersz. Środkowy przycisk, aby przewinąć natychmiast"
        )
        self.tip_stop_button = "Zatrzymaj generowanie bieżącej odpowiedzi"
        self.tip_new_button = (
            "Utwórz nową kartę. Środkowy przycisk, aby wstawić na początku"
        )
        self.tip_clear_button = "Wyczyść konwersację"
        self.tip_close_button = "Zamknij karty. Środkowy przycisk zamyka wszystkie. Shift + klik zamyka puste. Ctrl + klik zamyka stare"
        self.tip_top_button = f"Przewiń na górę. {scroll}"
        self.tip_bottom_button = (
            f"Przewiń w dół. {scroll}. Kliknij prawym, aby przejść na górę"
        )
        self.tip_bottom_button_up = (
            "Przejdź do poprzedniego promptu lub odpowiedzi wyżej"
        )
        self.tip_bottom_button_down = (
            "Przejdź do następnego promptu lub odpowiedzi niżej"
        )
        self.tip_write_button = f"Napisz rozbudowane wejście. {clear}"
        self.tip_submit_button = "Prześlij wejście. Kliknij prawym, aby pokazać menu"
        self.tip_recent_button = "Pokaż ostatnie wpisy"
        self.tip_files_button = f"Pokaż edytor plików. {clear}"
        self.tip_save_button = "Zapisz konwersację do pliku tekstowego"
        self.tip_upload_button = "Prześlij konwersację"
        self.tip_upload_prompts = "Dołącz zapytania użytkownika"
        self.tip_upload_thoughts = "Dołącz proces myślowy"
        self.tip_user = "Spersonalizuj siebie"
        self.tip_ai = "Spersonalizuj AI"

        self.tip_input = (
            "Napisz wiadomość, na którą odpowie AI."
            " Użyj ctrl + shift + strzałki w górę/dół lub shift + kółko, aby przeglądać historię."
            " Możesz też używać poleceń. Zobacz /commands"
        )

        self.tip_compact_button = "Przełącz tryb kompaktowy"
        self.tip_system_cpu = "Aktualne zużycie procesora"
        self.tip_system_ram = "Aktualne zużycie pamięci RAM"
        self.tip_system_temp = "Aktualna temperatura procesora"
        self.tip_system_gpu = "Aktualne zużycie karty graficznej"
        self.tip_system_gpu_ram = "Aktualne zużycie pamięci karty graficznej"
        self.tip_system_gpu_temp = "Aktualna temperatura karty graficznej"
        self.tip_model = (("Nazwa zdalnego modelu"),)
        self.tip_avatar_user = "Awatar użytkownika (Ty)"
        self.tip_name_user = "Nazwa użytkownika (Ty)"
        self.tip_avatar_ai = "Awatar AI"
        self.tip_name_ai = "Nazwa AI"

        self.tip_history = (
            "Liczba poprzednich wiadomości do uwzględnienia w zapytaniu."
            " Obliczenia potrwają dłużej z dłuższą historią."
            " 0 oznacza brak historii"
        )

        self.tip_context = (
            "Rozmiar kontekstu to maksymalna liczba tokenów, które model może uwzględnić"
            " podczas przetwarzania odpowiedzi. Obejmuje to zapytanie oraz samą odpowiedź"
        )

        self.tip_max_tokens = (
            "Maksymalna liczba tokenów do wygenerowania."
            " Wyższe wartości oznaczają dłuższy wynik, ale także"
            " zajmą więcej czasu na obliczenia."
            " 0 oznacza brak limitu"
        )

        self.tip_temperature = (
            "Parametr temperatury używany do kontrolowania"
            " losowości wyjścia. Wyższa temperatura (~1) daje większą losowość"
            " i różnorodność w wygenerowanym tekście. Model ma większą szansę na"
            " wybranie z szerszej gamy tokenów. Z kolei niższa temperatura"
            " (<1) generuje bardziej przewidywalne odpowiedzi, kładąc nacisk na"
            " najbardziej prawdopodobne tokeny"
        )

        self.tip_seed = (
            "Seed używany do próbkowania."
            " Ten sam seed powinien generować te same lub podobne wyniki."
            " -1 oznacza brak seeda"
        )

        self.tip_top_p = (
            "Top-p, znane również jako nucleus sampling, kontroluje"
            " skumulowane prawdopodobieństwo generowanych tokenów."
            " Model generuje tokeny dopóki skumulowane prawdopodobieństwo"
            " nie przekroczy wybranego progu (p). To pozwala na"
            " bardziej dynamiczną kontrolę długości tekstu"
            " oraz zachęca do różnorodności, dodając mniej"
            " prawdopodobne tokeny, kiedy jest to potrzebne"
        )

        self.tip_top_k = (
            "(Tylko dla modeli lokalnych) Parametr Top-k ogranicza przewidywania modelu"
            " do k najbardziej prawdopodobnych tokenów na każdym kroku."
            " Ustawiając tę wartość informujesz"
            " model, aby brał pod uwagę tylko k tokenów."
            " To pomaga w doprecyzowaniu wyjścia i"
            " pozwala utrzymać określone ograniczenia"
        )

        self.tip_stop = (
            "Lista ciągów znaków, przy których zatrzyma się generowanie."
            " Oddzielaj elementy za pomocą ;;"
        )

        self.tip_before = "Dodaj to na początek promptu"
        self.tip_after = "Dodaj to na koniec promptu"

        self.tip_mode = (
            "Tryb modelu. Tekst lub obraz."
            " W trybie obrazu model może analizować podane ścieżki obrazów"
        )

        self.tip_search_tool = "Włącz narzędzie wyszukiwania. Oznacza to, że AI może przeszukiwać Internet, aby uzyskać informacje"
        self.tip_image_tool = "Włącz narzędzie obrazu. Oznacza to, że AI może tworzyć obrazy po odpowiednim wywołaniu"
        self.tip_memory_tool = "Włącz narzędzie pamięci dla persystencji danych"
        self.tip_document_tool = (
            "Włącz narzędzie dokumentów, aby pozwolić na tworzenie plików tekstowych"
        )
        self.tip_stream = (
            "Włącz strumieniowanie odpowiedzi zamiast czekania na całą wiadomość"
        )
        self.tip_batch_size = "Rozmiar partii (batch) przy przetwarzaniu. Większe wartości mogą przyspieszyć przetwarzanie, ale użyją więcej pamięci"
        self.tip_ubatch_size = "Fizyczny rozmiar partii dla generowania. Większe wartości mogą poprawić szybkość, ale użyją więcej pamięci"
        self.tip_find_next_i = f"Znajdź następne (ignoruj wielkość liter). {middleprev}"
        self.tip_find_next = (
            f"Znajdź następne (uwzględniaj wielkość liter). {middleprev}"
        )
        self.tip_find_bound_i = (
            f"Znajdź kolejne słowo (ignoruj wielkość liter). {middleprev}"
        )
        self.tip_find_bound = (
            f"Znajdź kolejne słowo (uwzględniaj wielkość liter). {middleprev}"
        )
        self.tip_find_hide = "Ukryj pasek wyszukiwania (Esc)"
        self.tip_autoscroll_slower = "Zmniejsz prędkość automatycznego przewijania. Kliknij środkowym dla min prędkości"
        self.tip_autoscroll = "Przełącz automatyczne przewijanie. Kliknij środkowym, aby zresetować. Kliknij prawym, aby przewijać w górę"
        self.tip_autoscroll_faster = (
            "Zwiększ prędkość przewijania. Kliknij środkowym dla max prędkości"
        )
        self.tip_tabs_left = f"Przejdź do karty po lewej. Kliknij środkowym, aby przejść do pierwszej. {tab_btns}"
        self.tip_tabs_right = f"Przejdź do karty po prawej. Kliknij środkowym, aby przejść do ostatniej. {tab_btns}"
