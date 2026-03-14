import json
import threading
import tkinter as tk
from tkinter import messagebox
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

API_URL = "http://127.0.0.1:5001/books"
CARD_COLUMNS = 3
APP_BG = "#f4f1ea"
CARD_BG = "#fffdf8"
ACCENT = "#1f6f78"
TEXT = "#1e1e1e"
SUBTEXT = "#5f6b6d"


def load_books_from_api():
    request = Request(API_URL, headers={"Accept": "application/json"})
    with urlopen(request, timeout=5) as response:
        if response.status != 200:
            raise RuntimeError(f"API ตอบกลับด้วยสถานะ {response.status}")

        payload = json.load(response)

    if isinstance(payload, dict):
        books = payload.get("books", [])
    elif isinstance(payload, list):
        books = payload
    else:
        raise ValueError("รูปแบบข้อมูลจาก API ไม่ถูกต้อง")

    if not isinstance(books, list):
        raise ValueError("ข้อมูลหนังสือต้องอยู่ในรูปแบบ list")

    return books


def fetch_books():
    btn_load.config(state="disabled")
    status_var.set("กำลังดึงข้อมูลจาก Book API...")
    threading.Thread(target=_fetch_books_worker, daemon=True).start()


def _fetch_books_worker():
    try:
        books = load_books_from_api()
    except HTTPError as error:
        root.after(0, lambda: show_fetch_error(f"API error {error.code}: {error.reason}"))
        return
    except URLError:
        root.after(0, lambda: show_fetch_error("เชื่อมต่อ API ไม่ได้ กรุณาเปิด book.py ก่อน"))
        return
    except Exception as error:
        root.after(0, lambda: show_fetch_error(str(error)))
        return

    root.after(0, lambda: display_books(books))


def show_fetch_error(message):
    btn_load.config(state="normal")
    status_var.set("ไม่สามารถดึงข้อมูลได้")
    messagebox.showerror("API Connection Error", message)


def format_price(value):
    try:
        return f"{float(value):,.2f} THB"
    except (TypeError, ValueError):
        return "N/A"


def display_books(books):
    for widget in content_frame.winfo_children():
        widget.destroy()

    if not books:
        empty_label = tk.Label(
            content_frame,
            text="ไม่พบข้อมูลหนังสือจาก API",
            font=("Segoe UI", 12, "bold"),
            bg=APP_BG,
            fg=SUBTEXT,
            pady=30,
        )
        empty_label.grid(row=0, column=0, sticky="nsew")
        summary_var.set("จำนวนหนังสือ: 0 เล่ม")
        status_var.set("โหลดข้อมูลสำเร็จ")
        btn_load.config(state="normal")
        return

    summary_var.set(f"จำนวนหนังสือ: {len(books)} เล่ม")
    status_var.set("โหลดข้อมูลสำเร็จ")

    for column in range(CARD_COLUMNS):
        content_frame.grid_columnconfigure(column, weight=1, uniform="book-column")

    for index, book in enumerate(books):
        row_idx = index // CARD_COLUMNS
        col_idx = index % CARD_COLUMNS

        card = tk.Frame(
            content_frame,
            bg=CARD_BG,
            bd=1,
            relief="solid",
            padx=14,
            pady=14,
            highlightbackground="#d6d1c4",
            highlightthickness=1,
        )
        card.grid(row=row_idx, column=col_idx, padx=10, pady=10, sticky="nsew")

        tk.Label(
            card,
            text=f"ID #{book.get('id', '-')}",
            font=("Segoe UI", 9, "bold"),
            bg=CARD_BG,
            fg=ACCENT,
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            card,
            text=book.get("title", "N/A"),
            font=("Segoe UI", 11, "bold"),
            bg=CARD_BG,
            fg=TEXT,
            justify="left",
            wraplength=210,
            anchor="w",
            pady=8,
        ).pack(fill="x")

        tk.Label(
            card,
            text=f"Author: {book.get('author', 'Unknown')}",
            font=("Segoe UI", 10),
            bg=CARD_BG,
            fg=TEXT,
            justify="left",
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            card,
            text=f"Price: {format_price(book.get('price'))}",
            font=("Segoe UI", 10, "bold"),
            bg=CARD_BG,
            fg="#9b2226",
            justify="left",
            anchor="w",
            pady=6,
        ).pack(fill="x")

        tk.Label(
            card,
            text=f"Image URL: {book.get('image_url', 'N/A')}",
            font=("Segoe UI", 8),
            bg=CARD_BG,
            fg=SUBTEXT,
            justify="left",
            wraplength=210,
            anchor="w",
        ).pack(fill="x")

    btn_load.config(state="normal")


def update_scroll_region(_event=None):
    canvas.configure(scrollregion=canvas.bbox("all"))


def resize_content_frame(event):
    canvas.itemconfigure(content_window, width=event.width)


def on_mousewheel(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


root = tk.Tk()
root.title("Book Inventory System")
root.geometry("1024x720")
root.configure(bg=APP_BG)

status_var = tk.StringVar(value="พร้อมเชื่อมต่อ API")
summary_var = tk.StringVar(value="จำนวนหนังสือ: -")

header = tk.Label(
    root,
    text="รายการหนังสือจาก Book API",
    font=("Segoe UI", 22, "bold"),
    bg=APP_BG,
    fg=TEXT,
    pady=18,
)
header.pack()

subheader = tk.Label(
    root,
    text="แสดงข้อมูลหนังสือแบบ grid พร้อมรายละเอียดครบถ้วนจาก API",
    font=("Segoe UI", 11),
    bg=APP_BG,
    fg=SUBTEXT,
)
subheader.pack()

toolbar = tk.Frame(root, bg=APP_BG, pady=16)
toolbar.pack(fill="x", padx=24)

btn_load = tk.Button(
    toolbar,
    text="Refresh Books",
    command=fetch_books,
    bg=ACCENT,
    fg="white",
    activebackground="#15575d",
    activeforeground="white",
    font=("Segoe UI", 10, "bold"),
    padx=20,
    pady=10,
    relief="flat",
)
btn_load.pack(side="left")

summary_label = tk.Label(
    toolbar,
    textvariable=summary_var,
    font=("Segoe UI", 10, "bold"),
    bg=APP_BG,
    fg=TEXT,
    padx=20,
)
summary_label.pack(side="left")

status_label = tk.Label(
    toolbar,
    textvariable=status_var,
    font=("Segoe UI", 10),
    bg=APP_BG,
    fg=SUBTEXT,
)
status_label.pack(side="right")

container = tk.Frame(root, bg=APP_BG)
container.pack(fill="both", expand=True, padx=24, pady=(0, 24))

canvas = tk.Canvas(container, bg=APP_BG, highlightthickness=0)
scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
content_frame = tk.Frame(canvas, bg=APP_BG)
content_window = canvas.create_window((0, 0), window=content_frame, anchor="nw")

content_frame.bind("<Configure>", update_scroll_region)
canvas.bind("<Configure>", resize_content_frame)
canvas.bind_all("<MouseWheel>", on_mousewheel)
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

root.after(200, fetch_books)
root.mainloop()