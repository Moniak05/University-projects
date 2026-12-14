import json
import random
from collections import Counter

import numpy as np


class BoardFactory:
    """
    FACTORY
    Odpowiada za generowanie planszy 4x4 według algorytmu Boggle.
    """
    @staticmethod
    def load_json(path):
        with open(path, mode="r", encoding="utf-8") as file:
            return json.load(file)

    @staticmethod
    def build_prefixes(valid_lookup):
        prefixes = set()

        for word in valid_lookup.keys():
            for i in range(1, len(word) + 1):
                prefixes.add(word[:i])

        return prefixes

    @staticmethod
    def place_word_snake(word):
        while True:
            board = np.full((4, 4), "", dtype="U1")
            letters = list(word.upper())
            visited = []

            r, c = random.randint(0, 3), random.randint(0, 3)

            board[r, c] = letters.pop(0)
            visited.append((r, c))

            stuck = False

            while len(letters) > 0:
                neighbors = []

                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr == 0 and dc == 0:
                            continue

                        nr, nc = r + dr, c + dc

                        if 0 <= nr < 4 and 0 <= nc < 4 and (nr, nc) not in visited:
                            neighbors.append((nr, nc))

                if not neighbors:
                    stuck = True
                    break

                r, c = random.choice(neighbors)
                board[r, c] = letters.pop(0)
                visited.append((r, c))

            if not stuck:
                return board, word

    @staticmethod
    def fill_board(board):
        base_stats = {
            "A": 5, "B": 2.5, "C": 3, "D": 3.5, "E": 6, "F": 2,
            "G": 2.5, "H": 4, "I": 5, "J": 0.8, "K": 2, "L": 4,
            "M": 3, "N": 5, "O": 5, "P": 2.5, "Q": 0.5, "R": 5,
            "S": 5, "T": 5, "U": 3, "V": 1, "W": 2, "X": 0.5,
            "Y": 2.5, "Z": 0.5
        }

        vowels = set("AEIOUY")
        allowed_doubles = set("EELLTTOOSSFFPPRRCCDDGGMMNNBB")

        def get_context(r, c):
            neighbors = []
            v_count = 0
            c_count = 0

            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue

                    nr, nc = r + dr, c + dc

                    if 0 <= nr < 4 and 0 <= nc < 4:
                        char = board[nr, nc]

                        if char != "":
                            neighbors.append(char)

                            if char in vowels:
                                v_count += 1
                            else:
                                c_count += 1

            return neighbors, v_count, c_count

        empty_cells = [
            (r, c)
            for r in range(4)
            for c in range(4)
            if board[r, c] == ""
        ]

        random.shuffle(empty_cells)

        for r, c in empty_cells:
            current_counts = Counter(board.flatten())

            if "" in current_counts:
                del current_counts[""]

            neighbors, n_vowels, n_consonants = get_context(r, c)

            dynamic_candidates = []

            for char, weight in base_stats.items():
                adj_weight = weight

                count = current_counts.get(char, 0)
                adj_weight *= (0.7 ** count)

                is_vowel = char in vowels

                if is_vowel and n_vowels >= 2:
                    adj_weight *= 0.1

                if not is_vowel and n_consonants >= 3:
                    adj_weight *= 0.1

                if char in neighbors and char not in allowed_doubles:
                    adj_weight = 0

                if char in "JQXZV" and count >= 1:
                    adj_weight = 0

                if adj_weight > 0:
                    dynamic_candidates.append((char, adj_weight))

            dynamic_candidates.sort(key=lambda x: x[1], reverse=True)

            if dynamic_candidates:
                top_pool = dynamic_candidates[:3]
                chars = [x[0] for x in top_pool]
                weights = [x[1] for x in top_pool]
                board[r, c] = random.choices(chars, weights=weights)[0]
            else:
                board[r, c] = random.choice("RSTNALE")

        return board

    @staticmethod
    def create_board(target_words):
        words_6 = [
            word
            for word in target_words.keys()
            if 6 <= len(word) <= 8
        ]

        main_word = random.choice(words_6)

        board, chosen_word = BoardFactory.place_word_snake(main_word)
        board = BoardFactory.fill_board(board)

        return board.tolist(), chosen_word.upper()


class GameModel:
    """
    MODEL
    Przechowuje logikę gry:
    - planszę,
    - wybrane litery,
    - słownik angielski,
    - poprawne słowa możliwe do ułożenia,
    - wynik gracza.
    """

    def __init__(
        self,
        target_words_path="target_words.json",
        words_english_path="words_english.json",
    ):
        self.size = 4

        self.target_words = BoardFactory.load_json(target_words_path)
        self.valid_lookup = BoardFactory.load_json(words_english_path)

        self.prefixes = BoardFactory.build_prefixes(self.valid_lookup)

        self.letters = []
        self.chosen_word = ""
        self.possible_words = set()

        self.selected_positions = []
        self.found_words = set()
        self.score = 0

        self.generate_board()

    def generate_board(self):
        self.letters, self.chosen_word = BoardFactory.create_board(self.target_words)
        self.possible_words = self.count_constructible_words(self.valid_lookup)

    def select_letter(self, row, col):

        if (row, col) in self.selected_positions:
            return False, "This letter has already been used."

        if self.selected_positions:
            last_row, last_col = self.selected_positions[-1]

            row_diff = abs(row - last_row)
            col_diff = abs(col - last_col)

            if row_diff > 1 or col_diff > 1:
                return False, "Letters must be connected."

        self.selected_positions.append((row, col))
        return True, ""

    def clear_selection(self):
        self.selected_positions.clear()

    def get_current_word(self):
        word = ""

        for row, col in self.selected_positions:
            word += self.letters[row][col]

        return word

    def submit_word(self):
        word = self.get_current_word().lower()

        if len(word) < 3:
            return False, "Word must have at least 3 letters."

        if word.upper() in self.found_words:
            return False, "Word already found."

        if word not in self.possible_words:
            return False, "Invalid word."

        self.found_words.add(word.upper())
        self.score += len(word)
        self.clear_selection()

        return True, "Correct word."

    def reset_game(self):
        self.selected_positions.clear()
        self.found_words.clear()
        self.score = 0
        self.generate_board()

    def count_constructible_words(self, valid_lookup, limit=None):

        found_words = set()
        rows, cols = 4, 4

        def find_words_recursive(r, c, current_path, visited):
            if limit and len(found_words) >= limit:
                return

            if current_path not in self.prefixes:
                return

            if len(current_path) >= 3 and current_path in valid_lookup:
                found_words.add(current_path)

            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue

                    nr, nc = r + dr, c + dc

                    if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in visited:
                        new_word = current_path + self.letters[nr][nc].lower()

                        visited.add((nr, nc))
                        find_words_recursive(nr, nc, new_word, visited)
                        visited.remove((nr, nc))

        for r in range(rows):
            for c in range(cols):
                start_letter = self.letters[r][c].lower()
                find_words_recursive(r, c, start_letter, {(r, c)})

                if limit and len(found_words) >= limit:
                    break

        return found_words