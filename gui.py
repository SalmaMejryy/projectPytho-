import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
import threading
import logic


def start_app():
    window = tk.Tk()
    window.title("Proteome Word Finder")
    window.geometry("550x550")
    window.resizable(False, False)

    # Load files
    try:
        words = logic.readfile1("english-common-words.txt")
        proteome = logic.readfile2("human-proteome.fasta")
    except FileNotFoundError:
        messagebox.showerror("Error", "One or both input files are missing.")
        window.destroy()
        return

    # Title
    title_label = tk.Label(window, text="Human Proteome Word Finder", font=("Arial", 16, "bold"))
    title_label.pack(pady=10)

    # User word input
    input_label = tk.Label(window, text="Enter a word to search:", font=("Arial", 12))
    input_label.pack()

    word_entry = tk.Entry(window, width=30, font=("Arial", 12))
    word_entry.pack(pady=5)

    # Progress bar
    progress = ttk.Progressbar(window, orient="horizontal", length=350, mode="determinate")
    progress.pack(pady=10)
    progress["value"] = 0

    # Cancel system
    stop_event = threading.Event()

    # ---- SINGLE WORD SEARCH ----
    def search_word():
        user_word = word_entry.get().strip().upper()

        if len(user_word) < 3:
            messagebox.showwarning("Warning", "Please enter a word with at least 3 letters.")
            return

        results = logic.search([user_word], proteome)
        count = results.get(user_word, 0)
        result_label.config(text=f"'{user_word}' found in {count} sequences.")

    search_button = tk.Button(window, text="Search", font=("Arial", 12), width=10, command=search_word)
    search_button.pack(pady=10)

    # ---- BACKGROUND SEARCH ----
    def run_full_search(callback):
        """
        Runs the long search in a background thread.
        Supports cancellation.
        """
        results = {}
        total = len(words)
        progress["maximum"] = total

        seqs = list(proteome.values())

        for i, w in enumerate(words):
            if stop_event.is_set():
                callback(None, cancelled=True)
                return

            # manual search without regex (faster & matches your logic)
            count = 0
            for seq in seqs:
                if w in seq:
                    count += 1
            results[w] = count

            progress["value"] = i + 1
            window.update_idletasks()

        callback(results, cancelled=False)

    # ---- TOP 100 BUTTON ----
    def show_top_100():
        stop_event.clear()

        def on_finish(results, cancelled):
            if cancelled:
                messagebox.showinfo("Cancelled", "Operation was cancelled.")
                progress["value"] = 0
                return

            top100 = logic.top_100_words(results)

            top_window = tk.Toplevel(window)
            top_window.title("Top 100 Most Frequent Words")
            top_window.geometry("420x520")

            text_area = scrolledtext.ScrolledText(top_window, width=40, height=25, font=("Arial", 12))
            text_area.pack(pady=10)

            rank = 1
            for word, count in top100:
                text_area.insert(tk.END, f"{rank}. {word} → {count}\n")
                rank += 1

            progress["value"] = 0

        threading.Thread(target=run_full_search, args=(on_finish,), daemon=True).start()

    top100_button = tk.Button(window, text="Show Top 100 Words",
                              font=("Arial", 12), width=20, command=show_top_100)
    top100_button.pack(pady=5)

    # ---- MOST FREQUENT BUTTON ----
    def show_most_frequent():
        stop_event.clear()

        def on_finish(results, cancelled):
            if cancelled:
                messagebox.showinfo("Cancelled", "Operation was cancelled.")
                progress["value"] = 0
                return

            word, count = logic.most_frequent(results)
            total_sequences = len(proteome)
            percent = (count / total_sequences) * 100

            messagebox.showinfo(
                "Most Frequent Word",
                f"Word: {word}\nAppears in {count} sequences\n({percent:.2f}% of proteome)"
            )
            progress["value"] = 0

        threading.Thread(target=run_full_search, args=(on_finish,), daemon=True).start()

    most_freq_button = tk.Button(window, text="Show Most Frequent Word",
                                 font=("Arial", 12), width=22, command=show_most_frequent)
    most_freq_button.pack(pady=5)

    # ---- CANCEL BUTTON ----
    def cancel_search():
        stop_event.set()

    cancel_button = tk.Button(window, text="Cancel", font=("Arial", 12),
                              width=10, bg="red", fg="white", command=cancel_search)
    cancel_button.pack(pady=10)

    # OUTPUT LABEL
    result_label = tk.Label(window, text="", font=("Arial", 12))
    result_label.pack(pady=10)

    window.mainloop()
