import socket, json, subprocess, threading, concurrent.futures
import tkinter as tk

def ip_bul():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    return s.getsockname()[0].rsplit('.', 1)[0] + '.' 

def ping_at(ip):
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    
    komut = ["ping", "-n", "1", "-w", "300", ip]
    sonuc = subprocess.run(komut, startupinfo=si, stdout=subprocess.DEVNULL)
    
    return ip if sonuc.returncode == 0 else None

def taramayi_baslat():
    btn.config(state=tk.DISABLED)
    txt.delete(1.0, tk.END)
    taban_ip = ip_bul()
    acik_cihazlar = []

    def arka_plan_islemi():
        with concurrent.futures.ThreadPoolExecutor(50) as isci:
            gorevler = [isci.submit(ping_at, f"{taban_ip}{i}") for i in range(1, 255)]
            
            for i, islem in enumerate(concurrent.futures.as_completed(gorevler), 1):
                if islem.result():
                    acik_cihazlar.append(islem.result())
                
                root.after(0, lambda v=i: lbl.config(text=f"Taranan: {v} / 254"))
        
        acik_cihazlar.sort(key=lambda x: int(x.split('.')[-1]))
        json_sonuc = json.dumps({"aktif_cihazlar": acik_cihazlar}, indent=4)
        
        root.after(0, lambda: txt.insert(tk.END, json_sonuc))
        root.after(0, lambda: btn.config(state=tk.NORMAL))

    threading.Thread(target=arka_plan_islemi, daemon=True).start()

root = tk.Tk()
root.title("Ağ Tarayıcı")
root.geometry("400x350")

btn = tk.Button(root, text="Taramayı Başlat", command=taramayi_baslat, bg="green", fg="white", font=("Arial", 12))
btn.pack(pady=10)

lbl = tk.Label(root, text="Hazır", font=("Arial", 10))
lbl.pack()

txt = tk.Text(root, width=45, height=13)
txt.pack(pady=10)

root.mainloop()