MINESWEEPER VERSUS - BAGIAN 4: SETTINGS AND MENU

Isi folder:
- game_settings.py   : menyimpan data pengaturan permainan
- board_limits.py    : memeriksa batas ukuran papan dan jumlah ranjau
- difficulty.py      : menyediakan preset Easy, Medium, dan Hard
- input_validator.py : memeriksa nama pemain dan input Custom
- settings_form.py   : tampilan pilihan kesulitan dan pengaturan papan
- menu_screen.py     : tampilan menu dan nama dua pemain
- demo_menu.py       : program kecil untuk menguji menu bagian 4

ATURAN YANG DIGUNAKAN
Mengikuti agents.md:
- Dua pemain manusia bermain pada satu papan bersama.
- Easy: 9x9 dengan 10 ranjau.
- Medium: 16x16 dengan 40 ranjau.
- Hard: 16x30 dengan 99 ranjau.
- Custom: baris 5-24, kolom 5-30, ranjau 1 sampai (baris x kolom - 9).
- Nama kosong otomatis menjadi Player 1 dan Player 2.

CARA MENCOBA
Pastikan semua file berada di folder yang sama.
Jalankan:
    python demo_menu.py

Catatan:
demo_menu.py hanya untuk mengetes tampilan bagian 4.
Saat digabung ke proyek utama, MenuScreen dipanggil dari App atau file utama.
Callback on_start menerima tiga data:
    on_start(player1, player2, settings)

PENYESUAIAN DENGAN MATERI
- Class dan object: GameSettings, Difficulty, BoardLimits, InputValidator.
- Function/method: pemisahan tugas ke method kecil.
- try/except: menangani input yang bukan angka.
- Tkinter: Frame, Label, Entry, Button, command, pack, grid, mainloop.
- Algoritma: input nama -> pilih kesulitan -> validasi -> kirim pengaturan.
- Recursion tidak dipaksakan ke menu karena menu bukan masalah rekursif.

