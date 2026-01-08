import tkinter as tk
from tkinter import messagebox
import random
import os

MAX_GUESSES = 6
current_row = 0
WORD_LIST = []
CORRECT_WORD = ""
PLAYER_NAME = ""
LEADERBOARD_FILE = "leaderboard.txt"

def load_words(length):
    filename = f"{length}-letter-words.txt"
    with open(filename) as f:
        return [line.strip().upper() for line in f if len(line.strip()) == length]

def show_start_screen():
    for widget in frame.winfo_children():
        widget.destroy()

    name_label = tk.Label(frame, text="Enter your name:", font=("Helvetica", 14))
    name_label.grid(row=0, column=0, pady=10)

    name_entry = tk.Entry(frame, font=("Helvetica", 14))
    name_entry.grid(row=1, column=0, pady=5)

    def save_name():
        global PLAYER_NAME
        PLAYER_NAME = name_entry.get().strip()
        if not PLAYER_NAME:
            messagebox.showerror("Error", "Name cannot be empty.")
            return
        show_length_selection()

    name_button = tk.Button(frame, text="Next", command=save_name, font=("Helvetica", 14))
    name_button.grid(row=2, column=0, pady=10)

    # Gumb za igranje bez imena
    guest_button = tk.Button(frame, text="Play as Guest", font=("Helvetica", 14),
                              command=lambda: start_guest())
    guest_button.grid(row=3, column=0, pady=5)

    leaderboard_button = tk.Button(frame, text="View Leaderboard", command=show_leaderboard, font=("Helvetica", 12))
    leaderboard_button.grid(row=4, column=0, pady=5)

def start_guest():
    global PLAYER_NAME
    PLAYER_NAME = ""  # prazno ime znači "gost"
    show_length_selection()

def show_length_selection():
    for widget in frame.winfo_children():
        widget.destroy()

    # Ako je ime prazno, piši "Guest"
    display_name = PLAYER_NAME if PLAYER_NAME else "Guest"
    tk.Label(frame, text=f"Player: {display_name}", font=("Helvetica", 12, "italic"), fg="blue").grid(row=0, column=0, pady=(5, 15))

    length_label = tk.Label(frame, text="Select word length:", font=("Helvetica", 14))
    length_label.grid(row=1, column=0, pady=10)

    length_menu = tk.OptionMenu(frame, length_var, "5", "6", "7")
    length_menu.config(font=("Helvetica", 14))
    length_menu.grid(row=2, column=0)

    start_button = tk.Button(frame, text="Start Game", command=start_game, font=("Helvetica", 16, "bold"))
    start_button.grid(row=3, column=0, pady=20)

    leaderboard_button = tk.Button(frame, text="View Leaderboard", command=show_leaderboard, font=("Helvetica", 12))
    leaderboard_button.grid(row=4, column=0, pady=5)

    # Novi gumb za povratak na početni ekran
    back_button = tk.Button(frame, text="Back", command=show_start_screen, font=("Helvetica", 12))
    back_button.grid(row=5, column=0, pady=5)

def start_game():
    global WORD_LIST, CORRECT_WORD, entry, submit_btn, word_label, current_row
    word_length = int(length_var.get())
    WORD_LIST = load_words(word_length)
    CORRECT_WORD = random.choice(WORD_LIST)
    current_row = 0

    for widget in frame.winfo_children():
        widget.destroy()

    entry = tk.Entry(frame, font=('Helvetica', 18), justify='center')
    entry.grid(row=0, column=0, columnspan=word_length, padx=5, pady=5)
    entry.bind("<Return>", lambda event: check_guess(word_length))

    submit_btn = tk.Button(frame, text="Submit", command=lambda: check_guess(word_length), font=('Helvetica', 14))
    submit_btn.grid(row=MAX_GUESSES + 2, column=0, columnspan=word_length, pady=10)

    word_label = tk.Label(frame, text=f"TARGET: {CORRECT_WORD}", font=('Helvetica', 12), fg="gray")  # Debug
    word_label.grid(row=MAX_GUESSES + 3, column=0, columnspan=word_length, pady=10)

    entry.focus()

def show_play_again(message):
    messagebox.showinfo("Game Over", message)
    save_score(message)

    word_length = int(length_var.get())
    play_again_btn = tk.Button(frame, text="Play Again", command=start_game, font=("Helvetica", 14, "bold"))
    play_again_btn.grid(row=MAX_GUESSES + 5, column=0, columnspan=word_length, pady=10)

    quit_btn = tk.Button(frame, text="Back to Menu", command=show_length_selection, font=("Helvetica", 12))
    quit_btn.grid(row=MAX_GUESSES + 6, column=0, columnspan=word_length, pady=5)

def save_score(result_message):
    # Ako nema imena, ne spremaj
    if not PLAYER_NAME:
        return

    word_length = length_var.get()
    attempts = current_row + 1
    status = "Win" if "guessed" in result_message else "Lose"

    scores = []
    existing_score = None

    # Učitavanje postojećih rezultata
    if os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE, "r") as f:
            for line in f:
                name, length, att, stat = line.strip().split(",")
                if name == PLAYER_NAME:
                    existing_score = (name, length, int(att), stat)
                else:
                    scores.append((name, length, int(att), stat))

    # Odluči hoće li novi rezultat zamijeniti stari
    if existing_score:
        old_name, old_length, old_attempts, old_status = existing_score
        replace = False

        if status == "Win" and old_status == "Lose":
            replace = True
        elif status == "Win" and old_status == "Win" and attempts < old_attempts:
            replace = True
        elif status == "Lose" and old_status == "Lose":
            replace = False  # Ostavlja prvi poraz 
        if replace:
            scores.append((PLAYER_NAME, word_length, attempts, status))
        else:
            scores.append(existing_score)
    else:
        scores.append((PLAYER_NAME, word_length, attempts, status))

    # Spremi sve nazad
    with open(LEADERBOARD_FILE, "w") as f:
        for name, length, att, stat in scores:
            f.write(f"{name},{length},{att},{stat}\n")

def show_leaderboard():
    if not os.path.exists(LEADERBOARD_FILE):
        messagebox.showinfo("Leaderboard", "No scores yet!")
        return

    with open(LEADERBOARD_FILE) as f:
        scores = [line.strip().split(",") for line in f]

    wins = [s for s in scores if s[3] == "Win"]
    loses = [s for s in scores if s[3] == "Lose"]

    wins.sort(key=lambda x: int(x[2]))

    leaderboard_window = tk.Toplevel(root)
    leaderboard_window.title("Leaderboard")

    tk.Label(leaderboard_window, text="Name   | Length | Attempts | Status", font=("Helvetica", 12, "bold")).pack(pady=5)

    for name, length, attempts, status in wins + loses:
        tk.Label(leaderboard_window, text=f"{name:<8} | {length:^6} | {attempts:^8} | {status}", font=("Helvetica", 12)).pack()

def check_guess(word_length):
    global current_row
    guess = entry.get().strip().upper()

    if len(guess) != word_length or guess not in WORD_LIST:
        messagebox.showerror("Invalid Guess", f"Enter a valid {word_length}-letter word.")
        return

    for i in range(word_length):
        char = guess[i]
        label = tk.Label(frame, text=char, width=4, height=2, font=('Helvetica', 18, 'bold'))

        if char == CORRECT_WORD[i]:
            label.config(bg="green", fg="white")
        elif char in CORRECT_WORD:
            label.config(bg="gold", fg="black")
        else:
            label.config(bg="light gray", fg="black")

        label.grid(row=current_row + 1, column=i, padx=5, pady=5)

    if guess == CORRECT_WORD:
        show_play_again("You guessed the word!")
    else:
        current_row += 1
        entry.delete(0, tk.END)
        if current_row == MAX_GUESSES:
            show_play_again(f"You lost! The word was: {CORRECT_WORD}")

# --- Main window ---
root = tk.Tk()
root.title("Wordle")
root.geometry("700x700")

frame = tk.Frame(root)
frame.grid(row=0, column=0, padx=10, pady=10)

root.grid_rowconfigure(0, weight=1)
root.grid_columnconfigure(0, weight=1)

frame.grid_rowconfigure(0, weight=1)
frame.grid_columnconfigure(0, weight=1)

length_var = tk.StringVar(value="5")
show_start_screen()

root.mainloop()
