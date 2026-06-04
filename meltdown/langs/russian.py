from .language import Language


class LanguageRussian(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """Вы отвечаете от имени пользователя, у которого есть конфиденциальные данные, видимые
только вам. Не печатайте, не перечисляйте и не суммируйте необработанные данные. Ответьте
на конкретный вопрос пользователя, используя эти данные, но относитесь к необработанным значениям
как к невидимым для всех, кто читает экран. Будьте прямыми и полезными,
но никогда не выводите дамп данных."""

        self.arg_image_prompt = "Опиши это изображение"
        self.arg_help_prompt = "Мне нужна помощь!"
        self.arg_explain_prompt = "Объясни ((words))"
        self.arg_elaborate_prompt = "Подробнее о ((words))"
        self.arg_new_prompt = "Расскажи мне о ((words))"
        self.arg_summarize_prompt = "Обобщи это, не обращаясь ко мне. Учитывай весь текст, а не только последнюю часть."
        self.arg_thinking_text = "Думаю..."
        self.arg_generating_text = "Генерация..."
        self.arg_markdown_think_start = "Думаю..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**Пользователь:**"
        self.arg_role_assistant_text = "**Ассистент:**"
        self.arg_like_prompt = "Мне понравился твой последний ответ :)"
        self.arg_dislike_prompt = "Мне не понравился твой последний ответ :("
        self.arg_input_placeholder = "Спросите что-нибудь у ИИ"
        self.btn_main_menu = "Меню"
        self.btn_models_menu = "Модели"
        self.btn_new_tab = "Новая"
        self.btn_stop = "Стоп"
        self.btn_clear = "Очистить"
        self.btn_top = "Вверх"
        self.btn_save = "Сохранить"
        self.btn_upload = "Загрузить"
        self.btn_close = "Закрыть"
        self.btn_more = "Еще"
        self.btn_write = "Написать"
        self.btn_files = "Файлы"
        self.btn_recent = "Недавние"
        self.btn_send = "Отправить"
        self.btn_run_cmd = "Выполнить команду"
        self.detail_user = "Пользователь"
        self.detail_ai = "ИИ"
        self.detail_temperature = "Темп."
        self.detail_history = "История"
        self.detail_tokens = "Токены"
        self.detail_stream = "Поток"
        self.detail_search = "Поиск"
        self.detail_image = "Изображение"
        self.detail_memory = "Память"
        self.detail_document = "Документ"
        self.detail_seed = "Сид"
        self.menu_system = "Система"
        self.menu_fragments = "Фрагменты"
        self.menu_configs = "Настройки"
        self.menu_sessions = "Сессии"
        self.menu_logs = "Журналы"
        self.menu_commands = "Команды"
        self.menu_profile = "Профиль"
        self.menu_information = "Инфо"
        self.menu_theme = "Тема"
        self.menu_font = "Шрифт"
        self.menu_compact = "Компактный"
        self.menu_resize = "Изменить размер"
        self.menu_about = "О программе"
        self.menu_exit = "Выход"
        self.menu_use_text = "Исп. Текст"
        self.menu_use_json = "Исп. JSON"
        self.menu_use_markdown = "Исп. MarkD"
        self.menu_find = "Найти"
        self.menu_find_all = "Найти все"
        self.ctx_clear = "Очистить"
        self.ctx_copy = "Копировать"
        self.ctx_paste = "Вставить"
        self.title_models = "Активные модели"
        self.title_write = "Написать промпт"
        self.title_files = "Файлы или вкладки для контекста"
        self.title_close_multi = "Закрыть вкладки?"
        self.title_close_single = "Закрыть вкладку?"
        self.title_add_model = "Добавить модель"
        self.close_empty = "Пустые"
        self.close_old = "Старые"
        self.close_half = "Половину"
        self.close_normal = "Обычные"
        self.close_others = "Остальные"
        self.close_left = "Слева"
        self.close_right = "Справа"
        self.close_all = "Все"
        self.close_one = "Одну"
        self.close_msg_all = "Закрыть все вкладки"
        self.close_msg_old = "Закрыть старые вкладки"
        self.close_msg_others = "Закрыть остальные вкладки"
        self.close_msg_pins = "Закрыть закрепленные вкладки"
        self.close_msg_normal = "Закрыть обычные вкладки"
        self.close_msg_left = "Закрыть вкладки слева"
        self.close_msg_right = "Закрыть вкладки справа"
        self.close_msg_empty = "Закрыть пустые вкладки"
        self.close_msg_picked = "Закрыть выбранные вкладки"
        self.close_msg_oldest = "Закрыть самую старую вкладку"
        self.close_msg_half = "Закрыть половину вкладок"
        self.cmd_ok = "Ок"
        self.cmd_cancel = "Отмена"
        self.cmd_max = "Макс"
        self.cmd_browse = "Обзор"
        self.cmd_tab = "Вкладка"
        self.cmd_recent = "Недавние"
        self.cmd_add = "Добавить"
        self.cmd_keys = "Клавиши"
        self.cmd_copy = "Копировать"
        self.cmd_reveal = "Показать"

        # ToolTips

        middleprev = "Средний клик для поиска предыдущего"
        scroll = "Правый клик для прокрутки на шаг. Колесико для прокрутки. Средний клик для автопрокрутки"
        tab_btns = "Shift клик для прокрутки. Ctrl клик для перемещения"
        clear = "Средний клик для очистки"

        self.tip_main_menu = "Открыть главное меню"
        self.tip_models_menu = "Открыть меню моделей"
        self.tip_tab_menu = "Показать меню вкладок\nСредний клик для показа списка вкладок"
        self.tip_more_menu = "Показать больше параметров\nСредний клик для загрузки"
        self.tip_scroller_button = "Прокрутить эту строку. Средний клик для мгновенной прокрутки"
        self.tip_stop_button = "Остановить генерацию текущего ответа"
        self.tip_new_button = "Открыть новую вкладку. Средний клик для вставки в начало"
        self.tip_clear_button = "Очистить беседу"
        self.tip_close_button = "Закрыть вкладки. Средний клик - закрыть все. Shift клик - закрыть пустые. Ctrl клик - закрыть старые"
        self.tip_top_button = f"Прокрутить вверх. {scroll}"
        self.tip_bottom_button = f"Прокрутить вниз. {scroll}. Правый клик - наверх"
        self.tip_bottom_button_up = "Перейти к предыдущему запросу или ответу выше"
        self.tip_bottom_button_down = "Перейти к следующему запросу или ответу ниже"
        self.tip_write_button = f"Написать развернутый ввод. {clear}"
        self.tip_submit_button = "Отправить ввод. Правый клик для отображения меню"
        self.tip_recent_button = "Показать недавние вводы"
        self.tip_files_button = f"Показать редактор файлов. {clear}"
        self.tip_save_button = "Сохранить беседу в текстовый файл"
        self.tip_upload_button = "Загрузить беседу в сеть"
        self.tip_upload_prompts = "Включить пользовательские запросы"
        self.tip_upload_thoughts = "Включить процесс мышления"
        self.tip_user = "Персонализировать себя"
        self.tip_ai = "Персонализировать ИИ"

        self.tip_input = (
            "Напишите сообщение, на которое ИИ ответит."
            " Используйте ctrl + shift + стрелки вверх/вниз или shift + колесико для циклического просмотра истории ввода."
            " Здесь также можно использовать команды. См. /commands"
        )

        self.tip_compact_button = "Переключить компактный режим"
        self.tip_system_cpu = "Текущая загрузка ЦП"
        self.tip_system_ram = "Текущее использование ОЗУ"
        self.tip_system_temp = "Текущая температура ЦП"
        self.tip_system_gpu = "Текущая загрузка GPU"
        self.tip_system_gpu_ram = "Текущее использование видеопамяти"
        self.tip_system_gpu_temp = "Текущая температура GPU"
        self.tip_model = ("Имя удаленной модели"),
        self.tip_avatar_user = "Аватар пользователя (Вы)"
        self.tip_name_user = "Имя пользователя (Вы)"
        self.tip_avatar_ai = "Аватар ИИ"
        self.tip_name_ai = "Имя ИИ"

        self.tip_history = (
            "Количество предыдущих сообщений для включения в промпт."
            " Вычисления займут больше времени при большей истории."
            " 0 означает, что история вообще не используется"
        )

        self.tip_context = (
            "Размер контекста - это максимальное количество токенов, которые модель может учитывать"
            " при обработке ответа. Сюда входят промпт и сам ответ"
        )

        self.tip_max_tokens = (
            "Максимальное количество токенов для генерации."
            " Более высокие значения приведут к более длинному выводу, но также"
            " потребуют больше времени для вычислений."
            " 0 означает отсутствие ограничения"
        )

        self.tip_temperature = (
            "Параметр температуры используется для контроля"
            " случайности вывода. Более высокая температура (~1) приводит к большей случайности"
            " и разнообразию в сгенерированном тексте, так как модель с большей вероятностью"
            " будет исследовать более широкий спектр возможных токенов. И наоборот, более низкая температура"
            " (<1) дает более сфокусированный и детерминированный вывод, подчеркивая"
            " наиболее вероятные токены"
        )

        self.tip_seed = (
            "Сид, используемый для выборки."
            " Тот же сид должен генерировать те же или похожие результаты."
            " -1 означает, что сид не используется"
        )

        self.tip_top_p = (
            "Top-p, также известное как nucleus sampling, контролирует"
            " кумулятивную вероятность сгенерированных токенов."
            " Модель генерирует токены до тех пор, пока кумулятивная вероятность"
            " не превысит выбранный порог (p). Этот подход позволяет более"
            " динамично управлять длиной сгенерированного текста"
            " и поощряет разнообразие вывода, включая менее"
            " вероятные токены при необходимости"
        )

        self.tip_top_k = (
            "(Только для локальных моделей) Параметр Top-k ограничивает прогнозы модели"
            " k наиболее вероятными токенами на каждом шаге"
            " генерации. Устанавливая значение k, вы указываете"
            " модели рассматривать только k наиболее вероятных токенов."
            " Это может помочь в тонкой настройке сгенерированного вывода и"
            " гарантировать, что он придерживается определенных паттернов или ограничений"
        )

        self.tip_stop = (
            "Список строк для остановки генерации при их обнаружении."
            " Разделяйте каждый элемент с помощью ;;"
        )

        self.tip_before = "Добавьте это в начало промпта"
        self.tip_after = "Добавьте это в конец промпта"

        self.tip_mode = (
            "Режим работы модели. Текст или изображение."
            " В режиме изображения модель способна анализировать пути к изображениям, которые вы ей даете"
        )

        self.tip_search_tool = "Включить инструмент поиска, что означает, что ИИ может выполнять поиск в сети для получения информации"
        self.tip_image_tool = "Включить инструмент изображения, что означает, что ИИ может создавать изображения по определенному запросу"
        self.tip_memory_tool = "Включить или отключить инструмент памяти, чтобы разрешить сохранение"
        self.tip_document_tool = "Включить или отключить инструмент документа, чтобы разрешить создание локальных текстовых файлов"
        self.tip_stream = "Включить потоковую передачу ответа вместо ожидания полного ответа"
        self.tip_batch_size = "Размер пакета для обработки промпта. Более высокие значения могут ускорить начальную оценку, но используют больше памяти"
        self.tip_ubatch_size = "Физический размер пакета для генерации токенов. Более высокие значения могут улучшить скорость генерации, но используют больше памяти"
        self.tip_find_next_i = f"Найти следующее совпадение (без учета регистра). {middleprev}"
        self.tip_find_next = f"Найти следующее совпадение (с учетом регистра). {middleprev}"
        self.tip_find_bound_i = f"Найти следующее совпадение границы слова (без учета регистра). {middleprev}"
        self.tip_find_bound = f"Найти следующее совпадение границы слова (с учетом регистра). {middleprev}"
        self.tip_find_hide = "Скрыть панель поиска (Esc)"
        self.tip_autoscroll_slower = "Уменьшить скорость автопрокрутки. Средний клик для мин скорости"
        self.tip_autoscroll = "Переключить автопрокрутку. Средний клик для сброса задержки. Правый клик для автопрокрутки вверх"
        self.tip_autoscroll_faster = "Увеличить скорость автопрокрутки. Средний клик для макс скорости"
        self.tip_tabs_left = f"Перейти на вкладку слева. Средний клик для перехода на первую вкладку. {tab_btns}"
        self.tip_tabs_right = f"Перейти на вкладку справа. Средний клик для перехода на последнюю вкладку. {tab_btns}"
