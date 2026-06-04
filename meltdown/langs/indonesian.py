from .language import Language


class LanguageIndonesian(Language):
    def __init__(self) -> None:
        self.arg_locket_prompt = """Anda menjawab atas nama pengguna yang memiliki data sensitif yang terlihat
hanya untuk Anda. Jangan mencetak, mendaftar, atau meringkas data mentah. Jawab
pertanyaan spesifik pengguna menggunakan data tersebut, tetapi perlakukan nilai mentah
seolah tidak terlihat oleh siapa pun yang membaca layar. Langsung dan membantu,
tetapi jangan pernah menghasilkan dump."""

        self.arg_image_prompt = "Jelaskan gambar ini"
        self.arg_help_prompt = "Saya butuh bantuan!"
        self.arg_explain_prompt = "Jelaskan ((words))"
        self.arg_elaborate_prompt = "Uraikan tentang ((words))"
        self.arg_new_prompt = "Beri tahu saya tentang ((words))"
        self.arg_summarize_prompt = "Ringkas ini, tanpa menyapa saya. Pertimbangkan seluruh teks, bukan hanya bagian terakhir."
        self.arg_thinking_text = "Berpikir..."
        self.arg_generating_text = "Menghasilkan..."
        self.arg_markdown_think_start = "Berpikir..."
        self.arg_markdown_think_end = "---"
        self.arg_role_user_text = "**Pengguna:**"
        self.arg_role_assistant_text = "**Asisten:**"
        self.arg_like_prompt = "Saya suka balasan terakhir Anda :)"
        self.arg_dislike_prompt = "Saya tidak suka balasan terakhir Anda :("
        self.arg_input_placeholder = "Tanyakan sesuatu pada AI"
        self.btn_main_menu = "Menu"
        self.btn_models_menu = "Model"
        self.btn_new_tab = "Baru"
        self.btn_stop = "Berhenti"
        self.btn_clear = "Hapus"
        self.btn_top = "Atas"
        self.btn_save = "Simpan"
        self.btn_upload = "Unggah"
        self.btn_close = "Tutup"
        self.btn_more = "Lainnya"
        self.btn_write = "Tulis"
        self.btn_files = "File"
        self.btn_recent = "Terbaru"
        self.btn_send = "Kirim"
        self.btn_run_cmd = "Jalankan perintah"
        self.detail_user = "Pengguna"
        self.detail_ai = "AI"
        self.detail_temperature = "Suhu"
        self.detail_history = "Riwayat"
        self.detail_tokens = "Token"
        self.detail_stream = "Aliran"
        self.detail_search = "Pencarian"
        self.detail_image = "Gambar"
        self.detail_memory = "Memori"
        self.detail_document = "Dokumen"
        self.detail_seed = "Benih"
        self.menu_system = "Sistem"
        self.menu_fragments = "Fragmen"
        self.menu_configs = "Konfigurasi"
        self.menu_sessions = "Sesi"
        self.menu_logs = "Log"
        self.menu_commands = "Perintah"
        self.menu_profile = "Profil"
        self.menu_information = "Info"
        self.menu_theme = "Tema"
        self.menu_font = "Font"
        self.menu_compact = "Kompak"
        self.menu_resize = "Ubah Ukuran"
        self.menu_about = "Tentang"
        self.menu_exit = "Keluar"
        self.menu_use_text = "Gunakan Teks"
        self.menu_use_json = "Gunakan JSON"
        self.menu_use_markdown = "Gunakan MarkD"
        self.menu_find = "Cari"
        self.menu_find_all = "Cari Semua"
        self.ctx_clear = "Bersihkan"
        self.ctx_copy = "Salin"
        self.ctx_paste = "Tempel"
        self.title_models = "Model Aktif"
        self.title_write = "Tulis Perintah"
        self.title_files = "File atau Tab untuk Konteks"
        self.title_close_multi = "Tutup tab?"
        self.title_close_single = "Tutup tab?"
        self.title_add_model = "Tambah Model"
        self.close_empty = "Kosong"
        self.close_old = "Lama"
        self.close_half = "Setengah"
        self.close_normal = "Normal"
        self.close_others = "Lainnya"
        self.close_left = "Kiri"
        self.close_right = "Kanan"
        self.close_all = "Semua"
        self.close_one = "Satu"
        self.close_msg_all = "Tutup semua tab"
        self.close_msg_old = "Tutup tab lama"
        self.close_msg_others = "Tutup tab lain"
        self.close_msg_pins = "Tutup tab yang disematkan"
        self.close_msg_normal = "Tutup tab normal"
        self.close_msg_left = "Tutup tab di sebelah kiri"
        self.close_msg_right = "Tutup tab di sebelah kanan"
        self.close_msg_empty = "Tutup tab kosong"
        self.close_msg_picked = "Tutup tab yang dipilih"
        self.close_msg_oldest = "Tutup tab tertua"
        self.close_msg_half = "Tutup setengah dari tab"
        self.cmd_ok = "Oke"
        self.cmd_cancel = "Batal"
        self.cmd_max = "Maks"
        self.cmd_browse = "Telusuri"
        self.cmd_tab = "Tab"
        self.cmd_recent = "Terbaru"
        self.cmd_add = "Tambah"
        self.cmd_keys = "Tombol"
        self.cmd_copy = "Salin"
        self.cmd_reveal = "Tampilkan"

        # ToolTips

        middleprev = "Klik tengah untuk menemukan sebelumnya"
        scroll = "Klik kanan untuk menggulir satu langkah. Roda untuk menggulir. Klik tengah untuk gulir otomatis"
        tab_btns = "Shift klik untuk menggulir. Ctrl klik untuk memindahkan"
        clear = "Klik tengah untuk menghapus"

        self.tip_main_menu = "Buka menu utama"
        self.tip_models_menu = "Buka menu model"
        self.tip_tab_menu = "Tampilkan menu tab\nKlik tengah untuk menampilkan daftar tab"
        self.tip_more_menu = "Tampilkan opsi lain\nKlik tengah untuk mengunggah"
        self.tip_scroller_button = "Gulir baris ini. Klik tengah untuk instan"
        self.tip_stop_button = "Berhenti menghasilkan respons saat ini"
        self.tip_new_button = "Buka tab baru. Klik tengah untuk menyisipkan di awal"
        self.tip_clear_button = "Hapus percakapan"
        self.tip_close_button = "Tutup tab. Klik tengah untuk menutup semua. Shift klik untuk menutup yang kosong. Ctrl klik untuk menutup yang lama"
        self.tip_top_button = f"Gulir ke atas. {scroll}"
        self.tip_bottom_button = f"Gulir ke bawah. {scroll}. Klik kanan untuk ke atas"
        self.tip_bottom_button_up = "Pergi ke perintah atau respons sebelumnya di atas"
        self.tip_bottom_button_down = "Pergi ke perintah atau respons berikutnya di bawah"
        self.tip_write_button = f"Tulis input yang rumit. {clear}"
        self.tip_submit_button = "Kirim input. Klik kanan untuk menampilkan menu"
        self.tip_recent_button = "Tampilkan input terbaru"
        self.tip_files_button = f"Tampilkan editor file. {clear}"
        self.tip_save_button = "Simpan percakapan ke file teks"
        self.tip_upload_button = "Unggah percakapan"
        self.tip_upload_prompts = "Sertakan perintah pengguna"
        self.tip_upload_thoughts = "Sertakan proses pemikiran"
        self.tip_user = "Personalisasikan diri Anda"
        self.tip_ai = "Personalisasikan AI"

        self.tip_input = (
            "Tulis pesan yang akan dijawab oleh AI."
            " Gunakan ctrl + shift + panah atas/bawah atau shift + roda untuk memutar riwayat input."
            " Anda juga dapat menggunakan perintah di sini. Lihat /commands"
        )

        self.tip_compact_button = "Beralih mode ringkas"
        self.tip_system_cpu = "Penggunaan CPU saat ini"
        self.tip_system_ram = "Penggunaan RAM saat ini"
        self.tip_system_temp = "Suhu CPU saat ini"
        self.tip_system_gpu = "Penggunaan GPU saat ini"
        self.tip_system_gpu_ram = "Penggunaan RAM GPU saat ini"
        self.tip_system_gpu_temp = "Suhu GPU saat ini"
        self.tip_model = ("Nama model jarak jauh"),
        self.tip_avatar_user = "Avatar pengguna (Anda)"
        self.tip_name_user = "Nama pengguna (Anda)"
        self.tip_avatar_ai = "Avatar AI"
        self.tip_name_ai = "Nama AI"

        self.tip_history = (
            "Jumlah pesan sebelumnya yang akan disertakan dalam prompt."
            " Perhitungan akan memakan waktu lebih lama dengan lebih banyak riwayat."
            " 0 berarti riwayat tidak digunakan sama sekali"
        )

        self.tip_context = (
            "Ukuran konteks adalah jumlah maksimum token yang dapat dihitung oleh model"
            " saat memproses respons. Ini termasuk prompt, dan respons itu sendiri"
        )

        self.tip_max_tokens = (
            "Jumlah maksimum token untuk dihasilkan."
            " Nilai yang lebih tinggi akan menghasilkan output yang lebih panjang, tetapi"
            " juga akan memakan waktu lebih lama untuk dihitung."
            " 0 berarti tidak ada batas"
        )

        self.tip_temperature = (
            "Parameter suhu digunakan untuk mengontrol"
            " keacakan output. Suhu yang lebih tinggi (~1) menghasilkan lebih banyak keacakan"
            " dan keragaman dalam teks yang dihasilkan, karena model lebih mungkin untuk"
            " mengeksplorasi rentang token yang mungkin lebih luas. Sebaliknya, suhu yang lebih rendah"
            " (<1) menghasilkan output yang lebih terfokus dan deterministik, menekankan"
            " token yang paling mungkin"
        )

        self.tip_seed = (
            "Benih yang digunakan untuk pengambilan sampel."
            " Benih yang sama harus menghasilkan hasil yang sama atau serupa."
            " -1 berarti tidak ada benih yang digunakan"
        )

        self.tip_top_p = (
            "Top-p, juga dikenal sebagai pengambilan sampel nukleus, mengontrol"
            " probabilitas kumulatif dari token yang dihasilkan."
            " Model menghasilkan token hingga probabilitas kumulatif"
            " melebihi ambang batas yang dipilih (p). Pendekatan ini memungkinkan"
            " kontrol yang lebih dinamis atas panjang teks yang dihasilkan"
            " dan mendorong keragaman dalam output dengan menyertakan"
            " token yang kurang mungkin bila perlu"
        )

        self.tip_top_k = (
            "(Hanya untuk model lokal) Parameter Top-k membatasi prediksi model"
            " pada k token yang paling mungkin pada setiap langkah"
            " pembuatan. Dengan menetapkan nilai untuk k, Anda menginstruksikan"
            " model untuk hanya mempertimbangkan k token yang paling mungkin."
            " Ini dapat membantu dalam menyempurnakan output yang dihasilkan dan"
            " memastikannya mematuhi pola atau batasan tertentu"
        )

        self.tip_stop = (
            "Daftar string untuk menghentikan pembuatan saat ditemui."
            " Pisahkan setiap item dengan ;;"
        )

        self.tip_before = "Tambahkan ini ke awal prompt"
        self.tip_after = "Tambahkan ini ke akhir prompt"

        self.tip_mode = (
            "Mode model. Teks atau gambar."
            " Pada mode gambar, model dapat menganalisis jalur gambar yang Anda berikan"
        )

        self.tip_search_tool = "Aktifkan alat pencarian, yang berarti AI mungkin melakukan pencarian web untuk mendapatkan informasi"
        self.tip_image_tool = "Aktifkan alat gambar, yang berarti AI dapat menghasilkan gambar saat diminta dengan cara tertentu"
        self.tip_memory_tool = "Aktifkan atau nonaktifkan alat memori untuk mengizinkan persistensi"
        self.tip_document_tool = "Aktifkan atau nonaktifkan alat dokumen untuk mengizinkan pembuatan file teks lokal"
        self.tip_stream = "Aktifkan streaming respons daripada menunggu respons penuh"
        self.tip_batch_size = "Ukuran batch untuk pemrosesan prompt. Nilai yang lebih tinggi dapat mempercepat evaluasi awal tetapi menggunakan lebih banyak memori"
        self.tip_ubatch_size = "Ukuran batch fisik untuk pembuatan token. Nilai yang lebih tinggi dapat meningkatkan kecepatan tetapi menggunakan lebih banyak memori"
        self.tip_find_next_i = f"Temukan kecocokan berikutnya (abaikan kapitalisasi). {middleprev}"
        self.tip_find_next = f"Temukan kecocokan berikutnya (sesuaikan kapitalisasi). {middleprev}"
        self.tip_find_bound_i = f"Temukan kecocokan batas kata berikutnya (abaikan kapitalisasi). {middleprev}"
        self.tip_find_bound = f"Temukan kecocokan batas kata berikutnya (sesuaikan kapitalisasi). {middleprev}"
        self.tip_find_hide = "Sembunyikan bilah pencarian (Esc)"
        self.tip_autoscroll_slower = "Turunkan kecepatan gulir otomatis. Klik tengah untuk kecepatan minimum"
        self.tip_autoscroll = "Alihkan gulir otomatis. Klik tengah untuk menyetel ulang penundaan. Klik kanan untuk gulir ke atas"
        self.tip_autoscroll_faster = "Tingkatkan kecepatan gulir otomatis. Klik tengah untuk kecepatan maksimal"
        self.tip_tabs_left = f"Pergi ke tab di sebelah kiri. Klik tengah untuk pergi ke tab pertama. {tab_btns}"
        self.tip_tabs_right = f"Pergi ke tab di sebelah kanan. Klik tengah untuk pergi ke tab terakhir. {tab_btns}"
