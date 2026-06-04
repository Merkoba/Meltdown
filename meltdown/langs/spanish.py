from .language import Language


class LanguageSpanish(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """Estás respondiendo en nombre de un usuario que tiene datos sensibles visibles
solo para ti. No imprimas, listes ni resumas los datos sin procesar. Responde
a la pregunta específica del usuario utilizando los datos, pero trata los valores
en bruto como invisibles para cualquiera que lea la pantalla. Sé directo y útil,
pero nunca produzcas un volcado."""

        self.arg_image_prompt = "Describe esta imagen"
        self.arg_help_prompt = "¡Necesito ayuda!"
        self.arg_explain_prompt = "Explica ((words))"
        self.arg_elaborate_prompt = "Profundiza en ((words))"
        self.arg_new_prompt = "Háblame sobre ((words))"
        self.arg_summarize_prompt = "Resume esto, sin dirigirte a mí. Ten en cuenta todo el texto, no solo la última parte."
        self.arg_thinking_text = "Pensando..."
        self.arg_generating_text = "Generando..."
        self.arg_markdown_think_start = "Pensando..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**Usuario:**"
        self.arg_role_assistant_text = "**Asistente:**"
        self.arg_like_prompt = "Me gustó tu última respuesta :)"
        self.arg_dislike_prompt = "No me gustó tu última respuesta :("
        self.arg_input_placeholder = "Pregúntale algo a la IA"
        self.btn_main_menu = "Menú"
        self.btn_models_menu = "Modelos"
        self.btn_new_tab = "Nuevo"
        self.btn_stop = "Detener"
        self.btn_clear = "Limpiar"
        self.btn_top = "Arriba"
        self.btn_save = "Guardar"
        self.btn_upload = "Subir"
        self.btn_close = "Cerrar"
        self.btn_more = "Más"
        self.btn_write = "Escribir"
        self.btn_files = "Archivos"
        self.btn_recent = "Recientes"
        self.btn_send = "Enviar"
        self.btn_run_cmd = "Ejecutar un comando"
        self.detail_user = "Usuario"
        self.detail_ai = "IA"
        self.detail_temperature = "Temp"
        self.detail_history = "Historial"
        self.detail_tokens = "Tokens"
        self.detail_stream = "Stream"
        self.detail_search = "Búsqueda"
        self.detail_image = "Imagen"
        self.detail_memory = "Memoria"
        self.detail_document = "Documento"
        self.detail_seed = "Semilla"
        self.menu_system = "Sistema"
        self.menu_fragments = "Fragmentos"
        self.menu_configs = "Configuraciones"
        self.menu_sessions = "Sesiones"
        self.menu_logs = "Registros"
        self.menu_commands = "Comandos"
        self.menu_profile = "Perfil"
        self.menu_information = "Info"
        self.menu_theme = "Tema"
        self.menu_font = "Fuente"
        self.menu_compact = "Compacto"
        self.menu_resize = "Redimensionar"
        self.menu_about = "Acerca de"
        self.menu_exit = "Salir"
        self.menu_use_text = "Usar Texto"
        self.menu_use_json = "Usar JSON"
        self.menu_use_markdown = "Usar MarkD"
        self.menu_find = "Buscar"
        self.menu_find_all = "Buscar Todo"
        self.ctx_clear = "Limpiar"
        self.ctx_copy = "Copiar"
        self.ctx_paste = "Pegar"
        self.title_models = "Modelos Activos"
        self.title_write = "Escribir un Prompt"
        self.title_files = "Archivos o Pestañas para Contexto"
        self.title_close_multi = "¿Cerrar pestañas?"
        self.title_close_single = "¿Cerrar pestaña?"
        self.title_add_model = "Añadir Modelo"
        self.close_empty = "Vacias"
        self.close_old = "Antiguas"
        self.close_half = "Mitad"
        self.close_normal = "Normal"
        self.close_others = "Otras"
        self.close_left = "Izquierda"
        self.close_right = "Derecha"
        self.close_all = "Todas"
        self.close_one = "Una"
        self.close_msg_all = "Cerrar todas las pestañas"
        self.close_msg_old = "Cerrar pestañas antiguas"
        self.close_msg_others = "Cerrar otras pestañas"
        self.close_msg_pins = "Cerrar pestañas fijadas"
        self.close_msg_normal = "Cerrar pestañas normales"
        self.close_msg_left = "Cerrar pestañas a la izquierda"
        self.close_msg_right = "Cerrar pestañas a la derecha"
        self.close_msg_empty = "Cerrar pestañas vacías"
        self.close_msg_picked = "Cerrar pestañas seleccionadas"
        self.close_msg_oldest = "Cerrar pestaña más antigua"
        self.close_msg_half = "Cerrar la mitad de las pestañas"
        self.cmd_ok = "Ok"
        self.cmd_cancel = "Cancelar"
        self.cmd_max = "Max"
        self.cmd_browse = "Explorar"
        self.cmd_tab = "Pestaña"
        self.cmd_recent = "Reciente"
        self.cmd_add = "Añadir"
        self.cmd_keys = "Teclas"
        self.cmd_copy = "Copiar"
        self.cmd_reveal = "Revelar"

        # ToolTips

        middleprev = "Clic central para encontrar el anterior"
        scroll = "Clic derecho para desplazarse un paso. Rueda para desplazarse. Clic central para desplazamiento automático"
        tab_btns = "Shift clic para desplazarse. Ctrl clic para mover"
        clear = "Clic central para limpiar"

        self.tip_main_menu = "Abrir el menú principal"
        self.tip_models_menu = "Abrir el menú de modelos"
        self.tip_tab_menu = "Mostrar el menú de pestañas\nClic central para mostrar la lista de pestañas"
        self.tip_more_menu = "Mostrar más opciones\nClic central para subir"
        self.tip_scroller_button = "Desplazar esta fila. Clic central para instante"
        self.tip_stop_button = "Detener la generación de la respuesta actual"
        self.tip_new_button = "Abrir una nueva pestaña. Clic central para insertar al principio"
        self.tip_clear_button = "Limpiar la conversación"
        self.tip_close_button = "Cerrar pestañas. Clic central para cerrar todas. Shift clic para cerrar vacías. Ctrl clic para cerrar antiguas"
        self.tip_top_button = f"Desplazarse hacia arriba. {scroll}"
        self.tip_bottom_button = f"Desplazarse hacia abajo. {scroll}. Clic derecho para ir arriba"
        self.tip_bottom_button_up = "Ir a la siguiente pregunta o respuesta arriba"
        self.tip_bottom_button_down = "Ir a la siguiente pregunta o respuesta abajo"
        self.tip_write_button = f"Escribir una entrada detallada. {clear}"
        self.tip_submit_button = "Enviar la entrada. Clic derecho para mostrar un menú"
        self.tip_recent_button = "Mostrar entradas recientes"
        self.tip_files_button = f"Mostrar el editor de archivos. {clear}"
        self.tip_save_button = "Guardar la conversación en un archivo de texto"
        self.tip_upload_button = "Subir la conversación"
        self.tip_upload_prompts = "Incluir las preguntas del usuario"
        self.tip_upload_thoughts = "Incluir el proceso de pensamiento"
        self.tip_user = "Personalizarte a ti mismo"
        self.tip_ai = "Personalizar a la IA"

        self.tip_input = (
            "Escribe un mensaje al que responderá la IA."
            " Usa ctrl + shift + flechas arriba/abajo o shift + rueda para recorrer el historial de entrada."
            " También puedes usar comandos aquí. Ver /commands"
        )

        self.tip_compact_button = "Alternar modo compacto"
        self.tip_system_cpu = "Uso actual de CPU"
        self.tip_system_ram = "Uso actual de RAM"
        self.tip_system_temp = "Temperatura actual de CPU"
        self.tip_system_gpu = "Uso actual de GPU"
        self.tip_system_gpu_ram = "Uso actual de RAM de GPU"
        self.tip_system_gpu_temp = "Temperatura actual de GPU"
        self.tip_model = ("Nombre de un modelo remoto"),
        self.tip_avatar_user = "El avatar del usuario (Tú)"
        self.tip_name_user = "El nombre del usuario (Tú)"
        self.tip_avatar_ai = "El avatar de la IA"
        self.tip_name_ai = "El nombre de la IA"

        self.tip_history = (
            "El número de mensajes anteriores a incluir en el prompt."
            " El cálculo tomará más tiempo con más historial."
            " 0 significa que no se usa el historial en absoluto"
        )

        self.tip_context = (
            "El tamaño del contexto es el número máximo de tokens que el modelo puede tener en cuenta"
            " al procesar una respuesta. Esto incluye el prompt y la respuesta en sí"
        )

        self.tip_max_tokens = (
            "Número máximo de tokens a generar."
            " Valores más altos resultarán en una salida más larga, pero también"
            " tomará más tiempo para calcular."
            " 0 significa sin límite"
        )

        self.tip_temperature = (
            "El parámetro de temperatura se usa para controlar"
            " la aleatoriedad de la salida. Una temperatura más alta (~1) resulta en más aleatoriedad"
            " y diversidad en el texto generado, ya que el modelo es más propenso a"
            " explorar un rango más amplio de posibles tokens. Por el contrario, una temperatura más baja"
            " (<1) produce una salida más enfocada y determinista, enfatizando los"
            " tokens más probables"
        )

        self.tip_seed = (
            "La semilla a usar para el muestreo."
            " La misma semilla debería generar resultados iguales o similares."
            " -1 significa que no se usa semilla"
        )

        self.tip_top_p = (
            "Top-p, también conocido como muestreo de núcleo, controla"
            " la probabilidad acumulativa de los tokens generados."
            " El modelo genera tokens hasta que la probabilidad acumulativa"
            " excede el umbral elegido (p). Este enfoque permite un"
            " control más dinámico sobre la longitud del texto generado"
            " y fomenta la diversidad en la salida al incluir tokens menos"
            " probables cuando es necesario"
        )

        self.tip_top_k = (
            "(Solo para modelos locales) El parámetro Top-k limita las predicciones del modelo"
            " a los k tokens más probables en cada paso"
            " de generación. Al establecer un valor para k, le estás indicando"
            " al modelo que considere solo los k tokens más probables."
            " Esto puede ayudar a refinar la salida generada y"
            " asegurar que se adhiera a patrones o restricciones específicas"
        )

        self.tip_stop = (
            "Una lista de cadenas para detener la generación cuando se encuentren."
            " Separa cada elemento con ;;"
        )

        self.tip_before = "Añade esto al principio del prompt"
        self.tip_after = "Añade esto al final del prompt"

        self.tip_mode = (
            "El modo del modelo. Ya sea texto o imagen."
            " En el modo de imagen, el modelo puede analizar las rutas de las imágenes que le des"
        )

        self.tip_search_tool = "Habilitar la herramienta de búsqueda, lo que significa que la IA podría hacer búsquedas en la web para obtener información"
        self.tip_image_tool = "Habilitar la herramienta de imagen, lo que significa que la IA puede producir imágenes cuando se le solicita de cierta manera"
        self.tip_memory_tool = "Habilitar o deshabilitar la herramienta de memoria para permitir la persistencia"
        self.tip_document_tool = "Habilitar o deshabilitar la herramienta de documento para permitir crear archivos de texto locales"
        self.tip_stream = "Habilitar la transmisión de respuestas en lugar de esperar la respuesta completa"
        self.tip_batch_size = "Tamaño del lote para el procesamiento del prompt. Valores más altos pueden acelerar la evaluación inicial del prompt pero usar más memoria"
        self.tip_ubatch_size = "Tamaño del lote físico para la generación de tokens. Valores más altos pueden mejorar la velocidad de generación pero usar más memoria"
        self.tip_find_next_i = f"Encontrar siguiente coincidencia (ignorar mayúsculas). {middleprev}"
        self.tip_find_next = f"Encontrar siguiente coincidencia (distinguir mayúsculas). {middleprev}"
        self.tip_find_bound_i = f"Encontrar siguiente límite de palabra (ignorar mayúsculas). {middleprev}"
        self.tip_find_bound = f"Encontrar siguiente límite de palabra (distinguir mayúsculas). {middleprev}"
        self.tip_find_hide = "Ocultar la barra de búsqueda (Esc)"
        self.tip_autoscroll_slower = "Disminuir la velocidad de desplazamiento automático. Clic central para velocidad mínima"
        self.tip_autoscroll = "Alternar desplazamiento automático. Clic central para restablecer el retraso. Clic derecho para desplazar arriba"
        self.tip_autoscroll_faster = "Aumentar la velocidad de desplazamiento automático. Clic central para velocidad máxima"
        self.tip_tabs_left = f"Ir a la pestaña de la izquierda. Clic central para ir a la primera pestaña. {tab_btns}"
        self.tip_tabs_right = f"Ir a la pestaña de la derecha. Clic central para ir a la última pestaña. {tab_btns}"
