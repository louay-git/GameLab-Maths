import tkinter as tk
from tkinter import messagebox

QUESTIONS = [
    {
        "question": "What is the type of the heat equation  ∂t u - κΔu = f ?",
        "choices": ["Elliptic", "Parabolic", "Hyperbolic", "Algebraic"],
        "answer": "Parabolic",
        "explanation": "The heat equation contains a first-order time derivative and second-order space derivatives, so it is parabolic."
    },
    {
        "question": "Which boundary condition is of Dirichlet type?",
        "choices": [
            "∂u/∂n = 0",
            "u = g on the boundary",
            "∂t u = 0",
            "Δu = f"
        ],
        "answer": "u = g on the boundary",
        "explanation": "A Dirichlet condition prescribes the value of the unknown on the boundary."
    },
    {
        "question": "Which statement best matches H¹(Ω)?",
        "choices": [
            "u is continuous and bounded",
            "u ∈ L²(Ω) and ∇u ∈ (L²(Ω))^d",
            "u is twice differentiable everywhere",
            "u vanishes on the boundary"
        ],
        "answer": "u ∈ L²(Ω) and ∇u ∈ (L²(Ω))^d",
        "explanation": "This is the standard definition of the Sobolev space H¹(Ω)."
    },
    {
        "question": "In a standard finite-difference discretization of -Δu = 0 in 2D, which stencil is classical?",
        "choices": ["2-point stencil", "3-point stencil", "5-point stencil", "9-point time stencil"],
        "answer": "5-point stencil",
        "explanation": "The usual finite-difference discretization of the 2D Laplacian uses the 5-point stencil."
    },
    {
        "question": "For a variational formulation, which theorem is often used to prove existence and uniqueness?",
        "choices": ["Fubini theorem", "Cauchy-Lipschitz theorem", "Lax-Milgram theorem", "Gershgorin theorem"],
        "answer": "Lax-Milgram theorem",
        "explanation": "Lax-Milgram is a central result for proving well-posedness of many elliptic variational problems."
    }
]


class PDEQuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDE Quiz Prototype")
        self.root.geometry("860x520")
        self.root.minsize(760, 460)

        self.index = 0
        self.score = 0
        self.selected = tk.StringVar(value="")

        self.build_ui()
        self.load_question()

    def build_ui(self):
        self.root.configure(bg="#f4f6f8")

        self.title_label = tk.Label(
            self.root,
            text="PDE Quiz Prototype",
            font=("Arial", 22, "bold"),
            bg="#f4f6f8",
            fg="#1f2937"
        )
        self.title_label.pack(pady=(18, 6))

        self.subtitle_label = tk.Label(
            self.root,
            text="A minimal game-like quiz for PDE exam training",
            font=("Arial", 11),
            bg="#f4f6f8",
            fg="#4b5563"
        )
        self.subtitle_label.pack()

        self.progress_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 11, "bold"),
            bg="#f4f6f8",
            fg="#111827"
        )
        self.progress_label.pack(pady=(14, 8))

        self.card = tk.Frame(self.root, bg="white", bd=1, relief="solid", padx=20, pady=20)
        self.card.pack(fill="both", expand=True, padx=28, pady=12)

        self.question_label = tk.Label(
            self.card,
            text="",
            font=("Arial", 15, "bold"),
            bg="white",
            fg="#111827",
            wraplength=760,
            justify="left"
        )
        self.question_label.pack(anchor="w", pady=(0, 18))

        self.choice_buttons = []
        for _ in range(4):
            rb = tk.Radiobutton(
                self.card,
                text="",
                variable=self.selected,
                value="",
                font=("Arial", 12),
                bg="white",
                fg="#111827",
                activebackground="white",
                anchor="w",
                justify="left",
                wraplength=740,
                padx=8,
                pady=8
            )
            rb.pack(fill="x", anchor="w", pady=4)
            self.choice_buttons.append(rb)

        self.feedback_label = tk.Label(
            self.card,
            text="",
            font=("Arial", 11),
            bg="white",
            fg="#374151",
            wraplength=760,
            justify="left"
        )
        self.feedback_label.pack(anchor="w", pady=(18, 6))

        self.button_frame = tk.Frame(self.root, bg="#f4f6f8")
        self.button_frame.pack(pady=(0, 18))

        self.submit_button = tk.Button(
            self.button_frame,
            text="Submit answer",
            command=self.submit_answer,
            font=("Arial", 12, "bold"),
            bg="#2563eb",
            fg="white",
            padx=18,
            pady=10,
            relief="flat"
        )
        self.submit_button.grid(row=0, column=0, padx=8)

        self.next_button = tk.Button(
            self.button_frame,
            text="Next question",
            command=self.next_question,
            font=("Arial", 12, "bold"),
            bg="#10b981",
            fg="white",
            padx=18,
            pady=10,
            relief="flat",
            state="disabled"
        )
        self.next_button.grid(row=0, column=1, padx=8)

        self.restart_button = tk.Button(
            self.button_frame,
            text="Restart",
            command=self.restart_quiz,
            font=("Arial", 12, "bold"),
            bg="#6b7280",
            fg="white",
            padx=18,
            pady=10,
            relief="flat"
        )
        self.restart_button.grid(row=0, column=2, padx=8)

    def load_question(self):
        q = QUESTIONS[self.index]
        self.selected.set("")
        self.feedback_label.config(text="", fg="#374151")
        self.progress_label.config(
            text=f"Question {self.index + 1} / {len(QUESTIONS)}    |    Score: {self.score}"
        )
        self.question_label.config(text=q["question"])

        for button, choice in zip(self.choice_buttons, q["choices"]):
            button.config(text=choice, value=choice, state="normal")

        self.submit_button.config(state="normal")
        self.next_button.config(state="disabled")

    def submit_answer(self):
        chosen = self.selected.get()
        if not chosen:
            messagebox.showwarning("No answer selected", "Please select one answer before submitting.")
            return

        q = QUESTIONS[self.index]
        correct = (chosen == q["answer"])

        if correct:
            self.score += 1
            self.feedback_label.config(
                text=f"Correct! {q['explanation']}",
                fg="#047857"
            )
        else:
            self.feedback_label.config(
                text=f"Incorrect. Correct answer: {q['answer']}. {q['explanation']}",
                fg="#b91c1c"
            )

        for button in self.choice_buttons:
            button.config(state="disabled")

        self.progress_label.config(
            text=f"Question {self.index + 1} / {len(QUESTIONS)}    |    Score: {self.score}"
        )

        self.submit_button.config(state="disabled")
        self.next_button.config(state="normal")

    def next_question(self):
        if self.index < len(QUESTIONS) - 1:
            self.index += 1
            self.load_question()
        else:
            self.show_final_score()

    def show_final_score(self):
        percent = int((self.score / len(QUESTIONS)) * 100)
        messagebox.showinfo(
            "Quiz completed",
            f"Final score: {self.score}/{len(QUESTIONS)} ({percent}%)"
        )
        self.feedback_label.config(
            text=(
                f"Quiz completed. Final score: {self.score}/{len(QUESTIONS)} ({percent}%).\n"
                "This is a first prototype: next steps could include levels, timed mode, hints, "
                "or a small visualization of the heat equation."
            ),
            fg="#111827"
        )
        self.next_button.config(state="disabled")
        self.submit_button.config(state="disabled")

    def restart_quiz(self):
        self.index = 0
        self.score = 0
        self.load_question()


if __name__ == "__main__":
    root = tk.Tk()
    app = PDEQuizApp(root)
    root.mainloop()
