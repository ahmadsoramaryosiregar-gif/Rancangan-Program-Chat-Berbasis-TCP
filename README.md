👾 HackerChat (Python Socket Programming)

Proyek ini adalah aplikasi Chatting Client-Server berbasis GUI (Tkinter) yang dibuat menggunakan Python. Aplikasi ini mendukung komunikasi jaringan lokal (LAN) dengan tema antarmuka "Hacker/Terminal".

🚀 Fitur Utama

Sisi Server (Server_UAS.py)

-Multi-threaded: Mampu menangani banyak client sekaligus.

-Real-time Monitoring: Menampilkan log aktivitas dan daftar client yang terhubung secara real-time.

-Auto IP Detection: Otomatis mendeteksi IP LAN laptop server untuk kemudahan koneksi.

-Broadcasting & Routing: Mendukung pengiriman pesan ke semua (Broadcast) atau personal (Private).

-Log System: Mencatat aktivitas chat ke GUI dan file eksternal (server_log.txt).

Sisi Client (Client_UAS.py)

-Hacker Theme UI: Antarmuka hitam-hijau neon dengan font Monospace.

-Client Discovery: Sidebar otomatis menampilkan daftar user lain yang online.

-Broadcast & Private Message:

-Ketik ALL pada target untuk Broadcast.

-Klik nama user di list untuk Private Chat.

-Network Metrics: Menampilkan RTT (Round Trip Time) dalam milidetik (ms) untuk analisis latensi.

-ASCII Conversion: Fitur eksperimental untuk melihat representasi kode ASCII dari pesan.

🛠️ Prasyarat (Requirements)

Python 3.x

Tkinter (Biasanya sudah terinstall otomatis dengan Python)

Koneksi LAN (WiFi/Hotspot yang sama) untuk pengujian antar laptop.

▶️ Cara Menjalankan

1. Jalankan Server

Buka terminal dan jalankan:

python Server_UAS.py

pencet "INITIALIZE SYSTEM" lalu Catat IP yang muncul di pojok kanan atas aplikasi server (misal: 192.168.1.10).


2. Jalankan Client

Buka terminal baru (bisa di laptop yang sama atau laptop berbeda) dan jalankan:

python Client_UAS.py


3.Masukkan Nama ID kamu dan IP Server yang tertera pada langkah 1.

4.disini kamu bisa menggunakannya untuk chat secara pribadi, ataupun ke semua sekaligus. 
