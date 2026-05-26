# -*- coding: utf-8 -*-
import tkinter as tk
import random
import time

TOTAL_ROUNDS = 5

THEME = {
    "idle":    {"bg": "#2b2b2b", "fg": "white",   "sub": "#aaaaaa", "info": "#777777"},
    "waiting": {"bg": "#c62828", "fg": "white",   "sub": "white",   "info": "#ffcdd2"},
    "ready":   {"bg": "#2e7d32", "fg": "white",   "sub": "white",   "info": "#c8e6c9"},
    "warning": {"bg": "#e65100", "fg": "white",   "sub": "white",   "info": "#ffe0b2"},
    "result":  {"bg": "#1a237e", "fg": "white",   "sub": "#e3f2fd", "info": "#bbdefb"},
}

LEVELS = [
    (150, "전설",   "Legendary"),
    (200, "달인",   "Expert"),
    (250, "고수",   "Advanced"),
    (300, "중수",   "Intermediate"),
    (400, "초보",   "Beginner"),
    (999, "느림보", "Slow"),
]


class ReactionApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("반응속도 측정")
        self.root.geometry("700x540")
        self.root.minsize(500, 400)

        self.results = []
        self.valid_rounds = 0
        self.state = "idle"
        self.start_time = None
        self.after_id = None

        self._build_ui()
        self._apply_theme("idle")
        self.root.mainloop()

    # ------------------------------------------------------------------ UI

    def _build_ui(self):
        self.frame = tk.Frame(self.root)
        self.frame.pack(fill=tk.BOTH, expand=True)

        self.title_lbl = tk.Label(
            self.frame, text="반응속도 측정",
            font=("맑은 고딕", 30, "bold"))
        self.title_lbl.pack(pady=(70, 6))

        self.status_lbl = tk.Label(
            self.frame, text="시작 버튼을 눌러 게임을 시작하세요",
            font=("맑은 고딕", 15), justify=tk.CENTER)
        self.status_lbl.pack(pady=8)

        self.round_lbl = tk.Label(
            self.frame, text=f"라운드: 0 / {TOTAL_ROUNDS}",
            font=("맑은 고딕", 12))
        self.round_lbl.pack(pady=4)

        self.btn = tk.Button(
            self.frame, text="시  작",
            font=("맑은 고딕", 17, "bold"),
            bg="#388E3C", fg="white",
            activebackground="#2E7D32", activeforeground="white",
            relief=tk.FLAT, bd=0, padx=36, pady=12,
            cursor="hand2", command=self._start_round)
        self.btn.pack(pady=36)

        for w in (self.frame, self.title_lbl, self.status_lbl, self.round_lbl):
            w.bind("<Button-1>", self._on_click)

    def _apply_theme(self, name):
        t = THEME[name]
        for w in (self.root, self.frame):
            w.configure(bg=t["bg"])
        self.title_lbl.configure(bg=t["bg"], fg=t["fg"])
        self.status_lbl.configure(bg=t["bg"], fg=t["sub"])
        self.round_lbl.configure(bg=t["bg"], fg=t["info"])

    # --------------------------------------------------------------- Logic

    def _start_round(self):
        if self.state != "idle":
            return
        self.state = "waiting"
        self.btn.pack_forget()

        self._apply_theme("waiting")
        self.title_lbl.config(text="대기 중...")
        self.status_lbl.config(
            text="초록색이 되면 클릭하세요!\n(빨간 화면에서 클릭하면 이번 라운드 무효)")
        self.round_lbl.config(
            text=f"라운드: {self.valid_rounds + 1} / {TOTAL_ROUNDS}")

        delay_ms = random.randint(1000, 4000)
        self.after_id = self.root.after(delay_ms, self._turn_green)

    def _turn_green(self):
        self.state = "ready"
        self._apply_theme("ready")
        self.title_lbl.config(text="지금 클릭!")
        self.status_lbl.config(text="최대한 빠르게 클릭하세요!")
        self.start_time = time.time()

    def _on_click(self, event):
        if self.state == "waiting":
            self.root.after_cancel(self.after_id)
            self.after_id = None
            self._apply_theme("warning")
            self.title_lbl.config(text="경고!")
            self.status_lbl.config(
                text="초록색이 되기 전에 클릭했습니다.\n이 라운드는 무효 처리됩니다.")
            self.round_lbl.config(text="")
            self.state = "idle"
            self.root.after(2000, self._prompt_next)

        elif self.state == "ready":
            ms = (time.time() - self.start_time) * 1000
            self.results.append(ms)
            self.valid_rounds += 1
            self._apply_theme("idle")
            self.title_lbl.config(text="반응속도 측정")
            self.status_lbl.config(text=f"반응속도: {ms:.0f} ms")
            self.round_lbl.config(
                text=f"라운드: {self.valid_rounds} / {TOTAL_ROUNDS}")
            self.state = "idle"

            if self.valid_rounds >= TOTAL_ROUNDS:
                self.root.after(1200, self._show_results)
            else:
                self.root.after(1500, self._prompt_next)

    def _prompt_next(self):
        self._apply_theme("idle")
        self.title_lbl.config(text="반응속도 측정")
        self.status_lbl.config(text="다음 라운드를 시작하세요")
        self.round_lbl.config(
            text=f"라운드: {self.valid_rounds} / {TOTAL_ROUNDS}")
        self.btn.config(text=f"라운드 {self.valid_rounds + 1} 시작",
                        command=self._start_round)
        self.btn.pack(pady=36)

    # -------------------------------------------------------------- Results

    def _show_results(self):
        avg = sum(self.results) / len(self.results)
        level_kr, level_en = self._get_level(avg)

        detail = "\n".join(
            f"  라운드 {i + 1}: {t:.0f} ms"
            for i, t in enumerate(self.results))

        self._apply_theme("result")
        self.title_lbl.config(text="게임 완료!")
        self.status_lbl.config(
            text=(f"{detail}\n\n"
                  f"평균 반응속도: {avg:.0f} ms\n"
                  f"레벨: {level_kr}  ({level_en})"),
            justify=tk.LEFT)
        self.round_lbl.config(text="")
        self.btn.config(text="다시 시작", command=self._restart)
        self.btn.pack(pady=24)

    @staticmethod
    def _get_level(avg):
        for threshold, kr, en in LEVELS:
            if avg < threshold:
                return kr, en
        return "느림보", "Slow"

    def _restart(self):
        self.results = []
        self.valid_rounds = 0
        self.state = "idle"
        self._apply_theme("idle")
        self.title_lbl.config(text="반응속도 측정")
        self.status_lbl.config(text="시작 버튼을 눌러 게임을 시작하세요")
        self.round_lbl.config(text=f"라운드: 0 / {TOTAL_ROUNDS}")
        self.btn.config(text="시  작", command=self._start_round)


if __name__ == "__main__":
    ReactionApp()
