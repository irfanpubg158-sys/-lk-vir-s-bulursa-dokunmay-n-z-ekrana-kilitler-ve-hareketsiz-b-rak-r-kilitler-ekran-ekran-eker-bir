import cv2
import tkinter as tk
from PIL import Image, ImageTk, ImageFilter, ImageEnhance
import time
import threading
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from email.mime.text import MIMEText
from datetime import datetime

# ── AYARLAR ──────────────────────────────────────────────
KORKUNÇ_SÜRE = 3
ŞİFRE = "drag hyper"
FOTO_KLASÖR = os.path.join(os.path.expanduser("~"), "DragHyper_Fotolar")

GMAIL_GONDEREN = "jfhocigdhgfufu@gmail.com"
GMAIL_SIFRE    = "almm svxj dana wkbp"
GMAIL_ALICI    = "jfjfhfhcvxhdgfd@gmail.com"
# ─────────────────────────────────────────────────────────

os.makedirs(FOTO_KLASÖR, exist_ok=True)

def gmail_gönder(dosya_yolu, dosya_adı):
    try:
        zaman = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        msg = MIMEMultipart()
        msg["From"]    = GMAIL_GONDEREN
        msg["To"]      = GMAIL_ALICI
        msg["Subject"] = f"🐉 DragHyper — Biri Dokundu! {zaman}"
        body = MIMEText(f"""
🐉 DRAGHYPER KİLİT SİSTEMİ

Bilgisayara biri dokundu!
Saat: {zaman}
Fotoğraf ekte.
        """, "plain", "utf-8")
        msg.attach(body)
        with open(dosya_yolu, "rb") as f:
            img_data = f.read()
        img_ek = MIMEImage(img_data, name=dosya_adı)
        msg.attach(img_ek)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_GONDEREN, GMAIL_SIFRE)
            server.sendmail(GMAIL_GONDEREN, GMAIL_ALICI, msg.as_string())
        print(f"✅ Gmail'e gönderildi: {dosya_adı}")
    except Exception as e:
        print(f"❌ Gmail hatası: {e}")

def webcam_fotoğraf_çek():
    cap = cv2.VideoCapture(0)
    time.sleep(0.5)
    ret, frame = cap.read()
    cap.release()
    if not ret:
        return None, None
    zaman = datetime.now().strftime("%Y%m%d_%H%M%S")
    dosya_adı = f"kilit_{zaman}.jpg"
    dosya_yolu = os.path.join(FOTO_KLASÖR, dosya_adı)
    cv2.imwrite(dosya_yolu, frame)
    threading.Thread(target=gmail_gönder, args=(dosya_yolu, dosya_adı), daemon=True).start()
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(frame_rgb)
    r, g, b = img.split()
    r = ImageEnhance.Brightness(r).enhance(1.8)
    g = ImageEnhance.Brightness(g).enhance(0.4)
    b = ImageEnhance.Brightness(b).enhance(0.4)
    img = Image.merge("RGB", (r, g, b))
    img = ImageEnhance.Contrast(img).enhance(2.5)
    img = img.filter(ImageFilter.GaussianBlur(radius=1))
    return img, dosya_adı

class DragHyperKilit:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("DRAGHYPER")
        self.root.attributes("-fullscreen", True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#000000")
        self.root.bind("<Key>", self.tuş_yakala)
        self.root.protocol("WM_DELETE_WINDOW", lambda: None)
        self.girilen = ""
        self.faz = "fotoğraf"
        self.canvas = tk.Canvas(self.root, bg="#000000", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.ekran_w = self.root.winfo_screenwidth()
        self.ekran_h = self.root.winfo_screenheight()
        self.foto_img = None
        threading.Thread(target=self.sekans_başlat, daemon=True).start()
        self.root.mainloop()

    def sekans_başlat(self):
        self.root.after(500, self.fotoğraf_çek_ve_göster)

    def fotoğraf_çek_ve_göster(self):
        img, dosya_adı = webcam_fotoğraf_çek()
        if img:
            img_büyük = img.resize((self.ekran_w, self.ekran_h), Image.LANCZOS)
            self.foto_img = ImageTk.PhotoImage(img_büyük)
            self.canvas.delete("all")
            self.canvas.create_image(0, 0, anchor="nw", image=self.foto_img)
            self.canvas.create_text(
                self.ekran_w // 2, self.ekran_h // 2,
                text="😈 DRAGHYPER SENI GÖRDÜ 😈",
                fill="#FF0000",
                font=("Impact", 52, "bold")
            )
            self.canvas.create_text(
                self.ekran_w // 2, self.ekran_h - 80,
                text="📸 Fotoğraf Gmail'e gönderiliyor...",
                fill="#FF4400",
                font=("Courier New", 12)
            )
        else:
            self.canvas.create_text(
                self.ekran_w // 2, self.ekran_h // 2,
                text="DRAGHYPER 👁", fill="red",
                font=("Impact", 72)
            )
        self.root.after(KORKUNÇ_SÜRE * 1000, self.kilit_ekranı_göster)

    def kilit_ekranı_göster(self):
        self.faz = "kilit"
        self.canvas.delete("all")
        self.canvas.create_rectangle(0, 0, self.ekran_w, self.ekran_h, fill="#000000", outline="")
        self.canvas.create_text(
            self.ekran_w // 2, self.ekran_h // 2 - 160,
            text="🐉 DRAGHYPER 🐉",
            fill="#0088FF",
            font=("Impact", 64, "bold")
        )
        self.canvas.create_text(
            self.ekran_w // 2, self.ekran_h // 2 - 90,
            text="— EKRAN KİLİTLİ —",
            fill="#FFFFFF",
            font=("Courier New", 18)
        )
        self.canvas.create_rectangle(
            self.ekran_w // 2 - 200, self.ekran_h // 2 - 30,
            self.ekran_w // 2 + 200, self.ekran_h // 2 + 30,
            outline="#0088FF", width=2, fill="#111111"
        )
        self.şifre_text = self.canvas.create_text(
            self.ekran_w // 2, self.ekran_h // 2,
            text="Şifre gir...",
            fill="#555555",
            font=("Courier New", 20)
        )
        self.canvas.create_text(
            self.ekran_w // 2, self.ekran_h // 2 + 70,
            text="Şifreyi gir ve ENTER'a bas",
            fill="#444444",
            font=("Courier New", 13)
        )
        self.canvas.create_text(
            self.ekran_w // 2, self.ekran_h - 40,
            text="DRAGHYPER © 2026",
            fill="#002244",
            font=("Courier New", 11)
        )

    def tuş_yakala(self, event):
        if self.faz != "kilit":
            return
        if event.keysym == "Return":
            if self.girilen == ŞİFRE:
                self.root.destroy()
            else:
                self.canvas.itemconfig(self.şifre_text, text="❌ YANLIŞ ŞİFRE", fill="#FF0000")
                self.girilen = ""
                self.root.after(1000, lambda: self.canvas.itemconfig(
                    self.şifre_text, text="", fill="#FFFFFF"))
        elif event.keysym == "BackSpace":
            self.girilen = self.girilen[:-1]
            self.canvas.itemconfig(
                self.şifre_text,
                text="●" * len(self.girilen) or "Şifre gir...",
                fill="#FFFFFF" if self.girilen else "#555555"
            )
        elif len(event.char) == 1:
            self.girilen += event.char
            self.canvas.itemconfig(
                self.şifre_text,
                text="●" * len(self.girilen),
                fill="#FFFFFF"
            )

if __name__ == "__main__":
    DragHyperKilit()