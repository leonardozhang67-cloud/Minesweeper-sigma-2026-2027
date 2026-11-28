BAGIAN 4 - SETTINGS AND MENU

Isi folder:
- game_settings.py
- board_limits.py
- difficulty.py
- input_validator.py
- settings_form.py
- menu_screen.py
- demo_menu.py (hanya untuk mencoba menu)

Cara mencoba:
1. Simpan semua file dalam folder yang sama.
2. Buka terminal pada folder tersebut.
3. Jalankan: python demo_menu.py

Menu akan memanggil callback dengan urutan:
on_start(nama_pemain_1, nama_pemain_2, game_settings)

Objek GameSettings memiliki:
- rows
- cols
- mines
- label

Catatan integrasi:
File ini mengikuti rancangan agents.md. Saat digabung ke minesweeper.py,
urutan class dan pemanggilan callback perlu disesuaikan dengan App dan
Game milik kelompok. demo_menu.py tidak termasuk file akhir.
