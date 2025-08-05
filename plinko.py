import tkinter as tk
from tkinter import ttk
import random

# Constants
NUM_ROWS = 48
NUM_COLS = 24
PEG_RADIUS = 5
CHIP_RADIUS = 10
BOARD_WIDTH = 1100
BOARD_HEIGHT = 1000
LANDING_NAMES = ["Adam", "Casey", "Chris", "TTay", "JBaby", "Cup",
                 "Jay", "Lucas", "Cam", "Luke", "David", "Danny"]
NUM_SLOTS = len(LANDING_NAMES)

class PlinkoGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Plinko Draft Picker")
        self.PEG_AREA_WIDTH = BOARD_WIDTH - 200
        self.paused = False
        self.current_chip = None

        self.canvas = tk.Canvas(root, width=BOARD_WIDTH, height=BOARD_HEIGHT, bg="#1e1e2f")
        self.canvas.pack()

        # Frame for buttons
        button_frame = tk.Frame(root, bg="#f8f4f4")
        button_frame.pack(pady=10)

        self.shuffle_button = ttk.Button(button_frame, text="Shuffle", command=self.shuffle_names, style="Modern.TButton")
        self.shuffle_button.grid(row=0, column=0, padx=10)

        self.go_button = ttk.Button(button_frame, text="GO!", command=self.drop_chip, style="Go.TButton")
        self.go_button.grid(row=0, column=1, padx=10)

        self.pause_button = ttk.Button(button_frame, text="Pause", command=self.toggle_pause, style="Pause.TButton")
        self.pause_button.grid(row=0, column=2, padx=10)

        self.slots = LANDING_NAMES.copy()
        self.taken_slots = set()
        self.slot_coords = []
        self.draft_results = [None] * NUM_SLOTS
        self.next_pick_index = 0

        self.draw_board()

    def draw_board(self):
        self.canvas.delete("all")
        for row in range(NUM_ROWS):
            y = 50 + row * 40
            if y > BOARD_HEIGHT - 80:
                break
            for col in range(NUM_COLS):
                offset = (PEG_RADIUS * 2) if row % 2 == 0 else 0
                x = col * (self.PEG_AREA_WIDTH // NUM_COLS) + offset + (self.PEG_AREA_WIDTH // NUM_COLS // 2)
                self.canvas.create_oval(x - PEG_RADIUS, y - PEG_RADIUS,
                                        x + PEG_RADIUS, y + PEG_RADIUS,
                                        fill="#00bcd4", outline="#00bcd4")

        self.slot_coords = []
        slot_width = self.PEG_AREA_WIDTH // NUM_SLOTS

        for i, name in enumerate(self.slots):
            x = i * slot_width
            y = BOARD_HEIGHT - 30
            self.slot_coords.append((x + slot_width // 2, y))

            if i in self.taken_slots:
                fill_color = "#555555"  # taken slot: dark gray
                text_color = "#aaaaaa"
            else:
                fill_color = "#2e2e3e"  # available slot
                text_color = "white"

            self.canvas.create_rectangle(x, y, x + slot_width, y + 30, fill=fill_color, outline="#777777")
            self.canvas.create_text(x + slot_width // 2, y + 15, text=name, font=("Segoe UI", 11), fill=text_color)

        self.draw_draft_board()

    def draw_draft_board(self):
        self.canvas.delete("draft_board")
        x_start = self.PEG_AREA_WIDTH + 20
        y_start = 50
        row_height = 30
        board_width = 160

        self.canvas.create_text(x_start + board_width / 2, y_start - 30,
                                text="Order", font=("Segoe UI", 14, "bold"),
                                fill="#00e676", tags="draft_board")

        for i in range(NUM_SLOTS):
            pick_number = NUM_SLOTS - i
            y = y_start + i * row_height
            self.canvas.create_rectangle(x_start, y, x_start + board_width, y + row_height,
                                         fill="#2e2e3e", outline="#555555", tags="draft_board")
            name = self.draft_results[i] if self.draft_results[i] else ""
            self.canvas.create_text(x_start + 10, y + row_height / 2,
                                    anchor="w", text=f"{pick_number}. {name}",
                                    font=("Segoe UI", 11), fill="#00e676", tags="draft_board")

    def shuffle_names(self):
        free_indices = [i for i in range(NUM_SLOTS) if i not in self.taken_slots]
        free_names = [self.slots[i] for i in free_indices]
        random.shuffle(free_names)
        for idx, i in enumerate(free_indices):
            self.slots[i] = free_names[idx]
        self.draw_board()

    def drop_chip(self):
        if self.current_chip is not None:
            return  # prevent overlapping animations

        free_columns = [i for i in range(NUM_SLOTS) if i not in self.taken_slots]
        if not free_columns:
            self.canvas.create_text(self.PEG_AREA_WIDTH // 2, 20, text="All slots filled!",
                                    font=("Segoe UI", 16), fill="#ff5252", tags="message")
            self.root.after(2000, lambda: self.canvas.delete("message"))
            return

        start_x = random.randint(int(self.PEG_AREA_WIDTH * 0.1), int(self.PEG_AREA_WIDTH * 0.9))
        self.current_chip = {"x": start_x, "y": 30, "path": [], "direction": random.choice([-1, 1])}
        self.animate_chip()

    def animate_chip(self):
        if self.paused or self.current_chip is None:
            return

        chip = self.current_chip
        x, y, direction = chip["x"], chip["y"], chip["direction"]
        bottom_y = BOARD_HEIGHT - 60

        if y >= bottom_y:
            slot_width = self.PEG_AREA_WIDTH / NUM_SLOTS
            col = min(max(int(x // slot_width), 0), NUM_SLOTS - 1)

            if col in self.taken_slots:
                self.canvas.create_text(self.PEG_AREA_WIDTH // 2, 20, text="Slot Taken! Try Again.",
                                        font=("Segoe UI", 16), fill="#ff5252", tags="message")
                self.root.after(2000, lambda: self.canvas.delete("message"))
                self.current_chip = None
                return

            self.taken_slots.add(col)
            name = self.slots[col]

            if self.next_pick_index < NUM_SLOTS:
                self.draft_results[self.next_pick_index] = name
                self.next_pick_index += 1

            # ✅ Auto-fill final name if only one is left
            if len(self.taken_slots) == NUM_SLOTS - 1:
                remaining_index = (set(range(NUM_SLOTS)) - self.taken_slots).pop()
                remaining_name = self.slots[remaining_index]
                self.draft_results[self.next_pick_index] = remaining_name
                self.taken_slots.add(remaining_index)
                self.next_pick_index += 1

            # ✅ If all picks are made, launch confetti
            # ✅ Check if all picks are made after all updates
            self.draw_board()  # Ensure board reflects final picks
            if len(self.taken_slots) >= NUM_SLOTS:
                self.root.after(500, self.launch_confetti)

            self.canvas.create_oval(x - CHIP_RADIUS, BOARD_HEIGHT - 40 - CHIP_RADIUS,
                                    x + CHIP_RADIUS, BOARD_HEIGHT - 40 + CHIP_RADIUS,
                                    fill="#ff9800", outline="#ff9800")
            self.current_chip = None
            self.draw_board()
            return

        if random.random() < 0.2:
            direction *= -1

        dx = direction * random.randint(10, 25)
        dy = random.randint(15, 25)
        new_x = x + dx
        new_y = y + dy

        if new_x <= 10:
            direction = 1
            new_x = x + abs(dx)
        elif new_x >= self.PEG_AREA_WIDTH - 10:
            direction = -1
            new_x = x - abs(dx)

        chip["x"], chip["y"], chip["direction"] = new_x, new_y, direction
        self.canvas.delete("chip")
        self.canvas.create_oval(new_x - CHIP_RADIUS, new_y - CHIP_RADIUS,
                                new_x + CHIP_RADIUS, new_y + CHIP_RADIUS,
                                fill="#ff9800", outline="#ff9800", tags="chip")

        self.root.after(100, self.animate_chip)

    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_button.config(text="Resume" if self.paused else "Pause")
        if not self.paused and self.current_chip:
            self.animate_chip()

    def launch_confetti(self):
        self.confetti_pieces = []
        colors = ["#ff1744", "#f50057", "#d500f9", "#651fff", "#2979ff",
                "#00e5ff", "#1de9b6", "#00e676", "#76ff03", "#ffea00",
                "#ff9100", "#ff3d00"]

        for _ in range(100):  # Number of confetti pieces
            x = random.randint(0, self.PEG_AREA_WIDTH)
            y = random.randint(-200, 0)
            size = random.randint(5, 10)
            color = random.choice(colors)
            dx = random.choice([-2, -1, 0, 1, 2])
            dy = random.randint(2, 5)
            shape = self.canvas.create_oval(x, y, x + size, y + size,
                                            fill=color, outline="", tags="confetti")
            self.confetti_pieces.append({
                "id": shape,
                "x": x,
                "y": y,
                "dx": dx,
                "dy": dy
            })

        self.animate_confetti()

    def animate_confetti(self):
        still_falling = False
        for piece in self.confetti_pieces:
            piece["x"] += piece["dx"]
            piece["y"] += piece["dy"]

            if piece["y"] < BOARD_HEIGHT:
                still_falling = True
                self.canvas.move(piece["id"], piece["dx"], piece["dy"])
            else:
                self.canvas.itemconfig(piece["id"], state="hidden")

        if still_falling:
            self.root.after(30, self.animate_confetti)


if __name__ == "__main__":
    root = tk.Tk()

    # Style Setup
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Modern.TButton",
                    font=("Segoe UI", 12, "bold"),
                    padding=10,
                    foreground="white",
                    background="#007acc")
    style.map("Modern.TButton",
            background=[("active", "#005f99")])

    style.configure("Go.TButton",
                    font=("Segoe UI", 12, "bold"),
                    padding=10,
                    foreground="white",
                    background="#28a745")
    style.map("Go.TButton",
            background=[("active", "#218838")])

    style.configure("Pause.TButton",
                    font=("Segoe UI", 12, "bold"),
                    padding=10,
                    foreground="white",
                    background="#ff5722")
    style.map("Pause.TButton",
            background=[("active", "#e64a19")])

    game = PlinkoGame(root)
    root.mainloop()