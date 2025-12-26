import socket
import tkinter as tk
from tkinter import scrolledtext, messagebox, Listbox
import threading
import datetime

class UIClient:
    def __init__(self, root, client_id):
        self.root = root
        self.client_id = client_id
        self.root.title(f"HackerChat - {client_id} ")
        self.root.geometry("750x600")
        self.log_file = f"client_{client_id}_log.txt"
        # mengatur warna + tema
        self.bg_color = "#050505"          
        self.fg_color = "#39ff14"       # hijau hengker
        self.input_bg = "#202020"
        self.font_pixel = ("Courier New", 10, "bold") 
        self.root.configure(bg=self.bg_color)
         #UI
        self.root.columnconfigure(0, weight=3)  
        self.root.columnconfigure(1, weight=1) 
        self.root.rowconfigure(1, weight=1)
        #Bagian Header
        header_frame = tk.Frame(root, bg=self.bg_color, bd=1, relief="solid") 
        header_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=10)
        tk.Label(header_frame, text="SERVER IP:", bg=self.bg_color, fg=self.fg_color, font=self.font_pixel).pack(side=tk.LEFT)
        self.ip_entry = tk.Entry(header_frame, bg=self.input_bg, fg="white", insertbackground="white", font=self.font_pixel, width=15, bd=2, relief="sunken")
        self.ip_entry.insert(0, "10.85.55.200")
        self.ip_entry.pack(side=tk.LEFT, padx=5)
        self.btn_connect = tk.Button(header_frame, text="[ CONNECT ]", command=self.connect, bg=self.fg_color, fg="black", font=self.font_pixel, activebackground="white")
        self.btn_connect.pack(side=tk.LEFT, padx=10)
        self.lbl_status = tk.Label(header_frame, text="STATUS: OFFLINE", bg=self.bg_color, fg="red", font=self.font_pixel)
        self.lbl_status.pack(side=tk.RIGHT, padx=10)
        #chatlog (kiri)
        self.chat_area = scrolledtext.ScrolledText(root, bg="#000000", fg=self.fg_color, font=("Consolas", 10), insertbackground=self.fg_color, bd=2, relief="sunken")       
        self.chat_area.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=5)
        self.chat_area.config(state='disabled')
        # Client list (kanan)
        list_frame = tk.LabelFrame(root, text=" DETECTED UNITS ", bg=self.bg_color, fg=self.fg_color, font=self.font_pixel)
        list_frame.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=5)
        tk.Label(list_frame, text="[CLICK TO SELECT]", bg=self.bg_color, fg="gray", font=("Arial", 8)).pack()
        self.client_listbox = Listbox(list_frame, bg="#111", fg="cyan", font=self.font_pixel, selectbackground=self.fg_color, selectforeground="black", bd=0, highlightthickness=0)
        self.client_listbox.pack(fill="both", expand=True, padx=5, pady=5)
        self.client_listbox.bind('<<ListboxSelect>>', self.on_select_client)
        # INPUT AREA (Bawah) 
        input_frame = tk.Frame(root, bg=self.bg_color, bd=2, relief="solid")        
        input_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=10)
        # Target Field
        tk.Label(input_frame, text="TARGET >", bg=self.bg_color, fg=self.fg_color, font=self.font_pixel).pack(side=tk.LEFT, padx=5)       
        self.target_entry = tk.Entry(input_frame, width=12, bg=self.input_bg, fg="white", insertbackground="white", font=self.font_pixel)
        self.target_entry.insert(0, "ALL")
        self.target_entry.pack(side=tk.LEFT)
        # Tombol Reset
        tk.Button(input_frame, text="[ALL]", command=lambda: [self.target_entry.delete(0,tk.END), self.target_entry.insert(0,"ALL")], bg="#333", fg="white", font=("Arial", 8), bd=1).pack(side=tk.LEFT, padx=2) 
        # Message Field
        tk.Label(input_frame, text="MSG >", bg=self.bg_color, fg=self.fg_color, font=self.font_pixel).pack(side=tk.LEFT, padx=(10,0))        
        self.msg_entry = tk.Entry(input_frame, bg=self.input_bg, fg="white", insertbackground="white", font=self.font_pixel)
        self.msg_entry.pack(side=tk.LEFT, fill="x", expand=True, padx=5)
        self.msg_entry.bind("<Return>", self.send_message)
        # Tombol kirim
        tk.Button(input_frame, text="[ SEND ]", command=self.send_message, bg=self.fg_color, fg="black", font=self.font_pixel).pack(side=tk.RIGHT, padx=5, pady=5)        
        self.sock = None
        self.running = False

    def log(self, msg):
        """Mencatat Log ke GUI dan File External tanpa double timestamp."""
        # Jika pesan belum diawali '[' (berarti belum ada timestamp dari server)
        if not msg.strip().startswith("["):
            timestamp = datetime.datetime.now().strftime("%H:%M")
            log_entry = f"[{timestamp}] {msg}"
        else:
            log_entry = msg

        # GUI
        self.chat_area.config(state='normal')
        self.chat_area.insert(tk.END, log_entry + "\n")
        self.chat_area.see(tk.END)
        self.chat_area.config(state='disabled')
        # File External
        try:
            with open(self.log_file, "a") as f:
                f.write(log_entry + "\n")
        except Exception:
            pass 

    def connect(self):
        host = self.ip_entry.get()
        port = 12345
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((host, port))
            self.sock.send(self.client_id.encode('ascii'))
            self.log(f">> SYSTEM ONLINE: Terhubung ke {host}")
            self.log(f">> Saving logs to: {self.log_file}")
            
            self.lbl_status.config(text="STATUS: ONLINE", fg=self.fg_color)
            self.btn_connect.config(state='disabled', bg="#333", fg="gray")
            self.ip_entry.config(state='disabled')
            
            self.running = True
            threading.Thread(target=self.receive_loop, daemon=True).start()
        except Exception as e:
            messagebox.showerror("Error", f"Connection Failed: {e}")

    def on_select_client(self, event):
        selection = self.client_listbox.curselection()
        if selection:
            name = self.client_listbox.get(selection[0])
            name = name.split(" ")[0]
            if name != self.client_id:
                self.target_entry.delete(0, tk.END)
                self.target_entry.insert(0, name)
                self.msg_entry.focus_set()

    def update_list(self, raw_data):
        try:
            _, content = raw_data.split(":", 1)
            clients = content.split(",")
            
            self.client_listbox.delete(0, tk.END)
            for c in clients:
                if c == self.client_id:
                    self.client_listbox.insert(tk.END, f"{c} (YOU)")
                    self.client_listbox.itemconfig(tk.END, {'fg': 'white'})
                else:
                    self.client_listbox.insert(tk.END, c)
        except:
            pass

    def send_message(self, event=None):
        if not self.sock: return
        
        target = self.target_entry.get().strip()
        msg = self.msg_entry.get().strip()
        
        if target and msg:
            try:
                full_msg = ""
                if target.upper() == "ALL":
                    full_msg = f"ALL:{msg}"
                    self.log(f">> [BROADCAST]: {msg}")
                else:
                    full_msg = f"TO:{target}:{msg}"
                    self.log(f">> [PVT -> {target}]: {msg}")
                
                self.sock.send(full_msg.encode('ascii'))
                self.msg_entry.delete(0, tk.END)
                
                if msg.lower() == "exit":
                    self.running = False
                    self.sock.close()
                    self.root.quit()
            except:
                self.log("TRANSMISSION ERROR")

    def receive_loop(self):
        while self.running:
            try:
                data = self.sock.recv(1024).decode('ascii')
                if not data: break
                if data.startswith("LIST:"):
                    self.root.after(0, lambda: self.update_list(data))
                else:
                    self.log(data)
            except:
                break
        
        self.log("CONNECTION LOST")
        self.lbl_status.config(text="STATUS: OFFLINE", fg="red")
        self.btn_connect.config(state='normal', bg=self.fg_color, fg="black")
        self.ip_entry.config(state='normal')
        self.sock = None

if __name__ == "__main__":
    print("=== HackerChat CLIENT INITIALIZATION ===")
    cid = input("Masukkan Namamu: ")
    root = tk.Tk()
    app = UIClient(root, cid)
    root.mainloop()