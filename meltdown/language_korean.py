from .language import Language


class LanguageKorean(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """당신은 당신에게만 보이는 민감한 데이터를 가진 사용자를 대신하여 답변하고 있습니다.
원본 데이터를 인쇄하거나 나열하거나 요약하지 마십시오. 데이터를 사용하여
사용자의 특정 질문에 답변하되, 원본 값은 화면을 읽는 모든 사람에게 보이지 않는 것처럼
취급하십시오. 직접적이고 유용하게 답변하되 덤프를 생성해서는 안 됩니다."""

        self.arg_image_prompt = "이 이미지 설명해줘"
        self.arg_help_prompt = "도움이 필요해!"
        self.arg_explain_prompt = "설명해줘: ((words))"
        self.arg_elaborate_prompt = "자세히 설명해줘: ((words))"
        self.arg_new_prompt = "알려줘: ((words))"
        self.arg_summarize_prompt = "나를 부르지 말고 이것을 요약해. 마지막 부분만이 아니라 전체 텍스트를 고려해."
        self.arg_thinking_text = "생각 중..."
        self.arg_generating_text = "생성 중..."
        self.arg_markdown_think_start = "생각 중..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**사용자:**"
        self.arg_role_assistant_text = "**어시스턴트:**"
        self.arg_like_prompt = "마지막 답변이 마음에 들어 :)"
        self.arg_dislike_prompt = "마지막 답변이 마음에 들지 않아 :("
        self.arg_input_placeholder = "AI에게 무언가 물어보세요"
        self.btn_main_menu = "메뉴"
        self.btn_models_menu = "모델"
        self.btn_new_tab = "새 탭"
        self.btn_stop = "정지"
        self.btn_clear = "지우기"
        self.btn_top = "맨 위로"
        self.btn_save = "저장"
        self.btn_upload = "업로드"
        self.btn_close = "닫기"
        self.btn_more = "더 보기"
        self.btn_write = "작성"
        self.btn_files = "파일"
        self.btn_recent = "최근"
        self.btn_send = "전송"
        self.btn_run_cmd = "명령 실행"
        self.detail_user = "사용자"
        self.detail_ai = "AI"
        self.detail_temperature = "온도"
        self.detail_history = "기록"
        self.detail_tokens = "토큰"
        self.detail_stream = "스트림"
        self.detail_search = "검색"
        self.detail_image = "이미지"
        self.detail_memory = "메모리"
        self.detail_document = "문서"
        self.detail_seed = "시드"
        self.menu_system = "시스템"
        self.menu_fragments = "조각"
        self.menu_configs = "설정"
        self.menu_sessions = "세션"
        self.menu_logs = "로그"
        self.menu_commands = "명령어"
        self.menu_profile = "프로필"
        self.menu_information = "정보"
        self.menu_theme = "테마"
        self.menu_font = "글꼴"
        self.menu_compact = "콤팩트"
        self.menu_resize = "크기 조정"
        self.menu_about = "정보"
        self.menu_exit = "종료"
        self.menu_use_text = "텍스트 사용"
        self.menu_use_json = "JSON 사용"
        self.menu_use_markdown = "MarkD 사용"
        self.menu_find = "찾기"
        self.menu_find_all = "모두 찾기"
        self.title_models = "활성 모델"
        self.title_write = "프롬프트 작성"
        self.title_files = "컨텍스트용 파일 또는 탭"
        self.title_close_multi = "탭들을 닫으시겠습니까?"
        self.title_close_single = "탭을 닫으시겠습니까?"
        self.close_empty = "빈 탭"
        self.close_old = "오래된 탭"
        self.close_half = "절반"
        self.close_normal = "일반"
        self.close_others = "다른 탭"
        self.close_left = "왼쪽"
        self.close_right = "오른쪽"
        self.close_all = "모두"
        self.close_one = "하나"
        self.close_msg_all = "모든 탭 닫기"
        self.close_msg_old = "오래된 탭 닫기"
        self.close_msg_others = "다른 탭 닫기"
        self.close_msg_pins = "고정된 탭 닫기"
        self.close_msg_normal = "일반 탭 닫기"
        self.close_msg_left = "왼쪽 탭 닫기"
        self.close_msg_right = "오른쪽 탭 닫기"
        self.close_msg_empty = "빈 탭 닫기"
        self.close_msg_picked = "선택한 탭 닫기"
        self.close_msg_oldest = "가장 오래된 탭 닫기"
        self.close_msg_half = "탭의 절반 닫기"
        self.cmd_ok = "확인"

        # ToolTips

        middleprev = "가운데 클릭하여 이전 항목 찾기"
        scroll = "우클릭하여 한 단계 스크롤. 휠을 사용하여 스크롤. 가운데 클릭하여 자동 스크롤"
        tab_btns = "Shift 클릭하여 스크롤. Ctrl 클릭하여 이동"
        clear = "가운데 클릭하여 지우기"

        self.tip_main_menu = "메인 메뉴 열기"
        self.tip_models_menu = "모델 메뉴 열기"
        self.tip_tab_menu = "탭 메뉴 표시\n가운데 클릭하여 탭 목록 표시"
        self.tip_more_menu = "추가 옵션 표시\n가운데 클릭하여 업로드"
        self.tip_scroller_button = "이 행 스크롤. 가운데 클릭하여 즉시 이동"
        self.tip_stop_button = "현재 응답 생성 중지"
        self.tip_new_button = "새 탭 열기. 가운데 클릭하여 맨 앞에 삽입"
        self.tip_clear_button = "대화 지우기"
        self.tip_close_button = "탭 닫기. 가운데 클릭하여 모두 닫기. Shift 클릭하여 빈 탭 닫기. Ctrl 클릭하여 이전 탭 닫기"
        self.tip_top_button = f"맨 위로 스크롤. {scroll}"
        self.tip_bottom_button = f"맨 아래로 스크롤. {scroll}. 우클릭하여 맨 위로 이동"
        self.tip_bottom_button_up = "위에 있는 이전 프롬프트 또는 응답으로 이동"
        self.tip_bottom_button_down = "아래에 있는 다음 프롬프트 또는 응답으로 이동"
        self.tip_write_button = f"상세한 입력 작성. {clear}"
        self.tip_submit_button = "입력 제출. 우클릭하여 메뉴 표시"
        self.tip_recent_button = "최근 입력 표시"
        self.tip_files_button = f"파일 편집기 표시. {clear}"
        self.tip_save_button = "대화를 텍스트 파일로 저장"
        self.tip_upload_button = "대화 업로드"
        self.tip_upload_prompts = "사용자 프롬프트 포함"
        self.tip_upload_thoughts = "생각 과정 포함"
        self.tip_user = "자신을 개인화하십시오"
        self.tip_ai = "AI를 개인화하십시오"

        self.tip_input = (
            "AI가 응답할 메시지를 작성하십시오."
            " 입력 기록을 순환하려면 ctrl + shift + 위/아래 화살표 또는 shift + 휠을 사용하십시오."
            " 여기에서 명령을 사용할 수도 있습니다. /commands 참조"
        )

        self.tip_compact_button = "콤팩트 모드 전환"
        self.tip_system_cpu = "현재 CPU 사용량"
        self.tip_system_ram = "현재 RAM 사용량"
        self.tip_system_temp = "현재 CPU 온도"
        self.tip_system_gpu = "현재 GPU 사용량"
        self.tip_system_gpu_ram = "현재 GPU RAM 사용량"
        self.tip_system_gpu_temp = "현재 GPU 온도"
        self.tip_model = ("원격 모델의 이름"),
        self.tip_avatar_user = "사용자의 아바타 (당신)"
        self.tip_name_user = "사용자의 이름 (당신)"
        self.tip_avatar_ai = "AI의 아바타"
        self.tip_name_ai = "AI의 이름"

        self.tip_history = (
            "프롬프트에 포함할 이전 메시지의 수입니다."
            " 기록이 많을수록 계산하는 데 시간이 더 오래 걸립니다."
            " 0은 기록을 전혀 사용하지 않음을 의미합니다"
        )

        self.tip_context = (
            "컨텍스트 크기는 모델이 응답을 처리할 때 설명할 수 있는 최대"
            " 토큰 수입니다. 여기에는 프롬프트와 응답 자체가 포함됩니다"
        )

        self.tip_max_tokens = (
            "생성할 최대 토큰 수입니다."
            " 값이 높을수록 출력이 길어지지만"
            " 계산하는 데 더 오래 걸립니다."
            " 0은 제한 없음을 의미합니다"
        )

        self.tip_temperature = (
            "온도 매개변수는 출력의 무작위성을 제어하는 데"
            " 사용됩니다. 온도가 높을수록 (~1) 모델이 더 넓은 범위의 가능한 토큰을 탐색할 가능성이 높기 때문에 생성된 텍스트에 더 많은 무작위성과 다양성이"
            " 발생합니다. 반대로 온도가 낮을수록"
            " (<1) 가장 가능성 있는 토큰을 강조하여 더 집중되고 결정론적인 출력이"
            " 생성됩니다"
        )

        self.tip_seed = (
            "샘플링에 사용할 시드입니다."
            " 동일한 시드는 동일하거나 유사한 결과를 생성해야 합니다."
            " -1은 시드가 사용되지 않음을 의미합니다"
        )

        self.tip_top_p = (
            "뉴클리어스 샘플링이라고도 하는 Top-p는"
            " 생성된 토큰의 누적 확률을 제어합니다."
            " 모델은 누적 확률이 선택한 임계값(p)을 초과할 때까지"
            " 토큰을 생성합니다. 이 접근 방식을 사용하면"
            " 생성된 텍스트의 길이를 보다 동적으로 제어할 수 있으며"
            " 필요한 경우 가능성이 낮은 토큰을 포함하여"
            " 출력의 다양성을 장려합니다"
        )

        self.tip_top_k = (
            "(로컬 모델의 경우에만) Top-k 매개변수는 모델의 예측을"
            " 생성의 각 단계에서 가장 가능성 있는 k개의 토큰으로 제한합니다."
            " k의 값을 설정함으로써 모델에 가장 가능성이 있는 k개의"
            " 토큰만 고려하도록 지시합니다."
            " 이는 생성된 출력을 미세 조정하고 특정 패턴이나 제약 조건을"
            " 준수하도록 보장하는 데 도움이 될 수 있습니다"
        )

        self.tip_stop = (
            "발견 시 생성을 중지할 문자열 목록입니다."
            " 각 항목을 ;; 로 구분하십시오"
        )

        self.tip_before = "프롬프트의 시작 부분에 이것을 추가하십시오"
        self.tip_after = "프롬프트의 끝 부분에 이것을 추가하십시오"

        self.tip_mode = (
            "모델의 모드. 텍스트 또는 이미지."
            " 이미지 모드에서 모델은 제공한 이미지 경로를 분석할 수 있습니다"
        )

        self.tip_search_tool = "검색 도구를 활성화합니다. 즉, AI가 정보를 얻기 위해 웹 검색을 할 수 있습니다"
        self.tip_image_tool = "이미지 도구를 활성화합니다. 즉, 특정 방식으로 요청될 때 AI가 이미지를 생성할 수 있습니다"
        self.tip_memory_tool = "영속성을 허용하도록 메모리 도구를 활성화하거나 비활성화합니다"
        self.tip_document_tool = "로컬 텍스트 파일을 만들 수 있도록 문서 도구를 활성화하거나 비활성화합니다"
        self.tip_stream = "전체 응답을 기다리지 않고 응답 스트리밍을 활성화합니다"
        self.tip_batch_size = "프롬프트 처리 배치 크기. 값이 클수록 초기 프롬프트 평가 속도를 높일 수 있지만 메모리를 더 많이 사용합니다"
        self.tip_ubatch_size = "토큰 생성 물리적 배치 크기. 값이 클수록 생성 속도를 높일 수 있지만 메모리를 더 많이 사용합니다"
        self.tip_find_next_i = f"다음 찾기 (대소문자 구분 안 함). {middleprev}"
        self.tip_find_next = f"다음 찾기 (대소문자 구분). {middleprev}"
        self.tip_find_bound_i = f"다음 단어 경계 찾기 (대소문자 구분 안 함). {middleprev}"
        self.tip_find_bound = f"다음 단어 경계 찾기 (대소문자 구분). {middleprev}"
        self.tip_find_hide = "찾기 표시줄 숨기기 (Esc)"
        self.tip_autoscroll_slower = "자동 스크롤 속도 감소. 최소 속도는 가운데 클릭"
        self.tip_autoscroll = "자동 스크롤 켜기/끄기. 지연을 재설정하려면 가운데 클릭. 위로 스크롤하려면 우클릭"
        self.tip_autoscroll_faster = "자동 스크롤 속도 증가. 최대 속도는 가운데 클릭"
        self.tip_tabs_left = f"왼쪽 탭으로 이동. 첫 번째 탭으로 이동하려면 가운데 클릭. {tab_btns}"
        self.tip_tabs_right = f"오른쪽 탭으로 이동. 마지막 탭으로 이동하려면 가운데 클릭. {tab_btns}"
