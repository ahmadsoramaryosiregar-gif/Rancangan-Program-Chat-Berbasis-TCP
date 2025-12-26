import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, Listbox
import datetime

class UiServer:
    def __init__(self, root):
        self.root = root
        self.root.title("HACKERCHAT SERVER")
        self.root.geometry("650x500")
        
        # LOG FILE
        self.log_file = "server_log.txt"
        
        # TEMA
        self.bg_color = "#111111"
        self.fg_color = "#00ff00"
        self.accent_color = "#222222"
        self.font_console = ("Consolas", 10)
        self.root.configure(bg=self.bg_color)

        # LAYOUT GRID
        self.root.columnconfigure(0, weight=3)
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(1, weight=1)

        # Tombol & IP
        header_frame = tk.Frame(root, bg=self.bg_color)
        header_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=10)

        # Tombol Start
        self.start_btn = tk.Button(header_frame, text="[ INITIATE SYSTEM ]", command=self.start_server, bg="#008800", fg="white", font=("Consolas", 11, "bold"), bd=2, relief="raised")
        self.start_btn.pack(side=tk.LEFT, fill="x", expand=True, padx=(0, 10))
        
        # Label IP 
        self.ip_label = tk.Label(header_frame, text="IP: WAITING...", bg="black", fg="yellow", font=("Consolas", 12, "bold"), padx=10, pady=5, bd=2, relief="sunken")
        self.ip_label.pack(side=tk.RIGHT)

        # Log Area
        self.log_area = scrolledtext.ScrolledText(root, bg="black", fg=self.fg_color, font=self.font_console, insertbackground="white", bd=2, relief="sunken")
        self.log_area.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=10)
        
        # Client List Area
        self.list_frame = tk.Frame(root, bg=self.accent_color, bd=2, relief="sunken")
        self.list_frame.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=10)
        
        tk.Label(self.list_frame, text="CONNECTED CLIENT", bg=self.accent_color, fg="white", font=("Consolas", 10, "bold"), pady=5).pack(fill="x")
        
        self.client_listbox = Listbox(self.list_frame, bg="black", fg="cyan", font=self.font_console, bd=0, highlightthickness=0)
        self.client_listbox.pack(fill="both", expand=True, padx=2, pady=2)

        # DATA
        self.server_socket = None
        self.clients = {}  # Dictionary {client_id: socket}
        self.lock = threading.Lock()

    def get_local_ip(self):
        #Mendeteksi IP LAN fisik
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except:
            return "127.0.0.1"

    def log(self, msg):
        #Log ke GUI dan File External
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {msg}"
        
        # memperbarui GUI log area
        self.log_area.insert(tk.END, log_entry + "\n")
        self.log_area.see(tk.END)
        
        # simpan log ke file external 
        try:
            with open(self.log_file, "a") as f:
                f.write(log_entry + "\n")
        except Exception as e:
            print(f"Gagal menulis log: {e}")

    def update_active_list(self):
        # Update Listbox Server & Broadcast data list ke semua Client
        active_ids = list(self.clients.keys())
        # Update GUI Server
        self.client_listbox.delete(0, tk.END)
        for cid in active_ids:
            self.client_listbox.insert(tk.END, cid) 
        # Protocol Broadcast List
        list_str = "LIST:" + ",".join(active_ids)
        self.broadcast_system(list_str)

    def broadcast_system(self, message):
        # Kirim pesan sistem tersembunyi ke semua client.
        with self.lock:
            for sock in self.clients.values():
                try: sock.send(message.encode('ascii'))
                except: pass

    def start_server(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.bind(('0.0.0.0', 12345))
            self.server_socket.listen(5)
            
            local_ip = self.get_local_ip()
            self.ip_label.config(text=f"IP: {local_ip}")
            
            self.log(">> SYSTEM ONLINE. LISTENING ON PORT 12345")
            self.log(f">> HOST IP: {local_ip}")
            self.log(f">> Log disimpan di: {self.log_file}")
            
            self.start_btn.config(state='disabled')
            threading.Thread(target=self.accept_clients, daemon=True).start()
        except Exception as e:
            self.log(f"!! CRITICAL ERROR: {e}")

    def accept_clients(self):
        while True:
            try:
                client_sock, addr = self.server_socket.accept()
                # Terima ID Client
                client_id = client_sock.recv(1024).decode('ascii')
                
                with self.lock:
                    self.clients[client_id] = client_sock
                
                self.log(f">> NEW CONNECTION: {client_id} [{addr[0]}]")
                self.root.after(0, self.update_active_list)
                
                threading.Thread(target=self.handle_client, args=(client_sock, client_id), daemon=True).start()
            except:
                break

    def handle_client(self, conn, c_id):
        try:
            conn.send(f"Welcome to HackerChat, {c_id}.".encode('ascii'))
            while True:
                data = conn.recv(1024).decode('ascii')
                if not data: break
                # Variabel Waktu untuk Timestamp
                current_time = datetime.datetime.now().strftime("%H:%M:%S")
                # Routing Pesan
                if data.startswith("ALL:"):
                    _, msg = data.split(":", 1)
                    formatted_msg = f"([{current_time}] BROADCAST {c_id}): {msg}"
                    self.log(f"[CHAT] {formatted_msg}") # Log di server juga
                    self.broadcast_user_msg(formatted_msg, c_id)
                
                elif data.startswith("TO:"):
                    try:
                        _, target, msg = data.split(":", 2)
                        formatted_msg = f"([{current_time}] PRIVATE {c_id}): {msg}"
                        self.log(f"[CHAT] {c_id} -> {target}: {msg}") # Log di server
                        
                        # --- MODIFIKASI: Cek Keberhasilan Kirim ---
                        # Fungsi send_private sekarang mengembalikan True/False
                        sent_success = self.send_private(target, formatted_msg)
                        
                        if not sent_success:
                            # Jika Gagal (Target tidak ada di Dictionary)
                            error_msg = f"[SYSTEM] ERROR: User '{target}' tidak ditemukan/offline."
                            try: conn.send(error_msg.encode('ascii'))
                            except: pass
                            
                    except ValueError:
                        pass
        except Exception as e:
            self.log(f"!! ERROR {c_id}: {e}")
        finally:
            with self.lock:
                if c_id in self.clients:
                    del self.clients[c_id]
            conn.close()
            self.log(f"<< DISCONNECT: {c_id}")
            self.root.after(0, self.update_active_list)

    def broadcast_user_msg(self, message, sender_id):
        with self.lock:
            for uid, sock in self.clients.items():
                if uid != sender_id:
                    try: sock.send(message.encode('ascii'))
                    except: pass

    def send_private(self, target_id, message):
       # Kirim pesan privat ke target_id. Kembalikan True jika berhasil, False jika gagal.
        with self.lock:
            target_sock = self.clients.get(target_id)
            if target_sock:
                try: 
                    target_sock.send(message.encode('ascii'))
                    return True # Berhasil
                except: 
                    pass
            return False # Gagal

if __name__ == "__main__":
    root = tk.Tk()
    app = UiServer(root)
    root.mainloop()