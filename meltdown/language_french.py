from .language import Language


class LanguageFrench(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """Vous répondez au nom d'un utilisateur qui a des données sensibles visibles
uniquement par vous. N'imprimez pas, ne listez pas et ne résumez pas les données brutes. Répondez
à la question spécifique de l'utilisateur en utilisant les données, mais traitez les valeurs brutes
comme invisibles pour quiconque lit l'écran. Soyez direct et utile,
mais ne produisez jamais un vidage complet."""

        self.arg_image_prompt = "Décrivez cette image"
        self.arg_help_prompt = "J'ai besoin d'aide !"
        self.arg_explain_prompt = "Expliquez ((words))"
        self.arg_elaborate_prompt = "Élaborez sur ((words))"
        self.arg_new_prompt = "Parlez-moi de ((words))"
        self.arg_summarize_prompt = "Résumez ceci, sans vous adresser à moi. Prenez en compte tout le texte, pas seulement la dernière partie."
        self.arg_thinking_text = "Réflexion..."
        self.arg_generating_text = "Génération..."
        self.arg_markdown_think_start = "Réflexion..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**Utilisateur :**"
        self.arg_role_assistant_text = "**Assistant :**"
        self.arg_like_prompt = "J'ai aimé votre dernière réponse :)"
        self.arg_dislike_prompt = "Je n'ai pas aimé votre dernière réponse :("
        self.arg_input_placeholder = "Posez une question à l'IA"
        self.btn_main_menu = "Menu"
        self.btn_models_menu = "Modèles"
        self.btn_new_tab = "Nouveau"
        self.btn_stop = "Arrêter"
        self.btn_clear = "Effacer"
        self.btn_top = "Haut"
        self.btn_save = "Sauvegarder"
        self.btn_upload = "Téléverser"
        self.btn_close = "Fermer"
        self.btn_more = "Plus"
        self.btn_write = "Écrire"
        self.btn_files = "Fichiers"
        self.btn_recent = "Récents"
        self.btn_send = "Envoyer"
        self.btn_run_cmd = "Exécuter une commande"
        self.detail_user = "Utilisateur"
        self.detail_ai = "IA"
        self.detail_temperature = "Temp"
        self.detail_history = "Historique"
        self.detail_tokens = "Jetons"
        self.detail_stream = "Flux"
        self.detail_search = "Recherche"
        self.detail_image = "Image"
        self.detail_memory = "Mémoire"
        self.detail_document = "Document"
        self.detail_seed = "Graine"
        self.menu_system = "Système"
        self.menu_fragments = "Fragments"
        self.menu_configs = "Configurations"
        self.menu_sessions = "Sessions"
        self.menu_logs = "Journaux"
        self.menu_commands = "Commandes"
        self.menu_profile = "Profil"
        self.menu_information = "Info"
        self.menu_theme = "Thème"
        self.menu_font = "Police"
        self.menu_compact = "Compact"
        self.menu_resize = "Redimensionner"
        self.menu_about = "À propos"
        self.menu_exit = "Quitter"
        self.menu_use_text = "Utiliser Texte"
        self.menu_use_json = "Utiliser JSON"
        self.menu_use_markdown = "Utiliser MarkD"
        self.menu_find = "Rechercher"
        self.menu_find_all = "Rechercher Tout"
        self.ctx_clear = "Effacer"
        self.ctx_copy = "Copier"
        self.ctx_paste = "Coller"
        self.title_models = "Modèles Actifs"
        self.title_write = "Écrire un Prompt"
        self.title_files = "Fichiers ou Onglets pour Contexte"
        self.title_close_multi = "Fermer les onglets ?"
        self.title_close_single = "Fermer l'onglet ?"
        self.title_add_model = "Ajouter un Modèle"
        self.close_empty = "Vides"
        self.close_old = "Anciens"
        self.close_half = "Moitié"
        self.close_normal = "Normal"
        self.close_others = "Autres"
        self.close_left = "Gauche"
        self.close_right = "Droite"
        self.close_all = "Tous"
        self.close_one = "Un"
        self.close_msg_all = "Fermer tous les onglets"
        self.close_msg_old = "Fermer les anciens onglets"
        self.close_msg_others = "Fermer les autres onglets"
        self.close_msg_pins = "Fermer les onglets épinglés"
        self.close_msg_normal = "Fermer les onglets normaux"
        self.close_msg_left = "Fermer les onglets à gauche"
        self.close_msg_right = "Fermer les onglets à droite"
        self.close_msg_empty = "Fermer les onglets vides"
        self.close_msg_picked = "Fermer les onglets choisis"
        self.close_msg_oldest = "Fermer le plus ancien onglet"
        self.close_msg_half = "Fermer la moitié des onglets"
        self.cmd_ok = "Ok"
        self.cmd_cancel = "Annuler"
        self.cmd_max = "Max"
        self.cmd_browse = "Parcourir"
        self.cmd_tab = "Onglet"
        self.cmd_recent = "Récent"
        self.cmd_add = "Ajouter"
        self.cmd_keys = "Touches"
        self.cmd_copy = "Copier"
        self.cmd_reveal = "Révéler"

        # ToolTips

        middleprev = "Clic central pour trouver le précédent"
        scroll = "Clic droit pour faire défiler d'un pas. Molette pour faire défiler. Clic central pour le défilement automatique"
        tab_btns = "Maj + clic pour faire défiler. Ctrl + clic pour déplacer"
        clear = "Clic central pour effacer"

        self.tip_main_menu = "Ouvrir le menu principal"
        self.tip_models_menu = "Ouvrir le menu des modèles"
        self.tip_tab_menu = "Afficher le menu des onglets\nClic central pour afficher la liste des onglets"
        self.tip_more_menu = "Afficher plus d'options\nClic central pour téléverser"
        self.tip_scroller_button = "Faire défiler cette ligne. Clic central pour un défilement instantané"
        self.tip_stop_button = "Arrêter de générer la réponse actuelle"
        self.tip_new_button = "Ouvrir un nouvel onglet. Clic central pour insérer au début"
        self.tip_clear_button = "Effacer la conversation"
        self.tip_close_button = "Fermer les onglets. Clic central pour tout fermer. Maj + clic pour fermer les vides. Ctrl + clic pour fermer les anciens"
        self.tip_top_button = f"Faire défiler vers le haut. {scroll}"
        self.tip_bottom_button = f"Faire défiler vers le bas. {scroll}. Clic droit pour aller en haut"
        self.tip_bottom_button_up = "Aller à l'invite ou à la réponse précédente ci-dessus"
        self.tip_bottom_button_down = "Aller à l'invite ou à la réponse suivante ci-dessous"
        self.tip_write_button = f"Écrire une entrée élaborée. {clear}"
        self.tip_submit_button = "Soumettre l'entrée. Clic droit pour afficher un menu"
        self.tip_recent_button = "Afficher les entrées récentes"
        self.tip_files_button = f"Afficher l'éditeur de fichiers. {clear}"
        self.tip_save_button = "Sauvegarder la conversation dans un fichier texte"
        self.tip_upload_button = "Téléverser la conversation"
        self.tip_upload_prompts = "Inclure les invites de l'utilisateur"
        self.tip_upload_thoughts = "Inclure le processus de réflexion"
        self.tip_user = "Personnalisez-vous"
        self.tip_ai = "Personnaliser l'IA"

        self.tip_input = (
            "Écrivez un message auquel l'IA répondra."
            " Utilisez ctrl + maj + flèches haut/bas ou maj + molette pour parcourir l'historique des entrées."
            " Vous pouvez également utiliser des commandes ici. Voir /commands"
        )

        self.tip_compact_button = "Basculer en mode compact"
        self.tip_system_cpu = "Utilisation actuelle du processeur"
        self.tip_system_ram = "Utilisation actuelle de la RAM"
        self.tip_system_temp = "Température actuelle du processeur"
        self.tip_system_gpu = "Utilisation actuelle du GPU"
        self.tip_system_gpu_ram = "Utilisation actuelle de la RAM du GPU"
        self.tip_system_gpu_temp = "Température actuelle du GPU"
        self.tip_model = ("Nom d'un modèle distant"),
        self.tip_avatar_user = "L'avatar de l'utilisateur (Vous)"
        self.tip_name_user = "Le nom de l'utilisateur (Vous)"
        self.tip_avatar_ai = "L'avatar de l'IA"
        self.tip_name_ai = "Le nom de l'IA"

        self.tip_history = (
            "Le nombre de messages précédents à inclure dans l'invite."
            " Le calcul prendra plus de temps avec plus d'historique."
            " 0 signifie que l'historique n'est pas utilisé du tout"
        )

        self.tip_context = (
            "La taille du contexte est le nombre maximum de jetons que le modèle peut prendre en compte"
            " lors du traitement d'une réponse. Cela inclut l'invite et la réponse elle-même"
        )

        self.tip_max_tokens = (
            "Nombre maximum de jetons à générer."
            " Des valeurs plus élevées entraîneront une sortie plus longue, mais"
            " prendront également plus de temps à calculer."
            " 0 signifie aucune limite"
        )

        self.tip_temperature = (
            "Le paramètre de température est utilisé pour contrôler"
            " le caractère aléatoire de la sortie. Une température plus élevée (~ 1) donne plus de hasard"
            " et de diversité dans le texte généré, car le modèle est plus susceptible"
            " d'explorer un plus large éventail de jetons possibles. Inversement, une température plus basse"
            " (<1) produit une sortie plus ciblée et déterministe, en mettant l'accent sur les"
            " jetons les plus probables"
        )

        self.tip_seed = (
            "La graine à utiliser pour l'échantillonnage."
            " La même graine devrait générer des résultats identiques ou similaires."
            " -1 signifie qu'aucune graine n'est utilisée"
        )

        self.tip_top_p = (
            "Top-p, également connu sous le nom d'échantillonnage de noyau, contrôle"
            " la probabilité cumulée des jetons générés."
            " Le modèle génère des jetons jusqu'à ce que la probabilité cumulée"
            " dépasse le seuil choisi (p). Cette approche permet un"
            " contrôle plus dynamique de la longueur du texte généré"
            " et encourage la diversité de la sortie en incluant des"
            " jetons moins probables lorsque nécessaire"
        )

        self.tip_top_k = (
            "(Uniquement pour les modèles locaux) Le paramètre Top-k limite les prédictions du modèle"
            " aux k jetons les plus probables à chaque étape"
            " de la génération. En définissant une valeur pour k, vous demandez"
            " au modèle de ne prendre en compte que les k jetons les plus probables."
            " Cela peut aider à affiner la sortie générée et"
            " à s'assurer qu'elle respecte des modèles ou des contraintes spécifiques"
        )

        self.tip_stop = (
            "Une liste de chaînes de caractères pour arrêter la génération lorsqu'elles sont rencontrées."
            " Séparez chaque élément par ;;"
        )

        self.tip_before = "Ajoutez ceci au début de l'invite"
        self.tip_after = "Ajoutez ceci à la fin de l'invite"

        self.tip_mode = (
            "Le mode du modèle. Soit texte, soit image."
            " En mode image, le modèle est capable d'analyser les chemins d'images que vous lui donnez"
        )

        self.tip_search_tool = "Activer l'outil de recherche, ce qui signifie que l'IA peut effectuer des recherches Web pour obtenir des informations"
        self.tip_image_tool = "Activer l'outil d'image, ce qui signifie que l'IA peut produire des images lorsqu'elle y est invitée d'une certaine manière"
        self.tip_memory_tool = "Activer ou désactiver l'outil de mémoire pour permettre la persistance"
        self.tip_document_tool = "Activer ou désactiver l'outil de document pour permettre la création de fichiers texte locaux"
        self.tip_stream = "Activer la diffusion des réponses au lieu d'attendre la réponse complète"
        self.tip_batch_size = "Taille du lot pour le traitement des invites. Des valeurs plus élevées peuvent accélérer l'évaluation initiale des invites mais utiliser plus de mémoire"
        self.tip_ubatch_size = "Taille de lot physique pour la génération de jetons. Des valeurs plus élevées peuvent améliorer la vitesse de génération mais utiliser plus de mémoire"
        self.tip_find_next_i = f"Rechercher la correspondance suivante (insensible à la casse). {middleprev}"
        self.tip_find_next = f"Rechercher la correspondance suivante (sensible à la casse). {middleprev}"
        self.tip_find_bound_i = f"Rechercher la prochaine limite de mot (insensible à la casse). {middleprev}"
        self.tip_find_bound = f"Rechercher la prochaine limite de mot (sensible à la casse). {middleprev}"
        self.tip_find_hide = "Masquer la barre de recherche (Esc)"
        self.tip_autoscroll_slower = "Diminuer la vitesse de défilement automatique. Clic central pour la vitesse min"
        self.tip_autoscroll = "Basculer le défilement automatique. Clic central pour réinitialiser le délai. Clic droit pour défiler vers le haut"
        self.tip_autoscroll_faster = "Augmenter la vitesse de défilement automatique. Clic central pour la vitesse max"
        self.tip_tabs_left = f"Aller à l'onglet de gauche. Clic central pour aller au premier onglet. {tab_btns}"
        self.tip_tabs_right = f"Aller à l'onglet de droite. Clic central pour aller au dernier onglet. {tab_btns}"
