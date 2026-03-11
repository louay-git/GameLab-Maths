import tkinter as tk
from tkinter import messagebox
import math
import threading
import time

# =========================================================
# Goofy Ahh PDE - Prototype
# Minimal parkour / gate-choice game for PDE revision
# Controls:
#   Left / Right arrows: move
#   Space: jump
# Goal:
#   Reach the 5 gate sections and choose the correct answer.
# Wrong answer => goofy sound + reset to checkpoint.
# =========================================================

WIDTH = 1100
HEIGHT = 650
GROUND_Y = 590
PLAYER_W = 28
PLAYER_H = 38
GRAVITY = 0.9
MOVE_SPEED = 6
JUMP_SPEED = -16

BG_COLORS = ["#dbeafe", "#fde68a", "#fbcfe8", "#bbf7d0", "#ddd6fe"]

LEVELS = [
    {
        "checkpoint_x": 120,
        "question": "Heat equation: ∂t u - κΔu = f",
        "choices": ["Elliptic", "Parabolic", "Hyperbolic"],
        "correct": "Parabolic",
        "funny_bg": "#dbeafe",
    },
    {
        "checkpoint_x": 820,
        "question": "Laplace equation: -Δu = 0",
        "choices": ["Elliptic", "Parabolic", "Hyperbolic"],
        "correct": "Elliptic",
        "funny_bg": "#fde68a",
    },
    {
        "checkpoint_x": 1520,
        "question": "Dirichlet boundary condition means:",
        "choices": ["u = g on boundary", "∂u/∂n = g", "u(0,x) = u0(x)"],
        "correct": "u = g on boundary",
        "funny_bg": "#fbcfe8",
    },
    {
        "checkpoint_x": 2220,
        "question": "Theorem often used in weak formulations:",
        "choices": ["Fubini", "Lax-Milgram", "Gershgorin"],
        "correct": "Lax-Milgram",
        "funny_bg": "#bbf7d0",
    },
    {
        "checkpoint_x": 2920,
        "question": "Classical 2D stencil for -Δu = 0:",
        "choices": ["3-point stencil", "5-point stencil", "2-point stencil"],
        "correct": "5-point stencil",
        "funny_bg": "#ddd6fe",
    }
]

WORLD_END = 3650


class GoofyPDEGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Goofy Ahh PDE - Prototype")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.configure(bg="white")

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#dbeafe", highlightthickness=0)
        self.canvas.pack()

        self.info = tk.Label(
            root,
            text="Arrow keys = move | Space = jump | Reach the gates and choose the correct PDE answer",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#111827"
        )
        self.info.place(x=15, y=10)

        self.score_label = tk.Label(root, text="", font=("Arial", 12, "bold"), bg="white", fg="#1f2937")
        self.score_label.place(x=15, y=40)

        self.status_label = tk.Label(root, text="", font=("Arial", 12, "bold"), bg="white", fg="#7c2d12")
        self.status_label.place(x=15, y=70)

        self.keys = {"Left": False, "Right": False}
        self.player_x = 100
        self.player_y = GROUND_Y - PLAYER_H
        self.vx = 0
        self.vy = 0
        self.on_ground = True

        self.camera_x = 0
        self.current_level = 0
        self.checkpoint_x = 80
        self.answered_levels = [False] * len(LEVELS)
        self.score = 0
        self.game_finished = False
        self.question_active = False

        self.platforms = [
            (0, GROUND_Y, WORLD_END, HEIGHT),
            (460, 520, 580, 540),
            (1180, 520, 1320, 540),
            (1880, 520, 2020, 540),
            (2580, 520, 2720, 540),
        ]

        self.bind_keys()
        self.update_score()
        self.loop()

    def bind_keys(self):
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)

    def on_key_press(self, event):
        if event.keysym in self.keys:
            self.keys[event.keysym] = True
        elif event.keysym == "space" or event.keysym == "Up":
            if self.on_ground and not self.question_active and not self.game_finished:
                self.vy = JUMP_SPEED
                self.on_ground = False

    def on_key_release(self, event):
        if event.keysym in self.keys:
            self.keys[event.keysym] = False

    def update_score(self):
        self.score_label.config(
            text=f"Score: {self.score}/5   |   Checkpoint: {self.checkpoint_x}   |   Level: {min(self.current_level + 1, 5)}"
        )

    def play_goofy_sound(self):
        def do_sound():
            # Try Windows goofy beeps first
            try:
                import winsound
                notes = [(700, 120), (400, 100), (900, 120), (300, 160), (650, 120)]
                for freq, dur in notes:
                    winsound.Beep(freq, dur)
                    time.sleep(0.03)
                return
            except Exception:
                pass

            # Fallback: several bell rings
            for _ in range(5):
                try:
                    self.root.bell()
                except Exception:
                    pass
                time.sleep(0.08)

        threading.Thread(target=do_sound, daemon=True).start()

    def reset_to_checkpoint(self):
        self.player_x = self.checkpoint_x
        self.player_y = GROUND_Y - PLAYER_H
        self.vx = 0
        self.vy = 0
        self.on_ground = True

    def ask_question(self, level_index):
        if self.question_active or self.answered_levels[level_index]:
            return

        self.question_active = True
        level = LEVELS[level_index]
        self.status_label.config(text="Choose the correct gate...")
        popup = tk.Toplevel(self.root)
        popup.title("Gate Challenge")
        popup.geometry("520x290")
        popup.resizable(False, False)
        popup.configure(bg=level["funny_bg"])
        popup.transient(self.root)
        popup.grab_set()

        tk.Label(
            popup,
            text=f"Checkpoint {level_index + 1}",
            font=("Arial", 16, "bold"),
            bg=level["funny_bg"],
            fg="#111827"
        ).pack(pady=(18, 8))

        tk.Label(
            popup,
            text=level["question"],
            font=("Arial", 13, "bold"),
            bg=level["funny_bg"],
            fg="#1f2937",
            wraplength=460,
            justify="center"
        ).pack(pady=(5, 18))

        tk.Label(
            popup,
            text="Pick the correct answer to open the gate",
            font=("Arial", 11),
            bg=level["funny_bg"],
            fg="#334155"
        ).pack(pady=(0, 10))

        def choose(ans):
            popup.destroy()
            if ans == level["correct"]:
                self.answered_levels[level_index] = True
                self.score += 1
                self.checkpoint_x = level["checkpoint_x"]
                self.current_level = min(level_index + 1, len(LEVELS) - 1)
                self.status_label.config(text=f"Correct! Gate opened: {ans}")
                self.update_score()
                if all(self.answered_levels):
                    self.game_finished = True
                    self.status_label.config(text="You cleared all 5 PDE notions. Huge goofy math energy.")
                    self.show_victory()
            else:
                self.play_goofy_sound()
                self.status_label.config(text=f"Wrong answer... BONK. Reset to checkpoint. Correct was: {level['correct']}")
                self.reset_to_checkpoint()
            self.question_active = False

        btn_frame = tk.Frame(popup, bg=level["funny_bg"])
        btn_frame.pack(pady=12)

        for choice in level["choices"]:
            tk.Button(
                btn_frame,
                text=choice,
                command=lambda c=choice: choose(c),
                font=("Arial", 12, "bold"),
                bg="white",
                fg="#111827",
                relief="raised",
                padx=16,
                pady=10,
                width=18
            ).pack(pady=6)

        popup.protocol("WM_DELETE_WINDOW", lambda: None)

    def show_victory(self):
        messagebox.showinfo(
            "Victory",
            "You finished the prototype!\n\n"
            "Covered notions:\n"
            "- Heat equation classification\n"
            "- Laplace equation classification\n"
            "- Dirichlet boundary condition\n"
            "- Lax-Milgram theorem\n"
            "- 5-point stencil"
        )

    def update_physics(self):
        if self.question_active or self.game_finished:
            return

        self.vx = 0
        if self.keys["Left"]:
            self.vx -= MOVE_SPEED
        if self.keys["Right"]:
            self.vx += MOVE_SPEED

        self.player_x += self.vx
        self.player_x = max(0, min(self.player_x, WORLD_END - PLAYER_W))

        self.vy += GRAVITY
        self.player_y += self.vy

        self.on_ground = False

        # platform collision
        for px1, py1, px2, py2 in self.platforms:
            if (
                self.player_x + PLAYER_W > px1
                and self.player_x < px2
                and self.player_y + PLAYER_H >= py1
                and self.player_y + PLAYER_H - self.vy <= py1
                and self.vy >= 0
            ):
                self.player_y = py1 - PLAYER_H
                self.vy = 0
                self.on_ground = True

        # void / fall reset
        if self.player_y > HEIGHT + 100:
            self.play_goofy_sound()
            self.status_label.config(text="You fell into the goofy void. Back to checkpoint.")
            self.reset_to_checkpoint()

        # question triggers
        for i, level in enumerate(LEVELS):
            trigger_start = level["checkpoint_x"] + 90
            trigger_end = level["checkpoint_x"] + 170
            if trigger_start <= self.player_x <= trigger_end and not self.answered_levels[i]:
                self.ask_question(i)
                break

        # camera
        target_camera = self.player_x - WIDTH * 0.35
        self.camera_x = max(0, min(target_camera, WORLD_END - WIDTH))

    def draw_background(self):
        section = int(self.camera_x // 700) % len(BG_COLORS)
        self.canvas.configure(bg=BG_COLORS[section])

        # goofy hills
        for i in range(6):
            x = i * 260 - (self.camera_x * 0.3) % 260
            self.canvas.create_oval(x, 410, x + 260, 700, fill="#86efac", outline="")
        for i in range(6):
            x = i * 240 - (self.camera_x * 0.15) % 240
            self.canvas.create_oval(x, 460, x + 240, 760, fill="#a7f3d0", outline="")

        # silly sun
        sun_x = 920
        self.canvas.create_oval(sun_x, 40, sun_x + 90, 130, fill="#fde047", outline="")

    def draw_world(self):
        self.canvas.delete("all")
        self.draw_background()

        # Draw platforms
        for px1, py1, px2, py2 in self.platforms:
            self.canvas.create_rectangle(
                px1 - self.camera_x, py1, px2 - self.camera_x, py2,
                fill="#6b7280", outline="#374151"
            )

        # Draw checkpoints and gates
        for i, level in enumerate(LEVELS):
            cx = level["checkpoint_x"] - self.camera_x
            color = "#22c55e" if self.answered_levels[i] else "#ef4444"

            # checkpoint sign
            self.canvas.create_rectangle(cx - 20, 500, cx + 20, 590, fill="#92400e", outline="")
            self.canvas.create_rectangle(cx - 58, 455, cx + 58, 500, fill="#fef3c7", outline="#92400e")
            self.canvas.create_text(cx, 478, text=f"Q{i+1}", font=("Arial", 14, "bold"))

            # three goofy gates
            gate_y1, gate_y2 = 470, 590
            labels = level["choices"]
            for j, text in enumerate(labels):
                gx = cx + 120 + j * 95
                fill = "#60a5fa" if text == level["correct"] and self.answered_levels[i] else color
                self.canvas.create_rectangle(gx, gate_y1, gx + 70, gate_y2, fill=fill, outline="#111827", width=2)
                self.canvas.create_text(gx + 35, gate_y1 - 12, text=f"{j+1}", font=("Arial", 10, "bold"))
                self.canvas.create_text(gx + 35, gate_y1 + 60, text=text, font=("Arial", 8, "bold"), width=62)

        # Draw finish banner
        fx = WORLD_END - 180 - self.camera_x
        self.canvas.create_rectangle(fx, 430, fx + 12, 590, fill="#111827", outline="")
        self.canvas.create_polygon(fx + 12, 430, fx + 100, 455, fx + 12, 480, fill="#f97316", outline="#111827")
        self.canvas.create_text(fx + 48, 445, text="FINISH", font=("Arial", 10, "bold"), fill="white")

        # Player
        px = self.player_x - self.camera_x
        py = self.player_y
        self.canvas.create_rectangle(px, py, px + PLAYER_W, py + PLAYER_H, fill="#2563eb", outline="#111827", width=2)
        self.canvas.create_oval(px + 5, py + 8, px + 11, py + 14, fill="white", outline="")
        self.canvas.create_oval(px + 17, py + 8, px + 23, py + 14, fill="white", outline="")
        self.canvas.create_arc(px + 7, py + 18, px + 21, py + 30, start=200, extent=140, style=tk.ARC, width=2)

        # Top-right legend
        self.canvas.create_rectangle(WIDTH - 300, 12, WIDTH - 12, 92, fill="white", outline="#cbd5e1")
        self.canvas.create_text(
            WIDTH - 156, 32,
            text="Goal: reach each checkpoint and answer right",
            font=("Arial", 10, "bold"),
            fill="#111827"
        )
        self.canvas.create_text(
            WIDTH - 156, 55,
            text="Wrong answer = goofy noise + respawn",
            font=("Arial", 10),
            fill="#334155"
        )
        self.canvas.create_text(
            WIDTH - 156, 76,
            text="5 notions for now",
            font=("Arial", 10),
            fill="#334155"
        )

    def loop(self):
        self.update_physics()
        self.draw_world()
        self.root.after(16, self.loop)


if __name__ == "__main__":
    root = tk.Tk()
    game = GoofyPDEGame(root)
    root.mainloop()
