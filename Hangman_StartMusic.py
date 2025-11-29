import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3, random
import pygame
import os

# ---------------------- PYGAME / SOUND SETUP ----------------------
pygame_available = True
try:
    pygame.mixer.init()
except Exception as e:
    pygame_available = False
    print("Warning: pygame.mixer could not be initialized:", e)

# audio files (should be in same folder as this script)
MAIN_MUSIC = "C:/Users/yunus/Python Programlama Dili/HangmanSQLite_HANGMAN_MAIN_MUS.wav"
CLICK_SOUND = "C:/Users/yunus/Python Programlama Dili/HangmanSQLite_HANGMAN_CLICK_SOUND.wav"
WIN_SOUND = "C:/Users/yunus/Python Programlama Dili/HangmanSQLite_HANGMAN_WIN_SOUND2.wav"
LOSE_SOUND = "C:/Users/yunus/Python Programlama Dili/HangmanSQLite_HANGMAN_LOSS_SOUND.wav"

music_enabled = True  # toggle for background music

def safe_play_music(file, loop=False):
    """Play background music if available and file exists."""
    if not pygame_available:
        return
    try:
        if os.path.exists(file):
            pygame.mixer.music.load(file)
            pygame.mixer.music.play(-1 if loop else 0)
        else:
            print("Music file not found:", file)
    except Exception as e:
        print("Could not play music:", e)

def safe_stop_music():
    """Stop background music if pygame is available."""
    if not pygame_available:
        return
    try:
        pygame.mixer.music.stop()
    except Exception as e:
        print("Could not stop music:", e)

def safe_play_sound(file):
    """Play short sound effect if available."""
    if not pygame_available:
        return
    try:
        if os.path.exists(file):
            snd = pygame.mixer.Sound(file)
            snd.play()
        else:
            print("Sound file not found:", file)
    except Exception as e:
        print("Could not play sound:", e)

def play_click():
    safe_play_sound(CLICK_SOUND)

def play_win_sound():
    """Stop bg music, play win sound, then optionally restart bg music."""
    if pygame_available:
        safe_stop_music()
        safe_play_sound(WIN_SOUND)
        if music_enabled:
            root.after(2000, lambda: safe_play_music(MAIN_MUSIC, loop=True))

def play_loss_sound():
    """Stop bg music, play loss sound, then optionally restart bg music."""
    if pygame_available:
        safe_stop_music()
        safe_play_sound(LOSE_SOUND)
        if music_enabled:
            root.after(2000, lambda: safe_play_music(MAIN_MUSIC, loop=True))

def play_main_music():
    """Helper to start main music if enabled."""
    if music_enabled and pygame_available:
        safe_play_music(MAIN_MUSIC, loop=True)

def stop_main_music():
    safe_stop_music()

def toggle_music():
    """Toggle background music on/off."""
    global music_enabled
    if music_enabled:
        music_enabled = False
        safe_stop_music()
    else:
        music_enabled = True
        safe_play_music(MAIN_MUSIC, loop=True)

# ---------------------- DATABASE SETUP ----------------------
conn = sqlite3.connect("edugame.db")
c = conn.cursor()

# Users table
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
""")

# Topics table
c.execute("""
CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
)
""")

# Words table
c.execute("""
CREATE TABLE IF NOT EXISTS wordsmysql (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL,
    category TEXT NOT NULL
)
""")

# Scores table
c.execute("""
CREATE TABLE IF NOT EXISTS scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    topic TEXT,
    score INTEGER
)
""")

# Default data
c.execute("SELECT COUNT(*) FROM users")
if c.fetchone()[0] == 0:
    c.executemany("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", [
        ("teacher1", "1234", "teacher"),
        ("student1", "1234", "student")
    ])

c.execute("SELECT COUNT(*) FROM topics")
if c.fetchone()[0] == 0:
    c.executemany("INSERT INTO topics (name) VALUES (?)", [
        ("Programming",), ("Animals",), ("Countries",)
    ])

c.execute("SELECT COUNT(*) FROM wordsmysql")
if c.fetchone()[0] == 0:
    c.executemany("INSERT INTO wordsmysql (word, category) VALUES (?, ?)", [
        ("python", "Programming"),
        ("java", "Programming"),
        ("dog", "Animals"),
        ("cat", "Animals"),
        ("turkey", "Countries"),
        ("bulgaria", "Countries")
    ])

conn.commit()
conn.close()

# ---------------------- GLOBAL STATE ----------------------
current_user = {"username": None, "role": None}
current_topic = None

# ---------------------- ROOT WINDOW ----------------------
root = tk.Tk()
root.title("EduGame System")
root.geometry("600x700")
root.resizable(False, False)

# ---------------------- DATABASE HELPERS ----------------------
def get_topics():
    conn = sqlite3.connect("edugame.db")
    c = conn.cursor()
    c.execute("SELECT name FROM topics")
    topics = [r[0] for r in c.fetchall()]
    conn.close()
    return topics

def get_random_word(category):
    conn = sqlite3.connect("edugame.db")
    c = conn.cursor()
    c.execute("SELECT word FROM wordsmysql WHERE category=? ORDER BY RANDOM() LIMIT 1", (category,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else "default"

def save_score(username, topic, score):
    conn = sqlite3.connect("edugame.db")
    c = conn.cursor()
    c.execute("INSERT INTO scores (username, topic, score) VALUES (?, ?, ?)", (username, topic, score))
    conn.commit()
    conn.close()

# ---------------------- UTIL ----------------------
def clear_window():
    """Remove all widgets from root window."""
    for w in root.winfo_children():
        w.destroy()

# ---------------------- LOGIN SCREEN ----------------------
def login_screen():
    clear_window()
    tk.Label(root, text="EduGame Login", font=("Arial", 22, "bold")).pack(pady=20)

    tk.Label(root, text="Username:").pack()
    user_entry = tk.Entry(root)
    user_entry.pack()

    tk.Label(root, text="Password:").pack()
    pass_entry = tk.Entry(root, show="*")
    pass_entry.pack()

    def login():
        user = user_entry.get()
        pw = pass_entry.get()
        conn = sqlite3.connect("edugame.db")
        c = conn.cursor()
        c.execute("SELECT role FROM users WHERE username=? AND password=?", (user, pw))
        r = c.fetchone()
        conn.close()
        if r:
            current_user["username"] = user
            current_user["role"] = r[0]
            messagebox.showinfo("Login", f"Welcome {user} ({r[0]})!")
            main_menu()
        else:
            messagebox.showerror("Error", "Invalid credentials")

    tk.Button(root, text="Login", command=login).pack(pady=10)

# ---------------------- MAIN MENU ----------------------
def main_menu():
    clear_window()
    tk.Label(root, text=f"Welcome, {current_user['username']} ({current_user['role']})",
             font=("Arial", 18, "bold")).pack(pady=20)

    # Music toggle button
    music_btn = tk.Button(root, text="Music: ON" if music_enabled else "Music: OFF",
                          width=20,
                          command=lambda: [toggle_music(),
                                           music_btn.config(text="Music: ON" if music_enabled else "Music: OFF")])
    music_btn.pack(pady=5)

    # Start background music if enabled
    if music_enabled:
        safe_play_music(MAIN_MUSIC, loop=True)

    # Teacher options
    if current_user["role"] == "teacher":
        tk.Button(root, text="Manage Topics", width=20, command=manage_topics).pack(pady=5)
    else:
        tk.Button(root, text="Play Hangman", width=20, command=choose_topic).pack(pady=5)

    tk.Button(root, text="Leaderboard", width=20, command=leaderboard).pack(pady=5)
    tk.Button(root, text="Logout", width=20, command=login_screen).pack(pady=10)

# ---------------------- TOPIC MANAGEMENT ----------------------
def manage_topics():
    clear_window()
    tk.Label(root, text="Topic Management", font=("Arial", 18)).pack(pady=10)

    topics = get_topics()
    listbox = tk.Listbox(root)
    for t in topics:
        listbox.insert(tk.END, t)
    listbox.pack(pady=10)

    entry = tk.Entry(root)
    entry.pack()

    def add_topic():
        name = entry.get()
        if not name:
            return
        conn = sqlite3.connect("edugame.db")
        c = conn.cursor()
        c.execute("INSERT INTO topics (name) VALUES (?)", (name,))
        conn.commit()
        conn.close()
        manage_topics()

    def delete_topic():
        sel = listbox.get(tk.ACTIVE)
        conn = sqlite3.connect("edugame.db")
        c = conn.cursor()
        c.execute("DELETE FROM topics WHERE name=?", (sel,))
        conn.commit()
        conn.close()
        manage_topics()

    tk.Button(root, text="Add", command=add_topic).pack(pady=5)
    tk.Button(root, text="Delete Selected", command=delete_topic).pack(pady=5)
    tk.Button(root, text="Back", command=main_menu).pack(pady=10)

# ---------------------- CHOOSE TOPIC ----------------------
def choose_topic():
    clear_window()
    tk.Label(root, text="Select Topic", font=("Arial", 18)).pack(pady=10)
    topics = get_topics()
    box = ttk.Combobox(root, values=topics)
    if topics:
        box.current(0)
    box.pack(pady=10)

    def start():
        global current_topic
        current_topic = box.get()
        hangman_game()

    tk.Button(root, text="Start Game", command=start).pack(pady=10)
    tk.Button(root, text="Back", command=main_menu).pack(pady=10)

# ---------------------- HANGMAN GAME ----------------------
def hangman_game():
    clear_window()
    tk.Label(root, text=f"Hangman: {current_topic}", font=("Arial", 18, "bold")).pack(pady=10)

    # Play background music
    play_main_music()

    word = get_random_word(current_topic)
    guessed_letters = []
    attempts = 6
    max_attempts = 6
    score = 0

    canvas = tk.Canvas(root, width=300, height=300)
    canvas.create_line(50, 250, 250, 250, width=4)
    canvas.create_line(200, 250, 200, 100, width=4)
    canvas.create_line(100, 100, 200, 100, width=4)
    canvas.create_line(150, 100, 150, 120, width=4)
    canvas.pack()

    # Reset button
    reset_button = tk.Button(root, text="Reset", command=lambda: (play_click(), hangman_game()),
                             bg="lightcoral", font=("Arial", 12, "bold"))
    canvas.create_window(150, 50, window=reset_button)

    word_label = tk.Label(root, text="", font=("Arial", 26))
    word_label.pack()
    attempts_label = tk.Label(root, text=f"Attempts left: {attempts}", font=("Arial", 14))
    attempts_label.pack()
    guessed_label = tk.Label(root, text="Guessed: None", font=("Arial", 12))
    guessed_label.pack()

    hint_button = tk.Button(root, text="Hint", command=lambda: give_hint(), state=tk.DISABLED)
    hint_button.pack(pady=5)

    def update_display():
        display = " ".join(l if l in guessed_letters else "_" for l in word)
        word_label.config(text=display)
        attempts_label.config(text=f"Attempts left: {attempts}")
        guessed_label.config(text="Guessed: " + ", ".join(guessed_letters) if guessed_letters else "Guessed: None")
        draw_hangman()

    def draw_hangman():
        canvas.delete("Hangman")
        parts = max_attempts - attempts
        if parts >= 1: canvas.create_oval(125,125,175,175,width=3,tags="Hangman")  # Head
        if parts >= 2: canvas.create_line(150,175,150,225,width=3,tags="Hangman")  # Body
        if parts >= 3: canvas.create_line(150,200,125,175,width=3,tags="Hangman")  # L Arm
        if parts >= 4: canvas.create_line(150,200,175,175,width=3,tags="Hangman")  # R Arm
        if parts >= 5: canvas.create_line(150,225,125,250,width=3,tags="Hangman")  # L Leg
        if parts >= 6: canvas.create_line(150,225,175,250,width=3,tags="Hangman")  # R Leg

    def check_win():
        return all(l in guessed_letters for l in word)

    def give_hint():
        hidden = [l for l in word if l not in guessed_letters]
        if hidden:
            letter = random.choice(hidden)
            guessed_letters.append(letter)
            if letter in btns:
                btns[letter].config(state="disabled")
            play_click()
            update_display()
            messagebox.showinfo("Hint", f"Hint revealed: '{letter}'")
            hint_button.config(state=tk.DISABLED)

    def process_guess(ch):
        nonlocal attempts, score
        ch = ch.lower()
        play_click()
        if ch in guessed_letters or not ch.isalpha():
            return
        guessed_letters.append(ch)
        if ch in btns:
            btns[ch].config(state="disabled")
        if ch in word:
            score += 10
        else:
            attempts -= 1
        update_display()
        check_hint_activation()
        if check_win():
            play_win_sound()
            messagebox.showinfo("Congrats!", f"You won! Word: {word}/nScore: {score}")
            if current_user.get("username"):
                save_score(current_user["username"], current_topic, score)
            main_menu()
        elif attempts == 0:
            play_loss_sound()
            messagebox.showinfo("Game Over", f"You lost! The word was '{word}'")
            if current_user.get("username"):
                save_score(current_user["username"], current_topic, score)
            main_menu()

    def check_hint_activation():
        """Enable hint button if 3 wrong attempts have been made."""
        if attempts <= max_attempts - 3 and hint_button["state"] == tk.DISABLED:
            hint_button.config(state=tk.NORMAL)

    # Virtual keyboard
    frame = tk.Frame(root)
    frame.pack(pady=10)
    rows = ["q w e r t y u i o p", "a s d f g h j k l", "z x c v b n m"]
    btns = {}
    for row in rows:
        rf = tk.Frame(frame)
        rf.pack()
        for ch in row.split():
            b = tk.Button(rf, text=ch.upper(), width=4, height=2,
                          command=lambda c=ch: process_guess(c))
            b.pack(side=tk.LEFT, padx=2, pady=2)
            btns[ch] = b

    # Music toggle button inside Hangman
    music_btn = tk.Button(root, text="Music: ON" if music_enabled else "Music: OFF",
                          width=12,
                          command=lambda: [toggle_music(),
                                           music_btn.config(text="Music: ON" if music_enabled else "Music: OFF")])
    music_btn.pack(pady=5)

    tk.Button(root, text="Back", command=main_menu).pack(pady=5)
    update_display()

# ---------------------- LEADERBOARD ----------------------
def leaderboard():
    clear_window()
    tk.Label(root, text="Leaderboard", font=("Arial", 18, "bold")).pack(pady=10)
    tree = ttk.Treeview(root, columns=("User", "Topic", "Score"), show="headings")
    for col in ("User", "Topic", "Score"):
        tree.heading(col, text=col)
    tree.pack(fill=tk.BOTH, expand=True, pady=10)
    conn = sqlite3.connect("edugame.db")
    c = conn.cursor()
    c.execute("SELECT username, topic, score FROM scores ORDER BY score DESC LIMIT 10")
    for row in c.fetchall():
        tree.insert("", tk.END, values=row)
    conn.close()
    tk.Button(root, text="Back", command=main_menu).pack(pady=10)

# ---------------------- START APPLICATION ----------------------
login_screen()
root.mainloop()
