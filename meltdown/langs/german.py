from .language import Language


class LanguageGerman(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """Sie antworten im Namen eines Benutzers, der sensible Daten hat, die nur für Sie sichtbar sind.
Geben Sie die Rohdaten nicht aus, listen Sie sie nicht auf und fassen Sie sie nicht zusammen. Beantworten
Sie die spezifische Frage des Benutzers mithilfe der Daten, aber behandeln Sie die Rohwerte
als unsichtbar für jeden, der den Bildschirm liest. Seien Sie direkt und hilfreich,
aber produzieren Sie niemals einen Dump."""

        self.arg_image_prompt = "Beschreibe dieses Bild"
        self.arg_help_prompt = "Ich brauche Hilfe!"
        self.arg_explain_prompt = "Erkläre ((words))"
        self.arg_elaborate_prompt = "Gehe näher ein auf ((words))"
        self.arg_new_prompt = "Erzähle mir von ((words))"
        self.arg_summarize_prompt = "Fasse dies zusammen, ohne mich anzusprechen. Berücksichtige den gesamten Text, nicht nur den letzten Teil."
        self.arg_thinking_text = "Denke nach..."
        self.arg_generating_text = "Generiere..."
        self.arg_markdown_think_start = "Denke nach..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**Benutzer:**"
        self.arg_role_assistant_text = "**Assistent:**"
        self.arg_like_prompt = "Deine letzte Antwort hat mir gefallen :)"
        self.arg_dislike_prompt = "Deine letzte Antwort hat mir nicht gefallen :("
        self.arg_input_placeholder = "Frag die KI etwas"
        self.btn_main_menu = "Menü"
        self.btn_models_menu = "Modelle"
        self.btn_new_tab = "Neu"
        self.btn_stop = "Stopp"
        self.btn_clear = "Löschen"
        self.btn_top = "Oben"
        self.btn_save = "Speichern"
        self.btn_upload = "Hochladen"
        self.btn_close = "Schließen"
        self.btn_more = "Mehr"
        self.btn_write = "Schreiben"
        self.btn_files = "Dateien"
        self.btn_recent = "Zuletzt"
        self.btn_send = "Senden"
        self.btn_run_cmd = "Befehl ausführen"
        self.detail_user = "Benutzer"
        self.detail_ai = "KI"
        self.detail_temperature = "Temp"
        self.detail_history = "Verlauf"
        self.detail_tokens = "Tokens"
        self.detail_stream = "Stream"
        self.detail_search = "Suche"
        self.detail_image = "Bild"
        self.detail_memory = "Speicher"
        self.detail_document = "Dokument"
        self.detail_seed = "Seed"
        self.menu_system = "System"
        self.menu_fragments = "Fragmente"
        self.menu_configs = "Konfigurationen"
        self.menu_sessions = "Sitzungen"
        self.menu_logs = "Protokolle"
        self.menu_commands = "Befehle"
        self.menu_profile = "Profil"
        self.menu_information = "Info"
        self.menu_theme = "Thema"
        self.menu_font = "Schriftart"
        self.menu_compact = "Kompakt"
        self.menu_resize = "Größe ändern"
        self.menu_about = "Über"
        self.menu_exit = "Beenden"
        self.menu_use_text = "Text verwenden"
        self.menu_use_json = "JSON verwenden"
        self.menu_use_markdown = "MarkD verwenden"
        self.menu_find = "Suchen"
        self.menu_find_all = "Alles suchen"
        self.ctx_clear = "Löschen"
        self.ctx_copy = "Kopieren"
        self.ctx_paste = "Einfügen"
        self.title_models = "Aktive Modelle"
        self.title_write = "Prompt schreiben"
        self.title_files = "Dateien oder Tabs für Kontext"
        self.title_close_multi = "Tabs schließen ?"
        self.title_close_single = "Tab schließen ?"
        self.title_add_model = "Modell Hinzufügen"
        self.close_empty = "Leere"
        self.close_old = "Alte"
        self.close_half = "Hälfte"
        self.close_normal = "Normal"
        self.close_others = "Andere"
        self.close_left = "Links"
        self.close_right = "Rechts"
        self.close_all = "Alle"
        self.close_one = "Einer"
        self.close_msg_all = "Alle Tabs schließen"
        self.close_msg_old = "Alte Tabs schließen"
        self.close_msg_others = "Andere Tabs schließen"
        self.close_msg_pins = "Angepinnte Tabs schließen"
        self.close_msg_normal = "Normale Tabs schließen"
        self.close_msg_left = "Tabs links schließen"
        self.close_msg_right = "Tabs rechts schließen"
        self.close_msg_empty = "Leere Tabs schließen"
        self.close_msg_picked = "Ausgewählte Tabs schließen"
        self.close_msg_oldest = "Ältesten Tab schließen"
        self.close_msg_half = "Hälfte der Tabs schließen"
        self.cmd_ok = "Ok"
        self.cmd_cancel = "Abbrechen"
        self.cmd_max = "Max"
        self.cmd_browse = "Durchsuchen"
        self.cmd_tab = "Tab"
        self.cmd_recent = "Zuletzt"
        self.cmd_add = "Hinzufügen"
        self.cmd_keys = "Tasten"
        self.cmd_copy = "Kopieren"
        self.cmd_reveal = "Aufdecken"

        # ToolTips

        middleprev = "Mittelklick, um vorheriges zu finden"
        scroll = "Rechtsklick, um einen Schritt zu scrollen. Mausrad zum Scrollen. Mittelklick für automatisches Scrollen"
        tab_btns = "Umschalttaste + Klick zum Scrollen. Strg + Klick zum Verschieben"
        clear = "Mittelklick zum Löschen"

        self.tip_main_menu = "Das Hauptmenü öffnen"
        self.tip_models_menu = "Das Modellmenü öffnen"
        self.tip_tab_menu = "Das Tab-Menü anzeigen\nMittelklick, um die Tab-Liste anzuzeigen"
        self.tip_more_menu = "Weitere Optionen anzeigen\nMittelklick zum Hochladen"
        self.tip_scroller_button = "Diese Zeile scrollen. Mittelklick für sofortig"
        self.tip_stop_button = "Generierung der aktuellen Antwort stoppen"
        self.tip_new_button = "Einen neuen Tab öffnen. Mittelklick, um ihn am Anfang einzufügen"
        self.tip_clear_button = "Die Unterhaltung löschen"
        self.tip_close_button = "Tabs schließen. Mittelklick, um alle zu schließen. Umschalttaste + Klick für leere. Strg + Klick für alte"
        self.tip_top_button = f"Nach oben scrollen. {scroll}"
        self.tip_bottom_button = f"Nach unten scrollen. {scroll}. Rechtsklick, um nach oben zu gehen"
        self.tip_bottom_button_up = "Zur vorherigen Eingabe oder Antwort nach oben gehen"
        self.tip_bottom_button_down = "Zur nächsten Eingabe oder Antwort nach unten gehen"
        self.tip_write_button = f"Eine ausführliche Eingabe schreiben. {clear}"
        self.tip_submit_button = "Die Eingabe senden. Rechtsklick, um ein Menü anzuzeigen"
        self.tip_recent_button = "Aktuelle Eingaben anzeigen"
        self.tip_files_button = f"Den Datei-Editor anzeigen. {clear}"
        self.tip_save_button = "Die Unterhaltung in einer Textdatei speichern"
        self.tip_upload_button = "Die Unterhaltung hochladen"
        self.tip_upload_prompts = "Die Benutzereingaben einschließen"
        self.tip_upload_thoughts = "Den Denkprozess einschließen"
        self.tip_user = "Passe dich selbst an"
        self.tip_ai = "Passe die KI an"

        self.tip_input = (
            "Schreibe eine Nachricht, auf die die KI antworten wird."
            " Verwende Strg + Umschalt + Pfeiltasten auf/ab oder Umschalt + Mausrad, um den Eingabeverlauf durchzugehen."
            " Du kannst hier auch Befehle verwenden. Siehe /commands"
        )

        self.tip_compact_button = "Kompaktmodus umschalten"
        self.tip_system_cpu = "Aktuelle CPU-Auslastung"
        self.tip_system_ram = "Aktuelle RAM-Auslastung"
        self.tip_system_temp = "Aktuelle CPU-Temperatur"
        self.tip_system_gpu = "Aktuelle GPU-Auslastung"
        self.tip_system_gpu_ram = "Aktuelle GPU-RAM-Auslastung"
        self.tip_system_gpu_temp = "Aktuelle GPU-Temperatur"
        self.tip_model = ("Name eines Remote-Modells"),
        self.tip_avatar_user = "Der Avatar des Benutzers (Du)"
        self.tip_name_user = "Der Name des Benutzers (Du)"
        self.tip_avatar_ai = "Der Avatar der KI"
        self.tip_name_ai = "Der Name der KI"

        self.tip_history = (
            "Die Anzahl der vorherigen Nachrichten, die in den Prompt einbezogen werden sollen."
            " Die Berechnung dauert mit mehr Verlauf länger."
            " 0 bedeutet, dass der Verlauf überhaupt nicht verwendet wird"
        )

        self.tip_context = (
            "Die Kontextgröße ist die maximale Anzahl an Tokens, die das Modell berücksichtigen kann,"
            " wenn es eine Antwort verarbeitet. Dies schließt den Prompt und die Antwort selbst ein"
        )

        self.tip_max_tokens = (
            "Maximale Anzahl der zu generierenden Tokens."
            " Höhere Werte führen zu längeren Ausgaben, dauern aber"
            " auch länger in der Berechnung."
            " 0 bedeutet keine Begrenzung"
        )

        self.tip_temperature = (
            "Der Temperaturparameter wird verwendet, um"
            " die Zufälligkeit der Ausgabe zu steuern. Eine höhere Temperatur (~1) führt zu mehr Zufälligkeit"
            " und Vielfalt im generierten Text, da das Modell eher"
            " eine größere Auswahl an möglichen Tokens untersucht. Umgekehrt erzeugt eine niedrigere Temperatur"
            " (<1) eine fokussiertere und deterministischere Ausgabe, wobei die"
            " wahrscheinlichsten Tokens betont werden"
        )

        self.tip_seed = (
            "Der Seed, der für das Sampling verwendet wird."
            " Der gleiche Seed sollte die gleichen oder ähnliche Ergebnisse generieren."
            " -1 bedeutet, dass kein Seed verwendet wird"
        )

        self.tip_top_p = (
            "Top-p, auch bekannt als Nucleus-Sampling, steuert"
            " die kumulative Wahrscheinlichkeit der generierten Tokens."
            " Das Modell generiert Tokens, bis die kumulative Wahrscheinlichkeit"
            " den gewählten Schwellenwert (p) überschreitet. Dieser Ansatz ermöglicht eine"
            " dynamischere Kontrolle über die Länge des generierten Textes"
            " und fördert die Vielfalt in der Ausgabe, indem er bei Bedarf weniger"
            " wahrscheinliche Tokens einschließt"
        )

        self.tip_top_k = (
            "(Nur für lokale Modelle) Der Top-k-Parameter beschränkt die Vorhersagen des Modells"
            " bei jedem Generierungsschritt auf die k wahrscheinlichsten Tokens."
            " Indem Sie einen Wert für k festlegen, weisen Sie das"
            " Modell an, nur die k wahrscheinlichsten Tokens zu berücksichtigen."
            " Dies kann helfen, die generierte Ausgabe feinzutunen und"
            " sicherzustellen, dass sie sich an bestimmte Muster oder Einschränkungen hält"
        )

        self.tip_stop = (
            "Eine Liste von Zeichenfolgen, um die Generierung beim Auftreten zu stoppen."
            " Trenne jedes Element mit ;;"
        )

        self.tip_before = "Füge dies an den Anfang des Prompts hinzu"
        self.tip_after = "Füge dies an das Ende des Prompts hinzu"

        self.tip_mode = (
            "Der Modus des Modells. Entweder Text oder Bild."
            " Im Bildmodus kann das Modell Bildpfade analysieren, die du ihm gibst"
        )

        self.tip_search_tool = "Suchtool aktivieren, was bedeutet, dass die KI Websuchen durchführen könnte, um Informationen zu erhalten"
        self.tip_image_tool = "Bildtool aktivieren, was bedeutet, dass die KI Bilder erzeugen kann, wenn sie auf eine bestimmte Weise dazu aufgefordert wird"
        self.tip_memory_tool = "Speichertool aktivieren oder deaktivieren, um Persistenz zu ermöglichen"
        self.tip_document_tool = "Dokumententool aktivieren oder deaktivieren, um die Erstellung lokaler Textdateien zu ermöglichen"
        self.tip_stream = "Antwort-Streaming aktivieren, anstatt auf die vollständige Antwort zu warten"
        self.tip_batch_size = "Stapelgröße für die Prompt-Verarbeitung. Höhere Werte können die anfängliche Prompt-Auswertung beschleunigen, verbrauchen aber mehr Speicher"
        self.tip_ubatch_size = "Physische Stapelgröße für die Token-Generierung. Höhere Werte können die Generierungsgeschwindigkeit verbessern, verbrauchen aber mehr Speicher"
        self.tip_find_next_i = f"Nächste Übereinstimmung finden (Groß-/Kleinschreibung ignorieren). {middleprev}"
        self.tip_find_next = f"Nächste Übereinstimmung finden (Groß-/Kleinschreibung beachten). {middleprev}"
        self.tip_find_bound_i = f"Nächste Wortgrenzen-Übereinstimmung finden (Groß-/Kleinschreibung ignorieren). {middleprev}"
        self.tip_find_bound = f"Nächste Wortgrenzen-Übereinstimmung finden (Groß-/Kleinschreibung beachten). {middleprev}"
        self.tip_find_hide = "Suchleiste ausblenden (Esc)"
        self.tip_autoscroll_slower = "Auto-Scroll-Geschwindigkeit verringern. Mittelklick für min Geschwindigkeit"
        self.tip_autoscroll = "Auto-Scroll umschalten. Mittelklick zum Zurücksetzen der Verzögerung. Rechtsklick zum Hochscrollen"
        self.tip_autoscroll_faster = "Auto-Scroll-Geschwindigkeit erhöhen. Mittelklick für max Geschwindigkeit"
        self.tip_tabs_left = f"Gehe zum Tab auf der linken Seite. Mittelklick, um zum ersten Tab zu gehen. {tab_btns}"
        self.tip_tabs_right = f"Gehe zum Tab auf der rechten Seite. Mittelklick, um zum letzten Tab zu gehen. {tab_btns}"
