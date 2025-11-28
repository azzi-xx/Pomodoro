import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import time
import threading
import pygame
import os
from datetime import datetime, date
import math

size = "565x430"

os.chdir(os.path.dirname(os.path.abspath(__file__)))

pygame.mixer.init()

conn = sqlite3.connect("users.db")
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    pin TEXT
)
""")
c.execute("""
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    date TEXT,
    minutes_per_pomodoro INTEGER,
    pomodoros_completed INTEGER,
    start_time TEXT,
    end_time TEXT,
    total_minutes INTEGER,
    FOREIGN KEY (username) REFERENCES users (username)
)
""")
conn.commit()
conn.close()

def add_user(username, pin):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, pin) VALUES (?, ?)", (username, pin))
        conn.commit()
        conn.close()
        return True
    except:
        conn.close()
        return False

def authenticate(username, pin):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username = ? AND pin = ?", (username, pin))
    result = c.fetchone()
    conn.close()
    return result is not None

def add_session(username, date, minutes_per_pomodoro, pomodoros_completed, start_time, end_time, total_minutes):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO sessions (username, date, minutes_per_pomodoro, pomodoros_completed, start_time, end_time, total_minutes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (username, date, minutes_per_pomodoro, pomodoros_completed, start_time, end_time, total_minutes))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding session: {e}")
        conn.close()
        return False

def get_user_sessions(username):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT date, minutes_per_pomodoro, pomodoros_completed, start_time, end_time FROM sessions WHERE username = ? ORDER BY date DESC, id DESC", (username,))
    sessions = c.fetchall()
    conn.close()
    return sessions

class LoginApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Login")
        self.root.geometry(size)
        self.show_login_page()
        self.root.mainloop()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login_page(self):
        self.clear()

        title = tk.Label(self.root, text="LOGIN", font=("Segoe UI", 28, "bold"))
        title.pack(pady=20)

        container = tk.Frame(self.root)
        container.pack(pady=10, padx=50, fill="x")

        frame = tk.Frame(container)
        frame.pack(fill="x")

        self.username_entry = tk.Entry(frame, width=30, font=("Segoe UI", 12))
        self.pin_entry = tk.Entry(frame, width=30, font=("Segoe UI", 12), show="*")

        username_label = tk.Label(frame, text="Username", font=("Segoe UI", 11))
        username_label.grid(row=0, column=0, sticky="w")
        self.username_entry.grid(row=1, column=0, pady=(0, 20), sticky="ew")

        pin_label = tk.Label(frame, text="Pin", font=("Segoe UI", 11))
        pin_label.grid(row=2, column=0, sticky="w")
        self.pin_entry.grid(row=3, column=0, pady=(0, 20), sticky="ew")

        frame.columnconfigure(0, weight=1)

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        login_btn = tk.Button(button_frame, text="Login", width=20, height=2,
                            font=("Segoe UI", 10), bg="white", fg="black",
                            command=self.try_login)
        login_btn.grid(row=0, column=0, padx=10)

        create_btn = tk.Button(button_frame, text="Create Account", width=20, height=2,
                             font=("Segoe UI", 10), bg="white", fg="black",
                             command=self.show_create_page)
        create_btn.grid(row=0, column=1, padx=10)

    def try_login(self):
        username = self.username_entry.get()
        pin = self.pin_entry.get()

        if authenticate(username, pin):
            messagebox.showinfo("Success", "Login Successful")
            self.root.destroy()
            PomodoroTimer(username)
        else:
            messagebox.showerror("Error", "Invalid username or pin")

    def show_create_page(self):
        self.clear()

        title = tk.Label(self.root, text="CREATE ACCOUNT", font=("Segoe UI", 24, "bold"))
        title.pack(pady=20)

        container = tk.Frame(self.root)
        container.pack(pady=10, padx=50, fill="x")

        frame = tk.Frame(container)
        frame.pack(fill="x")

        self.new_username_entry = tk.Entry(frame, width=30, font=("Segoe UI", 12))
        self.new_pin_entry = tk.Entry(frame, width=30, font=("Segoe UI", 12), show="*")
        self.confirm_entry = tk.Entry(frame, width=30, font=("Segoe UI", 12), show="*")

        username_label = tk.Label(frame, text="Choose Username", font=("Segoe UI", 12))
        username_label.grid(row=0, column=0, sticky="w")
        self.new_username_entry.grid(row=1, column=0, pady=(0, 20), sticky="ew")

        pin_label = tk.Label(frame, text="Create Pin", font=("Segoe UI", 12))
        pin_label.grid(row=2, column=0, sticky="w")
        self.new_pin_entry.grid(row=3, column=0, pady=(0, 20), sticky="ew")

        confirm_label = tk.Label(frame, text="Confirm Pin", font=("Segoe UI", 12))
        confirm_label.grid(row=4, column=0, sticky="w")
        self.confirm_entry.grid(row=5, column=0, pady=(0, 20), sticky="ew")

        frame.columnconfigure(0, weight=1)

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        create_btn = tk.Button(button_frame, text="Create Account", width=20, height=2,
                             font=("Segoe UI", 10), bg="white", fg="black",
                             command=self.create_account)
        create_btn.grid(row=0, column=0, padx=10)

        back_btn = tk.Button(button_frame, text="Back", width=20, height=2,
                           font=("Segoe UI", 10), bg="white", fg="black",
                           command=self.show_login_page)
        back_btn.grid(row=0, column=1, padx=10)

    def create_account(self):
        u = self.new_username_entry.get()
        p = self.new_pin_entry.get()
        c = self.confirm_entry.get()

        if u == "" or p == "" or c == "":
            messagebox.showerror("Error", "Fields cannot be empty")
            return

        if p != c:
            messagebox.showerror("Error", "Pins do not match")
            return

        if add_user(u, p):
            messagebox.showinfo("Success", "Account Created")
            self.show_login_page()
        else:
            messagebox.showerror("Error", "Username already exists")

class PomodoroTimer:
    def __init__(self, username):
        self.username = username
        self.root = tk.Tk()
        self.root.geometry(size)
        self.root.title("Customizable Pomodoro Timer")
        self.root.configure(bg="white")
        
        self.session_start_time = None
        self.session_in_progress = False
        
        self.current_theme = None
        self.music_playing = False
        self.music_paused = False
        
        self.pomodoros = 0
        self.skipped = False
        self.stopped = False
        self.running = False
        
        self.timer_size = 250
        self.current_timer_seconds = 0
        self.total_timer_seconds = 0
        
        self.music_files = {
            "Christmas": "christmas_music.mp3",
            "Acoustic": "acoustic_music.mp3",
            "Winter": "winter_music.mp3",
            "Lofi": "lofi_music.mp3",
            "Jazz": "jazz_music.mp3",
            "Cafe": "cafe_ambience.mp3"
        }

        self.s = ttk.Style()
        self.s.configure("TNotebook", background="white")
        self.s.configure("TNotebook.Tab", 
                        font=("Segoe UI Bold", 10),
                        padding=[10, 5],
                        background="white",
                        foreground="black")
        self.s.map("TNotebook.Tab",
                  background=[("selected", "black")],
                  foreground=[("selected", "#7DBAFF")])
        self.s.configure("TButton", font=("Segoe UI", 9), background="white", foreground="black")
        self.s.configure("TFrame", background="white")
        
        self.pomodoro_time = 25
        self.short_break_time = 5
        self.long_break_time = 15
        self.sessions_before_long_break = 4
        
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", pady=10, expand=True)

        self.tab1 = ttk.Frame(self.tabs, width=600, height=100)
        self.tab2 = ttk.Frame(self.tabs, width=600, height=100)
        self.tab3 = ttk.Frame(self.tabs, width=600, height=100)
        self.tab4 = ttk.Frame(self.tabs, width=600, height=100)
        self.tab5 = ttk.Frame(self.tabs, width=600, height=100)
        self.tab6 = ttk.Frame(self.tabs, width=600, height=100)

        self.create_pomodoro_timer()
        self.create_short_break_timer()
        self.create_long_break_timer()

        self.tabs.add(self.tab1, text="Pomodoro")
        self.tabs.add(self.tab2, text="Short Break")
        self.tabs.add(self.tab3, text="Long Break")
        self.tabs.add(self.tab4, text="Music Theme")
        self.tabs.add(self.tab5, text="Settings")
        self.tabs.add(self.tab6, text="Sessions")

        self.create_sessions_tab()
        self.create_settings_tab()
        self.create_music_theme_tab()

        self.button_frame = ttk.Frame(self.root)
        self.button_frame.pack(pady=10)

        self.timer_buttons_frame = ttk.Frame(self.button_frame)
        self.timer_buttons_frame.grid(row=0, column=0)

        self.start_button = ttk.Button(self.timer_buttons_frame, text="Start", command=self.start_timer_thread)
        self.start_button.grid(row=0, column=0, padx=5, pady=2)

        self.skip_button = ttk.Button(self.timer_buttons_frame, text="Skip", command=self.skip_clock)
        self.skip_button.grid(row=0, column=1, padx=5, pady=2)

        self.end_session_button = ttk.Button(self.timer_buttons_frame, text="End Session", command=self.end_session)
        self.end_session_button.grid(row=0, column=2, padx=5, pady=2)

        self.music_buttons_frame = ttk.Frame(self.button_frame)
        self.music_buttons_frame.grid(row=0, column=0)

        self.play_music_button = ttk.Button(self.music_buttons_frame, text="Play Music", command=self.play_selected_music)
        self.play_music_button.grid(row=0, column=0, padx=5, pady=2)

        self.pause_music_button = ttk.Button(self.music_buttons_frame, text="Pause", command=self.pause_music)
        self.pause_music_button.grid(row=0, column=1, padx=5, pady=2)

        self.stop_music_button = ttk.Button(self.music_buttons_frame, text="Stop", command=self.stop_music)
        self.stop_music_button.grid(row=0, column=2, padx=5, pady=2)

        self.pomodoro_counter_label = tk.Label(self.button_frame, text="Pomodoro: 0", font=("Segoe UI", 12), bg="white", fg="black")
        self.pomodoro_counter_label.grid(row=1, column=0, columnspan=3, pady=10)

        self.music_buttons_frame.grid_remove()

        self.tabs.bind("<<NotebookTabChanged>>", self.on_tab_changed)

        self.root.mainloop()

    def create_circular_timer(self, parent, total_minutes):
        canvas = tk.Canvas(parent, width=self.timer_size, height=self.timer_size, bg="white", highlightthickness=0)
        canvas.pack(pady=10)

        timer_text = canvas.create_text(
            self.timer_size/2, self.timer_size/2 - 10,
            text=f"{total_minutes:02d}:00",
            font=("Segoe UI", 28, "bold"),
            fill="black"
        )

        subtitle_text = canvas.create_text(
            self.timer_size/2, self.timer_size/2 + 25,
            text="No music playing",
            font=("Segoe UI", 10),
            fill="black"
        )

        progress_arc = canvas.create_arc(
            10, 10, self.timer_size - 10, self.timer_size - 10,
            start=90, extent=359.9, width=15,
            style="arc", outline="black"
        )

        return {
            "canvas": canvas,
            "timer_text": timer_text,
            "subtitle_text": subtitle_text,
            "progress_arc": progress_arc,
            "total_seconds": total_minutes * 60,
            "current_seconds": total_minutes * 60
        }

    def create_pomodoro_timer(self):
        self.pomodoro_timer = self.create_circular_timer(self.tab1, self.pomodoro_time)

    def create_short_break_timer(self):
        self.short_break_timer = self.create_circular_timer(self.tab2, self.short_break_time)

    def create_long_break_timer(self):
        self.long_break_timer = self.create_circular_timer(self.tab3, self.long_break_time)

    def update_circular_timer(self, timer_dict, minutes, seconds):
        timer_dict["canvas"].itemconfig(timer_dict["timer_text"], text=f"{minutes:02d}:{seconds:02d}")
        
        percent = timer_dict["current_seconds"] / timer_dict["total_seconds"]
        angle = percent * 360
        timer_dict["canvas"].itemconfig(timer_dict["progress_arc"], extent=-angle)
        
        music_text = f"Playing: {self.current_theme}" if self.current_theme else "No music playing"
        timer_dict["canvas"].itemconfig(timer_dict["subtitle_text"], text=music_text)

    def reset_all_timers(self):
        self.pomodoro_timer["current_seconds"] = self.pomodoro_time * 60
        minutes = self.pomodoro_time
        seconds = 0
        self.update_circular_timer(self.pomodoro_timer, minutes, seconds)
        
        self.short_break_timer["current_seconds"] = self.short_break_time * 60
        minutes = self.short_break_time
        seconds = 0
        self.update_circular_timer(self.short_break_timer, minutes, seconds)
        
        self.long_break_timer["current_seconds"] = self.long_break_time * 60
        minutes = self.long_break_time
        seconds = 0
        self.update_circular_timer(self.long_break_timer, minutes, seconds)

    def create_sessions_tab(self):
        self.tab6.configure(style="TFrame")
        
        main_container = tk.Frame(self.tab6, bg="white")
        main_container.pack(fill="both", expand=True)

        canvas = tk.Canvas(main_container, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y")

        scrollable_frame.columnconfigure(0, weight=0)
        scrollable_frame.columnconfigure(1, weight=1)

        header_frame = tk.Frame(scrollable_frame, bg="white")
        header_frame.grid(row=0, column=1, sticky="ew", pady=(0, 10))
        
        header_frame.columnconfigure(0, weight=1)
        header_frame.columnconfigure(1, weight=1)
        header_frame.columnconfigure(2, weight=1)

        date_header = tk.Label(header_frame, text="Date", font=("Segoe UI", 12, "bold"), bg="white", fg="black")
        date_header.grid(row=0, column=0, padx=15, sticky="w")

        min_header = tk.Label(header_frame, text="Min/Pomodoro", font=("Segoe UI", 12, "bold"), bg="white", fg="black")
        min_header.grid(row=0, column=1, padx=15, sticky="w")

        start_header = tk.Label(header_frame, text="Start/End", font=("Segoe UI", 12, "bold"), bg="white", fg="black")
        start_header.grid(row=0, column=2, padx=15, sticky="w")

        self.sessions_content = scrollable_frame
        self.sessions_header_frame = header_frame
        self.sessions_canvas = canvas

    def update_sessions_display(self):
        for widget in self.sessions_content.grid_slaves():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()

        sessions = get_user_sessions(self.username)
        
        if not sessions:
            no_sessions_label = tk.Label(
                self.sessions_content, 
                text="No sessions recorded yet", 
                font=("Segoe UI", 12), 
                bg="white",
                fg="black"
            )
            no_sessions_label.grid(row=1, column=1, pady=50)
            
            self.sessions_canvas.configure(scrollregion=self.sessions_canvas.bbox("all"))
            return

        for idx in range(len(sessions)):
            circle = tk.Canvas(self.sessions_content, width=25, height=25, bg="white", highlightthickness=0)
            circle.grid(row=idx+1, column=0, padx=10, pady=10, sticky="n")
            circle.create_oval(5, 5, 20, 20, fill="black", outline="black")

        for i, (session_date, mins_per_pomo, pomodoros, start_time, end_time) in enumerate(sessions, start=1):
            row_frame = tk.Frame(self.sessions_content, bg="white")
            row_frame.grid(row=i, column=1, sticky="ew")
            
            row_frame.columnconfigure(0, weight=1)
            row_frame.columnconfigure(1, weight=1)
            row_frame.columnconfigure(2, weight=1)

            date_str = session_date
            mins_str = f"{mins_per_pomo}  x  {pomodoros}"
            times_str = f"{start_time} - {end_time}"

            tk.Label(row_frame, text=date_str, font=("Segoe UI", 10), bg="white", fg="black").grid(row=0, column=0, padx=15, sticky="w")
            tk.Label(row_frame, text=mins_str, font=("Segoe UI", 10), bg="white", fg="black").grid(row=0, column=1, padx=15, sticky="w")
            tk.Label(row_frame, text=times_str, font=("Segoe UI", 10), bg="white", fg="black").grid(row=0, column=2, padx=15, sticky="w")

        self.sessions_canvas.configure(scrollregion=self.sessions_canvas.bbox("all"))
        
    def on_tab_changed(self, event):
        current_tab = self.tabs.index(self.tabs.select())
        
        if current_tab in [0, 1, 2]:
            self.timer_buttons_frame.grid()
            self.music_buttons_frame.grid_remove()
            self.update_music_display()
        elif current_tab in [3, 4]:
            self.timer_buttons_frame.grid_remove()
            self.music_buttons_frame.grid()
        elif current_tab == 5:
            self.timer_buttons_frame.grid_remove()
            self.music_buttons_frame.grid_remove()
            self.update_sessions_display()

    def update_music_display(self):
        music_text = f"Playing: {self.current_theme}" if self.current_theme else "No music playing"
        
        self.pomodoro_timer["canvas"].itemconfig(self.pomodoro_timer["subtitle_text"], text=music_text)
        self.short_break_timer["canvas"].itemconfig(self.short_break_timer["subtitle_text"], text=music_text)
        self.long_break_timer["canvas"].itemconfig(self.long_break_timer["subtitle_text"], text=music_text)
    
    def create_music_theme_tab(self):
        main_frame = tk.Frame(self.tab4, bg="white")
        main_frame.pack(pady=10, fill="x")

        themes = [
            ["Christmas", "Acoustic", "Winter"],
            ["Lofi", "Jazz", "Cafe"]
        ]

        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(2, weight=1)

        self.selected_item = tk.StringVar(value="")
        self.all_circles = []

        def make_item(row, col, text):
            cell = tk.Frame(main_frame, bg="white")
            cell.grid(row=row, column=col, sticky="w", padx=20, pady=15)

            canvas = tk.Canvas(cell, width=25, height=25, bg="white", highlightthickness=0)
            canvas.pack(side="left")

            circle = canvas.create_oval(5, 5, 20, 20, outline="black", width=2, fill="white")

            label = tk.Label(cell, text=text, font=("Segoe UI", 11), bg="white", fg="black", anchor="w")
            label.pack(side="left", padx=10)

            def select_item(event=None):
                self.selected_item.set(text)
                self.current_theme = text
                self.update_circles()
                self.update_music_display()
                if self.running and not self.music_playing:
                    self.play_selected_music()

            cell.bind("<Button-1>", select_item)
            label.bind("<Button-1>", select_item)
            canvas.bind("<Button-1>", select_item)

            return canvas, circle, text

        for row in range(2):
            for col in range(3):
                if row < len(themes) and col < len(themes[row]):
                    c, circ, name = make_item(row, col, themes[row][col])
                    self.all_circles.append((c, circ, name))
    
    def update_circles(self):
        for canvas, circ, name in self.all_circles:
            if name == self.selected_item.get():
                canvas.itemconfig(circ, fill="black")
            else:
                canvas.itemconfig(circ, fill="white")
    
    def play_selected_music(self):
        if not self.current_theme:
            messagebox.showwarning("No Theme Selected", "Please select a music theme first")
            return
            
        music_file = self.music_files.get(self.current_theme)
        
        if not os.path.exists(music_file):
            messagebox.showerror("File Not Found", 
                               f"Music file '{music_file}' not found.\n\n"
                               f"Please add your {self.current_theme} theme music file to the program directory.")
            return
            
        try:
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.play(-1)
            self.music_playing = True
            self.music_paused = False
            self.update_music_display()
            print(f"Now playing: {self.current_theme} theme")
        except Exception as e:
            messagebox.showerror("Playback Error", f"Could not play music file: {str(e)}")
    
    def pause_music(self):
        if self.music_playing and not self.music_paused:
            pygame.mixer.music.pause()
            self.music_paused = True
            print("Music paused")
        elif self.music_playing and self.music_paused:
            pygame.mixer.music.unpause()
            self.music_paused = False
            print("Music resumed")
    
    def stop_music(self):
        pygame.mixer.music.stop()
        self.music_playing = False
        self.music_paused = False
        self.update_music_display()
        print("Music stopped")
    
    def create_settings_tab(self):
        settings_frame = ttk.Frame(self.tab5)
        settings_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ttk.Label(settings_frame, text="Pomodoro Time (minutes):", font=("Segoe UI", 10), background="white").grid(row=0, column=0, sticky="w", pady=5)
        self.pomodoro_var = tk.IntVar(value=self.pomodoro_time)
        pomodoro_scale = ttk.Scale(settings_frame, from_=10, to=60, variable=self.pomodoro_var, 
                                  orient="horizontal", length=180)
        pomodoro_scale.grid(row=0, column=1, padx=10, pady=5)
        self.pomodoro_value_label = ttk.Label(settings_frame, text=f"{self.pomodoro_time} min", font=("Segoe UI", 9), background="white")
        self.pomodoro_value_label.grid(row=0, column=2, padx=5)
        
        ttk.Label(settings_frame, text="Short Break Time (minutes):", font=("Segoe UI", 10), background="white").grid(row=1, column=0, sticky="w", pady=5)
        self.short_break_var = tk.IntVar(value=self.short_break_time)
        short_break_scale = ttk.Scale(settings_frame, from_=1, to=20, variable=self.short_break_var, 
                                     orient="horizontal", length=180)
        short_break_scale.grid(row=1, column=1, padx=10, pady=5)
        self.short_break_value_label = ttk.Label(settings_frame, text=f"{self.short_break_time} min", font=("Segoe UI", 9), background="white")
        self.short_break_value_label.grid(row=1, column=2, padx=5)
        
        ttk.Label(settings_frame, text="Long Break Time (minutes):", font=("Segoe UI", 10), background="white").grid(row=2, column=0, sticky="w", pady=5)
        self.long_break_var = tk.IntVar(value=self.long_break_time)
        long_break_scale = ttk.Scale(settings_frame, from_=5, to=30, variable=self.long_break_var, 
                                    orient="horizontal", length=180)
        long_break_scale.grid(row=2, column=1, padx=10, pady=5)
        self.long_break_value_label = ttk.Label(settings_frame, text=f"{self.long_break_time} min", font=("Segoe UI", 9), background="white")
        self.long_break_value_label.grid(row=2, column=2, padx=5)
        
        ttk.Label(settings_frame, text="Sessions before Long Break:", font=("Segoe UI", 10), background="white").grid(row=3, column=0, sticky="w", pady=5)
        self.sessions_var = tk.IntVar(value=self.sessions_before_long_break)
        sessions_scale = ttk.Scale(settings_frame, from_=1, to=12, variable=self.sessions_var, 
                                  orient="horizontal", length=180)
        sessions_scale.grid(row=3, column=1, padx=10, pady=5)
        self.sessions_value_label = ttk.Label(settings_frame, text=f"{self.sessions_before_long_break} sessions", font=("Segoe UI", 9), background="white")
        self.sessions_value_label.grid(row=3, column=2, padx=5)
        
        apply_button = ttk.Button(settings_frame, text="Apply Settings", command=self.apply_settings)
        apply_button.grid(row=4, column=0, columnspan=3, pady=20)
        
        pomodoro_scale.configure(command=self.update_pomodoro_label)
        short_break_scale.configure(command=self.update_short_break_label)
        long_break_scale.configure(command=self.update_long_break_label)
        sessions_scale.configure(command=self.update_sessions_label)
    
    def update_pomodoro_label(self, value):
        self.pomodoro_value_label.config(text=f"{int(float(value))} min")
    
    def update_short_break_label(self, value):
        self.short_break_value_label.config(text=f"{int(float(value))} min")
    
    def update_long_break_label(self, value):
        self.long_break_value_label.config(text=f"{int(float(value))} min")
    
    def update_sessions_label(self, value):
        self.sessions_value_label.config(text=f"{int(float(value))} sessions")
    
    def apply_settings(self):
        if not self.running:
            self.pomodoro_time = self.pomodoro_var.get()
            self.short_break_time = self.short_break_var.get()
            self.long_break_time = self.long_break_var.get()
            self.sessions_before_long_break = self.sessions_var.get()
            
            self.reset_all_timers()
            
            print("Settings applied successfully!")
        else:
            print("Cannot change settings while timer is running!")
    
    def start_timer_thread(self):
        if not self.running:
            if not self.session_in_progress:
                self.session_start_time = datetime.now()
                self.session_in_progress = True
                print(f"Session started at: {self.session_start_time.strftime('%H:%M')}")
            
            self.running = True
            if self.current_theme and not self.music_playing:
                self.play_selected_music()
            t = threading.Thread(target=self.start_timer)
            t.daemon = True
            t.start()

    def start_timer(self):
        self.stopped = False
        self.skipped = False
        timer_id = self.tabs.index(self.tabs.select()) + 1

        if timer_id == 1:
            current_timer = self.pomodoro_timer
            current_timer["current_seconds"] = self.pomodoro_time * 60
        elif timer_id == 2:
            current_timer = self.short_break_timer
            current_timer["current_seconds"] = self.short_break_time * 60
        elif timer_id == 3:
            current_timer = self.long_break_timer
            current_timer["current_seconds"] = self.long_break_time * 60
        else:
            return

        while current_timer["current_seconds"] > 0 and not self.stopped:
            minutes = current_timer["current_seconds"] // 60
            seconds = current_timer["current_seconds"] % 60
            
            self.update_circular_timer(current_timer, minutes, seconds)
            
            self.root.update()
            time.sleep(1)
            current_timer["current_seconds"] -= 1

        if self.skipped or not self.stopped:
            if timer_id == 1:
                self.pomodoros += 1
                self.pomodoro_counter_label.config(text=f"Pomodoro: {self.pomodoros}")

                if self.pomodoros % self.sessions_before_long_break == 0:
                    self.tabs.select(2)
                else:
                    self.tabs.select(1)

                self.start_timer()

            elif timer_id == 2:
                self.tabs.select(0)
                self.start_timer()

            elif timer_id == 3:
                self.tabs.select(0)
                self.start_timer()

    def end_session(self):
        if self.session_in_progress:
            session_end_time = datetime.now()
            
            if self.session_start_time:
                total_duration = session_end_time - self.session_start_time
                total_minutes = int(total_duration.total_seconds() / 60)
                
                success = add_session(
                    username=self.username,
                    date=date.today().strftime("%m/%d/%y"),
                    minutes_per_pomodoro=self.pomodoro_time,
                    pomodoros_completed=self.pomodoros,
                    start_time=self.session_start_time.strftime("%H:%M"),
                    end_time=session_end_time.strftime("%H:%M"),
                    total_minutes=total_minutes
                )
                
                if success:
                    print(f"Session saved: {self.pomodoros} pomodoros, {total_minutes} minutes")
                else:
                    print("Failed to save session")
            
            self.session_in_progress = False
            self.session_start_time = None
        
        self.stopped = True
        self.skipped = False
        self.pomodoros = 0
        self.reset_all_timers()
        self.pomodoro_counter_label.config(text="Pomodoro: 0")
        self.running = False
        self.stop_music()

    def skip_clock(self):
        current_tab = self.tabs.index(self.tabs.select())
        if current_tab == 0:
            self.pomodoro_timer["current_seconds"] = self.pomodoro_time * 60
            self.update_circular_timer(self.pomodoro_timer, self.pomodoro_time, 0)
        elif current_tab == 1:
            self.short_break_timer["current_seconds"] = self.short_break_time * 60
            self.update_circular_timer(self.short_break_timer, self.short_break_time, 0)
        elif current_tab == 2:
            self.long_break_timer["current_seconds"] = self.long_break_time * 60
            self.update_circular_timer(self.long_break_timer, self.long_break_time, 0)
        
        self.skipped = True
        self.stopped = True
        self.running = False

if __name__ == "__main__":
    LoginApp()