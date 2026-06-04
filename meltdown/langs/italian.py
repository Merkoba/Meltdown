from .language import Language


class LanguageItalian(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """Stai rispondendo per conto di un utente che ha dati sensibili visibili
solo a te. Non stampare, elencare o riassumere i dati grezzi. Rispondi
alla domanda specifica dell'utente utilizzando i dati, ma tratta i valori grezzi
come invisibili a chiunque legga lo schermo. Sii diretto e utile,
ma non produrre mai un dump completo."""

        self.arg_image_prompt = "Descrivi questa immagine"
        self.arg_help_prompt = "Ho bisogno di aiuto!"
        self.arg_explain_prompt = "Spiega ((words))"
        self.arg_elaborate_prompt = "Elabora su ((words))"
        self.arg_new_prompt = "Parlami di ((words))"
        self.arg_summarize_prompt = "Riassumi questo, senza rivolgerti a me. Prendi in considerazione l'intero testo, non solo l'ultima parte."
        self.arg_thinking_text = "Pensando..."
        self.arg_generating_text = "Generando..."
        self.arg_markdown_think_start = "Pensando..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**Utente:**"
        self.arg_role_assistant_text = "**Assistente:**"
        self.arg_like_prompt = "Mi è piaciuta la tua ultima risposta :)"
        self.arg_dislike_prompt = "Non mi è piaciuta la tua ultima risposta :("
        self.arg_input_placeholder = "Chiedi qualcosa all'IA"
        self.btn_main_menu = "Menu"
        self.btn_models_menu = "Modelli"
        self.btn_new_tab = "Nuovo"
        self.btn_stop = "Stop"
        self.btn_clear = "Pulisci"
        self.btn_top = "Su"
        self.btn_save = "Salva"
        self.btn_upload = "Carica"
        self.btn_close = "Chiudi"
        self.btn_more = "Altro"
        self.btn_write = "Scrivi"
        self.btn_files = "File"
        self.btn_recent = "Recenti"
        self.btn_send = "Invia"
        self.btn_run_cmd = "Esegui un comando"
        self.detail_user = "Utente"
        self.detail_ai = "IA"
        self.detail_temperature = "Temp"
        self.detail_history = "Cronologia"
        self.detail_tokens = "Token"
        self.detail_stream = "Stream"
        self.detail_search = "Ricerca"
        self.detail_image = "Immagine"
        self.detail_memory = "Memoria"
        self.detail_document = "Documento"
        self.detail_seed = "Seed"
        self.menu_system = "Sistema"
        self.menu_fragments = "Frammenti"
        self.menu_configs = "Configurazioni"
        self.menu_sessions = "Sessioni"
        self.menu_logs = "Log"
        self.menu_commands = "Comandi"
        self.menu_profile = "Profilo"
        self.menu_information = "Info"
        self.menu_theme = "Tema"
        self.menu_font = "Carattere"
        self.menu_compact = "Compatto"
        self.menu_resize = "Ridimensiona"
        self.menu_about = "Informazioni"
        self.menu_exit = "Esci"
        self.menu_use_text = "Usa Testo"
        self.menu_use_json = "Usa JSON"
        self.menu_use_markdown = "Usa MarkD"
        self.menu_find = "Trova"
        self.menu_find_all = "Trova Tutti"
        self.ctx_clear = "Pulisci"
        self.ctx_copy = "Copia"
        self.ctx_paste = "Incolla"
        self.title_models = "Modelli Attivi"
        self.title_write = "Scrivi un Prompt"
        self.title_files = "File o Schede per Contesto"
        self.title_close_multi = "Chiudere le schede?"
        self.title_close_single = "Chiudere la scheda?"
        self.title_add_model = "Aggiungi Modello"
        self.close_empty = "Vuote"
        self.close_old = "Vecchie"
        self.close_half = "Metà"
        self.close_normal = "Normali"
        self.close_others = "Altre"
        self.close_left = "Sinistra"
        self.close_right = "Destra"
        self.close_all = "Tutte"
        self.close_one = "Una"
        self.close_msg_all = "Chiudi tutte le schede"
        self.close_msg_old = "Chiudi le vecchie schede"
        self.close_msg_others = "Chiudi le altre schede"
        self.close_msg_pins = "Chiudi le schede fissate"
        self.close_msg_normal = "Chiudi le schede normali"
        self.close_msg_left = "Chiudi le schede a sinistra"
        self.close_msg_right = "Chiudi le schede a destra"
        self.close_msg_empty = "Chiudi le schede vuote"
        self.close_msg_picked = "Chiudi le schede scelte"
        self.close_msg_oldest = "Chiudi la scheda più vecchia"
        self.close_msg_half = "Chiudi metà delle schede"
        self.cmd_ok = "Ok"
        self.cmd_cancel = "Annulla"
        self.cmd_max = "Max"
        self.cmd_browse = "Sfoglia"
        self.cmd_tab = "Scheda"
        self.cmd_recent = "Recente"
        self.cmd_add = "Aggiungi"
        self.cmd_keys = "Tasti"
        self.cmd_copy = "Copia"
        self.cmd_reveal = "Rivela"

        # ToolTips

        middleprev = "Clic centrale per trovare il precedente"
        scroll = "Clic destro per scorrere di un passo. Rotellina per scorrere. Clic centrale per scorrimento automatico"
        tab_btns = "Maiusc + clic per scorrere. Ctrl + clic per spostare"
        clear = "Clic centrale per pulire"

        self.tip_main_menu = "Apri il menu principale"
        self.tip_models_menu = "Apri il menu dei modelli"
        self.tip_tab_menu = "Mostra il menu delle schede\nClic centrale per mostrare l'elenco delle schede"
        self.tip_more_menu = "Mostra altre opzioni\nClic centrale per caricare"
        self.tip_scroller_button = "Scorri questa riga. Clic centrale per istantaneo"
        self.tip_stop_button = "Interrompi la generazione della risposta corrente"
        self.tip_new_button = "Apri una nuova scheda. Clic centrale per inserirla all'inizio"
        self.tip_clear_button = "Pulisci la conversazione"
        self.tip_close_button = "Chiudi schede. Clic centrale per chiuderle tutte. Maiusc + clic per chiudere quelle vuote. Ctrl + clic per chiudere le vecchie"
        self.tip_top_button = f"Scorri verso l'alto. {scroll}"
        self.tip_bottom_button = f"Scorri verso il basso. {scroll}. Clic destro per andare in cima"
        self.tip_bottom_button_up = "Vai alla richiesta o risposta precedente in alto"
        self.tip_bottom_button_down = "Vai alla richiesta o risposta successiva in basso"
        self.tip_write_button = f"Scrivi un input elaborato. {clear}"
        self.tip_submit_button = "Invia l'input. Clic destro per mostrare un menu"
        self.tip_recent_button = "Mostra input recenti"
        self.tip_files_button = f"Mostra l'editor dei file. {clear}"
        self.tip_save_button = "Salva la conversazione in un file di testo"
        self.tip_upload_button = "Carica la conversazione"
        self.tip_upload_prompts = "Includi i prompt dell'utente"
        self.tip_upload_thoughts = "Includi il processo di pensiero"
        self.tip_user = "Personalizza te stesso"
        self.tip_ai = "Personalizza l'IA"

        self.tip_input = (
            "Scrivi un messaggio a cui l'IA risponderà."
            " Usa ctrl + maiusc + frecce su/giù o maiusc + rotellina per scorrere la cronologia degli input."
            " Puoi usare anche dei comandi qui. Vedi /commands"
        )

        self.tip_compact_button = "Attiva/disattiva modalità compatta"
        self.tip_system_cpu = "Utilizzo attuale della CPU"
        self.tip_system_ram = "Utilizzo attuale della RAM"
        self.tip_system_temp = "Temperatura attuale della CPU"
        self.tip_system_gpu = "Utilizzo attuale della GPU"
        self.tip_system_gpu_ram = "Utilizzo attuale della RAM della GPU"
        self.tip_system_gpu_temp = "Temperatura attuale della GPU"
        self.tip_model = ("Nome di un modello remoto"),
        self.tip_avatar_user = "L'avatar dell'utente (Tu)"
        self.tip_name_user = "Il nome dell'utente (Tu)"
        self.tip_avatar_ai = "L'avatar dell'IA"
        self.tip_name_ai = "Il nome dell'IA"

        self.tip_history = (
            "Il numero di messaggi precedenti da includere nel prompt."
            " Il calcolo richiederà più tempo con più cronologia."
            " 0 significa che la cronologia non viene usata affatto"
        )

        self.tip_context = (
            "La dimensione del contesto è il numero massimo di token che il modello può prendere in considerazione"
            " quando elabora una risposta. Questo include il prompt e la risposta stessa"
        )

        self.tip_max_tokens = (
            "Numero massimo di token da generare."
            " Valori più alti produrranno output più lunghi, ma"
            " richiederanno anche più tempo per essere calcolati."
            " 0 significa nessun limite"
        )

        self.tip_temperature = (
            "Il parametro della temperatura viene utilizzato per controllare"
            " la casualità dell'output. Una temperatura più alta (~1) si traduce in più casualità"
            " e diversità nel testo generato, poiché il modello è più propenso a"
            " esplorare una gamma più ampia di possibili token. Viceversa, una temperatura più bassa"
            " (<1) produce un output più mirato e deterministico, enfatizzando i"
            " token più probabili"
        )

        self.tip_seed = (
            "Il seed da usare per il campionamento."
            " Lo stesso seed dovrebbe generare risultati uguali o simili."
            " -1 significa che non viene usato alcun seed"
        )

        self.tip_top_p = (
            "Top-p, noto anche come campionamento del nucleo, controlla"
            " la probabilità cumulativa dei token generati."
            " Il modello genera token finché la probabilità cumulativa"
            " supera la soglia scelta (p). Questo approccio consente un"
            " controllo più dinamico sulla lunghezza del testo generato"
            " e incoraggia la diversità nell'output includendo token meno"
            " probabili quando necessario"
        )

        self.tip_top_k = (
            "(Solo per modelli locali) Il parametro Top-k limita le previsioni del modello"
            " ai k token più probabili in ogni fase"
            " della generazione. Impostando un valore per k, si indica"
            " al modello di considerare solo i k token più probabili."
            " Questo può aiutare a mettere a punto l'output generato e"
            " garantire che aderisca a modelli o vincoli specifici"
        )

        self.tip_stop = (
            "Un elenco di stringhe per interrompere la generazione quando vengono incontrate."
            " Separa ogni elemento con ;;"
        )

        self.tip_before = "Aggiungi questo all'inizio del prompt"
        self.tip_after = "Aggiungi questo alla fine del prompt"

        self.tip_mode = (
            "La modalità del modello. Testo o immagine."
            " In modalità immagine, il modello è in grado di analizzare i percorsi delle immagini che gli fornisci"
        )

        self.tip_search_tool = "Abilita lo strumento di ricerca, il che significa che l'IA potrebbe fare ricerche sul web per ottenere informazioni"
        self.tip_image_tool = "Abilita lo strumento immagine, il che significa che l'IA può produrre immagini quando le viene richiesto in un certo modo"
        self.tip_memory_tool = "Abilita o disabilita lo strumento memoria per consentire la persistenza"
        self.tip_document_tool = "Abilita o disabilita lo strumento documento per consentire la creazione di file di testo locali"
        self.tip_stream = "Abilita lo streaming della risposta invece di attendere la risposta completa"
        self.tip_batch_size = "Dimensione del batch per l'elaborazione del prompt. Valori più alti possono accelerare la valutazione iniziale del prompt ma usano più memoria"
        self.tip_ubatch_size = "Dimensione fisica del batch per la generazione dei token. Valori più alti possono migliorare la velocità di generazione ma usano più memoria"
        self.tip_find_next_i = f"Trova la corrispondenza successiva (ignora maiuscole/minuscole). {middleprev}"
        self.tip_find_next = f"Trova la corrispondenza successiva (rispetta maiuscole/minuscole). {middleprev}"
        self.tip_find_bound_i = f"Trova la corrispondenza successiva per parola (ignora maiuscole/minuscole). {middleprev}"
        self.tip_find_bound = f"Trova la corrispondenza successiva per parola (rispetta maiuscole/minuscole). {middleprev}"
        self.tip_find_hide = "Nascondi la barra di ricerca (Esc)"
        self.tip_autoscroll_slower = "Riduci la velocità di scorrimento automatico. Clic centrale per la velocità minima"
        self.tip_autoscroll = "Attiva/disattiva scorrimento automatico. Clic centrale per ripristinare il ritardo. Clic destro per scorrere verso l'alto"
        self.tip_autoscroll_faster = "Aumenta la velocità di scorrimento automatico. Clic centrale per la velocità massima"
        self.tip_tabs_left = f"Vai alla scheda a sinistra. Clic centrale per andare alla prima scheda. {tab_btns}"
        self.tip_tabs_right = f"Vai alla scheda a destra. Clic centrale per andare all'ultima scheda. {tab_btns}"
