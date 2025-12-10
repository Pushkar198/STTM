
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from Get_STTM import get_sttm
import pandas as pd


# ------------------- COLORS -------------------
BG = "#f0f2f5"
CARD = "#ffffff"
HEADER_BG = "#0d6efd"
HEADER_FG = "white"
BTN_BG = "#e4e6eb"
BTN_FG = "#000000"
BTN_HOVER = "#d0d3d8"
TEXT_BG = "#ffffff"
TEXT_FG = "#222222"

current_df = None   # To store latest DataFrame


# ------------------- FILE LOADER -------------------
def load_file():
    path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
    if not path:
        return
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    text_area.delete("1.0", tk.END)
    text_area.insert(tk.END, content)


# ------------------- PROCESS TEXT -------------------
def process_text():
    global current_df

    raw = text_area.get("1.0", tk.END).strip()
    if not raw:
        messagebox.showwarning("No Input", "Please enter or load text first!")
        return

    df = get_sttm(raw)

    if not isinstance(df, pd.DataFrame):
        messagebox.showerror("Invalid Output", "get_sttm() must return a DataFrame.")
        return

    current_df = df
    save_btn.config(state="normal")        
    show_dataframe(df)


def show_dataframe(df):
    for widget in output_frame.winfo_children():
        widget.destroy()

    scroll_y = tk.Scrollbar(output_frame)
    scroll_y.pack(side="right", fill="y")

    scroll_x = tk.Scrollbar(output_frame, orient="horizontal")
    scroll_x.pack(side="bottom", fill="x")

    table = ttk.Treeview(
        output_frame,
        columns=list(df.columns),
        show="headings",
        yscrollcommand=scroll_y.set,
        xscrollcommand=scroll_x.set
    )

    scroll_y.config(command=table.yview)
    scroll_x.config(command=table.xview)

    style = ttk.Style()
    style.theme_use("default")
    style.configure(
        "Treeview",
        background="#1a1a1a",
        fieldbackground="#1a1a1a",
        foreground="#00e27b",
        font=("Consolas", 12),
        rowheight=28
    )
    style.configure(
        "Treeview.Heading",
        background="#0d6efd",
        foreground="white",
        font=("Helvetica", 12, "bold")
    )

    for col in df.columns:
        table.heading(col, text=col)
        table.column(col, width=150, anchor="center")

    for _, row in df.iterrows():
        table.insert("", tk.END, values=list(row))

    table.pack(fill="both", expand=True)


# ------------------- SAVE TO EXCEL -------------------
def save_to_excel():
    if current_df is None:
        messagebox.showwarning("No Data", "No DataFrame to save!")
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel File", "*.xlsx")],
        title="Save as Excel"
    )

    if not file_path:
        return

    try:
        current_df.to_excel(file_path, index=False)
        messagebox.showinfo("Success", f"File saved:\n{file_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Could not save file:\n{e}")


def style_button(btn):
    def on_enter(e):
        btn["background"] = BTN_HOVER

    def on_leave(e):
        btn["background"] = BTN_BG

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)


root = tk.Tk()
root.title("STTM Text Processor — Premium UI")
root.geometry("1100x700")
root.configure(bg=BG)

# Header
header = tk.Frame(root, bg=HEADER_BG, height=60)
header.pack(fill="x")

title = tk.Label(
    header,
    text="STTM Text Processing Tool",
    bg=HEADER_BG,
    fg=HEADER_FG,
    font=("Helvetica", 22, "bold")
)
title.pack(pady=10)

# Main container
container = tk.Frame(root, bg=BG)
container.pack(fill="both", expand=True, padx=20, pady=20)

# ---------------- LEFT PANEL ----------------
left_card = tk.Frame(container, bg=CARD)
left_card.pack(side="left", fill="both", expand=True, padx=10)
left_card.configure(highlightthickness=1, highlightbackground="#d9d9d9")

left_title = tk.Label(
    left_card, text="Input Text", bg=CARD, fg="#0d6efd",
    font=("Helvetica", 16, "bold")
)
left_title.pack(pady=10)

load_btn = tk.Button(
    left_card, text="📂  Upload Text File", bg=BTN_BG, fg=BTN_FG,
    relief="flat", font=("Helvetica", 12), padx=10, pady=8,
    command=load_file
)
load_btn.pack(fill="x", padx=15, pady=6)
style_button(load_btn)

process_btn = tk.Button(
    left_card, text="⚙️  Process Text", bg=BTN_BG, fg=BTN_FG,
    relief="flat", font=("Helvetica", 12), padx=10, pady=8,
    command=process_text
)
process_btn.pack(fill="x", padx=15, pady=6)
style_button(process_btn)

# Text box
input_frame = tk.Frame(left_card, bg=CARD)
input_frame.pack(fill="both", expand=True, padx=10, pady=10)

scroll1 = tk.Scrollbar(input_frame)
scroll1.pack(side="right", fill="y")

text_area = tk.Text(
    input_frame,
    wrap="word", bg=TEXT_BG, fg=TEXT_FG,
    font=("Consolas", 12), yscrollcommand=scroll1.set
)
text_area.pack(fill="both", expand=True)
scroll1.config(command=text_area.yview)


# ---------------- RIGHT PANEL ----------------
right_card = tk.Frame(container, bg=CARD)
right_card.pack(side="right", fill="both", expand=True, padx=10)
right_card.configure(highlightthickness=1, highlightbackground="#d9d9d9")

right_title = tk.Label(
    right_card, text="Processed Output", bg=CARD, fg="#0d6efd",
    font=("Helvetica", 16, "bold")
)
right_title.pack(pady=10)

# Save button
save_btn = tk.Button(
    right_card,
    text="💾  Save as Excel (.xlsx)",
    bg=BTN_BG,
    fg=BTN_FG,
    relief="flat",
    font=("Helvetica", 12),
    padx=10,
    pady=8,
    command=save_to_excel,
    state="disabled"
)
save_btn.pack(fill="x", padx=15, pady=6)
style_button(save_btn)

# Output table frame
output_frame = tk.Frame(right_card, bg=CARD)
output_frame.pack(fill="both", expand=True, padx=10, pady=10)

root.mainloop()
