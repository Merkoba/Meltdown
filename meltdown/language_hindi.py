from .language import Language


class LanguageHindi(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """आप एक ऐसे उपयोगकर्ता की ओर से उत्तर दे रहे हैं जिसका संवेदनशील डेटा
केवल आपको दिखाई देता है। कच्चे डेटा को प्रिंट, सूचीबद्ध या सारांशित न करें। डेटा का
उपयोग करके उपयोगकर्ता के विशिष्ट प्रश्न का उत्तर दें, लेकिन कच्चे मानों को ऐसा मानें
जैसे वे स्क्रीन पढ़ने वाले किसी भी व्यक्ति के लिए अदृश्य हैं। सीधे और मददगार बनें,
लेकिन कभी भी डंप न बनाएं।"""

        self.arg_image_prompt = "इस छवि का वर्णन करें"
        self.arg_help_prompt = "मुझे मदद चाहिए!"
        self.arg_explain_prompt = "समझाइए: ((words))"
        self.arg_elaborate_prompt = "विस्तार से बताएं: ((words))"
        self.arg_new_prompt = "मुझे ((words)) के बारे में बताएं"
        self.arg_summarize_prompt = "इसे बिना मुझे संबोधित किए संक्षेप में बताएं। केवल अंतिम भाग को ही नहीं, बल्कि पूरे पाठ को ध्यान में रखें।"
        self.arg_thinking_text = "सोच रहा है..."
        self.arg_generating_text = "बना रहा है..."
        self.arg_markdown_think_start = "सोच रहा है..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**उपयोगकर्ता:**"
        self.arg_role_assistant_text = "**सहायक:**"
        self.arg_like_prompt = "मुझे आपका पिछला जवाब पसंद आया :)"
        self.arg_dislike_prompt = "मुझे आपका पिछला जवाब पसंद नहीं आया :("
        self.arg_input_placeholder = "AI से कुछ पूछें"
        self.btn_main_menu = "मेन्यू"
        self.btn_models_menu = "मॉडल"
        self.btn_new_tab = "नया"
        self.btn_stop = "रोकें"
        self.btn_clear = "साफ़ करें"
        self.btn_top = "शीर्ष"
        self.btn_save = "सहेजें"
        self.btn_upload = "अपलोड"
        self.btn_close = "बंद करें"
        self.btn_more = "अधिक"
        self.btn_write = "लिखें"
        self.btn_files = "फ़ाइलें"
        self.btn_recent = "हाल ही का"
        self.btn_send = "भेजें"
        self.btn_run_cmd = "कमांड चलाएँ"
        self.detail_user = "उपयोगकर्ता"
        self.detail_ai = "AI"
        self.detail_temperature = "तापमान"
        self.detail_history = "इतिहास"
        self.detail_tokens = "टोकन"
        self.detail_stream = "स्ट्रीम"
        self.detail_search = "खोज"
        self.detail_image = "छवि"
        self.detail_memory = "मेमोरी"
        self.detail_document = "दस्तावेज़"
        self.detail_seed = "सीड"
        self.menu_system = "सिस्टम"
        self.menu_fragments = "टुकड़े"
        self.menu_configs = "कॉन्फ़िगरेशन"
        self.menu_sessions = "सत्र"
        self.menu_logs = "लॉग"
        self.menu_commands = "कमांड्स"
        self.menu_profile = "प्रोफ़ाइल"
        self.menu_information = "जानकारी"
        self.menu_theme = "थीम"
        self.menu_font = "फ़ॉन्ट"
        self.menu_compact = "कॉम्पैक्ट"
        self.menu_resize = "आकार बदलें"
        self.menu_about = "बारे में"
        self.menu_exit = "बाहर निकलें"
        self.menu_use_text = "टेक्स्ट का उपयोग करें"
        self.menu_use_json = "JSON का उपयोग करें"
        self.menu_use_markdown = "MarkD का उपयोग करें"
        self.menu_find = "खोजें"
        self.menu_find_all = "सभी खोजें"
        self.ctx_clear = "साफ़ करें"
        self.ctx_copy = "कॉपी"
        self.ctx_paste = "पेस्ट"
        self.title_models = "सक्रिय मॉडल"
        self.title_write = "एक प्रॉम्प्ट लिखें"
        self.title_files = "संदर्भ के लिए फ़ाइलें या टैब"
        self.title_close_multi = "टैब बंद करें?"
        self.title_close_single = "टैब बंद करें?"
        self.title_add_model = "मॉडल जोड़ें"
        self.close_empty = "खाली"
        self.close_old = "पुराने"
        self.close_half = "आधा"
        self.close_normal = "सामान्य"
        self.close_others = "अन्य"
        self.close_left = "बाएं"
        self.close_right = "दाएं"
        self.close_all = "सभी"
        self.close_one = "एक"
        self.close_msg_all = "सभी टैब बंद करें"
        self.close_msg_old = "पुराने टैब बंद करें"
        self.close_msg_others = "अन्य टैब बंद करें"
        self.close_msg_pins = "पिन किए गए टैब बंद करें"
        self.close_msg_normal = "सामान्य टैब बंद करें"
        self.close_msg_left = "बाईं ओर के टैब बंद करें"
        self.close_msg_right = "दाईं ओर के टैब बंद करें"
        self.close_msg_empty = "खाली टैब बंद करें"
        self.close_msg_picked = "चुने गए टैब बंद करें"
        self.close_msg_oldest = "सबसे पुराना टैब बंद करें"
        self.close_msg_half = "आधे टैब बंद करें"
        self.cmd_ok = "ठीक है"
        self.cmd_cancel = "रद्द करें"
        self.cmd_max = "अधिकतम"
        self.cmd_browse = "ब्राउज़ करें"
        self.cmd_tab = "टैब"
        self.cmd_recent = "हाल का"
        self.cmd_add = "जोड़ें"
        self.cmd_keys = "कुंजियाँ"
        self.cmd_copy = "कॉपी"
        self.cmd_reveal = "प्रकट करें"

        # ToolTips

        middleprev = "पिछला खोजने के लिए मध्य क्लिक"
        scroll = "एक कदम स्क्रॉल करने के लिए राइट क्लिक। स्क्रॉल करने के लिए व्हील। ऑटोज़्क्रोल के लिए मध्य क्लिक"
        tab_btns = "स्क्रॉल करने के लिए शिफ्ट क्लिक। स्थानांतरित करने के लिए Ctrl क्लिक"
        clear = "साफ़ करने के लिए मध्य क्लिक"

        self.tip_main_menu = "मुख्य मेनू खोलें"
        self.tip_models_menu = "मॉडल मेनू खोलें"
        self.tip_tab_menu = "टैब मेनू दिखाएँ\nटैब सूची दिखाने के लिए मध्य क्लिक"
        self.tip_more_menu = "अधिक विकल्प दिखाएँ\nअपलोड करने के लिए मध्य क्लिक"
        self.tip_scroller_button = "इस पंक्ति को स्क्रॉल करें। तुरंत के लिए मध्य क्लिक"
        self.tip_stop_button = "वर्तमान प्रतिक्रिया बनाना बंद करें"
        self.tip_new_button = "एक नया टैब खोलें। शुरुआत में डालने के लिए मध्य क्लिक"
        self.tip_clear_button = "बातचीत साफ़ करें"
        self.tip_close_button = "टैब बंद करें। सभी को बंद करने के लिए मध्य क्लिक। खाली बंद करने के लिए शिफ्ट क्लिक। पुराने बंद करने के लिए Ctrl क्लिक"
        self.tip_top_button = f"शीर्ष पर स्क्रॉल करें। {scroll}"
        self.tip_bottom_button = f"नीचे स्क्रॉल करें। {scroll}। शीर्ष पर जाने के लिए राइट क्लिक"
        self.tip_bottom_button_up = "ऊपर दिए गए पिछले प्रॉम्प्ट या उत्तर पर जाएँ"
        self.tip_bottom_button_down = "नीचे दिए गए अगले प्रॉम्प्ट या उत्तर पर जाएँ"
        self.tip_write_button = f"विस्तृत इनपुट लिखें। {clear}"
        self.tip_submit_button = "इनपुट सबमिट करें। मेनू दिखाने के लिए राइट क्लिक"
        self.tip_recent_button = "हाल के इनपुट दिखाएँ"
        self.tip_files_button = f"फ़ाइल संपादक दिखाएँ। {clear}"
        self.tip_save_button = "बातचीत को टेक्स्ट फ़ाइल में सहेजें"
        self.tip_upload_button = "बातचीत अपलोड करें"
        self.tip_upload_prompts = "उपयोगकर्ता प्रॉम्प्ट शामिल करें"
        self.tip_upload_thoughts = "विचार प्रक्रिया शामिल करें"
        self.tip_user = "स्वयं को वैयक्तिकृत करें"
        self.tip_ai = "AI को वैयक्तिकृत करें"

        self.tip_input = (
            "एक संदेश लिखें जिसका AI उत्तर देगा।"
            " इनपुट इतिहास को चक्रित करने के लिए ctrl + shift + ऊपर/नीचे तीर या shift + व्हील का उपयोग करें।"
            " आप यहाँ कमांड का भी उपयोग कर सकते हैं। /commands देखें"
        )

        self.tip_compact_button = "कॉम्पैक्ट मोड चालू/बंद करें"
        self.tip_system_cpu = "वर्तमान CPU उपयोग"
        self.tip_system_ram = "वर्तमान RAM उपयोग"
        self.tip_system_temp = "वर्तमान CPU तापमान"
        self.tip_system_gpu = "वर्तमान GPU उपयोग"
        self.tip_system_gpu_ram = "वर्तमान GPU RAM उपयोग"
        self.tip_system_gpu_temp = "वर्तमान GPU तापमान"
        self.tip_model = ("दूरस्थ मॉडल का नाम"),
        self.tip_avatar_user = "उपयोगकर्ता का अवतार (आप)"
        self.tip_name_user = "उपयोगकर्ता का नाम (आप)"
        self.tip_avatar_ai = "AI का अवतार"
        self.tip_name_ai = "AI का नाम"

        self.tip_history = (
            "प्रॉम्प्ट में शामिल करने के लिए पिछले संदेशों की संख्या।"
            " अधिक इतिहास के साथ गणना में अधिक समय लगेगा।"
            " 0 का अर्थ है कि इतिहास का बिल्कुल भी उपयोग नहीं किया गया है"
        )

        self.tip_context = (
            "प्रसंग का आकार अधिकतम टोकन की संख्या है जिसे मॉडल प्रतिक्रिया संसाधित करते समय"
            " ध्यान में रख सकता है। इसमें प्रॉम्प्ट और प्रतिक्रिया स्वयं शामिल है"
        )

        self.tip_max_tokens = (
            "उत्पन्न करने के लिए टोकन की अधिकतम संख्या।"
            " उच्च मूल्यों के परिणामस्वरूप लंबा आउटपुट होगा, लेकिन"
            " गणना करने में अधिक समय भी लगेगा।"
            " 0 का मतलब कोई सीमा नहीं है"
        )

        self.tip_temperature = (
            "तापमान पैरामीटर का उपयोग आउटपुट की यादृच्छिकता को नियंत्रित करने के लिए"
            " किया जाता है। एक उच्च तापमान (~1) के परिणामस्वरूप उत्पन्न पाठ में अधिक यादृच्छिकता"
            " और विविधता होती है, क्योंकि मॉडल द्वारा संभावित टोकन की व्यापक"
            " श्रेणी का पता लगाने की अधिक संभावना होती है। इसके विपरीत, कम तापमान"
            " (<1) सबसे संभावित टोकन पर जोर देते हुए अधिक केंद्रित और"
            " नियतात्मक आउटपुट उत्पन्न करता है"
        )

        self.tip_seed = (
            "नमूनाकरण के लिए उपयोग किया जाने वाला सीड।"
            " एक ही सीड समान या समान परिणाम उत्पन्न करना चाहिए।"
            " -1 का अर्थ है कि किसी सीड का उपयोग नहीं किया जाता है"
        )

        self.tip_top_p = (
            "Top-p, जिसे न्यूक्लियस सैंपलिंग भी कहा जाता है, उत्पन्न टोकन की"
            " संचयी संभावना को नियंत्रित करता है।"
            " मॉडल तब तक टोकन उत्पन्न करता है जब तक संचयी संभावना"
            " चुनी हुई सीमा (p) से अधिक नहीं हो जाती। यह दृष्टिकोण उत्पन्न"
            " पाठ की लंबाई पर अधिक गतिशील नियंत्रण की अनुमति देता है"
            " और आवश्यकता पड़ने पर कम संभावित टोकन"
            " शामिल करके आउटपुट में विविधता को प्रोत्साहित करता है"
        )

        self.tip_top_k = (
            "(केवल स्थानीय मॉडल के लिए) Top-k पैरामीटर मॉडल की भविष्यवाणियों को"
            " पीढ़ी के प्रत्येक चरण में शीर्ष k सबसे संभावित टोकन तक सीमित करता है।"
            " k के लिए एक मान निर्धारित करके, आप मॉडल को केवल k सबसे संभावित टोकन पर"
            " विचार करने का निर्देश दे रहे हैं।"
            " यह उत्पन्न आउटपुट को फाइन-ट्यून करने में मदद कर सकता है और यह सुनिश्चित"
            " कर सकता है कि यह विशिष्ट पैटर्न या बाधाओं का पालन करता है"
        )

        self.tip_stop = (
            "मिलने पर पीढ़ी को रोकने के लिए स्ट्रिंग्स की एक सूची।"
            " प्रत्येक आइटम को ;; से अलग करें"
        )

        self.tip_before = "इसे प्रॉम्प्ट के शुरुआत में जोड़ें"
        self.tip_after = "इसे प्रॉम्प्ट के अंत में जोड़ें"

        self.tip_mode = (
            "मॉडल का मोड। पाठ या छवि।"
            " छवि मोड पर, मॉडल आपके द्वारा दिए गए छवि पथों का विश्लेषण करने में सक्षम है"
        )

        self.tip_search_tool = "खोज उपकरण सक्षम करें, जिसका अर्थ है कि जानकारी प्राप्त करने के लिए AI वेब खोज कर सकता है"
        self.tip_image_tool = "छवि उपकरण सक्षम करें, जिसका अर्थ है कि एक निश्चित तरीके से संकेत दिए जाने पर AI चित्र बना सकता है"
        self.tip_memory_tool = "स्थायित्व की अनुमति देने के लिए मेमोरी टूल को सक्षम या अक्षम करें"
        self.tip_document_tool = "स्थानीय टेक्स्ट फ़ाइलें बनाने की अनुमति देने के लिए दस्तावेज़ टूल को सक्षम या अक्षम करें"
        self.tip_stream = "पूर्ण प्रतिक्रिया की प्रतीक्षा करने के बजाय प्रतिक्रिया स्ट्रीमिंग सक्षम करें"
        self.tip_batch_size = "प्रॉम्प्ट प्रोसेसिंग के लिए बैच आकार। उच्च मान प्रारंभिक प्रॉम्प्ट मूल्यांकन को गति दे सकते हैं लेकिन अधिक मेमोरी का उपयोग करते हैं"
        self.tip_ubatch_size = "टोकन पीढ़ी के लिए भौतिक बैच आकार। उच्च मान पीढ़ी की गति में सुधार कर सकते हैं लेकिन अधिक मेमोरी का उपयोग करते हैं"
        self.tip_find_next_i = f"अगला मिलान खोजें (केस असंवेदनशील)। {middleprev}"
        self.tip_find_next = f"अगला मिलान खोजें (केस संवेदनशील)। {middleprev}"
        self.tip_find_bound_i = f"अगला शब्द-बद्ध मिलान खोजें (केस असंवेदनशील)। {middleprev}"
        self.tip_find_bound = f"अगला शब्द-बद्ध मिलान खोजें (केस संवेदनशील)। {middleprev}"
        self.tip_find_hide = "खोज पट्टी छिपाएँ (Esc)"
        self.tip_autoscroll_slower = "ऑटोस्क्रॉल गति कम करें। न्यूनतम गति के लिए मध्य क्लिक"
        self.tip_autoscroll = "ऑटोस्क्रॉल चालू/बंद करें। विलंब रीसेट करने के लिए मध्य क्लिक। ऊपर ऑटोस्क्रॉल करने के लिए राइट क्लिक"
        self.tip_autoscroll_faster = "ऑटोस्क्रॉल गति बढ़ाएँ। अधिकतम गति के लिए मध्य क्लिक"
        self.tip_tabs_left = f"बाईं ओर टैब पर जाएँ। पहले टैब पर जाने के लिए मध्य क्लिक। {tab_btns}"
        self.tip_tabs_right = f"दाईं ओर टैब पर जाएँ। अंतिम टैब पर जाने के लिए मध्य क्लिक। {tab_btns}"
