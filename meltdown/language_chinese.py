from .language import Language


class LanguageChinese(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """你正在代表一个拥有仅对你可见的敏感数据的用户进行回答。
请勿打印、列出或总结原始数据。使用这些数据回答用户的特定问题，
但要将原始值视为对任何阅读屏幕的人不可见。直接提供帮助，
但切勿生成数据转储。"""

        self.arg_image_prompt = "描述这张图片"
        self.arg_help_prompt = "我需要帮助！"
        self.arg_explain_prompt = "解释 ((words))"
        self.arg_elaborate_prompt = "详细说明 ((words))"
        self.arg_new_prompt = "告诉我关于 ((words))"
        self.arg_summarize_prompt = "总结这段内容，不要称呼我。请考虑整段文本，而不仅仅是最后一部分。"
        self.arg_thinking_text = "思考中..."
        self.arg_generating_text = "生成中..."
        self.arg_markdown_think_start = "思考中..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**用户:**"
        self.arg_role_assistant_text = "**助手:**"
        self.arg_like_prompt = "我喜欢你上一个回答 :)"
        self.arg_dislike_prompt = "我不喜欢你上一个回答 :("
        self.arg_input_placeholder = "向AI询问点什么"
        self.btn_main_menu = "菜单"
        self.btn_models_menu = "模型"
        self.btn_new_tab = "新建"
        self.btn_stop = "停止"
        self.btn_clear = "清空"
        self.btn_top = "顶部"
        self.btn_save = "保存"
        self.btn_upload = "上传"
        self.btn_close = "关闭"
        self.btn_more = "更多"
        self.btn_write = "写入"
        self.btn_files = "文件"
        self.btn_recent = "最近"
        self.btn_send = "发送"
        self.btn_run_cmd = "运行命令"
        self.detail_user = "用户"
        self.detail_ai = "AI"
        self.detail_temperature = "温度"
        self.detail_history = "历史"
        self.detail_tokens = "Tokens"
        self.detail_stream = "流式"
        self.detail_search = "搜索"
        self.detail_image = "图片"
        self.detail_memory = "记忆"
        self.detail_document = "文档"
        self.detail_seed = "种子"
        self.menu_system = "系统"
        self.menu_fragments = "片段"
        self.menu_configs = "配置"
        self.menu_sessions = "会话"
        self.menu_logs = "日志"
        self.menu_commands = "命令"
        self.menu_profile = "配置文件"
        self.menu_information = "信息"
        self.menu_theme = "主题"
        self.menu_font = "字体"
        self.menu_compact = "紧凑"
        self.menu_resize = "调整大小"
        self.menu_about = "关于"
        self.menu_exit = "退出"
        self.menu_use_text = "使用文本"
        self.menu_use_json = "使用 JSON"
        self.menu_use_markdown = "使用 MarkD"
        self.menu_find = "查找"
        self.menu_find_all = "查找全部"
        self.title_models = "活跃模型"
        self.title_write = "编写提示词"
        self.title_files = "用于上下文的文件或标签"
        self.title_close_multi = "关闭标签页？"
        self.title_close_single = "关闭标签页？"
        self.close_empty = "空标签"
        self.close_old = "旧标签"
        self.close_half = "一半"
        self.close_normal = "正常"
        self.close_others = "其他"
        self.close_left = "左侧"
        self.close_right = "右侧"
        self.close_all = "全部"
        self.close_one = "一个"
        self.close_msg_all = "关闭所有标签页"
        self.close_msg_old = "关闭旧标签页"
        self.close_msg_others = "关闭其他标签页"
        self.close_msg_pins = "关闭已固定的标签页"
        self.close_msg_normal = "关闭普通标签页"
        self.close_msg_left = "关闭左侧标签页"
        self.close_msg_right = "关闭右侧标签页"
        self.close_msg_empty = "关闭空标签页"
        self.close_msg_picked = "关闭选中的标签页"
        self.close_msg_oldest = "关闭最旧的标签页"
        self.close_msg_half = "关闭一半的标签页"
        self.cmd_ok = "确定"

        # ToolTips

        middleprev = "中键点击查找上一个"
        scroll = "右键点击滚动一步。滚轮滚动。中键点击自动滚动"
        tab_btns = "Shift点击滚动。Ctrl点击移动"
        clear = "中键点击清空"

        self.tip_main_menu = "打开主菜单"
        self.tip_models_menu = "打开模型菜单"
        self.tip_tab_menu = "显示标签页菜单\n中键点击显示标签页列表"
        self.tip_more_menu = "显示更多选项\n中键点击上传"
        self.tip_scroller_button = "滚动此行。中键点击立即滚动"
        self.tip_stop_button = "停止生成当前回复"
        self.tip_new_button = "打开新标签页。中键点击插入在最前面"
        self.tip_clear_button = "清空对话"
        self.tip_close_button = "关闭标签页。中键点击全部关闭。Shift点击关闭空标签页。Ctrl点击关闭旧标签页"
        self.tip_top_button = f"滚动到顶部。{scroll}"
        self.tip_bottom_button = f"滚动到底部。{scroll}。右键点击回到顶部"
        self.tip_bottom_button_up = "转到上方的上一个提示或回复"
        self.tip_bottom_button_down = "转到下方的下一个提示或回复"
        self.tip_write_button = f"撰写详细的输入。{clear}"
        self.tip_submit_button = "提交输入。右键点击显示菜单"
        self.tip_recent_button = "显示最近输入"
        self.tip_files_button = f"显示文件编辑器。{clear}"
        self.tip_save_button = "将对话保存到文本文件"
        self.tip_upload_button = "上传对话"
        self.tip_upload_prompts = "包含用户提示"
        self.tip_upload_thoughts = "包含思考过程"
        self.tip_user = "个性化你自己"
        self.tip_ai = "个性化AI"

        self.tip_input = (
            "写一条AI将回复的消息。"
            " 使用 ctrl + shift + 上/下方向键或 shift + 滚轮来循环输入历史。"
            " 你也可以在这里使用命令。参见 /commands"
        )

        self.tip_compact_button = "切换紧凑模式"
        self.tip_system_cpu = "当前CPU使用率"
        self.tip_system_ram = "当前RAM使用率"
        self.tip_system_temp = "当前CPU温度"
        self.tip_system_gpu = "当前GPU使用率"
        self.tip_system_gpu_ram = "当前GPU RAM使用率"
        self.tip_system_gpu_temp = "当前GPU温度"
        self.tip_model = ("远程模型的名称"),
        self.tip_avatar_user = "用户的头像 (你)"
        self.tip_name_user = "用户的名字 (你)"
        self.tip_avatar_ai = "AI的头像"
        self.tip_name_ai = "AI的名字"

        self.tip_history = (
            "提示中要包含的先前消息的数量。"
            " 包含的历史越多，计算需要的时间就越长。"
            " 0 表示完全不使用历史"
        )

        self.tip_context = (
            "上下文大小是模型在处理响应时能够考虑的"
            " 最大token数。这包括提示和响应本身"
        )

        self.tip_max_tokens = (
            "要生成的最大token数。"
            " 较高的值将导致输出更长，但同时"
            " 计算也会花费更长时间。"
            " 0 表示没有限制"
        )

        self.tip_temperature = (
            "温度参数用于控制"
            " 输出的随机性。较高的温度 (~1) 会产生更多的随机性"
            " 和生成的文本的多样性，因为模型更有可能"
            " 探索更广泛的可能token。相反，较低的温度"
            " (<1) 会产生更集中和确定性的输出，强调"
            " 最可能的token"
        )

        self.tip_seed = (
            "用于采样的种子。"
            " 相同的种子应该生成相同或相似的结果。"
            " -1 表示不使用种子"
        )

        self.tip_top_p = (
            "Top-p，也被称为核采样，控制"
            " 生成token的累积概率。"
            " 模型生成token直到累积概率"
            " 超过选择的阈值 (p)。这种方法允许对"
            " 生成文本的长度进行更动态的控制"
            " 并在必要时包含不太可能出现的"
            " token，从而鼓励输出的多样性"
        )

        self.tip_top_k = (
            "(仅针对本地模型) Top-k 参数限制模型在每一步生成时的"
            " 预测在最可能的 k 个 token 之内。"
            " 通过设置 k 的值，你指示"
            " 模型仅考虑 k 个最可能的 token。"
            " 这有助于微调生成的输出并"
            " 确保它符合特定的模式或约束"
        )

        self.tip_stop = (
            "遇到时停止生成的字符串列表。"
            " 用 ;; 分隔每个项目"
        )

        self.tip_before = "将其添加到提示的开头"
        self.tip_after = "将其添加到提示的末尾"

        self.tip_mode = (
            "模型的模式。文本或图像。"
            " 在图像模式下，模型能够分析你提供给它的图像路径"
        )

        self.tip_search_tool = "启用搜索工具，这意味着AI可能会进行网络搜索以获取信息"
        self.tip_image_tool = "启用图像工具，这意味着当以某种方式提示时，AI可以生成图像"
        self.tip_memory_tool = "启用或禁用记忆工具以允许持久化"
        self.tip_document_tool = "启用或禁用文档工具以允许创建本地文本文件"
        self.tip_stream = "启用流式响应，而不是等待完整的响应"
        self.tip_batch_size = "提示处理的批次大小。较高的值可以加快初始提示评估，但会使用更多内存"
        self.tip_ubatch_size = "token生成的物理批次大小。较高的值可以提高生成速度，但会使用更多内存"
        self.tip_find_next_i = f"查找下一个 (不区分大小写)。{middleprev}"
        self.tip_find_next = f"查找下一个 (区分大小写)。{middleprev}"
        self.tip_find_bound_i = f"查找下一个词边界匹配 (不区分大小写)。{middleprev}"
        self.tip_find_bound = f"查找下一个词边界匹配 (区分大小写)。{middleprev}"
        self.tip_find_hide = "隐藏查找栏 (Esc)"
        self.tip_autoscroll_slower = "减慢自动滚动速度。中键点击设为最小速度"
        self.tip_autoscroll = "切换自动滚动。中键点击重置延迟。右键点击向上滚动"
        self.tip_autoscroll_faster = "加快自动滚动速度。中键点击设为最大速度"
        self.tip_tabs_left = f"转到左侧标签页。中键点击转到第一个标签页。{tab_btns}"
        self.tip_tabs_right = f"转到右侧标签页。中键点击转到最后一个标签页。{tab_btns}"
