import customtkinter as ctk

from model import GameModel
from view import GameView


class GameController:
    """
    CONTROLLER
    Łączy Model i View.
    """

    def __init__(self, root):
        self.root = root
        self.model = GameModel()
        self.view = GameView(root, size=4)

        self.cycle_char = ""
        self.cycle_paths = []
        self.cycle_index = 0
        self.cycle_base = []

        self.message_timer = None

        self.connect_view()
        self.bind_keyboard()
        self.refresh_view()

    def connect_view(self):
        for row in range(self.model.size):
            for col in range(self.model.size):
                self.view.set_letter_button_command(
                    row,
                    col,
                    lambda r=row, c=col: self.handle_letter_click(r, c)
                )

        self.view.set_submit_command(self.handle_submit_word)
        self.view.set_clear_command(self.handle_clear_selection)
        self.view.set_end_game_command(self.handle_end_game)

    def bind_keyboard(self):
        self.root.bind("<Key>", self.handle_keypress)
        self.root.bind("<Return>", lambda e: self.handle_submit_word())
        self.root.bind("<Escape>", lambda e: self.handle_clear_selection())
        self.root.bind("<BackSpace>", lambda e: self.handle_backspace())

    def show_message(self, text, color="#d00000"):
        self.view.message_label.configure(text=text, text_color=color)

        if self.message_timer:
            self.root.after_cancel(self.message_timer)

        self.message_timer = self.root.after(2500, lambda: self.view.message_label.configure(text=""))

    def get_char_paths(self, base_positions, target_char):
        paths = []

        def dfs(current_path, visited):
            if current_path:
                last_r, last_c = current_path[-1]
            elif base_positions:
                last_r, last_c = base_positions[-1]
            else:
                for r in range(self.model.size):
                    for c in range(self.model.size):
                        if self.model.letters[r][c] == target_char and (r, c) not in visited:
                            new_path = current_path + [(r, c)]
                            paths.append(new_path)
                            dfs(new_path, visited | {(r, c)})
                return

            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = last_r + dr, last_c + dc
                    if 0 <= nr < self.model.size and 0 <= nc < self.model.size:
                        if self.model.letters[nr][nc] == target_char and (nr, nc) not in visited:
                            new_path = current_path + [(nr, nc)]
                            paths.append(new_path)
                            dfs(new_path, visited | {(nr, nc)})

        visited_initial = set(base_positions)
        dfs([], visited_initial)
        return paths

    def handle_keypress(self, event):
        char = event.char.upper()

        if not char.isalpha() or len(char) != 1:
            return

        if char == self.cycle_char and self.cycle_paths:
            self.cycle_index = (self.cycle_index + 1) % len(self.cycle_paths)
        else:
            base = self.model.selected_positions.copy()
            paths = self.get_char_paths(base, char)

            if not paths:
                self.show_message(f"'{char}' is not available nearby or already used!")
                return

            self.cycle_char = char
            self.cycle_paths = paths
            self.cycle_index = 0
            self.cycle_base = base

        self.model.selected_positions = self.cycle_base.copy()
        for r, c in self.cycle_paths[self.cycle_index]:
            self.model.selected_positions.append((r, c))

        self.view.reset_button_colors()
        for r, c in self.model.selected_positions:
            self.view.mark_selected(r, c)
        self.view.update_current_word(self.model.get_current_word())
        self.view.message_label.configure(text="")

    def handle_backspace(self):
        if self.model.selected_positions:
            self.model.selected_positions.pop()
            self.view.reset_button_colors()

            for r, c in self.model.selected_positions:
                self.view.mark_selected(r, c)

            self.view.update_current_word(self.model.get_current_word())

            if self.model.selected_positions:
                last_r, last_c = self.model.selected_positions[-1]
                char = self.model.letters[last_r][last_c].upper()

                base_idx = len(self.model.selected_positions) - 1
                while base_idx > 0:
                    pr, pc = self.model.selected_positions[base_idx - 1]
                    if self.model.letters[pr][pc].upper() == char:
                        base_idx -= 1
                    else:
                        break

                self.cycle_base = self.model.selected_positions[:base_idx]
                self.cycle_char = char
                self.cycle_paths = self.get_char_paths(self.cycle_base, char)

                current_extension = self.model.selected_positions[base_idx:]
                try:
                    self.cycle_index = self.cycle_paths.index(current_extension)
                except ValueError:
                    self.cycle_index = 0
            else:
                self.cycle_char = ""
                self.cycle_paths = []
                self.cycle_base = []

    def handle_letter_click(self, row, col):
        success, message = self.model.select_letter(row, col)

        self.cycle_char = ""
        self.cycle_paths = []
        self.cycle_base = []

        if success:
            self.view.mark_selected(row, col)
            self.view.update_current_word(self.model.get_current_word())
            self.view.message_label.configure(text="")
        else:
            self.show_message(message)

    def handle_submit_word(self):
        selected_positions = self.model.selected_positions.copy()

        if not selected_positions:
            return

        success, message = self.model.submit_word()

        self.cycle_char = ""
        self.cycle_paths = []
        self.cycle_base = []

        if success:
            self.show_message(message, color="#2d6a4f")
            self.view.mark_selection_color(
                selected_positions,
                color="#2d6a4f",
                hover_color="#1b4332"
            )
        else:
            self.show_message(message)
            self.view.mark_selection_color(
                selected_positions,
                color="#d00000",
                hover_color="#9d0208"
            )
            self.model.clear_selection()

        self.root.after(800, self.refresh_view)

    def handle_clear_selection(self):
        self.model.clear_selection()
        self.view.reset_button_colors()
        self.view.update_current_word("")

        self.cycle_char = ""
        self.cycle_paths = []
        self.cycle_base = []

    def handle_new_game(self):
        self.model.reset_game()

        self.cycle_char = ""
        self.cycle_paths = []
        self.cycle_base = []

        self.refresh_view()

    def handle_close_app(self):
        self.root.destroy()

    def handle_end_game(self):
        self.view.show_end_game_window(
            score=self.model.score,
            found_words=self.model.found_words,
            possible_words=self.model.possible_words,
            new_game_command=self.handle_new_game,
            close_command=self.handle_close_app
        )

    def refresh_view(self):
        self.view.update_board(self.model.letters)
        self.view.update_current_word(self.model.get_current_word())
        self.view.update_score(self.model.score)
        self.view.update_found_words(self.model.found_words)
        self.view.update_possible_words_count(len(self.model.possible_words))
        self.view.update_found_count(len(self.model.found_words))
        self.view.reset_button_colors()

        for r, c in self.model.selected_positions:
            self.view.mark_selected(r, c)


if __name__ == "__main__":
    root = ctk.CTk()
    app = GameController(root)
    root.mainloop()