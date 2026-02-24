import json
import random
import tkinter as tk
from dataclasses import dataclass, field
from tkinter import filedialog, messagebox


@dataclass
class OptionRuntime:
    text: str
    is_correct: bool


@dataclass
class QuestionRuntime:
    qid: str
    text: str
    options: list[OptionRuntime]
    multi: bool
    explanation: str | None = None
    selection: set[int] = field(default_factory=set)

    def correct_set(self) -> set[int]:
        return {i for i, opt in enumerate(self.options) if opt.is_correct}


class ExamApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Exam Simulator")
        self.root.geometry("900x650")

        self.exam_title = "Exam Simulator"
        self.questions: list[QuestionRuntime] = []
        self.current_index = 0
        self.option_vars: list[tk.IntVar] = []

        self._build_ui()

    def _build_ui(self) -> None:
        top = tk.Frame(self.root)
        top.pack(fill="x", padx=12, pady=10)

        self.title_label = tk.Label(top, text=self.exam_title, font=("Segoe UI", 16, "bold"))
        self.title_label.pack(side="left")

        self.progress_label = tk.Label(top, text="No exam loaded", font=("Segoe UI", 11))
        self.progress_label.pack(side="right")

        mid = tk.Frame(self.root)
        mid.pack(fill="both", expand=True, padx=12)

        self.question_label = tk.Label(
            mid,
            text="Open a JSON file to begin.",
            font=("Segoe UI", 13),
            wraplength=820,
            justify="left",
            anchor="w",
        )
        self.question_label.pack(fill="x", pady=(8, 16))

        self.options_frame = tk.Frame(mid)
        self.options_frame.pack(fill="both", expand=True)

        bottom = tk.Frame(self.root)
        bottom.pack(fill="x", padx=12, pady=10)

        self.open_btn = tk.Button(bottom, text="Open JSON", command=self.open_exam)
        self.open_btn.pack(side="left")

        self.prev_btn = tk.Button(bottom, text="Previous", command=self.prev_question, state="disabled")
        self.prev_btn.pack(side="left", padx=6)

        self.next_btn = tk.Button(bottom, text="Next", command=self.next_question, state="disabled")
        self.next_btn.pack(side="left")

        self.submit_btn = tk.Button(bottom, text="Submit", command=self.submit_exam, state="disabled")
        self.submit_btn.pack(side="right")

    def open_exam(self) -> None:
        path = filedialog.askopenfilename(
            title="Open Exam JSON",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._load_exam_data(data)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Error", f"Failed to load exam JSON.\n\n{exc}")

    def _load_exam_data(self, data: dict) -> None:
        title = data.get("title") or "Exam"
        raw_questions = data.get("questions")
        if not isinstance(raw_questions, list) or not raw_questions:
            raise ValueError("JSON must contain a non-empty 'questions' list.")

        questions: list[QuestionRuntime] = []
        for i, q in enumerate(raw_questions, start=1):
            text = q.get("question")
            options = q.get("options")
            answers = q.get("answer")
            multi = bool(q.get("multi", False))
            qid = str(q.get("id", i))
            explanation = q.get("explanation")

            if not text or not isinstance(options, list) or len(options) < 2:
                raise ValueError(f"Question {i} is missing text or options.")
            if answers is None:
                raise ValueError(f"Question {i} missing 'answer'.")

            if isinstance(answers, int):
                answer_set = {answers}
            elif isinstance(answers, list):
                answer_set = set(answers)
            else:
                raise ValueError(f"Question {i} has invalid 'answer' type.")

            if not answer_set:
                raise ValueError(f"Question {i} has empty 'answer'.")

            option_pairs: list[OptionRuntime] = []
            for idx, opt_text in enumerate(options):
                is_correct = idx in answer_set
                option_pairs.append(OptionRuntime(text=str(opt_text), is_correct=is_correct))

            random.shuffle(option_pairs)
            if len(answer_set) > 1:
                multi = True

            questions.append(
                QuestionRuntime(
                    qid=qid,
                    text=str(text),
                    options=option_pairs,
                    multi=multi,
                    explanation=str(explanation) if explanation else None,
                )
            )

        random.shuffle(questions)

        self.exam_title = title
        self.questions = questions
        self.current_index = 0
        self.title_label.config(text=self.exam_title)
        self.prev_btn.config(state="normal" if len(self.questions) > 1 else "disabled")
        self.next_btn.config(state="normal" if len(self.questions) > 1 else "disabled")
        self.submit_btn.config(state="normal")
        self._render_question()

    def _render_question(self) -> None:
        if not self.questions:
            return

        q = self.questions[self.current_index]
        self.progress_label.config(
            text=f"Question {self.current_index + 1} of {len(self.questions)}"
        )
        self.question_label.config(text=f"{q.qid}. {q.text}")

        for child in self.options_frame.winfo_children():
            child.destroy()

        self.option_vars = []

        if q.multi:
            for i, opt in enumerate(q.options):
                var = tk.IntVar(value=1 if i in q.selection else 0)
                cb = tk.Checkbutton(
                    self.options_frame,
                    text=opt.text,
                    variable=var,
                    anchor="w",
                    justify="left",
                    wraplength=820,
                )
                cb.pack(fill="x", pady=4)
                self.option_vars.append(var)
        else:
            selected = next(iter(q.selection), None)
            var = tk.IntVar(value=selected if selected is not None else -1)
            for i, opt in enumerate(q.options):
                rb = tk.Radiobutton(
                    self.options_frame,
                    text=opt.text,
                    value=i,
                    variable=var,
                    anchor="w",
                    justify="left",
                    wraplength=820,
                )
                rb.pack(fill="x", pady=4)
            self.option_vars.append(var)

    def _save_selection(self) -> None:
        if not self.questions:
            return
        q = self.questions[self.current_index]
        if q.multi:
            selected = {i for i, var in enumerate(self.option_vars) if var.get() == 1}
        else:
            val = self.option_vars[0].get()
            selected = {val} if val >= 0 else set()
        q.selection = selected

    def next_question(self) -> None:
        if not self.questions:
            return
        self._save_selection()
        if self.current_index < len(self.questions) - 1:
            self.current_index += 1
            self._render_question()

    def prev_question(self) -> None:
        if not self.questions:
            return
        self._save_selection()
        if self.current_index > 0:
            self.current_index -= 1
            self._render_question()

    def submit_exam(self) -> None:
        if not self.questions:
            return
        self._save_selection()
        total = len(self.questions)
        correct = 0
        for q in self.questions:
            if q.selection == q.correct_set():
                correct += 1

        percent = (correct / total) * 100
        messagebox.showinfo(
            "Score",
            f"Score: {correct} / {total}\nPercentage: {percent:.1f}%",
        )
        self._show_review()

    def _show_review(self) -> None:
        review = tk.Toplevel(self.root)
        review.title("Review")
        review.geometry("900x650")

        text = tk.Text(review, wrap="word")
        text.pack(fill="both", expand=True)

        for i, q in enumerate(self.questions, start=1):
            correct_set = q.correct_set()
            selected = q.selection
            ok = selected == correct_set
            status = "Correct" if ok else "Incorrect"

            text.insert("end", f"{i}. {q.text}\n")
            text.insert("end", f"Status: {status}\n")
            text.insert("end", "Your answer: ")
            if not selected:
                text.insert("end", "No selection\n")
            else:
                chosen = ", ".join(q.options[idx].text for idx in sorted(selected))
                text.insert("end", f"{chosen}\n")
            correct_text = ", ".join(q.options[idx].text for idx in sorted(correct_set))
            text.insert("end", f"Correct answer: {correct_text}\n")
            if q.explanation:
                text.insert("end", f"Explanation: {q.explanation}\n")
            text.insert("end", "\n")

        text.config(state="disabled")


def main() -> None:
    root = tk.Tk()
    app = ExamApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
