import customtkinter as ctk


class GameView:
    """
    VIEW
    Odpowiada wyłącznie za GUI.
    """

    def __init__(self, root, size=4):
        self.root = root
        self.size = size

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.root.title("English Word Hunter 4x4")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        self.main_frame = ctk.CTkFrame(root, corner_radius=20)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="ENGLISH WORD HUNTER",
            font=("Arial", 30, "bold")
        )
        self.title_label.pack(pady=(20, 5))

        self.subtitle_label = ctk.CTkLabel(
            self.main_frame,
            text="Find as many connected English words as possible",
            font=("Arial", 14)
        )
        self.subtitle_label.pack(pady=(0, 15))

        self.content_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.left_frame = ctk.CTkFrame(self.content_frame, corner_radius=15)
        self.left_frame.grid(row=0, column=0, padx=15, pady=10, sticky="n")

        self.right_frame = ctk.CTkFrame(self.content_frame, corner_radius=15)
        self.right_frame.grid(row=0, column=1, padx=15, pady=10, sticky="n")

        self.current_word_label = ctk.CTkLabel(
            self.left_frame,
            text="Current word:",
            font=("Arial", 18, "bold")
        )
        self.current_word_label.pack(pady=(20, 10))

        self.board_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.board_frame.pack(padx=20, pady=5)

        self.letter_buttons = []

        for row in range(size):
            button_row = []
            for col in range(size):
                button = ctk.CTkButton(
                    self.board_frame,
                    text="",
                    width=75,
                    height=65,
                    font=("Arial", 24, "bold"),
                    corner_radius=12
                )
                button.grid(row=row, column=col, padx=6, pady=6)
                button_row.append(button)
            self.letter_buttons.append(button_row)

        self.message_label = ctk.CTkLabel(
            self.left_frame,
            text="",
            font=("Arial", 14, "bold")
        )
        self.message_label.pack(pady=(0, 5))

        self.controls_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.controls_frame.pack(pady=(5, 20))

        self.submit_button = ctk.CTkButton(
            self.controls_frame,
            text="Submit word",
            width=160,
            height=40
        )
        self.submit_button.grid(row=0, column=0, padx=8)

        self.clear_button = ctk.CTkButton(
            self.controls_frame,
            text="Clear",
            width=160,
            height=40,
            fg_color="#6c757d",
            hover_color="#5c636a"
        )
        self.clear_button.grid(row=0, column=1, padx=8)

        self.score_label = ctk.CTkLabel(
            self.right_frame,
            text="Score: 0",
            font=("Arial", 22, "bold")
        )
        self.score_label.pack(pady=(25, 10))

        self.possible_words_label = ctk.CTkLabel(
            self.right_frame,
            text="Possible words: 0",
            font=("Arial", 14)
        )
        self.possible_words_label.pack(pady=5)

        self.found_count_label = ctk.CTkLabel(
            self.right_frame,
            text="Found words count: 0",
            font=("Arial", 14)
        )
        self.found_count_label.pack(pady=5)

        self.words_title_label = ctk.CTkLabel(
            self.right_frame,
            text="Found words",
            font=("Arial", 18, "bold")
        )
        self.words_title_label.pack(pady=(5, 5))

        self.words_textbox = ctk.CTkTextbox(
            self.right_frame,
            width=280,
            height=110,
            font=("Arial", 14)
        )
        self.words_textbox.pack(padx=20, pady=10)


        self.end_game_button = ctk.CTkButton(
            self.right_frame,
            text="End game",
            width=200,
            height=40,
            fg_color="#9d0208",
            hover_color="#6a040f"
        )
        self.end_game_button.pack(pady=15)

    def set_letter_button_command(self, row, col, command):
        self.letter_buttons[row][col].configure(command=command)

    def set_submit_command(self, command):
        self.submit_button.configure(command=command)

    def set_clear_command(self, command):
        self.clear_button.configure(command=command)

    def set_end_game_command(self, command):
        self.end_game_button.configure(command=command)

    def update_board(self, letters):
        for row in range(self.size):
            for col in range(self.size):
                self.letter_buttons[row][col].configure(
                    text=letters[row][col],
                    state="normal",
                    fg_color="#1f6aa5",
                    hover_color="#144870"
                )

    def mark_selected(self, row, col):
        self.letter_buttons[row][col].configure(
            fg_color="#f77f00",
            hover_color="#d66a00"
        )

    def mark_selection_color(self, positions, color, hover_color):
        for row, col in positions:
            self.letter_buttons[row][col].configure(
                fg_color=color,
                hover_color=hover_color
            )

    def reset_button_colors(self):
        for row in range(self.size):
            for col in range(self.size):
                self.letter_buttons[row][col].configure(
                    fg_color="#1f6aa5",
                    hover_color="#144870"
                )

    def update_current_word(self, word):
        if word:
            self.current_word_label.configure(text=f"Current word: {word}")
        else:
            self.current_word_label.configure(text="Current word:")

    def update_score(self, score):
        self.score_label.configure(text=f"Score: {score}")

    def update_possible_words_count(self, count):
        self.possible_words_label.configure(text=f"Possible words: {count}")

    def update_found_count(self, count):
        self.found_count_label.configure(text=f"Found words count: {count}")

    def update_found_words(self, words):
        self.words_textbox.configure(state="normal")
        self.words_textbox.delete("1.0", "end")

        if not words:
            self.words_textbox.insert("end", "No words found yet.")
        else:
            for word in sorted(words):
                self.words_textbox.insert("end", f"• {word}\n")

        self.words_textbox.configure(state="disabled")

    def show_end_game_window(self, score, found_words, possible_words, new_game_command, close_command):
        end_window = ctk.CTkToplevel(self.root)
        end_window.title("Game summary")
        end_window.geometry("700x650")

        end_window.wait_visibility()
        end_window.grab_set()

        title_label = ctk.CTkLabel(end_window, text="SUMMARY", font=("Arial", 28, "bold"))
        title_label.pack(pady=(20, 10))

        score_label = ctk.CTkLabel(end_window, text=f"Final score: {score}", font=("Arial", 20, "bold"))
        score_label.pack(pady=10)

        found_label = ctk.CTkLabel(end_window, text=f"Found words: {len(found_words)}", font=("Arial", 16))
        found_label.pack(pady=5)

        possible_label = ctk.CTkLabel(end_window, text=f"All possible words: {len(possible_words)}", font=("Arial", 16))
        possible_label.pack(pady=5)

        lists_frame = ctk.CTkFrame(end_window, fg_color="transparent")
        lists_frame.pack(pady=15, padx=20)

        left_frame = ctk.CTkFrame(lists_frame)
        left_frame.grid(row=0, column=0, padx=15)
        found_words_title = ctk.CTkLabel(left_frame, text="Your words", font=("Arial", 18, "bold"))
        found_words_title.pack(pady=(10, 5))
        found_words_box = ctk.CTkTextbox(left_frame, width=260, height=300, font=("Arial", 14))
        found_words_box.pack(padx=10, pady=10)
        for word in sorted(found_words):
            found_words_box.insert("end", f"{word}\n")
        found_words_box.configure(state="disabled")

        right_frame = ctk.CTkFrame(lists_frame)
        right_frame.grid(row=0, column=1, padx=15)
        possible_words_title = ctk.CTkLabel(right_frame, text="All possible words", font=("Arial", 18, "bold"))
        possible_words_title.pack(pady=(10, 5))
        possible_words_box = ctk.CTkTextbox(right_frame, width=260, height=300, font=("Arial", 14))
        possible_words_box.pack(padx=10, pady=10)
        for word in sorted(possible_words):
            possible_words_box.insert("end", f"{word.upper()}\n")
        possible_words_box.configure(state="disabled")

        buttons_frame = ctk.CTkFrame(end_window, fg_color="transparent")
        buttons_frame.pack(pady=10)

        def handle_next_game():
            end_window.destroy()
            new_game_command()

        next_game_btn = ctk.CTkButton(
            buttons_frame,
            text="Next game",
            width=160,
            height=40,
            font=("Arial", 16, "bold"),
            fg_color="#2d6a4f",
            hover_color="#1b4332",
            command=handle_next_game
        )
        next_game_btn.grid(row=0, column=0, padx=15)

        close_btn = ctk.CTkButton(
            buttons_frame,
            text="Close",
            width=160,
            height=40,
            font=("Arial", 16, "bold"),
            fg_color="#6c757d",
            hover_color="#5c636a",
            command=close_command
        )
        close_btn.grid(row=0, column=1, padx=15)