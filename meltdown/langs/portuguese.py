from .language import Language


class LanguagePortuguese(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """Você está respondendo em nome de um usuário que possui dados sensíveis visíveis
apenas para você. Não imprima, liste ou resuma os dados brutos. Responda
à pergunta específica do usuário usando os dados, mas trate os valores brutos
como invisíveis para qualquer um lendo a tela. Seja direto e prestativo,
mas nunca produza um dump."""

        self.arg_image_prompt = "Descreva esta imagem"
        self.arg_help_prompt = "Preciso de ajuda!"
        self.arg_explain_prompt = "Explique ((words))"
        self.arg_elaborate_prompt = "Elabore sobre ((words))"
        self.arg_new_prompt = "Fale-me sobre ((words))"
        self.arg_summarize_prompt = "Resuma isso, sem se dirigir a mim. Leve em consideração o texto todo, não apenas a última parte."
        self.arg_thinking_text = "Pensando..."
        self.arg_generating_text = "Gerando..."
        self.arg_markdown_think_start = "Pensando..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**Usuário:**"
        self.arg_role_assistant_text = "**Assistente:**"
        self.arg_like_prompt = "Gostei da sua última resposta :)"
        self.arg_dislike_prompt = "Não gostei da sua última resposta :("
        self.arg_input_placeholder = "Pergunte algo à IA"
        self.btn_main_menu = "Menu"
        self.btn_models_menu = "Modelos"
        self.btn_new_tab = "Novo"
        self.btn_stop = "Parar"
        self.btn_clear = "Limpar"
        self.btn_top = "Topo"
        self.btn_save = "Salvar"
        self.btn_upload = "Upload"
        self.btn_close = "Fechar"
        self.btn_more = "Mais"
        self.btn_write = "Escrever"
        self.btn_files = "Arquivos"
        self.btn_recent = "Recentes"
        self.btn_send = "Enviar"
        self.btn_run_cmd = "Executar um comando"
        self.detail_user = "Usuário"
        self.detail_ai = "IA"
        self.detail_temperature = "Temp"
        self.detail_history = "Histórico"
        self.detail_tokens = "Tokens"
        self.detail_stream = "Stream"
        self.detail_search = "Busca"
        self.detail_image = "Imagem"
        self.detail_memory = "Memória"
        self.detail_document = "Documento"
        self.detail_seed = "Seed"
        self.menu_system = "Sistema"
        self.menu_fragments = "Fragmentos"
        self.menu_configs = "Configurações"
        self.menu_sessions = "Sessões"
        self.menu_logs = "Logs"
        self.menu_commands = "Comandos"
        self.menu_profile = "Perfil"
        self.menu_information = "Info"
        self.menu_theme = "Tema"
        self.menu_font = "Fonte"
        self.menu_compact = "Compacto"
        self.menu_resize = "Redimensionar"
        self.menu_about = "Sobre"
        self.menu_exit = "Sair"
        self.menu_use_text = "Usar Texto"
        self.menu_use_json = "Usar JSON"
        self.menu_use_markdown = "Usar MarkD"
        self.menu_find = "Buscar"
        self.menu_find_all = "Buscar Tudo"
        self.ctx_clear = "Limpar"
        self.ctx_copy = "Copiar"
        self.ctx_paste = "Colar"
        self.title_models = "Modelos Ativos"
        self.title_write = "Escrever um Prompt"
        self.title_files = "Arquivos ou Guias para Contexto"
        self.title_close_multi = "Fechar guias?"
        self.title_close_single = "Fechar guia?"
        self.title_add_model = "Adicionar Modelo"
        self.close_empty = "Vazias"
        self.close_old = "Antigas"
        self.close_half = "Metade"
        self.close_normal = "Normal"
        self.close_others = "Outras"
        self.close_left = "Esquerda"
        self.close_right = "Direita"
        self.close_all = "Todas"
        self.close_one = "Uma"
        self.close_msg_all = "Fechar todas as guias"
        self.close_msg_old = "Fechar guias antigas"
        self.close_msg_others = "Fechar outras guias"
        self.close_msg_pins = "Fechar guias fixadas"
        self.close_msg_normal = "Fechar guias normais"
        self.close_msg_left = "Fechar guias à esquerda"
        self.close_msg_right = "Fechar guias à direita"
        self.close_msg_empty = "Fechar guias vazias"
        self.close_msg_picked = "Fechar guias escolhidas"
        self.close_msg_oldest = "Fechar a guia mais antiga"
        self.close_msg_half = "Fechar metade das guias"
        self.cmd_ok = "Ok"
        self.cmd_cancel = "Cancelar"
        self.cmd_max = "Máx"
        self.cmd_browse = "Procurar"
        self.cmd_tab = "Aba"
        self.cmd_recent = "Recente"
        self.cmd_add = "Adicionar"
        self.cmd_keys = "Teclas"
        self.cmd_copy = "Copiar"
        self.cmd_reveal = "Revelar"

        # ToolTips

        middleprev = "Clique do meio para encontrar anterior"
        scroll = "Clique direito para rolar um passo. Roda para rolar. Clique do meio para rolagem automática"
        tab_btns = "Shift clique para rolar. Ctrl clique para mover"
        clear = "Clique do meio para limpar"

        self.tip_main_menu = "Abra o menu principal"
        self.tip_models_menu = "Abra o menu de modelos"
        self.tip_tab_menu = "Mostre o menu de guias\nClique do meio para mostrar a lista de guias"
        self.tip_more_menu = "Mostre mais opções\nClique do meio para fazer upload"
        self.tip_scroller_button = "Role esta linha. Clique do meio para instantâneo"
        self.tip_stop_button = "Pare de gerar a resposta atual"
        self.tip_new_button = "Abra uma nova guia. Clique do meio para inserir no início"
        self.tip_clear_button = "Limpar a conversa"
        self.tip_close_button = "Fechar guias. Clique do meio para fechar todas. Shift clique para fechar vazias. Ctrl clique para fechar antigas"
        self.tip_top_button = f"Rolar para o topo. {scroll}"
        self.tip_bottom_button = f"Rolar para baixo. {scroll}. Clique direito para ir ao topo"
        self.tip_bottom_button_up = "Vá para o próximo prompt ou resposta acima"
        self.tip_bottom_button_down = "Vá para o próximo prompt ou resposta abaixo"
        self.tip_write_button = f"Escreva uma entrada elaborada. {clear}"
        self.tip_submit_button = "Envie a entrada. Clique direito para mostrar um menu"
        self.tip_recent_button = "Mostrar entradas recentes"
        self.tip_files_button = f"Mostrar o editor de arquivos. {clear}"
        self.tip_save_button = "Salvar a conversa em um arquivo de texto"
        self.tip_upload_button = "Fazer upload da conversa"
        self.tip_upload_prompts = "Incluir os prompts do usuário"
        self.tip_upload_thoughts = "Incluir o processo de pensamento"
        self.tip_user = "Personalize a si mesmo"
        self.tip_ai = "Personalize a IA"

        self.tip_input = (
            "Escreva uma mensagem à qual a IA responderá."
            " Use ctrl + shift + setas para cima/baixo ou shift + roda para ciclar o histórico de entradas."
            " Você também pode usar comandos aqui. Veja /commands"
        )

        self.tip_compact_button = "Alternar modo compacto"
        self.tip_system_cpu = "Uso atual da CPU"
        self.tip_system_ram = "Uso atual da RAM"
        self.tip_system_temp = "Temperatura atual da CPU"
        self.tip_system_gpu = "Uso atual da GPU"
        self.tip_system_gpu_ram = "Uso atual da RAM da GPU"
        self.tip_system_gpu_temp = "Temperatura atual da GPU"
        self.tip_model = ("Nome de um modelo remoto"),
        self.tip_avatar_user = "O avatar do usuário (Você)"
        self.tip_name_user = "O nome do usuário (Você)"
        self.tip_avatar_ai = "O avatar da IA"
        self.tip_name_ai = "O nome da IA"

        self.tip_history = (
            "O número de mensagens anteriores a incluir no prompt."
            " O cálculo demorará mais com mais histórico."
            " 0 significa que o histórico não é usado"
        )

        self.tip_context = (
            "O tamanho do contexto é o número máximo de tokens que o modelo pode contabilizar"
            " ao processar uma resposta. Isso inclui o prompt e a própria resposta"
        )

        self.tip_max_tokens = (
            "Número máximo de tokens para gerar."
            " Valores mais altos resultarão em saídas mais longas, mas"
            " também demorarão mais para calcular."
            " 0 significa sem limite"
        )

        self.tip_temperature = (
            "O parâmetro de temperatura é usado para controlar"
            " a aleatoriedade da saída. Uma temperatura mais alta (~1) resulta em mais aleatoriedade"
            " e diversidade no texto gerado, pois o modelo tem maior probabilidade de"
            " explorar uma gama maior de tokens possíveis. Por outro lado, uma temperatura mais baixa"
            " (<1) produz uma saída mais focada e determinística, enfatizando os"
            " tokens mais prováveis"
        )

        self.tip_seed = (
            "O seed para usar para amostragem."
            " O mesmo seed deve gerar resultados iguais ou semelhantes."
            " -1 significa que nenhum seed é usado"
        )

        self.tip_top_p = (
            "Top-p, também conhecido como nucleus sampling, controla"
            " a probabilidade cumulativa dos tokens gerados."
            " O modelo gera tokens até que a probabilidade cumulativa"
            " exceda o limite escolhido (p). Essa abordagem permite um"
            " controle mais dinâmico sobre o tamanho do texto gerado"
            " e incentiva a diversidade na saída incluindo tokens menos"
            " prováveis quando necessário"
        )

        self.tip_top_k = (
            "(Apenas para modelos locais) O parâmetro Top-k limita as previsões do modelo"
            " aos k tokens mais prováveis em cada etapa"
            " da geração. Ao definir um valor para k, você está instruindo"
            " o modelo a considerar apenas os k tokens mais prováveis."
            " Isso pode ajudar no ajuste fino da saída gerada e"
            " garantir que ela cumpra padrões ou restrições específicos"
        )

        self.tip_stop = (
            "Uma lista de strings para parar a geração quando encontradas."
            " Separe cada item com ;;"
        )

        self.tip_before = "Adicione isso ao início do prompt"
        self.tip_after = "Adicione isso ao fim do prompt"

        self.tip_mode = (
            "O modo do modelo. Seja texto ou imagem."
            " No modo imagem, o modelo é capaz de analisar os caminhos de imagem que você fornece"
        )

        self.tip_search_tool = "Ativar a ferramenta de busca, o que significa que a IA pode fazer buscas na web para obter informações"
        self.tip_image_tool = "Ativar a ferramenta de imagem, o que significa que a IA pode produzir imagens quando solicitada de uma certa forma"
        self.tip_memory_tool = "Ativar ou desativar a ferramenta de memória para permitir persistência"
        self.tip_document_tool = "Ativar ou desativar a ferramenta de documento para permitir a criação de arquivos de texto locais"
        self.tip_stream = "Ativar o streaming de resposta em vez de aguardar a resposta completa"
        self.tip_batch_size = "Tamanho do lote para o processamento de prompts. Valores mais altos podem acelerar a avaliação inicial mas usar mais memória"
        self.tip_ubatch_size = "Tamanho de lote físico para geração de tokens. Valores mais altos podem melhorar a velocidade de geração mas usar mais memória"
        self.tip_find_next_i = f"Encontrar próxima correspondência (ignorar maiúsculas/minúsculas). {middleprev}"
        self.tip_find_next = f"Encontrar próxima correspondência (diferenciar maiúsculas/minúsculas). {middleprev}"
        self.tip_find_bound_i = f"Encontrar próximo limite de palavra (ignorar maiúsculas/minúsculas). {middleprev}"
        self.tip_find_bound = f"Encontrar próximo limite de palavra (diferenciar maiúsculas/minúsculas). {middleprev}"
        self.tip_find_hide = "Esconder a barra de busca (Esc)"
        self.tip_autoscroll_slower = "Diminuir a velocidade de rolagem automática. Clique do meio para velocidade min"
        self.tip_autoscroll = "Alternar rolagem automática. Clique do meio para resetar atraso. Clique direito para rolar para cima"
        self.tip_autoscroll_faster = "Aumentar a velocidade de rolagem automática. Clique do meio para velocidade máx"
        self.tip_tabs_left = f"Ir para a guia da esquerda. Clique do meio para ir para a primeira guia. {tab_btns}"
        self.tip_tabs_right = f"Ir para a guia da direita. Clique do meio para ir para a última guia. {tab_btns}"
