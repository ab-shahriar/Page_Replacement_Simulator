import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from algorithms import fifo, lru, optimal

# ==========================================
# THEME 3: CARBON & CRIMSON - GROUP 9
# ==========================================

BG = "#08090C"
PANEL = "#101218"
CARD = "#161821"
INPUT_BG = "#1C1F2B"
CRIMSON = "#E11D48"
CRIMSON_HOVER = "#F43F5E"
CRIMSON_MUTED = "#3B0A18"
WHITE = "#FFFFFF"
MUTED = "#A1A8B8"
HIT_COLOR = "#4ADE80"
FAULT_COLOR = "#FDA4AF"
BORDER = "#2A2430"
ROW_ALT = "#14161E"
SELECT_BG = "#4C0519"

root = tk.Tk()
root.title("Page Replacement Simulator — Carbon & Crimson (Group 09)")
root.geometry("1340x960")
root.minsize(1100, 760)
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=PANEL,
    foreground=WHITE,
    fieldbackground=PANEL,
    rowheight=42,
    borderwidth=0,
    font=("Segoe UI", 10)
)
style.configure(
    "Treeview.Heading",
    background="#19131B",
    foreground=WHITE,
    font=("Segoe UI", 10, "bold"),
    relief="flat",
    padding=10
)
style.map(
    "Treeview",
    background=[("selected", SELECT_BG)],
    foreground=[("selected", WHITE)]
)

style.configure(
    "Comparison.Treeview",
    background=PANEL,
    foreground=WHITE,
    fieldbackground=PANEL,
    rowheight=30,
    borderwidth=0,
    font=("Segoe UI", 10)
)
style.configure(
    "Comparison.Treeview.Heading",
    background="#19131B",
    foreground=WHITE,
    font=("Segoe UI", 9, "bold"),
    relief="flat",
    padding=7
)
style.map(
    "Comparison.Treeview",
    background=[("selected", SELECT_BG)],
    foreground=[("selected", WHITE)]
)

style.configure(
    "Vertical.TScrollbar",
    background="#2A2430",
    troughcolor=BG,
    bordercolor=BG,
    arrowcolor=WHITE
)

page_input = tk.StringVar()
frame_input = tk.StringVar(value="3")
selected_algorithm = tk.StringVar(value="FIFO")
current_results = {}
algo_buttons = {}


def make_button(parent, text, command, primary=False, key=None):
    bg_color = CRIMSON if primary else "#191B24"
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg_color,
        fg=WHITE,
        activebackground=CRIMSON_HOVER,
        activeforeground=WHITE,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=18,
        pady=9,
        highlightthickness=1,
        highlightbackground=CRIMSON if primary else BORDER
    )
    if key:
        algo_buttons[key] = btn
    return btn


def highlight_algorithm(active_name):
    for name, btn in algo_buttons.items():
        if name == active_name:
            btn.config(bg=CRIMSON_MUTED, fg=WHITE, highlightbackground=CRIMSON)
        else:
            btn.config(bg="#191B24", fg=WHITE, highlightbackground=BORDER)


def make_card(parent, title, accent):
    card = tk.Frame(
        parent,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    card.pack(side="left", fill="both", expand=True, padx=6)

    tk.Label(
        card,
        text=title,
        bg=CARD,
        fg=MUTED,
        font=("Segoe UI", 9, "bold")
    ).pack(pady=(9, 2))

    value = tk.Label(
        card,
        text="0",
        bg=CARD,
        fg=accent,
        font=("Segoe UI", 22, "bold")
    )
    value.pack(pady=(0, 9))
    return value


def get_input():
    try:
        pages = [int(x) for x in page_input.get().replace(",", " ").split()]
        frames = int(frame_input.get())
        if not pages:
            raise ValueError("Please enter a page reference string.")
        if frames <= 0:
            raise ValueError("Number of frames must be greater than 0.")
        if frames > 20:
            raise ValueError("Maximum 20 frames allowed.")
        if any(p < 0 for p in pages):
            raise ValueError("Page numbers cannot be negative.")
        return pages, frames
    except ValueError as err:
        messagebox.showerror("Input Error", str(err))
        return None, None


def show_result(name):
    if name not in current_results:
        return
    selected_algorithm.set(name)
    highlight_algorithm(name)
    result = current_results[name]

    for item in result_table.get_children():
        result_table.delete(item)

    for i, step in enumerate(result["steps"], start=1):
        frame_text = "   |   ".join("-" if p is None else str(p) for p in step["frames"])
        replaced = "-" if step["replaced"] is None else str(step["replaced"])
        row_tag = "evenrow" if i % 2 == 0 else "oddrow"
        status_tag = "HIT" if step["status"] == "HIT" else "FAULT"

        result_table.insert(
            "",
            "end",
            values=(f"{i:02d}", step["page"], frame_text, step["status"], replaced),
            tags=(row_tag, status_tag)
        )

    result_table.tag_configure("oddrow", background=PANEL, foreground=WHITE)
    result_table.tag_configure("evenrow", background=ROW_ALT, foreground=WHITE)
    result_table.tag_configure("HIT", foreground=HIT_COLOR)
    result_table.tag_configure("FAULT", foreground=FAULT_COLOR)

    hits_label.config(text=str(result["hits"]))
    faults_label.config(text=str(result["faults"]))
    ratio_label.config(text=f'{result["fault_ratio"] * 100:.2f}%')

    algorithm_title.config(text=f"{name} Algorithm — Step-by-Step Simulation")
    step_badge.config(text=f"{len(result['steps'])} STEPS  •  {name.upper()}")

    children = result_table.get_children()
    if children:
        result_table.see(children[0])


def update_comparison():
    for item in comparison_table.get_children():
        comparison_table.delete(item)

    best_name = min(
        ["FIFO", "LRU", "Optimal"],
        key=lambda n: (current_results[n]["faults"], current_results[n]["fault_ratio"])
    )

    for idx, name in enumerate(["FIFO", "LRU", "Optimal"]):
        res = current_results[name]
        label = f"★ {name} (Best)" if name == best_name else name
        tag = "bestrow" if name == best_name else ("evenrow" if idx % 2 else "oddrow")
        comparison_table.insert(
            "",
            "end",
            values=(label, res["hits"], res["faults"], f'{res["fault_ratio"] * 100:.2f}%'),
            tags=(tag,)
        )

    comparison_table.tag_configure("oddrow", background=PANEL, foreground=WHITE)
    comparison_table.tag_configure("evenrow", background=ROW_ALT, foreground=WHITE)
    comparison_table.tag_configure("bestrow", background=CRIMSON_MUTED, foreground=WHITE)


def compute_all(pages, frames):
    return {
        "FIFO": fifo(pages, frames),
        "LRU": lru(pages, frames),
        "Optimal": optimal(pages, frames)
    }


def run_all():
    global current_results
    pages, frames = get_input()
    if pages is None:
        return
    current_results = compute_all(pages, frames)
    update_comparison()
    show_result(selected_algorithm.get())


def run_single(name):
    global current_results
    pages, frames = get_input()
    if pages is None:
        return
    current_results = compute_all(pages, frames)
    update_comparison()
    show_result(name)



def export_results():
    if not current_results:
        messagebox.showinfo("No Results", "Run a simulation before exporting results.")
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")],
        title="Save Simulation Results"
    )
    if not file_path:
        return

    try:
        with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["Algorithm", "Step", "Page", "Frames", "Status", "Replaced Page"])
            for algorithm_name, result in current_results.items():
                for step_number, step in enumerate(result["steps"], start=1):
                    frame_values = ["-" if p is None else p for p in step["frames"]]
                    writer.writerow([
                        algorithm_name, step_number, step["page"],
                        " | ".join(map(str, frame_values)), step["status"],
                        "-" if step["replaced"] is None else step["replaced"]
                    ])
                writer.writerow([
                    algorithm_name, "SUMMARY", "", "",
                    f'Hits={result["hits"]}; Faults={result["faults"]}',
                    f'Fault Ratio={result["fault_ratio"]:.2%}'
                ])
        messagebox.showinfo("Export Complete", "Results exported successfully.")
    except OSError as error:
        messagebox.showerror("Export Error", str(error))


def reset_all():
    page_input.set("")
    frame_input.set("3")
    current_results.clear()
    for item in result_table.get_children():
        result_table.delete(item)
    for item in comparison_table.get_children():
        comparison_table.delete(item)
    hits_label.config(text="0")
    faults_label.config(text="0")
    ratio_label.config(text="0.00%")
    algorithm_title.config(text="Simulation Results")
    step_badge.config(text="STEP BY STEP")
    selected_algorithm.set("FIFO")
    highlight_algorithm("FIFO")


# HEADER
header = tk.Frame(root, bg=BG)
header.pack(fill="x", padx=28, pady=(14, 6))

header_left = tk.Frame(header, bg=BG)
header_left.pack(side="left")

tk.Label(
    header_left,
    text="PAGE REPLACEMENT SIMULATOR",
    bg=BG,
    fg=WHITE,
    font=("Segoe UI", 22, "bold")
).pack(anchor="w")

tk.Label(
    header_left,
    text="OPERATING SYSTEMS LAB  •  CARBON & CRIMSON EDITION",
    bg=BG,
    fg=FAULT_COLOR,
    font=("Segoe UI", 9, "bold")
).pack(anchor="w", pady=(2, 0))

tk.Label(
    header,
    text="GROUP 09",
    bg=CRIMSON_MUTED,
    fg=WHITE,
    font=("Segoe UI", 10, "bold"),
    padx=14,
    pady=7
).pack(side="right", pady=4)

# INPUT PANEL
input_panel = tk.Frame(root, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
input_panel.pack(fill="x", padx=28, pady=(4, 6))

input_row = tk.Frame(input_panel, bg=PANEL)
input_row.pack(fill="x", padx=18, pady=12)

page_box = tk.Frame(input_row, bg=PANEL)
page_box.pack(side="left", fill="x", expand=True, padx=(0, 14))

tk.Label(
    page_box,
    text="PAGE REFERENCE STRING",
    bg=PANEL,
    fg=MUTED,
    font=("Segoe UI", 8, "bold")
).pack(anchor="w", pady=(0, 5))

page_entry = tk.Entry(
    page_box,
    textvariable=page_input,
    bg=INPUT_BG,
    fg=WHITE,
    insertbackground=CRIMSON,
    relief="flat",
    font=("Segoe UI", 11),
    highlightthickness=1,
    highlightbackground=BORDER,
    highlightcolor=CRIMSON
)
page_entry.pack(fill="x", ipady=8)
page_entry.bind("<Return>", lambda _e: run_all())

frame_box = tk.Frame(input_row, bg=PANEL)
frame_box.pack(side="left")

tk.Label(
    frame_box,
    text="FRAMES",
    bg=PANEL,
    fg=MUTED,
    font=("Segoe UI", 8, "bold")
).pack(anchor="w", pady=(0, 5))

frame_entry = tk.Entry(
    frame_box,
    textvariable=frame_input,
    width=16,
    bg=INPUT_BG,
    fg=WHITE,
    insertbackground=CRIMSON,
    relief="flat",
    font=("Segoe UI", 11),
    justify="center",
    highlightthickness=1,
    highlightbackground=BORDER,
    highlightcolor=CRIMSON
)
frame_entry.pack(ipady=8)
frame_entry.bind("<Return>", lambda _e: run_all())

# CONTROLS
button_panel = tk.Frame(root, bg=BG)
button_panel.pack(fill="x", padx=28, pady=6)

make_button(button_panel, "RUN ALL", run_all, primary=True).pack(side="left", padx=(0, 8))
make_button(button_panel, "FIFO", lambda: run_single("FIFO"), key="FIFO").pack(side="left", padx=4)
make_button(button_panel, "LRU", lambda: run_single("LRU"), key="LRU").pack(side="left", padx=4)
make_button(button_panel, "OPTIMAL", lambda: run_single("Optimal"), key="Optimal").pack(side="left", padx=4)
make_button(button_panel, "EXPORT CSV", export_results).pack(side="right", padx=(8, 0))
make_button(button_panel, "RESET", reset_all).pack(side="right")

highlight_algorithm("FIFO")

# STATS
stats_panel = tk.Frame(root, bg=BG)
stats_panel.pack(fill="x", padx=22, pady=6)

hits_label = make_card(stats_panel, "TOTAL PAGE HITS", HIT_COLOR)
faults_label = make_card(stats_panel, "TOTAL PAGE FAULTS", FAULT_COLOR)
ratio_label = make_card(stats_panel, "PAGE FAULT RATIO", WHITE)

# SIMULATION RESULT PANEL (LARGE)
result_panel = tk.Frame(root, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
result_panel.pack(fill="both", expand=True, padx=28, pady=(6, 6))

result_header = tk.Frame(result_panel, bg=PANEL)
result_header.pack(fill="x", padx=18, pady=(10, 8))

algorithm_title = tk.Label(
    result_header,
    text="Simulation Results",
    bg=PANEL,
    fg=WHITE,
    font=("Segoe UI", 14, "bold")
)
algorithm_title.pack(side="left")

step_badge = tk.Label(
    result_header,
    text="STEP BY STEP",
    bg=CRIMSON_MUTED,
    fg=WHITE,
    font=("Segoe UI", 8, "bold"),
    padx=12,
    pady=5
)
step_badge.pack(side="right")

table_frame = tk.Frame(result_panel, bg=PANEL)
table_frame.pack(fill="both", expand=True, padx=16, pady=(0, 14))

columns = ("Step", "Page", "Frame Contents", "Status", "Replaced Page")
result_table = ttk.Treeview(table_frame, columns=columns, show="headings", height=16)

widths = {
    "Step": 85,
    "Page": 110,
    "Frame Contents": 490,
    "Status": 150,
    "Replaced Page": 170
}
for col in columns:
    result_table.heading(col, text=col)
    result_table.column(col, width=widths[col], minwidth=70, anchor="center", stretch=True)

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=result_table.yview,
    style="Vertical.TScrollbar"
)
result_table.configure(yscrollcommand=scrollbar.set)
result_table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# COMPARISON PANEL (COMPACT)
comparison_panel = tk.Frame(root, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
comparison_panel.pack(fill="x", padx=28, pady=(2, 6))

tk.Label(
    comparison_panel,
    text="Algorithm Performance Comparison",
    bg=PANEL,
    fg=WHITE,
    font=("Segoe UI", 11, "bold")
).pack(anchor="w", padx=16, pady=(7, 5))

comparison_table = ttk.Treeview(
    comparison_panel,
    columns=("Algorithm", "Hits", "Faults", "Fault Ratio"),
    show="headings",
    height=3,
    style="Comparison.Treeview"
)
for col in ("Algorithm", "Hits", "Faults", "Fault Ratio"):
    comparison_table.heading(col, text=col)
    comparison_table.column(col, width=180, anchor="center", stretch=True)
comparison_table.pack(fill="x", padx=14, pady=(0, 8))

# FOOTER
tk.Label(
    root,
    text="OPERATING SYSTEMS LAB  •  GROUP 09  •  PAGE REPLACEMENT SIMULATOR",
    bg=BG,
    fg=MUTED,
    font=("Segoe UI", 8)
).pack(pady=(0, 8))

root.mainloop()