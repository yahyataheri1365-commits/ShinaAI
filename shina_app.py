import json
import os
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

APP_TITLE = "SHINA AI"

class ShinaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SHINA AI | دستیار شخصی")
        self.root.geometry("900x650")
        self.root.minsize(700, 520)
        self.root.configure(bg="#071426")
        self.server_url = os.environ.get("SHINA_SERVER_URL", "https://shinaai.onrender.com")
        self.busy = False
        self._style()
        self._build()
        self._add_message("شینا", "سلام! من شینا هستم. برای شروع، آدرس سرور آنلاین خودت را از تنظیمات وارد کن.")

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TButton", font=("Segoe UI", 10), padding=8)
        style.configure("TEntry", fieldbackground="#10243c", foreground="#eaf4ff")

    def _build(self):
        header = tk.Frame(self.root, bg="#071426")
        header.pack(fill="x", padx=22, pady=(18, 8))
        tk.Label(header, text="SHINA", fg="#53b7ff", bg="#071426",
                 font=("Segoe UI", 25, "bold")).pack(side="left")
        tk.Label(header, text="دستیار هوشمند شخصی", fg="#d8eaff", bg="#071426",
                 font=("Segoe UI", 12)).pack(side="left", padx=14, pady=(8,0))
        tk.Button(header, text="تنظیمات اتصال", command=self.settings,
                  bg="#12375a", fg="white", activebackground="#1b5686",
                  relief="flat", padx=12, pady=7).pack(side="right")

        orb_wrap = tk.Frame(self.root, bg="#071426")
        orb_wrap.pack(pady=5)
        self.canvas = tk.Canvas(orb_wrap, width=130, height=130, bg="#071426",
                                highlightthickness=0)
        self.canvas.pack()
        self.canvas.create_oval(9, 9, 121, 121, outline="#167cc2", width=3)
        self.canvas.create_oval(20, 20, 110, 110, outline="#2b9fe8", width=2)
        self.canvas.create_oval(34, 34, 96, 96, fill="#0d3152", outline="#67c7ff", width=2)
        self.canvas.create_text(65, 65, text="S", fill="#dff5ff",
                                font=("Segoe UI", 30, "bold"))
        self.status = tk.Label(self.root, text="آماده", fg="#76caff",
                               bg="#071426", font=("Segoe UI", 10))
        self.status.pack(pady=(0, 8))

        chat_frame = tk.Frame(self.root, bg="#0b1d32", highlightbackground="#16466d",
                              highlightthickness=1)
        chat_frame.pack(fill="both", expand=True, padx=22, pady=8)
        self.chat = tk.Text(chat_frame, wrap="word", bg="#0b1d32", fg="#e8f3ff",
                            insertbackground="white", relief="flat", padx=14, pady=12,
                            font=("Segoe UI", 11), state="disabled")
        self.chat.pack(fill="both", expand=True)
        self.chat.tag_configure("who", foreground="#64c4ff", font=("Segoe UI", 10, "bold"))

        bottom = tk.Frame(self.root, bg="#071426")
        bottom.pack(fill="x", padx=22, pady=(8, 18))
        self.entry = tk.Entry(bottom, bg="#10243c", fg="#f2f8ff",
                              insertbackground="white", relief="flat",
                              font=("Segoe UI", 12))
        self.entry.pack(side="left", fill="x", expand=True, ipady=11, padx=(0,8))
        self.entry.bind("<Return>", lambda event: self.send())
        self.send_btn = tk.Button(bottom, text="ارسال", command=self.send,
                                  bg="#087fc1", fg="white", activebackground="#159bdc",
                                  relief="flat", font=("Segoe UI", 11, "bold"),
                                  padx=22, pady=8)
        self.send_btn.pack(side="right")
        self.entry.focus_set()

    def _add_message(self, who, message):
        self.chat.configure(state="normal")
        self.chat.insert("end", who + "\n", "who")
        self.chat.insert("end", message + "\n\n")
        self.chat.see("end")
        self.chat.configure(state="disabled")

    def settings(self):
        win = tk.Toplevel(self.root)
        win.title("تنظیمات شینا")
        win.geometry("520x190")
        win.configure(bg="#071426")
        win.transient(self.root)
        tk.Label(win, text="آدرس سرور شینا (HTTPS برای سرور عمومی)", bg="#071426",
                 fg="#eaf4ff", font=("Segoe UI", 11)).pack(anchor="w", padx=18, pady=(18,8))
        value = tk.StringVar(value=self.server_url)
        ent = tk.Entry(win, textvariable=value, bg="#10243c", fg="white",
                       insertbackground="white", relief="flat", font=("Segoe UI", 11))
        ent.pack(fill="x", padx=18, ipady=8)
        def save():
            self.server_url = value.get().strip().rstrip("/")
            self._add_message("سیستم", "آدرس سرور در این نشست تنظیم شد.")
            win.destroy()
        tk.Button(win, text="ذخیره", command=save, bg="#087fc1", fg="white",
                  relief="flat", padx=18, pady=7).pack(anchor="e", padx=18, pady=16)

    def send(self):
        if self.busy:
            return
        message = self.entry.get().strip()
        if not message:
            return
        self.entry.delete(0, "end")
        self._add_message("شما", message)
        self.busy = True
        self.status.config(text="در حال اتصال به شینا...")
        self.send_btn.config(state="disabled")
        threading.Thread(target=self._request_server, args=(message,), daemon=True).start()

    def _request_server(self, message):
        try:
            payload = json.dumps({"message": message}, ensure_ascii=False).encode("utf-8")
            req = Request(self.server_url + "/chat", data=payload,
                          headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(req, timeout=45) as response:
                data = json.loads(response.read().decode("utf-8"))
            answer = str(data.get("reply", "پاسخی از سرور دریافت نشد."))
        except HTTPError as e:
            answer = f"خطای سرور: HTTP {e.code}"
        except (URLError, TimeoutError, ValueError) as e:
            answer = "اتصال برقرار نشد. آدرس سرور و اینترنت را بررسی کن.\nجزئیات: " + str(e)
        except Exception as e:
            answer = "خطای غیرمنتظره: " + str(e)
        self.root.after(0, self._finish, answer)

    def _finish(self, answer):
        self._add_message("شینا", answer)
        self.status.config(text="آماده")
        self.busy = False
        self.send_btn.config(state="normal")

if __name__ == "__main__":
    root = tk.Tk()
    app = ShinaApp(root)
    root.mainloop()
