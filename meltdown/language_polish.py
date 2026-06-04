from .language import Language


class LanguagePolish(Language):
    def __init__(self) -> None:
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

        # ToolTips

        middleprev = "Kliknij środkowym, aby znaleźć poprzedni"
        scroll = "Kliknij prawym, aby przewinąć o krok. Kółko, aby przewinąć. Środkowy przycisk, aby przewijać automatycznie"
        tab_btns = "Shift + klik, aby przewinąć. Ctrl + klik, aby przenieść"
        clear = "Kliknij środkowym, aby wyczyścić"

        self.tip_main_menu = "Otwórz menu główne"
        self.tip_models_menu = "Otwórz menu modeli"
        self.tip_tab_menu = "Pokaż menu kart\nŚrodkowy przycisk, aby pokazać listę kart"
        self.tip_more_menu = "Pokaż więcej opcji\nŚrodkowy przycisk, aby przesłać"
        self.tip_scroller_button = "Przewiń ten wiersz. Środkowy przycisk, aby przewinąć natychmiast"
        self.tip_stop_button = "Zatrzymaj generowanie bieżącej odpowiedzi"
        self.tip_new_button = "Utwórz nową kartę. Środkowy przycisk, aby wstawić na początku"
        self.tip_clear_button = "Wyczyść konwersację"
        self.tip_close_button = "Zamknij karty. Środkowy przycisk zamyka wszystkie. Shift + klik zamyka puste. Ctrl + klik zamyka stare"
        self.tip_top_button = f"Przewiń na górę. {scroll}"
        self.tip_bottom_button = f"Przewiń w dół. {scroll}. Kliknij prawym, aby przejść na górę"
        self.tip_bottom_button_up = "Przejdź do poprzedniego promptu lub odpowiedzi wyżej"
        self.tip_bottom_button_down = "Przejdź do następnego promptu lub odpowiedzi niżej"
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
        self.tip_model = ("Nazwa zdalnego modelu"),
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
        self.tip_document_tool = "Włącz narzędzie dokumentów, aby pozwolić na tworzenie plików tekstowych"
        self.tip_stream = "Włącz strumieniowanie odpowiedzi zamiast czekania na całą wiadomość"
        self.tip_batch_size = "Rozmiar partii (batch) przy przetwarzaniu. Większe wartości mogą przyspieszyć przetwarzanie, ale użyją więcej pamięci"
        self.tip_ubatch_size = "Fizyczny rozmiar partii dla generowania. Większe wartości mogą poprawić szybkość, ale użyją więcej pamięci"
        self.tip_find_next_i = f"Znajdź następne (ignoruj wielkość liter). {middleprev}"
        self.tip_find_next = f"Znajdź następne (uwzględniaj wielkość liter). {middleprev}"
        self.tip_find_bound_i = f"Znajdź kolejne słowo (ignoruj wielkość liter). {middleprev}"
        self.tip_find_bound = f"Znajdź kolejne słowo (uwzględniaj wielkość liter). {middleprev}"
        self.tip_find_hide = "Ukryj pasek wyszukiwania (Esc)"
        self.tip_autoscroll_slower = "Zmniejsz prędkość automatycznego przewijania. Kliknij środkowym dla min prędkości"
        self.tip_autoscroll = "Przełącz automatyczne przewijanie. Kliknij środkowym, aby zresetować. Kliknij prawym, aby przewijać w górę"
        self.tip_autoscroll_faster = "Zwiększ prędkość przewijania. Kliknij środkowym dla max prędkości"
        self.tip_tabs_left = f"Przejdź do karty po lewej. Kliknij środkowym, aby przejść do pierwszej. {tab_btns}"
        self.tip_tabs_right = f"Przejdź do karty po prawej. Kliknij środkowym, aby przejść do ostatniej. {tab_btns}"
