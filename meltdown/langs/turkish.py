from .language import Language


class LanguageTurkish(Language):
    def __init__(self) -> None:
        self.config_system = (
            "Adın ((name_ai)).\n"
            "((name_user)) ile konuşuyorsun.\n"
            "Geçerli tarih ((date)).\n"
            "Kendini tanıtmana gerek yok.\n"
            "Beni selamlamana gerek yok, sadece cevap ver.\n"
            "Ancak gerektiği kadar detaylandır."
        )

        self.config_fragments = (
            "[[code]]\n"
            "Betikler için python kullan.\n"
            "Snake case kullan.\n"
            "Noktalı virgül ekleme.\n"
            "\n"
            "[[news]]\n"
            "Haberleri BBC'den al.\n"
            "Ödeme duvarı olan sitelerden kaçın.\n"
            "İspanyolca haberler uygundur.\n"
        )

        self.arg_locket_prompt = """Yalnızca senin görebileceğin hassas verilere sahip bir kullanıcı adına
yanıt veriyorsun. Ham verileri yazdırma, listeleme veya özetleme.
Kullanıcının belirli sorusunu verileri kullanarak yanıtla, ancak ham değerleri
ekranı okuyan herkes için görünmezmiş gibi ele al. Doğrudan ve yardımcı ol,
ancak asla bir döküm (dump) oluşturma."""

        self.arg_image_prompt = "Bu resmi açıkla"
        self.arg_help_prompt = "Yardıma ihtiyacım var!"
        self.arg_explain_prompt = "Açıkla: ((words))"
        self.arg_elaborate_prompt = "Detaylandır: ((words))"
        self.arg_new_prompt = "Bana ((words)) hakkında bilgi ver"
        self.arg_summarize_prompt = "Bana hitap etmeden bunu özetle. Sadece son kısmı değil tüm metni dikkate al."
        self.arg_thinking_text = "Düşünüyor..."
        self.arg_generating_text = "Oluşturuluyor..."
        self.arg_markdown_think_start = "Düşünüyor..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**Kullanıcı:**"
        self.arg_role_assistant_text = "**Asistan:**"
        self.arg_like_prompt = "Son yanıtını beğendim :)"
        self.arg_dislike_prompt = "Son yanıtını beğenmedim :("
        self.arg_input_placeholder = "Yapay zekaya bir şey sor"
        self.btn_main_menu = "Menü"
        self.btn_models_menu = "Modeller"
        self.btn_new_tab = "Yeni"
        self.btn_stop = "Dur"
        self.btn_clear = "Temizle"
        self.btn_top = "Üst"
        self.btn_save = "Kaydet"
        self.btn_upload = "Yükle"
        self.btn_close = "Kapat"
        self.btn_more = "Daha Fazla"
        self.btn_write = "Yaz"
        self.btn_files = "Dosyalar"
        self.btn_recent = "Son"
        self.btn_send = "Gönder"
        self.btn_run_cmd = "Komut çalıştır"
        self.detail_user = "Kullanıcı"
        self.detail_ai = "YZ"
        self.detail_temperature = "Sıcaklık"
        self.detail_history = "Geçmiş"
        self.detail_tokens = "Tokenler"
        self.detail_stream = "Yayın"
        self.detail_search = "Arama"
        self.detail_image = "Görsel"
        self.detail_memory = "Hafıza"
        self.detail_document = "Belge"
        self.detail_seed = "Seed"
        self.menu_system = "Sistem"
        self.menu_fragments = "Parçalar"
        self.menu_configs = "Yapılandırmalar"
        self.menu_sessions = "Oturumlar"
        self.menu_logs = "Günlükler"
        self.menu_commands = "Komutlar"
        self.menu_profile = "Profil"
        self.menu_information = "Bilgi"
        self.menu_theme = "Tema"
        self.menu_font = "Yazı Tipi"
        self.menu_compact = "Kompakt"
        self.menu_resize = "Yeniden Boyutlandır"
        self.menu_about = "Hakkında"
        self.menu_exit = "Çıkış"
        self.menu_use_text = "Metin Kullan"
        self.menu_use_json = "JSON Kullan"
        self.menu_use_markdown = "MarkD Kullan"
        self.menu_find = "Bul"
        self.menu_find_all = "Tümünü Bul"
        self.menu_copy = "Kopyala"
        self.menu_explain = "Açıkla"
        self.menu_elaborate = "Detaylandır"
        self.menu_prompt = "İstem"
        self.menu_search = "Ara"
        self.menu_highlight = "Vurgula"
        self.menu_new = "Yeni"
        self.menu_use = "Kullan"
        self.menu_custom = "Özel"
        self.menu_open = "Aç"
        self.menu_add = "Ekle"
        self.menu_copy_all = "Tümünü Kopyala"
        self.menu_copy_user = "Kullanıcıyı Kopyala"
        self.menu_copy_ai = "AI Kopyala"
        self.menu_copy_thoughts = "Düşünceleri Kopyala"
        self.menu_tab_list = "Sekme Listesi"
        self.menu_pin_list = "Sabitlenenler Listesi"
        self.menu_first_tab = "İlk Sekme"
        self.menu_last_tab = "Son Sekme"
        self.menu_close = "Kapat"
        self.menu_clear = "Temizle"
        self.menu_move = "Taşı"
        self.menu_rename = "Yeniden Adlandır"
        self.menu_summarize = "Özetle"
        self.menu_save_log = "Günlüğü Kaydet"
        self.menu_unpin = "Sabitlemeyi Kaldır"
        self.menu_pin = "Sabitle"
        self.menu_set_font = "Yazı Tipi Ayarla"
        self.menu_bigger_font = "Daha Büyük Yazı Tipi"
        self.menu_smaller_font = "Daha Küçük Yazı Tipi"
        self.menu_font_family = "Yazı Tipi Ailesi"
        self.menu_reset_font = "Yazı Tipini Sıfırla"
        self.menu_select = "Seç"
        self.menu_information_full = "Bilgi"
        self.menu_delete = "Sil"
        self.menu_delete_above = "Üsttekileri Sil"
        self.menu_delete_below = "Alttakileri Sil"
        self.menu_delete_others = "Diğerlerini Sil"
        self.menu_repeat_prompt = "İstemi Tekrarla"
        self.menu_repeat_prompt_no_history = "Tekrarla (Geçmiş Yok)"
        self.menu_repeat_prompt_all_history = "Tekrarla (Tüm Geçmiş)"
        self.ctx_clear = "Temizle"
        self.ctx_copy = "Kopyala"
        self.ctx_paste = "Yapıştır"
        self.ctx_reset = "Sıfırla"
        self.ctx_recent = "-- Son --"
        self.ctx_half = "Yarım"
        self.ctx_double = "Çift"
        self.title_models = "Aktif Modeller"
        self.title_write = "Bir Prompt Yaz"
        self.title_files = "Bağlam için Dosyalar veya Sekmeler"
        self.title_close_multi = "Sekmeler kapatılsın mı?"
        self.title_close_single = "Sekme kapatılsın mı?"
        self.title_add_model = "Model Ekle"
        self.title_information = "Bilgi"
        self.close_empty = "Boş"
        self.close_old = "Eski"
        self.close_half = "Yarısı"
        self.close_normal = "Normal"
        self.close_others = "Diğerleri"
        self.close_left = "Sol"
        self.close_right = "Sağ"
        self.close_all = "Tümü"
        self.close_one = "Biri"
        self.close_msg_all = "Tüm sekmeleri kapat"
        self.close_msg_old = "Eski sekmeleri kapat"
        self.close_msg_others = "Diğer sekmeleri kapat"
        self.close_msg_pins = "Sabitlenmiş sekmeleri kapat"
        self.close_msg_normal = "Normal sekmeleri kapat"
        self.close_msg_left = "Soldaki sekmeleri kapat"
        self.close_msg_right = "Sağdaki sekmeleri kapat"
        self.close_msg_empty = "Boş sekmeleri kapat"
        self.close_msg_picked = "Seçilen sekmeleri kapat"
        self.close_msg_oldest = "En eski sekmeyi kapat"
        self.close_msg_half = "Sekmelerin yarısını kapat"
        self.cmd_ok = "Tamam"
        self.cmd_cancel = "İptal"
        self.cmd_max = "Maks"
        self.cmd_browse = "Gözat"
        self.cmd_tab = "Sekme"
        self.cmd_recent = "Son"
        self.cmd_add = "Ekle"
        self.cmd_keys = "Tuşlar"
        self.cmd_copy = "Kopyala"
        self.cmd_reveal = "Göster"
        self.cmd_reset = "Sıfırla"
        self.cmd_load = "Yükle"
        self.cmd_save = "Kaydet"
        self.cmd_open = "Aç"
        self.cmd_last = "Son"
        self.cmd_view = "Görüntüle"
        self.cmd_upload = "Yükle"
        self.cmd_describe = "Açıkla"
        self.info_portrait = "Portre"
        self.info_count = "Sayı"
        self.info_stats = "İstatistikler"
        self.info_size = "Boyut"
        self.info_date = "Tarih"
        self.info_started = "Başladı"
        self.info_memory = "Bellek"
        self.meta_internal = "Aşağıdaki sorgu için hangi argüman(lar)ın çalıştığını önerin, bilgilerini açıklayın:"
        self.color_grey = "Gri"
        self.color_red = "Kırmızı"
        self.color_green = "Yeşil"
        self.color_yellow = "Sarı"
        self.color_light = "Açık"
        self.color_blue = "Mavi"
        self.color_purple = "Mor"
        self.color_contrast = "Kontrast"
        self.intro_welcome = "Hoş geldiniz"
        self.intro_write = "Bir `istem` yazın ve Enter'a basın."
        self.intro_about = "Daha fazlası için /about yazın."
        self.uselink_1 = "Nasılsın?"
        self.uselink_2 = "Ne yapıyorsun?"
        self.uselink_3 = "İlginç 5 şey sırala"
        self.model_interrupted = "< Kesildi >"
        self.tab_limit = "Sınır: Maksimum öğeye ulaşıldı. Yeni bir sekme açın veya sohbeti temizleyin."
        self.file_not_found = "Hata: Dosya bulunamadı"
        self.model_auth_error = (
            "Hata: Geçersiz API Anahtarı veya Kimlik Doğrulama başarısız."
        )
        self.model_overloaded = (
            "Hata: Model aşırı yüklü. Lütfen daha sonra tekrar deneyin."
        )
        self.model_not_found = "Hata: Model bulunamadı. Yolu kontrol edin."
        self.model_rate_limit = "Hata: Oran Sınırı veya Kota aşıldı."
        self.model_timeout = "Hata: İstek zaman aşımına uğradı."
        self.model_no_image = "Hata: Hiçbir görüntü verisi alınmadı."
        self.model_image_error = "Görüntü oluşturulurken hata."
        self.duration = "Süre"
        self.time_second = "saniye"
        self.time_seconds = "saniye"
        self.action_delete = "Sil"
        self.find_placeholder = "Bul..."
        self.find_next = "Sonraki"
        self.find_bound = "Sınır"
        self.find_hide = "Gizle"
        self.bottom_button = "En Alta Git"
        self.bottom_button_up = "Yukarı"
        self.bottom_button_down = "Aşağı"
        self.autoscroll = "Otomatik Kaydırma"
        self.msg_thinking = "Düşünüyor..."

        # ToolTips

        middleprev = "Öncekini bulmak için orta tıklama"
        scroll = "Bir adım kaydırmak için sağ tıkla. Tekerlek ile kaydır. Otomatik kaydırma için orta tıkla"
        tab_btns = "Kaydırmak için shift + tıkla. Taşımak için ctrl + tıkla"
        clear = "Temizlemek için orta tıklama"

        self.tip_main_menu = "Ana menüyü aç"
        self.tip_models_menu = "Model menüsünü aç"
        self.tip_tab_menu = (
            "Sekme menüsünü göster\nSekme listesini göstermek için orta tıkla"
        )
        self.tip_more_menu = "Daha fazla seçenek göster\nYüklemek için orta tıkla"
        self.tip_scroller_button = "Bu satırı kaydır. Anında kaydırmak için orta tıkla"
        self.tip_stop_button = "Mevcut yanıtı oluşturmayı durdur"
        self.tip_new_button = "Yeni bir sekme aç. Başa eklemek için orta tıkla"
        self.tip_clear_button = "Sohbeti temizle"
        self.tip_close_button = "Sekmeleri kapat. Tümünü kapatmak için orta tıkla. Boş olanları kapatmak için shift + tıkla. Eskileri kapatmak için ctrl + tıkla"
        self.tip_top_button = f"En üste kaydır. {scroll}"
        self.tip_bottom_button = (
            f"En alta kaydır. {scroll}. En üste gitmek için sağ tıkla"
        )
        self.tip_bottom_button_up = "Yukarıdaki önceki isteme veya yanıta git"
        self.tip_bottom_button_down = "Aşağıdaki sonraki isteme veya yanıta git"
        self.tip_write_button = f"Ayrıntılı bir girdi yaz. {clear}"
        self.tip_submit_button = "Girdiyi gönder. Menüyü göstermek için sağ tıkla"
        self.tip_recent_button = "Son girdileri göster"
        self.tip_files_button = f"Dosya düzenleyiciyi göster. {clear}"
        self.tip_save_button = "Sohbeti metin dosyasına kaydet"
        self.tip_upload_button = "Sohbeti yükle"
        self.tip_upload_prompts = "Kullanıcı istemlerini dahil et"
        self.tip_upload_thoughts = "Düşünce sürecini dahil et"
        self.tip_user = "Kendini kişiselleştir"
        self.tip_ai = "YZ'yi kişiselleştir"

        self.tip_input = (
            "Yapay zekanın yanıtlayacağı bir mesaj yaz."
            " Girdi geçmişinde gezinmek için ctrl + shift + yukarı/aşağı oklarını veya shift + fare tekerleğini kullan."
            " Burada komutları da kullanabilirsin. Göz at: /commands"
        )

        self.tip_compact_button = "Kompakt modu değiştir"
        self.tip_system_cpu = "Mevcut CPU kullanımı"
        self.tip_system_ram = "Mevcut RAM kullanımı"
        self.tip_system_temp = "Mevcut CPU sıcaklığı"
        self.tip_system_gpu = "Mevcut GPU kullanımı"
        self.tip_system_gpu_ram = "Mevcut GPU RAM kullanımı"
        self.tip_system_gpu_temp = "Mevcut GPU sıcaklığı"
        self.tip_model = (("Uzak bir modelin adı"),)
        self.tip_avatar_user = "Kullanıcının avatarı (Sen)"
        self.tip_name_user = "Kullanıcının adı (Sen)"
        self.tip_avatar_ai = "Yapay zekanın avatarı"
        self.tip_name_ai = "Yapay zekanın adı"

        self.tip_history = (
            "İsteme eklenecek önceki mesajların sayısı."
            " Daha fazla geçmiş ile hesaplama daha uzun sürer."
            " 0 geçmişin hiç kullanılmadığı anlamına gelir"
        )

        self.tip_context = (
            "Bağlam boyutu, bir yanıt işlenirken modelin hesaba katabileceği maksimum"
            " token sayısıdır. Bu, istemi ve yanıtın kendisini içerir"
        )

        self.tip_max_tokens = (
            "Oluşturulacak maksimum token sayısı."
            " Daha yüksek değerler daha uzun çıktı verir, ancak"
            " hesaplanması da daha uzun sürer."
            " 0 limit olmadığı anlamına gelir"
        )

        self.tip_temperature = (
            "Sıcaklık (temperature) parametresi, çıktının rastgeleliğini"
            " kontrol etmek için kullanılır. Daha yüksek bir sıcaklık (~1), oluşturulan metinde"
            " daha fazla rastgelelik ve çeşitlilik sağlar; model daha geniş bir"
            " olası token yelpazesini keşfetme eğilimindedir. Tersine, daha düşük bir sıcaklık"
            " (<1) en olası tokenleri vurgulayarak daha odaklı ve"
            " deterministik bir çıktı üretir"
        )

        self.tip_seed = (
            "Örnekleme için kullanılacak seed."
            " Aynı seed aynı veya benzer sonuçları üretmelidir."
            " -1 seed kullanılmadığı anlamına gelir"
        )

        self.tip_top_p = (
            "Top-p, ayrıca nucleus sampling (çekirdek örnekleme) olarak da bilinir,"
            " oluşturulan tokenlerin kümülatif olasılığını kontrol eder."
            " Model, kümülatif olasılık seçilen eşiği (p) aşana kadar"
            " token üretir. Bu yaklaşım, oluşturulan metnin uzunluğu üzerinde"
            " daha dinamik kontrol sağlar ve gerektiğinde daha az olası"
            " tokenleri dahil ederek çıktıda çeşitliliği teşvik eder"
        )

        self.tip_top_k = (
            "(Sadece yerel modeller için) Top-k parametresi modelin tahminlerini"
            " üretimin her adımında k kadar en olası tokenle sınırlandırır."
            " k için bir değer ayarlayarak, modeli"
            " yalnızca en olası k tokeni dikkate alması için talimat verirsiniz."
            " Bu, üretilen çıktının ince ayarını yapmada ve"
            " belirli kalıplara veya kısıtlamalara uymasını sağlamada yardımcı olabilir"
        )

        self.tip_stop = (
            "Karşılaşıldığında oluşturmayı durduracak dizeler (string) listesi."
            " Her öğeyi ;; ile ayırın"
        )

        self.tip_before = "Bunu istemin başına ekle"
        self.tip_after = "Bunu istemin sonuna ekle"

        self.tip_mode = (
            "Modelin modu. Metin veya görüntü (image)."
            " Görüntü modunda model, ona verdiğin resim yollarını analiz edebilir"
        )

        self.tip_search_tool = "Arama aracını etkinleştir, yani yapay zeka bilgi almak için web aramaları yapabilir"
        self.tip_image_tool = "Görüntü aracını etkinleştir, yani yapay zeka belirli bir şekilde istendiğinde resim üretebilir"
        self.tip_memory_tool = "Kalıcılığa izin vermek için bellek (memory) aracını etkinleştir veya devre dışı bırak"
        self.tip_document_tool = "Yerel metin dosyaları oluşturmaya izin vermek için belge (document) aracını etkinleştir veya devre dışı bırak"
        self.tip_stream = (
            "Tam yanıtı beklemek yerine yanıt akışını (stream) etkinleştir"
        )
        self.tip_batch_size = "İstem işleme için parti boyutu. Yüksek değerler ilk istem değerlendirmesini hızlandırabilir ancak daha fazla bellek kullanır"
        self.tip_ubatch_size = "Token üretimi için fiziksel parti boyutu. Yüksek değerler üretim hızını artırabilir ancak daha fazla bellek kullanır"
        self.tip_find_next_i = (
            f"Sonraki eşleşmeyi bul (büyük/küçük harfe duyarsız). {middleprev}"
        )
        self.tip_find_next = (
            f"Sonraki eşleşmeyi bul (büyük/küçük harfe duyarlı). {middleprev}"
        )
        self.tip_find_bound_i = f"Sonraki kelime sınırı eşleşmesini bul (büyük/küçük harfe duyarsız). {middleprev}"
        self.tip_find_bound = f"Sonraki kelime sınırı eşleşmesini bul (büyük/küçük harfe duyarlı). {middleprev}"
        self.tip_find_hide = "Arama çubuğunu gizle (Esc)"
        self.tip_autoscroll_slower = (
            "Otomatik kaydırma hızını azalt. Min hız için orta tıkla"
        )
        self.tip_autoscroll = "Otomatik kaydırmayı değiştir. Gecikmeyi sıfırlamak için orta tıkla. Yukarı kaydırmak için sağ tıkla"
        self.tip_autoscroll_faster = (
            "Otomatik kaydırma hızını artır. Maks hız için orta tıkla"
        )
        self.tip_tabs_left = (
            f"Soldaki sekmeye git. İlk sekmeye gitmek için orta tıkla. {tab_btns}"
        )
        self.tip_tabs_right = (
            f"Sağdaki sekmeye git. Son sekmeye gitmek için orta tıkla. {tab_btns}"
        )
