from .language import Language


class LanguageVietnamese(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """Bạn đang trả lời thay cho một người dùng có dữ liệu nhạy cảm chỉ hiển thị
với bạn. Không in, liệt kê hoặc tóm tắt dữ liệu thô. Trả lời
câu hỏi cụ thể của người dùng bằng cách sử dụng dữ liệu, nhưng hãy xử lý các giá trị thô
như thể chúng không thể nhìn thấy đối với bất kỳ ai đọc màn hình. Trực tiếp và hữu ích,
nhưng không bao giờ tạo ra một bản kết xuất (dump)."""

        self.arg_image_prompt = "Mô tả hình ảnh này"
        self.arg_help_prompt = "Tôi cần giúp đỡ!"
        self.arg_explain_prompt = "Giải thích ((words))"
        self.arg_elaborate_prompt = "Nói rõ hơn về ((words))"
        self.arg_new_prompt = "Kể cho tôi nghe về ((words))"
        self.arg_summarize_prompt = "Tóm tắt cái này, không xưng hô với tôi. Cân nhắc toàn bộ văn bản, không chỉ phần cuối."
        self.arg_thinking_text = "Đang suy nghĩ..."
        self.arg_generating_text = "Đang tạo..."
        self.arg_markdown_think_start = "Đang suy nghĩ..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**Người dùng:**"
        self.arg_role_assistant_text = "**Trợ lý:**"
        self.arg_like_prompt = "Tôi thích phản hồi cuối cùng của bạn :)"
        self.arg_dislike_prompt = "Tôi không thích phản hồi cuối cùng của bạn :("
        self.arg_input_placeholder = "Hỏi AI điều gì đó"
        self.btn_main_menu = "Menu"
        self.btn_models_menu = "Mô hình"
        self.btn_new_tab = "Mới"
        self.btn_stop = "Dừng"
        self.btn_clear = "Xóa"
        self.btn_top = "Lên đầu"
        self.btn_save = "Lưu"
        self.btn_upload = "Tải lên"
        self.btn_close = "Đóng"
        self.btn_more = "Thêm"
        self.btn_write = "Viết"
        self.btn_files = "Tệp"
        self.btn_recent = "Gần đây"
        self.btn_send = "Gửi"
        self.btn_run_cmd = "Chạy lệnh"
        self.detail_user = "Người dùng"
        self.detail_ai = "AI"
        self.detail_temperature = "Nhiệt độ"
        self.detail_history = "Lịch sử"
        self.detail_tokens = "Tokens"
        self.detail_stream = "Luồng"
        self.detail_search = "Tìm kiếm"
        self.detail_image = "Hình ảnh"
        self.detail_memory = "Bộ nhớ"
        self.detail_document = "Tài liệu"
        self.detail_seed = "Hạt giống"
        self.menu_system = "Hệ thống"
        self.menu_fragments = "Đoạn"
        self.menu_configs = "Cấu hình"
        self.menu_sessions = "Phiên"
        self.menu_logs = "Nhật ký"
        self.menu_commands = "Lệnh"
        self.menu_profile = "Hồ sơ"
        self.menu_information = "Thông tin"
        self.menu_theme = "Chủ đề"
        self.menu_font = "Phông chữ"
        self.menu_compact = "Nhỏ gọn"
        self.menu_resize = "Đổi kích thước"
        self.menu_about = "Giới thiệu"
        self.menu_exit = "Thoát"
        self.menu_use_text = "Dùng Văn bản"
        self.menu_use_json = "Dùng JSON"
        self.menu_use_markdown = "Dùng MarkD"
        self.menu_find = "Tìm"
        self.menu_find_all = "Tìm tất cả"
        self.ctx_clear = "Xóa"
        self.ctx_copy = "Sao chép"
        self.ctx_paste = "Dán"
        self.title_models = "Mô hình đang hoạt động"
        self.title_write = "Viết Lời nhắc"
        self.title_files = "Tệp hoặc Tab để làm Ngữ cảnh"
        self.title_close_multi = "Đóng các tab?"
        self.title_close_single = "Đóng tab?"
        self.title_add_model = "Thêm mô hình"
        self.close_empty = "Trống"
        self.close_old = "Cũ"
        self.close_half = "Một nửa"
        self.close_normal = "Bình thường"
        self.close_others = "Khác"
        self.close_left = "Trái"
        self.close_right = "Phải"
        self.close_all = "Tất cả"
        self.close_one = "Một"
        self.close_msg_all = "Đóng tất cả tab"
        self.close_msg_old = "Đóng tab cũ"
        self.close_msg_others = "Đóng các tab khác"
        self.close_msg_pins = "Đóng các tab đã ghim"
        self.close_msg_normal = "Đóng các tab bình thường"
        self.close_msg_left = "Đóng các tab bên trái"
        self.close_msg_right = "Đóng các tab bên phải"
        self.close_msg_empty = "Đóng các tab trống"
        self.close_msg_picked = "Đóng các tab đã chọn"
        self.close_msg_oldest = "Đóng tab cũ nhất"
        self.close_msg_half = "Đóng một nửa số tab"
        self.cmd_ok = "Ok"
        self.cmd_cancel = "Hủy"
        self.cmd_max = "Tối đa"
        self.cmd_browse = "Duyệt"
        self.cmd_tab = "Tab"
        self.cmd_recent = "Gần đây"
        self.cmd_add = "Thêm"
        self.cmd_keys = "Phím"
        self.cmd_copy = "Sao chép"
        self.cmd_reveal = "Tiết lộ"

        # ToolTips

        middleprev = "Nhấp chuột giữa để tìm cái trước"
        scroll = "Nhấp chuột phải để cuộn một bước. Cuộn chuột để cuộn. Nhấp chuột giữa để tự động cuộn"
        tab_btns = "Shift + nhấp để cuộn. Ctrl + nhấp để di chuyển"
        clear = "Nhấp chuột giữa để xóa"

        self.tip_main_menu = "Mở menu chính"
        self.tip_models_menu = "Mở menu mô hình"
        self.tip_tab_menu = "Hiển thị menu tab\nNhấp chuột giữa để hiển thị danh sách tab"
        self.tip_more_menu = "Hiển thị thêm tùy chọn\nNhấp chuột giữa để tải lên"
        self.tip_scroller_button = "Cuộn dòng này. Nhấp chuột giữa để tức thì"
        self.tip_stop_button = "Dừng tạo phản hồi hiện tại"
        self.tip_new_button = "Mở tab mới. Nhấp chuột giữa để chèn vào đầu"
        self.tip_clear_button = "Xóa cuộc trò chuyện"
        self.tip_close_button = "Đóng các tab. Nhấp chuột giữa để đóng tất cả. Shift + nhấp để đóng tab trống. Ctrl + nhấp để đóng tab cũ"
        self.tip_top_button = f"Cuộn lên trên cùng. {scroll}"
        self.tip_bottom_button = f"Cuộn xuống dưới cùng. {scroll}. Nhấp chuột phải để lên đầu"
        self.tip_bottom_button_up = "Chuyển đến lời nhắc hoặc phản hồi trước đó ở trên"
        self.tip_bottom_button_down = "Chuyển đến lời nhắc hoặc phản hồi tiếp theo ở dưới"
        self.tip_write_button = f"Viết một đầu vào chi tiết. {clear}"
        self.tip_submit_button = "Gửi đầu vào. Nhấp chuột phải để hiển thị menu"
        self.tip_recent_button = "Hiển thị các đầu vào gần đây"
        self.tip_files_button = f"Hiển thị trình chỉnh sửa tệp. {clear}"
        self.tip_save_button = "Lưu cuộc trò chuyện vào tệp văn bản"
        self.tip_upload_button = "Tải lên cuộc trò chuyện"
        self.tip_upload_prompts = "Bao gồm lời nhắc của người dùng"
        self.tip_upload_thoughts = "Bao gồm quá trình suy nghĩ"
        self.tip_user = "Cá nhân hóa bản thân"
        self.tip_ai = "Cá nhân hóa AI"

        self.tip_input = (
            "Viết tin nhắn mà AI sẽ phản hồi."
            " Sử dụng ctrl + shift + mũi tên lên/xuống hoặc shift + cuộn chuột để duyệt qua lịch sử đầu vào."
            " Bạn cũng có thể sử dụng các lệnh ở đây. Xem /commands"
        )

        self.tip_compact_button = "Chuyển đổi chế độ nhỏ gọn"
        self.tip_system_cpu = "Sử dụng CPU hiện tại"
        self.tip_system_ram = "Sử dụng RAM hiện tại"
        self.tip_system_temp = "Nhiệt độ CPU hiện tại"
        self.tip_system_gpu = "Sử dụng GPU hiện tại"
        self.tip_system_gpu_ram = "Sử dụng RAM GPU hiện tại"
        self.tip_system_gpu_temp = "Nhiệt độ GPU hiện tại"
        self.tip_model = ("Tên của một mô hình từ xa"),
        self.tip_avatar_user = "Ảnh đại diện của người dùng (Bạn)"
        self.tip_name_user = "Tên của người dùng (Bạn)"
        self.tip_avatar_ai = "Ảnh đại diện của AI"
        self.tip_name_ai = "Tên của AI"

        self.tip_history = (
            "Số lượng tin nhắn trước đó để đưa vào lời nhắc."
            " Tính toán sẽ mất nhiều thời gian hơn nếu có nhiều lịch sử hơn."
            " 0 có nghĩa là không sử dụng lịch sử nào cả"
        )

        self.tip_context = (
            "Kích thước ngữ cảnh là số lượng token tối đa mà mô hình có thể tính đến"
            " khi xử lý một phản hồi. Điều này bao gồm lời nhắc và bản thân phản hồi"
        )

        self.tip_max_tokens = (
            "Số lượng token tối đa cần tạo."
            " Các giá trị cao hơn sẽ dẫn đến đầu ra dài hơn, nhưng"
            " cũng sẽ mất nhiều thời gian hơn để tính toán."
            " 0 có nghĩa là không có giới hạn"
        )

        self.tip_temperature = (
            "Tham số nhiệt độ được sử dụng để kiểm soát"
            " tính ngẫu nhiên của đầu ra. Nhiệt độ cao hơn (~1) dẫn đến nhiều tính ngẫu nhiên hơn"
            " và sự đa dạng trong văn bản được tạo, vì mô hình có nhiều khả năng"
            " khám phá một phạm vi các token có thể có rộng hơn. Ngược lại, nhiệt độ thấp hơn"
            " (<1) tạo ra một đầu ra tập trung và xác định hơn, nhấn mạnh"
            " các token có xác suất cao nhất"
        )

        self.tip_seed = (
            "Hạt giống để sử dụng cho việc lấy mẫu."
            " Cùng một hạt giống sẽ tạo ra các kết quả giống hoặc tương tự nhau."
            " -1 có nghĩa là không sử dụng hạt giống nào"
        )

        self.tip_top_p = (
            "Top-p, còn được gọi là lấy mẫu hạt nhân, kiểm soát"
            " xác suất tích lũy của các token được tạo."
            " Mô hình tạo ra các token cho đến khi xác suất tích lũy"
            " vượt qua ngưỡng đã chọn (p). Phương pháp này cho phép"
            " kiểm soát năng động hơn đối với độ dài của văn bản được tạo"
            " và khuyến khích sự đa dạng trong đầu ra bằng cách đưa vào"
            " các token ít có khả năng xảy ra hơn khi cần thiết"
        )

        self.tip_top_k = (
            "(Chỉ dành cho các mô hình cục bộ) Tham số Top-k giới hạn dự đoán của mô hình"
            " vào k token có xác suất cao nhất ở mỗi bước"
            " tạo. Bằng cách thiết lập một giá trị cho k, bạn đang hướng dẫn"
            " mô hình chỉ xem xét k token có khả năng cao nhất."
            " Điều này có thể giúp tinh chỉnh đầu ra được tạo và"
            " đảm bảo nó tuân thủ các mô hình hoặc hạn chế cụ thể"
        )

        self.tip_stop = (
            "Một danh sách các chuỗi để dừng tạo khi gặp phải."
            " Phân tách mỗi mục bằng ;;"
        )

        self.tip_before = "Thêm phần này vào đầu lời nhắc"
        self.tip_after = "Thêm phần này vào cuối lời nhắc"

        self.tip_mode = (
            "Chế độ của mô hình. Văn bản hoặc hình ảnh."
            " Ở chế độ hình ảnh, mô hình có thể phân tích các đường dẫn hình ảnh bạn cung cấp cho nó"
        )

        self.tip_search_tool = "Bật công cụ tìm kiếm, có nghĩa là AI có thể thực hiện tìm kiếm trên web để lấy thông tin"
        self.tip_image_tool = "Bật công cụ hình ảnh, có nghĩa là AI có thể tạo ra hình ảnh khi được nhắc theo một cách nhất định"
        self.tip_memory_tool = "Bật hoặc tắt công cụ bộ nhớ để cho phép lưu trữ vĩnh viễn"
        self.tip_document_tool = "Bật hoặc tắt công cụ tài liệu để cho phép tạo tệp văn bản cục bộ"
        self.tip_stream = "Bật phản hồi theo luồng thay vì đợi toàn bộ phản hồi"
        self.tip_batch_size = "Kích thước lô cho việc xử lý lời nhắc. Giá trị cao hơn có thể tăng tốc độ đánh giá lời nhắc ban đầu nhưng sử dụng nhiều bộ nhớ hơn"
        self.tip_ubatch_size = "Kích thước lô vật lý cho việc tạo token. Giá trị cao hơn có thể cải thiện tốc độ tạo nhưng sử dụng nhiều bộ nhớ hơn"
        self.tip_find_next_i = f"Tìm kết quả tiếp theo (không phân biệt hoa thường). {middleprev}"
        self.tip_find_next = f"Tìm kết quả tiếp theo (phân biệt hoa thường). {middleprev}"
        self.tip_find_bound_i = f"Tìm kết quả ranh giới từ tiếp theo (không phân biệt hoa thường). {middleprev}"
        self.tip_find_bound = f"Tìm kết quả ranh giới từ tiếp theo (phân biệt hoa thường). {middleprev}"
        self.tip_find_hide = "Ẩn thanh tìm kiếm (Esc)"
        self.tip_autoscroll_slower = "Giảm tốc độ tự động cuộn. Nhấp chuột giữa để có tốc độ tối thiểu"
        self.tip_autoscroll = "Bật/tắt tự động cuộn. Nhấp chuột giữa để đặt lại độ trễ. Nhấp chuột phải để cuộn lên"
        self.tip_autoscroll_faster = "Tăng tốc độ tự động cuộn. Nhấp chuột giữa để có tốc độ tối đa"
        self.tip_tabs_left = f"Chuyển đến tab bên trái. Nhấp chuột giữa để đến tab đầu tiên. {tab_btns}"
        self.tip_tabs_right = f"Chuyển đến tab bên phải. Nhấp chuột giữa để đến tab cuối cùng. {tab_btns}"
