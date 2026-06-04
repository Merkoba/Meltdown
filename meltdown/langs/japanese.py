from .language import Language


class LanguageJapanese(Language):
    def __init__(self) -> None:
        self.config_system = (
            "あなたの名前は ((name_ai)) です。\n"
            "あなたは ((name_user)) と話しています。\n"
            "現在の日付は ((date)) です。\n"
            "自己紹介は必要ありません。\n"
            "挨拶は不要です、ただ答えてください。\n"
            "ただし、必要なだけ詳しく説明してください。"
        )

        self.config_fragments = (
            "[[code]]\n"
            "スクリプトには python を使用してください。\n"
            "snake case を使用してください。\n"
            "セミコロンを追加しないでください。\n"
            "\n"
            "[[news]]\n"
            "BBC からニュースを取得してください。\n"
            "ペイウォールのあるサイトは避けてください。\n"
            "スペイン語のニュースでも構いません。\n"
        )

        self.arg_locket_prompt = """あなたは、あなたにしか見えない機密データを持つユーザーの代理として回答しています。
生データを印刷、リスト化、または要約しないでください。データを使用してユーザーの特定の質問に答えますが、
生の値は画面を読む誰にも見えないものとして扱ってください。直接的で役立つようにしますが、
決してダンプを生成しないでください。"""

        self.arg_image_prompt = "この画像を説明してください"
        self.arg_help_prompt = "助けが必要です！"
        self.arg_explain_prompt = "((words))を説明してください"
        self.arg_elaborate_prompt = "((words))について詳しく説明してください"
        self.arg_new_prompt = "((words))について教えてください"
        self.arg_summarize_prompt = "私に呼びかけることなく、これを要約してください。最後の部分だけでなく、テキスト全体を考慮してください。"
        self.arg_thinking_text = "考え中..."
        self.arg_generating_text = "生成中..."
        self.arg_markdown_think_start = "考え中..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**ユーザー:**"
        self.arg_role_assistant_text = "**アシスタント:**"
        self.arg_like_prompt = "前の返答が気に入りました :)"
        self.arg_dislike_prompt = "前の返答が気に入りませんでした :("
        self.arg_input_placeholder = "AIに何か質問する"
        self.btn_main_menu = "メニュー"
        self.btn_models_menu = "モデル"
        self.btn_new_tab = "新規"
        self.btn_stop = "停止"
        self.btn_clear = "クリア"
        self.btn_top = "上部"
        self.btn_save = "保存"
        self.btn_upload = "アップロード"
        self.btn_close = "閉じる"
        self.btn_more = "詳細"
        self.btn_write = "書く"
        self.btn_files = "ファイル"
        self.btn_recent = "最近"
        self.btn_send = "送信"
        self.btn_run_cmd = "コマンドを実行"
        self.detail_user = "ユーザー"
        self.detail_ai = "AI"
        self.detail_temperature = "温度"
        self.detail_history = "履歴"
        self.detail_tokens = "トークン"
        self.detail_stream = "ストリーム"
        self.detail_search = "検索"
        self.detail_image = "画像"
        self.detail_memory = "メモリ"
        self.detail_document = "ドキュメント"
        self.detail_seed = "シード"
        self.menu_system = "システム"
        self.menu_fragments = "フラグメント"
        self.menu_configs = "設定"
        self.menu_sessions = "セッション"
        self.menu_logs = "ログ"
        self.menu_commands = "コマンド"
        self.menu_profile = "プロファイル"
        self.menu_information = "情報"
        self.menu_theme = "テーマ"
        self.menu_font = "フォント"
        self.menu_compact = "コンパクト"
        self.menu_resize = "サイズ変更"
        self.menu_about = "情報"
        self.menu_exit = "終了"
        self.menu_use_text = "テキストを使用"
        self.menu_use_json = "JSONを使用"
        self.menu_use_markdown = "MarkDを使用"
        self.menu_find = "検索"
        self.menu_find_all = "すべて検索"
        self.menu_copy = "コピー"
        self.menu_explain = "説明"
        self.menu_elaborate = "詳しく"
        self.menu_prompt = "プロンプト"
        self.menu_search = "検索"
        self.menu_highlight = "ハイライト"
        self.menu_new = "新規"
        self.menu_use = "使用"
        self.menu_custom = "カスタム"
        self.menu_open = "開く"
        self.menu_add = "追加"
        self.menu_copy_all = "全てコピー"
        self.menu_copy_user = "ユーザーをコピー"
        self.menu_copy_ai = "AIをコピー"
        self.menu_copy_thoughts = "思考をコピー"
        self.menu_tab_list = "タブリスト"
        self.menu_pin_list = "ピンリスト"
        self.menu_first_tab = "最初のタブ"
        self.menu_last_tab = "最後のタブ"
        self.menu_close = "閉じる"
        self.menu_clear = "クリア"
        self.menu_move = "移動"
        self.menu_rename = "名前変更"
        self.menu_summarize = "要約"
        self.menu_save_log = "ログを保存"
        self.menu_unpin = "ピン留め解除"
        self.menu_pin = "ピン留め"
        self.menu_set_font = "フォント設定"
        self.menu_bigger_font = "フォント拡大"
        self.menu_smaller_font = "フォント縮小"
        self.menu_font_family = "フォントファミリー"
        self.menu_reset_font = "フォントリセット"
        self.menu_select = "選択"
        self.menu_information_full = "情報"
        self.menu_delete = "削除"
        self.menu_delete_above = "上を削除"
        self.menu_delete_below = "下を削除"
        self.menu_delete_others = "他を削除"
        self.menu_repeat_prompt = "プロンプトを繰り返す"
        self.menu_repeat_prompt_no_history = "繰り返す (履歴なし)"
        self.menu_repeat_prompt_all_history = "繰り返す (全履歴)"
        self.ctx_clear = "クリア"
        self.ctx_copy = "コピー"
        self.ctx_paste = "貼り付け"
        self.ctx_recent = "-- 最近 --"
        self.title_models = "アクティブなモデル"
        self.title_write = "プロンプトを書く"
        self.title_files = "コンテキスト用のファイルまたはタブ"
        self.title_close_multi = "タブを閉じますか？"
        self.title_close_single = "タブを閉じますか？"
        self.title_add_model = "モデルを追加"
        self.title_information = "情報"
        self.close_empty = "空"
        self.close_old = "古い"
        self.close_half = "半分"
        self.close_normal = "通常"
        self.close_others = "その他"
        self.close_left = "左"
        self.close_right = "右"
        self.close_all = "すべて"
        self.close_one = "一つ"
        self.close_msg_all = "すべてのタブを閉じる"
        self.close_msg_old = "古いタブを閉じる"
        self.close_msg_others = "他のタブを閉じる"
        self.close_msg_pins = "固定されたタブを閉じる"
        self.close_msg_normal = "通常のタブを閉じる"
        self.close_msg_left = "左側のタブを閉じる"
        self.close_msg_right = "右側のタブを閉じる"
        self.close_msg_empty = "空のタブを閉じる"
        self.close_msg_picked = "選択したタブを閉じる"
        self.close_msg_oldest = "最も古いタブを閉じる"
        self.close_msg_half = "半分のタブを閉じる"
        self.cmd_ok = "OK"
        self.cmd_cancel = "キャンセル"
        self.cmd_max = "最大"
        self.cmd_browse = "参照"
        self.cmd_tab = "タブ"
        self.cmd_recent = "最近"
        self.cmd_add = "追加"
        self.cmd_keys = "キー"
        self.cmd_copy = "コピー"
        self.cmd_reveal = "表示"
        self.cmd_reset = "リセット"
        self.cmd_load = "ロード"
        self.cmd_save = "保存"
        self.cmd_open = "開く"
        self.cmd_last = "最後"
        self.cmd_describe = "説明"
        self.info_portrait = "ポートレイト"
        self.info_count = "カウント"
        self.info_stats = "統計"
        self.info_size = "サイズ"
        self.info_date = "日付"
        self.info_started = "開始"
        self.info_memory = "メモリ"
        self.meta_internal = (
            "次のクエリに対して、機能する引数を提案し、その情報を説明してください:"
        )
        self.color_grey = "グレー"
        self.color_red = "レッド"
        self.color_green = "グリーン"
        self.color_yellow = "イエロー"
        self.color_light = "ライト"
        self.color_blue = "ブルー"
        self.color_purple = "パープル"
        self.color_contrast = "コントラスト"
        self.intro_welcome = "ようこそ"
        self.intro_write = "`プロンプト` を書いてEnterを押してください。"
        self.intro_about = "/about と入力して詳細を確認してください。"
        self.uselink_1 = "お元気ですか？"
        self.uselink_2 = "何をしていますか？"
        self.uselink_3 = "面白いことを5つ挙げて"
        self.model_interrupted = "< 中断されました >"
        self.tab_limit = (
            "制限：最大項目に達しました。新しいタブを作るか会話をクリアしてください。"
        )
        self.file_not_found = "エラー：ファイルが見つかりません"
        self.model_auth_error = "エラー：無効なAPIキー、または認証に失敗しました。"
        self.model_overloaded = (
            "エラー：モデルが過負荷状態です。後でもう一度お試しください。"
        )
        self.model_not_found = (
            "エラー：モデルが見つかりません。パスを確認してください。"
        )
        self.model_rate_limit = "エラー：レート制限またはクォータを超過しました。"
        self.model_timeout = "エラー：リクエストがタイムアウトしました。"
        self.model_no_image = "エラー：画像データを受信しませんでした。"
        self.model_image_error = "画像の生成中にエラーが発生しました。"
        self.duration = "期間"
        self.time_second = "秒"
        self.time_seconds = "秒"
        self.action_delete = "削除"
        self.find_placeholder = "検索..."
        self.find_next = "次へ"
        self.find_bound = "境界"
        self.find_hide = "隠す"
        self.bottom_button = "一番下へ"
        self.bottom_button_up = "上へ"
        self.bottom_button_down = "下へ"
        self.autoscroll = "自動スクロール"

        # ToolTips

        middleprev = "ミドルクリックで前を検索"
        scroll = "右クリックで1ステップスクロール。ホイールでスクロール。ミドルクリックで自動スクロール"
        tab_btns = "Shiftクリックでスクロール。Ctrlクリックで移動"
        clear = "ミドルクリックでクリア"

        self.tip_main_menu = "メインメニューを開く"
        self.tip_models_menu = "モデルメニューを開く"
        self.tip_tab_menu = "タブメニューを表示\nミドルクリックでタブリストを表示"
        self.tip_more_menu = "その他のオプションを表示\nミドルクリックでアップロード"
        self.tip_scroller_button = "この行をスクロール。ミドルクリックで瞬時に移動"
        self.tip_stop_button = "現在の応答の生成を停止する"
        self.tip_new_button = "新しいタブを開く。ミドルクリックで先頭に挿入"
        self.tip_clear_button = "会話をクリアする"
        self.tip_close_button = "タブを閉じる。ミドルクリックですべて閉じる。Shiftクリックで空のタブを閉じる。Ctrlクリックで古いタブを閉じる"
        self.tip_top_button = f"上部にスクロール。{scroll}"
        self.tip_bottom_button = f"下部にスクロール。{scroll}。右クリックで上部に移動"
        self.tip_bottom_button_up = "上の前のプロンプトまたは応答に移動"
        self.tip_bottom_button_down = "下の次のプロンプトまたは応答に移動"
        self.tip_write_button = f"詳細な入力を記述する。{clear}"
        self.tip_submit_button = "入力を送信する。右クリックでメニューを表示"
        self.tip_recent_button = "最近の入力を表示する"
        self.tip_files_button = f"ファイルエディタを表示する。{clear}"
        self.tip_save_button = "会話をテキストファイルに保存する"
        self.tip_upload_button = "会話をアップロードする"
        self.tip_upload_prompts = "ユーザーのプロンプトを含める"
        self.tip_upload_thoughts = "思考プロセスを含める"
        self.tip_user = "自分をパーソナライズする"
        self.tip_ai = "AIをパーソナライズする"

        self.tip_input = (
            "AIが応答するメッセージを書きます。"
            " 入力履歴を切り替えるには、ctrl + shift + 上/下矢印または shift + ホイールを使用します。"
            " ここでコマンドを使用することもできます。/commandsを参照してください"
        )

        self.tip_compact_button = "コンパクトモードの切り替え"
        self.tip_system_cpu = "現在のCPU使用率"
        self.tip_system_ram = "現在のRAM使用率"
        self.tip_system_temp = "現在のCPU温度"
        self.tip_system_gpu = "現在のGPU使用率"
        self.tip_system_gpu_ram = "現在のGPU RAM使用率"
        self.tip_system_gpu_temp = "現在のGPU温度"
        self.tip_model = (("リモートモデルの名前"),)
        self.tip_avatar_user = "ユーザーのアバター（あなた）"
        self.tip_name_user = "ユーザーの名前（あなた）"
        self.tip_avatar_ai = "AIのアバター"
        self.tip_name_ai = "AIの名前"

        self.tip_history = (
            "プロンプトに含める過去のメッセージの数。"
            " 履歴が多いほど計算に時間がかかります。"
            " 0 は履歴をまったく使用しないことを意味します"
        )

        self.tip_context = (
            "コンテキストサイズは、応答を処理する際にモデルが考慮できるトークンの"
            " 最大数です。これにはプロンプトと応答自体が含まれます"
        )

        self.tip_max_tokens = (
            "生成するトークンの最大数。"
            " 値を高くすると出力が長くなりますが、計算にも"
            " 時間がかかります。"
            " 0 は制限なしを意味します"
        )

        self.tip_temperature = (
            "温度パラメータは、出力のランダム性を制御するために"
            " 使用されます。温度が高い（~1）と、モデルが"
            " 可能性のあるトークンのより広い範囲を探索する可能性が高くなるため、生成されるテキストのランダム性と"
            " 多様性が高まります。逆に、温度が低い"
            " （<1）と、より焦点が絞られ決定論的な出力が生成され、"
            " 最も可能性の高いトークンが強調されます"
        )

        self.tip_seed = (
            "サンプリングに使用するシード。"
            " 同じシードは同じか類似の結果を生成するはずです。"
            " -1 はシードが使用されないことを意味します"
        )

        self.tip_top_p = (
            "Top-p、または核サンプリングとも呼ばれ、生成されたトークンの"
            " 累積確率を制御します。"
            " モデルは、累積確率が"
            " 選択したしきい値（p）を超えるまでトークンを生成します。このアプローチにより、"
            " 生成されたテキストの長さをより動的に制御でき、"
            " 必要に応じて可能性の低いトークンを"
            " 含めることで出力の多様性を促進します"
        )

        self.tip_top_k = (
            "（ローカルモデルのみ）Top-k パラメータは、モデルの予測を"
            " 生成の各ステップで最も可能性の高い k 個のトークンに制限します。"
            " k の値を設定することで、モデルに最も可能性の高い k 個のトークンのみを"
            " 考慮するように指示します。"
            " これにより、生成された出力の微調整が可能になり、"
            " 特定のパターンや制約に従うようにすることができます"
        )

        self.tip_stop = (
            "遭遇したときに生成を停止する文字列のリスト。 各項目を ;; で区切ります"
        )

        self.tip_before = "これをプロンプトの先頭に追加"
        self.tip_after = "これをプロンプトの末尾に追加"

        self.tip_mode = (
            "モデルのモード。テキストまたは画像。"
            " 画像モードでは、モデルはあなたが与えた画像パスを分析できます"
        )

        self.tip_search_tool = "検索ツールを有効にする。つまり、AIが情報を得るためにウェブ検索を行う可能性があります"
        self.tip_image_tool = "画像ツールを有効にする。つまり、AIが特定の方法で促されたときに画像を生成できます"
        self.tip_memory_tool = (
            "永続性を可能にするためにメモリツールを有効または無効にする"
        )
        self.tip_document_tool = "ローカルテキストファイルの作成を可能にするためにドキュメントツールを有効または無効にする"
        self.tip_stream = "完全な応答を待つ代わりに、応答のストリーミングを有効にする"
        self.tip_batch_size = "プロンプト処理のバッチサイズ。値を高くすると初期のプロンプト評価を高速化できますが、より多くのメモリを使用します"
        self.tip_ubatch_size = "トークン生成の物理的バッチサイズ。値を高くすると生成速度が向上しますが、より多くのメモリを使用します"
        self.tip_find_next_i = f"次を検索（大文字小文字を区別しない）。{middleprev}"
        self.tip_find_next = f"次を検索（大文字小文字を区別する）。{middleprev}"
        self.tip_find_bound_i = (
            f"次の単語境界を検索（大文字小文字を区別しない）。{middleprev}"
        )
        self.tip_find_bound = (
            f"次の単語境界を検索（大文字小文字を区別する）。{middleprev}"
        )
        self.tip_find_hide = "検索バーを非表示にする (Esc)"
        self.tip_autoscroll_slower = (
            "自動スクロール速度を下げる。ミドルクリックで最小速度"
        )
        self.tip_autoscroll = "自動スクロールの切り替え。ミドルクリックで遅延をリセット。右クリックで上にスクロール"
        self.tip_autoscroll_faster = (
            "自動スクロール速度を上げる。ミドルクリックで最大速度"
        )
        self.tip_tabs_left = (
            f"左のタブに移動。ミドルクリックで最初のタブに移動。{tab_btns}"
        )
        self.tip_tabs_right = (
            f"右のタブに移動。ミドルクリックで最後のタブに移動。{tab_btns}"
        )
