import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
import threading
import logic


def start_app():
    window = tk.Tk()
    window.title("Proteome Word Finder")
    window.geometry("600x700")
    window.resizable(False, False)
    
    # Modern color scheme
    BG_COLOR = "#f0f4f8"
    CARD_COLOR = "#ffffff"
    PRIMARY_COLOR = "#2563eb"
    SECONDARY_COLOR = "#7c3aed"
    SUCCESS_COLOR = "#10b981"
    DANGER_COLOR = "#ef4444"
    TEXT_COLOR = "#1e293b"
    SUBTITLE_COLOR = "#64748b"
    
    window.configure(bg=BG_COLOR)

    # Load files
    try:
        words = logic.readfile1("english-common-words.txt")
        proteome = logic.readfile2("human-proteome.fasta")
    except FileNotFoundError:
        messagebox.showerror("Error", "One or both input files are missing.")
        window.destroy()
        return

    # ============ HEADER SECTION ============
    header_frame = tk.Frame(window, bg=PRIMARY_COLOR, height=120)
    header_frame.pack(fill="x")
    header_frame.pack_propagate(False)
    
    title_label = tk.Label(
        header_frame, 
        text="🧬 Human Proteome Word Finder",
        font=("Segoe UI", 20, "bold"),
        bg=PRIMARY_COLOR,
        fg="white",
        pady=15
    )
    title_label.pack()
    
    subtitle_label = tk.Label(
        header_frame,
        text=f"Analyzing {len(proteome)} protein sequences • {len(words)} words in dictionary",
        font=("Segoe UI", 10),
        bg=PRIMARY_COLOR,
        fg="#93c5fd"
    )
    subtitle_label.pack()

    # ============ MAIN CONTENT ============
    main_frame = tk.Frame(window, bg=BG_COLOR)
    main_frame.pack(fill="both", expand=True, padx=20, pady=20)

    # ---- SEARCH CARD ----
    search_card = tk.Frame(main_frame, bg=CARD_COLOR, relief="flat", bd=0)
    search_card.pack(fill="x", pady=(0, 15))
    
    # Add subtle shadow effect with border
    search_card.config(highlightbackground="#e2e8f0", highlightthickness=1)
    
    search_inner = tk.Frame(search_card, bg=CARD_COLOR)
    search_inner.pack(padx=20, pady=20)
    
    input_label = tk.Label(
        search_inner,
        text="🔍 Search for a word",
        font=("Segoe UI", 13, "bold"),
        bg=CARD_COLOR,
        fg=TEXT_COLOR
    )
    input_label.pack(anchor="w")
    
    hint_label = tk.Label(
        search_inner,
        text="Enter at least 3 letters to search in protein sequences",
        font=("Segoe UI", 9),
        bg=CARD_COLOR,
        fg=SUBTITLE_COLOR
    )
    hint_label.pack(anchor="w", pady=(0, 10))

    # Entry with better styling
    entry_frame = tk.Frame(search_inner, bg=CARD_COLOR)
    entry_frame.pack(fill="x", pady=(0, 15))
    
    word_entry = tk.Entry(
        entry_frame,
        width=30,
        font=("Segoe UI", 12),
        relief="solid",
        bd=1,
        highlightthickness=2,
        highlightcolor=PRIMARY_COLOR,
        highlightbackground="#cbd5e1"
    )
    word_entry.pack(side="left", ipady=8, ipadx=10, fill="x", expand=True)
    
    # Cancel system
    stop_event = threading.Event()

    # ---- SINGLE WORD SEARCH ----
    def search_word():
        user_word = word_entry.get().strip().upper()

        if len(user_word) < 3:
            messagebox.showwarning("⚠️ Warning", "Please enter a word with at least 3 letters.")
            return

        results = logic.search([user_word], proteome)
        count = results.get(user_word, 0)
        total = len(proteome)
        percent = (count / total) * 100 if count > 0 else 0
        
        result_label.config(
            text=f"✓ '{user_word}' found in {count} sequences ({percent:.1f}%)",
            fg=SUCCESS_COLOR
        )

    search_button = tk.Button(
        entry_frame,
        text="Search",
        font=("Segoe UI", 11, "bold"),
        bg=PRIMARY_COLOR,
        fg="white",
        relief="flat",
        cursor="hand2",
        command=search_word,
        padx=25,
        pady=8
    )
    search_button.pack(side="left", padx=(10, 0))
    
    # Hover effects
    def on_enter(e):
        search_button.config(bg="#1d4ed8")
    
    def on_leave(e):
        search_button.config(bg=PRIMARY_COLOR)
    
    search_button.bind("<Enter>", on_enter)
    search_button.bind("<Leave>", on_leave)

    # OUTPUT LABEL
    result_label = tk.Label(
        search_inner,
        text="",
        font=("Segoe UI", 11),
        bg=CARD_COLOR,
        fg=TEXT_COLOR
    )
    result_label.pack(pady=(5, 0))

    # ---- PROGRESS BAR CARD ----
    progress_card = tk.Frame(main_frame, bg=CARD_COLOR, relief="flat", bd=0)
    progress_card.pack(fill="x", pady=(0, 15))
    progress_card.config(highlightbackground="#e2e8f0", highlightthickness=1)
    
    progress_inner = tk.Frame(progress_card, bg=CARD_COLOR)
    progress_inner.pack(padx=20, pady=15)
    
    progress_label = tk.Label(
        progress_inner,
        text="⚙️ Processing Status",
        font=("Segoe UI", 11, "bold"),
        bg=CARD_COLOR,
        fg=TEXT_COLOR
    )
    progress_label.pack(anchor="w", pady=(0, 8))
    
    # Custom style for progress bar
    style = ttk.Style()
    style.theme_use('clam')
    style.configure(
        "Custom.Horizontal.TProgressbar",
        troughcolor='#e2e8f0',
        background=PRIMARY_COLOR,
        darkcolor=PRIMARY_COLOR,
        lightcolor=PRIMARY_COLOR,
        bordercolor='#e2e8f0',
        thickness=20
    )
    
    progress = ttk.Progressbar(
        progress_inner,
        orient="horizontal",
        length=520,
        mode="determinate",
        style="Custom.Horizontal.TProgressbar"
    )
    progress.pack(fill="x")
    progress["value"] = 0

    # ---- ACTIONS CARD ----
    actions_card = tk.Frame(main_frame, bg=CARD_COLOR, relief="flat", bd=0)
    actions_card.pack(fill="x", pady=(0, 15))
    actions_card.config(highlightbackground="#e2e8f0", highlightthickness=1)
    
    actions_inner = tk.Frame(actions_card, bg=CARD_COLOR)
    actions_inner.pack(padx=20, pady=20)
    
    actions_title = tk.Label(
        actions_inner,
        text="📊 Analysis Options",
        font=("Segoe UI", 13, "bold"),
        bg=CARD_COLOR,
        fg=TEXT_COLOR
    )
    actions_title.pack(anchor="w", pady=(0, 15))

    # ---- BACKGROUND SEARCH ----
    def run_full_search(callback):
        results = {}
        total = len(words)
        progress["maximum"] = total

        seqs = list(proteome.values())

        for i, w in enumerate(words):
            if stop_event.is_set():
                callback(None, cancelled=True)
                return

            count = 0
            for seq in seqs:
                if w in seq:
                    count += 1
            results[w] = count

            progress["value"] = i + 1
            window.update_idletasks()

        callback(results, cancelled=False)

    # Button frame for side-by-side layout
    button_frame = tk.Frame(actions_inner, bg=CARD_COLOR)
    button_frame.pack(fill="x")

    # ---- TOP 100 BUTTON ----
    def show_top_100():
        stop_event.clear()

        def on_finish(results, cancelled):
            if cancelled:
                messagebox.showinfo("ℹ️ Cancelled", "Operation was cancelled.")
                progress["value"] = 0
                return

            top100 = logic.top_100_words(results)

            top_window = tk.Toplevel(window)
            top_window.title("Top 100 Most Frequent Words")
            top_window.geometry("500x600")
            top_window.configure(bg=BG_COLOR)

            # Header
            top_header = tk.Frame(top_window, bg=SECONDARY_COLOR, height=80)
            top_header.pack(fill="x")
            top_header.pack_propagate(False)
            
            tk.Label(
                top_header,
                text="📈 Top 100 Words",
                font=("Segoe UI", 16, "bold"),
                bg=SECONDARY_COLOR,
                fg="white"
            ).pack(pady=20)

            text_frame = tk.Frame(top_window, bg=CARD_COLOR)
            text_frame.pack(fill="both", expand=True, padx=20, pady=20)

            text_area = scrolledtext.ScrolledText(
                text_frame,
                width=50,
                height=25,
                font=("Consolas", 11),
                relief="flat",
                bg=CARD_COLOR,
                fg=TEXT_COLOR,
                wrap="word"
            )
            text_area.pack(fill="both", expand=True)

            rank = 1
            for word, count in top100:
                text_area.insert(tk.END, f"{rank:2d}. {word:15s} → {count:4d} sequences\n")
                rank += 1

            progress["value"] = 0

        threading.Thread(target=run_full_search, args=(on_finish,), daemon=True).start()

    top100_button = tk.Button(
        button_frame,
        text="📊 Top 100 Words",
        font=("Segoe UI", 11, "bold"),
        bg=SECONDARY_COLOR,
        fg="white",
        relief="flat",
        cursor="hand2",
        command=show_top_100,
        padx=20,
        pady=12
    )
    top100_button.pack(side="left", expand=True, fill="x", padx=(0, 5))

    # ---- MOST FREQUENT BUTTON ----
    def show_most_frequent():
        stop_event.clear()

        def on_finish(results, cancelled):
            if cancelled:
                messagebox.showinfo("ℹ️ Cancelled", "Operation was cancelled.")
                progress["value"] = 0
                return

            word, count = logic.most_frequent(results)
            total_sequences = len(proteome)
            percent = (count / total_sequences) * 100

            messagebox.showinfo(
                "🏆 Most Frequent Word",
                f"Word: {word}\n\nAppears in {count} sequences\n({percent:.2f}% of proteome)"
            )
            progress["value"] = 0

        threading.Thread(target=run_full_search, args=(on_finish,), daemon=True).start()

    most_freq_button = tk.Button(
        button_frame,
        text="🏆 Most Frequent",
        font=("Segoe UI", 11, "bold"),
        bg=SUCCESS_COLOR,
        fg="white",
        relief="flat",
        cursor="hand2",
        command=show_most_frequent,
        padx=20,
        pady=12
    )
    most_freq_button.pack(side="left", expand=True, fill="x", padx=(5, 0))

    # Hover effects for action buttons
    def create_hover_effect(button, normal_color, hover_color):
        def on_enter(e):
            button.config(bg=hover_color)
        def on_leave(e):
            button.config(bg=normal_color)
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
    
    create_hover_effect(top100_button, SECONDARY_COLOR, "#6d28d9")
    create_hover_effect(most_freq_button, SUCCESS_COLOR, "#059669")

    # ---- CANCEL BUTTON ----
    def cancel_search():
        stop_event.set()

    cancel_button = tk.Button(
        actions_inner,
        text="✕ Cancel Operation",
        font=("Segoe UI", 10, "bold"),
        bg=DANGER_COLOR,
        fg="white",
        relief="flat",
        cursor="hand2",
        command=cancel_search,
        pady=10
    )
    cancel_button.pack(fill="x", pady=(15, 0))
    
    create_hover_effect(cancel_button, DANGER_COLOR, "#dc2626")

    # Footer
    footer = tk.Label(
        window,
        text="Proteome Analysis Tool • Made with Python & Tkinter",
        font=("Segoe UI", 8),
        bg=BG_COLOR,
        fg=SUBTITLE_COLOR
    )
    footer.pack(side="bottom", pady=10)

    window.mainloop()