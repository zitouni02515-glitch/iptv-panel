import customtkinter as ctk
import requests
import base64
import json
import collections
from tkinter import filedialog # Pour choisir où enregistrer

class MarvalIptvFull(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("MARVAL IPTV - FULL EXTRACTOR")
        self.geometry("800x650")
        ctk.set_appearance_mode("dark")
        
        # Variables de connexion
        self.url = "http://marveltv.in/tcode/v1/marvel.php"
        self.key = "9yLxnB0XIO"
        self.ua = "HAHA IPTV 2000plus 2.1.1"
        self.last_channels_data = "" # Stockage pour la sauvegarde

        # UI
        self.label = ctk.CTkLabel(self, text="MARVAL SYSTEM : ACTIVE & CHANNELS", font=("Arial", 20, "bold"))
        self.label.pack(pady=10)

        self.f = ctk.CTkFrame(self)
        self.f.pack(padx=20, pady=5, fill="x")
        
        self.e_mac = ctk.CTkEntry(self.f, placeholder_text="MAC", width=180)
        self.e_mac.grid(row=0, column=0, padx=5, pady=10)
        self.e_sn = ctk.CTkEntry(self.f, placeholder_text="SN", width=180)
        self.e_sn.grid(row=0, column=1, padx=5, pady=10)
        self.e_code = ctk.CTkEntry(self.f, placeholder_text="CODE", width=180)
        self.e_code.grid(row=0, column=2, padx=5, pady=10)

        # Boutons
        self.btn_run = ctk.CTkButton(self, text="EXTRACT ALL DATA", command=self.start, fg_color="green")
        self.btn_run.pack(pady=5)

        self.btn_save = ctk.CTkButton(self, text="SAVE CHANNELS (.txt)", command=self.save_to_file, fg_color="blue")
        self.btn_save.pack(pady=5)

        self.txt = ctk.CTkTextbox(self, width=750, height=350)
        self.txt.pack(padx=10, pady=10)

    def _xor(self, data):
        return "".join(chr(ord(data[i]) ^ ord(self.key[i % len(self.key)])) for i in range(len(data)))

    def request_server(self, payload):
        json_str = json.dumps(payload, separators=(',', ':'))
        encrypted = self._xor(json_str)
        hashed = base64.b64encode(encrypted.encode('utf-8')).decode('utf-8')
        
        headers = {"User-Agent": self.ua, "Content-Type": "application/x-www-form-urlencoded"}
        resp = requests.post(self.url, data=f"json={hashed}", headers=headers)
        return self._xor(resp.text)

    def save_to_file(self):
        """Fonction pour sauvegarder les chaînes dans un fichier"""
        if not self.last_channels_data:
            ctk.messagebox.showwarning("Erreur", "Aucune donnée à sauvegarder. Lancez l'extraction d'abord.")
            return
            
        filepath = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if filepath:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(self.last_channels_data)
            self.txt.insert("end", f"\n[OK] Fichier sauvegardé : {filepath}\n")

    def start(self):
        mac = self.e_mac.get("3913137782")
        sn = self.e_sn.get("3913137782")
        code = self.e_code.get("1111111111")
        self.txt.delete("0.0", "end")

        # ETAPE 1 : ACTIVATION
        self.txt.insert("end", "[*] Step 1: Activating Account...\n")
        p1 = {"mode": "active", "code": code, "mac": mac, "sn": sn, "chipid": "", "model": "X2 plus", "firmware_ver": "100"}
        res1 = self.request_server(p1)
        self.txt.insert("end", f"Response: {res1}\n\n")

        # ETAPE 2 : RECUPERATION DES CHAINES
        self.txt.insert("end", "[*] Step 2: Fetching Channels List...\n")
        p2 = {"mode": "channel", "code": code, "mac": mac, "sn": sn, "model": "X2 plus", "cat_id": "686", "from": 0, "lenght": 1000}
        res2 = self.request_server(p2)
        
        try:
            data = json.loads(res2)
            channels = data.get("channels", data) 
            self.last_channels_data = json.dumps(channels, indent=2, ensure_ascii=False) # On stocke pour le bouton SAVE
            self.txt.insert("end", f"[+] Found {len(channels)} channels!\n")
            self.txt.insert("end", self.last_channels_data)
        except:
            self.last_channels_data = res2
            self.txt.insert("end", f"[!] Raw Channel Data: {res2}")

if __name__ == "__main__":
    app = MarvalIptvFull()
    app.mainloop()
