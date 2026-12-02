import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
from google import genai
from google.genai import types

# ==========================================
# 1. GOOGLE AI STUDIO API КІЛТІҢІЗДІ ҚОЙЫҢЫЗ
# ==========================================
API_KEY = "AQ.Ab8RN6JhtbvDwg2Y2nnJ4Hz3mJdeZHaFwD4X5e_aiu762tBGwg"

MODELS_TO_TRY = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
]

SYSTEM_PROMPT = (
    "Сен — NEXUS AI атты өте ақылды, мейірімді әрі әмбебап жасанды интеллект көмекшісісің. "
    "Пайдаланушының КЕЗ КЕЛГЕН сұрағына (университет, тарих, бағдарламалау, математика, "
    "жаратылыстану, әдебиет, тұрмыс, кеңес, әңгіме) міндетті түрде жауап бер — "
    "сұрақтың тақырыбын шектеме. "
    "Әрдайым таза, түсінікті әрі сауатты қазақ тілінде жауап бер, жауапты ретті етіп құрылымда. "
    "Егер сурет жіберілсе, суретті мұқият талда: онда қанша адам бар, "
    "қанша жануар (ит, мысық, түлкі, құс және т.б.) немесе басқа заттар бар, "
    "түстері, киімдері және жалпы көрінісі қандай — бәрін дәл санап, толық әрі әдемі баянда."
)

BG_DARK = "#0F172A"
BG_PANEL = "#1E293B"
BG_CHAT = "#0B1120"
BG_USER_MSG = "#1D4ED8"
BG_AI_MSG = "#1E293B"
BORDER_COLOR = "#334155"
TEXT_MAIN = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT_BLUE = "#3B82F6"
ACCENT_GREEN = "#10B981"
ACCENT_RED = "#EF4444"


class AIChatApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("NEXUS AI // Кез Келген Сұрақ және Сурет Талдау")
        self.root.geometry("1000x720")
        self.root.minsize(800, 580)
        self.root.configure(bg=BG_DARK)

        self.selected_image_path: str | None = None
        self.is_generating = False
        self.client = None
        self.chat = None
        self.current_model = MODELS_TO_TRY[0]

        self._init_genai()
        self._build_ui()
        self._add_welcome_message()

    def _init_genai(self):
        if not API_KEY or API_KEY.startswith("СІЗДІҢ_"):
            self.client = None
            self.chat = None
            return
        try:
            self.client = genai.Client(api_key=API_KEY.strip())
            self._create_chat_session(self.current_model)
        except Exception as e:
            self.client = None
            self.chat = None
            print(f"Init error: {e}")

    def _create_chat_session(self, model_name: str):
        if not self.client:
            return
        self.current_model = model_name
        self.chat = self.client.chats.create(
            model=model_name,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.7,
            ),
        )

    def _build_ui(self):
        header = tk.Frame(
            self.root,
            bg=BG_PANEL,
            height=58,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        title_lbl = tk.Label(
            header,
            text="✦ NEXUS AI",
            font=("Segoe UI", 15, "bold"),
            bg=BG_PANEL,
            fg=TEXT_MAIN,
        )
        title_lbl.pack(side=tk.LEFT, padx=(18, 8))

        sub_lbl = tk.Label(
            header,
            text="Кез келген сұраққа жауап • Сурет тану және санау",
            font=("Segoe UI", 10),
            bg=BG_PANEL,
            fg=TEXT_MUTED,
        )
        sub_lbl.pack(side=tk.LEFT)

        btn_new_chat = tk.Button(
            header,
            text="↺ Жаңа чат",
            command=self.clear_chat,
            font=("Segoe UI", 10, "bold"),
            bg="#334155",
            fg=TEXT_MAIN,
            activebackground="#475569",
            activeforeground=TEXT_MAIN,
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
        )
        btn_new_chat.pack(side=tk.RIGHT, padx=16, pady=12)

        body = tk.Frame(self.root, bg=BG_DARK)
        body.pack(fill=tk.BOTH, expand=True, padx=14, pady=14)

        sidebar = tk.Frame(
            body,
            bg=BG_PANEL,
            width=285,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="СУРЕТ ПАНЕЛІ",
            font=("Segoe UI", 10, "bold"),
            bg=BG_PANEL,
            fg=TEXT_MUTED,
        ).pack(anchor="w", padx=14, pady=(14, 6))

        self.preview_frame = tk.Frame(
            sidebar,
            bg=BG_CHAT,
            width=253,
            height=220,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        self.preview_frame.pack(padx=14, pady=6)
        self.preview_frame.pack_propagate(False)

        self.img_preview_label = tk.Label(
            self.preview_frame,
            text="Сурет таңдалмаған\n\nСурет жүктеп,\nадам немесе жануар\nсанын сұраңыз",
            font=("Segoe UI", 10),
            bg=BG_CHAT,
            fg=TEXT_MUTED,
            justify=tk.CENTER,
        )
        self.img_preview_label.place(relx=0.5, rely=0.5, anchor="center")

        self.img_name_label = tk.Label(
            sidebar,
            text="",
            font=("Segoe UI", 9),
            bg=BG_PANEL,
            fg=ACCENT_GREEN,
            wraplength=253,
        )
        self.img_name_label.pack(padx=14, pady=(4, 8))

        btn_pick = tk.Button(
            sidebar,
            text="🖼 Сурет таңдау",
            command=self.select_image,
            font=("Segoe UI", 10, "bold"),
            bg=ACCENT_BLUE,
            fg="white",
            activebackground="#2563EB",
            activeforeground="white",
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=9,
            cursor="hand2",
        )
        btn_pick.pack(fill=tk.X, padx=14, pady=(0, 8))

        btn_remove = tk.Button(
            sidebar,
            text="✖ Суретті өшіру",
            command=self.remove_image,
            font=("Segoe UI", 9, "bold"),
            bg="#334155",
            fg=TEXT_MAIN,
            activebackground="#475569",
            activeforeground=TEXT_MAIN,
            relief=tk.FLAT,
            bd=0,
            padx=10,
            pady=7,
            cursor="hand2",
        )
        btn_remove.pack(fill=tk.X, padx=14)

        tip_box = tk.Frame(sidebar, bg=BG_CHAT, highlightbackground=BORDER_COLOR, highlightthickness=1)
        tip_box.pack(side=tk.BOTTOM, fill=tk.X, padx=14, pady=14)
        tk.Label(
            tip_box,
            text="Не сұрауға болады?\n• Кез келген тақырыпқа сұрақ\n• Мұнда неше адам/жануар бар?\n• Код, есеп, тарих, анықтама",
            font=("Segoe UI", 9),
            bg=BG_CHAT,
            fg=TEXT_MUTED,
            justify=tk.LEFT,
        ).pack(anchor="w", padx=10, pady=10)

        chat_container = tk.Frame(
            body,
            bg=BG_PANEL,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        chat_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        canvas_wrap = tk.Frame(chat_container, bg=BG_CHAT)
        canvas_wrap.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 6))

        self.canvas = tk.Canvas(canvas_wrap, bg=BG_CHAT, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(canvas_wrap, orient="vertical", command=self.canvas.yview)
        self.messages_frame = tk.Frame(self.canvas, bg=BG_CHAT)

        self.messages_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas_window = self.canvas.create_window((0, 0), window=self.messages_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        self.status_label = tk.Label(
            chat_container,
            text="Дайын",
            font=("Segoe UI", 9),
            bg=BG_PANEL,
            fg=TEXT_MUTED,
            anchor="w",
        )
        self.status_label.pack(fill=tk.X, padx=14, pady=(2, 0))

        input_bar = tk.Frame(chat_container, bg=BG_PANEL)
        input_bar.pack(fill=tk.X, padx=10, pady=10)

        self.input_entry = tk.Entry(
            input_bar,
            font=("Segoe UI", 12),
            bg=BG_CHAT,
            fg=TEXT_MAIN,
            insertbackground=TEXT_MAIN,
            relief=tk.FLAT,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=10, padx=(0, 10))
        self.input_entry.bind("<Return>", lambda event: self.send_message())

        self.send_btn = tk.Button(
            input_bar,
            text="Жіберу ➤",
            command=self.send_message,
            font=("Segoe UI", 11, "bold"),
            bg=ACCENT_BLUE,
            fg="white",
            activebackground="#2563EB",
            activeforeground="white",
            relief=tk.FLAT,
            bd=0,
            padx=18,
            pady=9,
            cursor="hand2",
        )
        self.send_btn.pack(side=tk.RIGHT)
        self.input_entry.focus_set()

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        if self.canvas.winfo_exists():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _scroll_to_bottom(self):
        self.root.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def _add_welcome_message(self):
        self._append_bubble(
            sender="NEXUS AI",
            text=(
                "Сәлем! Мен кез келген сұрағыңызға қазақ тілінде жауап бере алатын "
                "және суреттерді талдайтын көмекшімін.\n\n"
                "• Қандай сұрақ қойсаңыз да, толық әрі түсінікті жауап беремін.\n"
                "• Сол жақтан сурет жүктесеңіз, ішіндегі адамдар мен жануарларды санап, "
                "толық сипаттап беремін."
            ),
            is_user=False,
        )

    def _append_bubble(
        self,
        sender: str,
        text: str,
        is_user: bool,
        image_path: str | None = None,
        is_error: bool = False,
    ):
        row = tk.Frame(self.messages_frame, bg=BG_CHAT)
        row.pack(fill=tk.X, padx=6, pady=6)

        bubble_bg = ACCENT_RED if is_error else (BG_USER_MSG if is_user else BG_AI_MSG)
        anchor = "e" if is_user else "w"
        side = tk.RIGHT if is_user else tk.LEFT

        bubble = tk.Frame(
            row,
            bg=bubble_bg,
            highlightbackground=BORDER_COLOR if not is_user else BG_USER_MSG,
            highlightthickness=1,
        )
        bubble.pack(side=side, anchor=anchor, padx=(80 if is_user else 0, 0 if is_user else 80))

        sender_lbl = tk.Label(
            bubble,
            text=sender,
            font=("Segoe UI", 9, "bold"),
            bg=bubble_bg,
            fg="#DBEAFE" if is_user else TEXT_MUTED,
            anchor="w",
        )
        sender_lbl.pack(anchor="w", padx=12, pady=(8, 2))

        if image_path:
            try:
                pil_img = Image.open(image_path)
                pil_img.thumbnail((220, 180))
                tk_img = ImageTk.PhotoImage(pil_img)
                img_lbl = tk.Label(bubble, image=tk_img, bg=bubble_bg)
                img_lbl.image = tk_img
                img_lbl.pack(anchor="w", padx=12, pady=(2, 6))
            except Exception:
                pass

        msg_lbl = tk.Label(
            bubble,
            text=text,
            font=("Segoe UI", 11),
            bg=bubble_bg,
            fg=TEXT_MAIN,
            justify=tk.LEFT,
            wraplength=540,
        )
        msg_lbl.pack(anchor="w", padx=12, pady=(0, 10))
        self._scroll_to_bottom()
        return msg_lbl

    def select_image(self):
        path = filedialog.askopenfilename(
            title="Сурет таңдау",
            filetypes=[("Сурет файлдары", "*.jpg *.jpeg *.png *.webp *.bmp")],
        )
        if not path:
            return
        try:
            pil_img = Image.open(path)
            pil_img.thumbnail((241, 208))
            tk_img = ImageTk.PhotoImage(pil_img)

            self.selected_image_path = path
            self.img_preview_label.config(image=tk_img, text="")
            self.img_preview_label.image = tk_img

            short_name = path.split("/")[-1].split("\\")[-1]
            self.img_name_label.config(text=f"✓ {short_name}")
            self.status_label.config(text="Сурет таңдалды — сұрақ жазып жіберіңіз")
        except Exception as e:
            messagebox.showerror("Қате", f"Суретті ашу мүмкін болмады:\n{e}")

    def remove_image(self):
        self.selected_image_path = None
        self.img_preview_label.config(
            image="",
            text="Сурет таңдалмаған\n\nСурет жүктеп,\nадам немесе жануар\nсанын сұраңыз",
        )
        self.img_preview_label.image = None
        self.img_name_label.config(text="")
        self.status_label.config(text="Сурет өшірілді")

    def clear_chat(self):
        if self.is_generating:
            return
        for widget in self.messages_frame.winfo_children():
            widget.destroy()
        self.remove_image()
        if self.client:
            self._create_chat_session(MODELS_TO_TRY[0])
        self._add_welcome_message()
        self.status_label.config(text="Жаңа чат басталды")

    def send_message(self):
        if self.is_generating:
            return

        user_text = self.input_entry.get().strip()
        img_path = self.selected_image_path

        if not user_text and not img_path:
            return

        if not self.client or not self.chat:
            messagebox.showwarning(
                "API кілті қажет",
                "Кодтың басындағы API_KEY орнына Google AI Studio-дан алынған кілтті қойыңыз!",
            )
            return

        prompt_to_send = (
            user_text
            if user_text
            else (
                "Бұл суретті толық талда: онда қанша адам бар, қанша жануар бар, "
                "олардың түрі мен түстері қандай, жалпы суретте не болып жатыр? "
                "Бәрін нақты санап, қазақ тілінде жаз."
            )
        )

        self.input_entry.delete(0, tk.END)
        if img_path:
            self.remove_image()

        self._append_bubble(
            sender="Сіз",
            text=user_text if user_text else "[Суретті толық талдау]",
            is_user=True,
            image_path=img_path,
        )
        thinking_lbl = self._append_bubble(
            sender="NEXUS AI",
            text="Жауап дайындалуда...",
            is_user=False,
        )

        self.is_generating = True
        self.send_btn.config(state=tk.DISABLED, text="...")
        self.status_label.config(text="AI жауап жазып жатыр...")

        worker = threading.Thread(
            target=self._request_ai,
            args=(prompt_to_send, img_path, thinking_lbl),
            daemon=True,
        )
        worker.start()

    def _request_ai(self, prompt: str, img_path: str | None, thinking_lbl: tk.Label):
        pil_img = None
        last_error = None
        try:
            parts = []
            if img_path:
                pil_img = Image.open(img_path)
                parts.append(pil_img)
            parts.append(prompt)

            for model_name in MODELS_TO_TRY:
                try:
                    if self.current_model != model_name or self.chat is None:
                        self._create_chat_session(model_name)
                    response = self.chat.send_message(parts)
                    reply_text = response.text or "Жауап бос қайтты."
                    self.root.after(0, self._on_ai_success, thinking_lbl, reply_text)
                    return
                except Exception as e:
                    last_error = e
                    self.chat = None

            self.root.after(0, self._on_ai_error, thinking_lbl, str(last_error))
        finally:
            if pil_img is not None:
                pil_img.close()

    def _on_ai_success(self, thinking_lbl: tk.Label, reply_text: str):
        if thinking_lbl.winfo_exists():
            thinking_lbl.config(text=reply_text.strip())
        self.is_generating = False
        self.send_btn.config(state=tk.NORMAL, text="Жіберу ➤")
        self.status_label.config(text="Дайын")
        self.input_entry.focus_set()
        self._scroll_to_bottom()

    def _on_ai_error(self, thinking_lbl: tk.Label, error_msg: str):
        if thinking_lbl.winfo_exists():
            thinking_lbl.config(text=f"Қате орын алды:\n{error_msg}")
        self.is_generating = False
        self.send_btn.config(state=tk.NORMAL, text="Жіберу ➤")
        self.status_label.config(text="Қате шықты")
        self._scroll_to_bottom()


if __name__ == "__main__":
    root = tk.Tk()
    app = AIChatApp(root)
    root.mainloop()