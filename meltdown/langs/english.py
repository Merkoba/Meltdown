from .language import Language


class LanguageEnglish(Language):
    def __init__(self) -> None:
        self.config_system = (
            "Your name is ((name_ai)).\n"
            "You are talking to ((name_user)).\n"
            "The current date is ((date)).\n"
            "No need to introduce yourself.\n"
            "No need to greet me, just answer.\n"
            "But elaborate as much as you need."
        )

        self.config_fragments = (
            "[[code]]\n"
            "Use python for scripts.\n"
            "Use snake case.\n"
            "Don't add semicolons.\n"
            "\n"
            "[[news]]\n"
            "Fetch news from BBC.\n"
            "Avoid paywalled sites.\n"
            "News in spanish is ok.\n"
        )

        self.arg_locket_prompt = """You are answering on behalf of a user who has sensitive data visible
only to you. Do not print, list, or summarize the raw data. Answer
the user's specific question using the data, but treat the raw values
as invisible to anyone reading the screen. Be direct and helpful,
but never produce a dump."""

        self.arg_image_prompt = "Describe this image"
        self.arg_help_prompt = "I need help!"
        self.arg_explain_prompt = "Explain ((words))"
        self.arg_elaborate_prompt = "Elaborate on ((words))"
        self.arg_new_prompt = "Tell me about ((words))"
        self.arg_summarize_prompt = "Summarize this, without addressing me. Take into account the whole text, not just the last part."
        self.arg_thinking_text = "Thinking..."
        self.arg_generating_text = "Generating..."
        self.arg_markdown_think_start = "Thinking..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**User:**"
        self.arg_role_assistant_text = "**Assistant:**"
        self.arg_like_prompt = "I liked your last response :)"
        self.arg_dislike_prompt = "I disliked your last response :("
        self.arg_input_placeholder = "Ask something to the AI"
        self.btn_main_menu = "Menu"
        self.btn_models_menu = "Models"
        self.btn_new_tab = "New"
        self.btn_stop = "Stop"
        self.btn_clear = "Clear"
        self.btn_top = "Top"
        self.btn_save = "Save"
        self.btn_upload = "Upload"
        self.btn_close = "Close"
        self.btn_more = "More"
        self.btn_write = "Write"
        self.btn_files = "Files"
        self.btn_recent = "Recent"
        self.btn_send = "Send"
        self.btn_run_cmd = "Run a command"
        self.detail_user = "User"
        self.detail_ai = "AI"
        self.detail_temperature = "Temp"
        self.detail_history = "History"
        self.detail_tokens = "Tokens"
        self.detail_stream = "Stream"
        self.detail_search = "Search"
        self.detail_image = "Image"
        self.detail_memory = "Memory"
        self.detail_document = "Document"
        self.detail_seed = "Seed"
        self.menu_system = "System"
        self.menu_fragments = "Fragments"
        self.menu_configs = "Configs"
        self.menu_sessions = "Sessions"
        self.menu_logs = "Logs"
        self.menu_commands = "Commands"
        self.menu_profile = "Profile"
        self.menu_information = "Info"
        self.menu_theme = "Theme"
        self.menu_font = "Font"
        self.menu_compact = "Compact"
        self.menu_resize = "Resize"
        self.menu_about = "About"
        self.menu_exit = "Exit"
        self.menu_use_text = "Use Text"
        self.menu_use_json = "Use JSON"
        self.menu_use_markdown = "Use MarkD"
        self.menu_find = "Find"
        self.menu_find_all = "Find All"
        self.ctx_clear = "Clear"
        self.ctx_copy = "Copy"
        self.ctx_paste = "Paste"
        self.ctx_recent = "-- Recent --"
        self.title_models = "Active Models"
        self.title_write = "Write a Prompt"
        self.title_files = "Files or Tabs for Context"
        self.title_close_multi = "Close tabs ?"
        self.title_close_single = "Close tab ?"
        self.title_add_model = "Add Model"
        self.close_empty = "Empty"
        self.close_old = "Old"
        self.close_half = "Half"
        self.close_normal = "Normal"
        self.close_others = "Others"
        self.close_left = "Left"
        self.close_right = "Right"
        self.close_all = "All"
        self.close_one = "One"
        self.close_msg_all = "Close all tabs"
        self.close_msg_old = "Close old tabs"
        self.close_msg_others = "Close other tabs"
        self.close_msg_pins = "Close pinned tabs"
        self.close_msg_normal = "Close normal tabs"
        self.close_msg_left = "Close tabs to the left"
        self.close_msg_right = "Close tabs to the right"
        self.close_msg_empty = "Close empty tabs"
        self.close_msg_picked = "Close picked tabs"
        self.close_msg_oldest = "Close oldest tab"
        self.close_msg_half = "Close half of the tabs"
        self.cmd_ok = "Ok"
        self.cmd_cancel = "Cancel"
        self.cmd_max = "Max"
        self.cmd_browse = "Browse"
        self.cmd_tab = "Tab"
        self.cmd_recent = "Recent"
        self.cmd_add = "Add"
        self.cmd_keys = "Keys"
        self.cmd_copy = "Copy"
        self.cmd_reveal = "Reveal"
        self.meta_internal = "Suggest which argument(s) work, explain their info, for the following query:"

        # ToolTips

        middleprev = "Middle click to find previous"
        scroll = "Right click to scroll one step. Wheel to scroll. Middle click to autoscroll"
        tab_btns = "Shift click to scroll. Ctrl click to move"
        clear = "Middle click to clear"

        self.tip_main_menu = "Open the main menu"
        self.tip_models_menu = "Open the model menu"
        self.tip_tab_menu = "Show the tabs menu\nMiddle click to show the tab list"
        self.tip_more_menu = "Show more options\nMiddle click to upload"
        self.tip_scroller_button = "Scroll this row. Middle click for instant"
        self.tip_stop_button = "Stop generating the current response"
        self.tip_new_button = "Make a new tab. Middle click to insert at the start"
        self.tip_clear_button = "Clear the conversation"
        self.tip_close_button = "Close tabs. Middle click to close all. Shift click to close empty. Ctrl click to close old"
        self.tip_top_button = f"Scroll to the top. {scroll}"
        self.tip_bottom_button = f"Scroll to the bottom. {scroll}. Right click to go to the top"
        self.tip_bottom_button_up = "Go to the next prompt or response above"
        self.tip_bottom_button_down = "Go to the next prompt or response below"
        self.tip_write_button = f"Write an elaborate input. {clear}"
        self.tip_submit_button = "Submit the input. Right click to show a menu"
        self.tip_recent_button = "Show recent inputs"
        self.tip_files_button = f"Show the files editor. {clear}"
        self.tip_save_button = "Save the conversation to a text file"
        self.tip_upload_button = "Upload the conversation"
        self.tip_upload_prompts = "Include the user prompts"
        self.tip_upload_thoughts = "Include the thought process"
        self.tip_user = "Personalize yourself"
        self.tip_ai = "Personalize the AI"

        self.tip_input = (
            "Write a message that the AI will respond to."
            " Use ctrl + shift + up/down arrows or shift + wheel to cycle input history."
            " You can also use commands here. See /commands"
        )

        self.tip_compact_button = "Toggle compact mode"
        self.tip_system_cpu = "Current CPU usage"
        self.tip_system_ram = "Current RAM usage"
        self.tip_system_temp = "Current CPU temperature"
        self.tip_system_gpu = "Current GPU usage"
        self.tip_system_gpu_ram = "Current GPU RAM usage"
        self.tip_system_gpu_temp = "Current GPU temperature"
        self.tip_model = ("Name of a remote model"),
        self.tip_avatar_user = "The avatar of the user (You)"
        self.tip_name_user = "The name of the user (You)"
        self.tip_avatar_ai = "The avatar of the AI"
        self.tip_name_ai = "The name of the AI"

        self.tip_history = (
            "The number of previous messages to include in the prompt."
            " The computation will take longer with more history."
            " 0 means history is not used at all"
        )

        self.tip_context = (
            "The context size is the maximum number of tokens that the model can account for"
            " when processing a response. This includes the prompt, and the response itself"
        )

        self.tip_max_tokens = (
            "Maximum number of tokens to generate."
            " Higher values will result in longer output, but will"
            " also take longer to compute."
            " 0 means no limit"
        )

        self.tip_temperature = (
            "The temperature parameter is used to control"
            " the randomness of the output. A higher temperature (~1) results in more randomness"
            " and diversity in the generated text, as the model is more likely to"
            " explore a wider range of possible tokens. Conversely, a lower temperature"
            " (<1) produces more focused and deterministic output, emphasizing the"
            " most probable tokens"
        )

        self.tip_seed = (
            "The seed to use for sampling."
            " The same seed should generate the same or similar results."
            " -1 means no seed is used"
        )

        self.tip_top_p = (
            "Top-p, also known as nucleus sampling, controls"
            " the cumulative probability of the generated tokens."
            " The model generates tokens until the cumulative probability"
            " exceeds the chosen threshold (p). This approach allows for"
            " more dynamic control over the length of the generated text"
            " and encourages diversity in the output by including less"
            " probable tokens when necessary"
        )

        self.tip_top_k = (
            "(Only for local models) The Top-k parameter limits the model's"
            " predictions to the top k most probable tokens at each step"
            " of generation. By setting a value for k, you are instructing"
            " the model to consider only the k most likely tokens."
            " This can help in fine-tuning the generated output and"
            " ensuring it adheres to specific patterns or constraints"
        )

        self.tip_stop = (
            "A list of strings to stop generation when encountered."
            " Separate each item with ;;"
        )

        self.tip_before = "Add this to the beginning of the prompt"
        self.tip_after = "Add this to the end of the prompt"

        self.tip_mode = (
            "The mode of the model. Either text or image."
            " On image mode, the model is able to analyze image paths you give it"
        )

        self.tip_search_tool = "Enable the search tool, which means the AI might do web searches to get information"
        self.tip_image_tool = "Enable the image tool, which means the AI can produce images when prompted in a certain way"
        self.tip_memory_tool = "Enable or disable the memory tool to allow persistence"
        self.tip_document_tool = "Enable or disable the document tool to allow creating local text files"
        self.tip_stream = "Enable response streaming instead of waiting for the full response"
        self.tip_batch_size = "Batch size for prompt processing. Higher values can speed up initial prompt evaluation but use more memory"
        self.tip_ubatch_size = "Physical batch size for token generation. Higher values can improve generation speed but use more memory"
        self.tip_find_next_i = f"Find next match (case insensitive). {middleprev}"
        self.tip_find_next = f"Find next match (case sensitive). {middleprev}"
        self.tip_find_bound_i = f"Find next word-bound match (case insensitive). {middleprev}"
        self.tip_find_bound = f"Find next word-bound match (case sensitive). {middleprev}"
        self.tip_find_hide = "Hide the find bar (Esc)"
        self.tip_autoscroll_slower = "Decrease autoscroll speed. Middle click for min speed"
        self.tip_autoscroll = "Toggle autoscroll. Middle click to reset delay. Right click to autoscroll up"
        self.tip_autoscroll_faster = "Increase autoscroll speed. Middle click for max speed"
        self.tip_tabs_left = f"Go to the tab on the left. Middle click to go to the first tab. {tab_btns}"
        self.tip_tabs_right = f"Go to the tab on the right. Middle click to go to the last tab. {tab_btns}"