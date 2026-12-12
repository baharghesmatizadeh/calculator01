import tkinter as tk


class RoundButton(tk.Canvas):

    def __init__(self, master, text, command, bg, fg, width=64, height=52,
                 radius=16, parent_bg="#C1E4DE", font=("Tahoma", 16)):
        super().__init__(master, width=width, height=height, bg=parent_bg,
                         highlightthickness=0, cursor="hand2")
        self.command = command
        self.bg = bg
        self.hover_bg = self._darken(bg)
        r = radius
        w, h = width - 1, height - 1
        points = [
            r, 0, w - r, 0, w, 0, w, r,
            w, h - r, w, h, w - r, h, r, h,
            0, h, 0, h - r, 0, r, 0, 0,
        ]
        self.shape = self.create_polygon(points, smooth=True, fill=bg, outline=bg)
        self.create_text(width / 2, height / 2, text=text, fill=fg, font=font)

        self.bind("<Enter>", lambda e: self.itemconfig(self.shape, fill=self.hover_bg, outline=self.hover_bg))
        self.bind("<Leave>", lambda e: self.itemconfig(self.shape, fill=self.bg, outline=self.bg))
        self.bind("<ButtonRelease-1>", lambda e: self.command())

    @staticmethod
    def _darken(color, factor=0.92):
        c = color.lstrip("#")
        r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
        return "#{:02x}{:02x}{:02x}".format(int(r * factor), int(g * factor), int(b * factor))


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("calculator")
        self.resizable(False, False)
        self.configure(bg="#C1E4DE", padx=16, pady=16)

        self.value = "0"      
        self.prev = None       
        self.op = None        
        self.just_evaluated = False
        self.awaiting = False  

        self.history_var = tk.StringVar()
        self.current_var = tk.StringVar(value="0")

        tk.Label(self, textvariable=self.history_var, anchor="e", bg="#a4e3cf",
                 fg="#39655D", font=("Tahoma", 11), width=24).grid(
            row=0, column=0, columnspan=4, sticky="ew")
        tk.Label(self, textvariable=self.current_var, anchor="e", bg="#ffffff",
                 font=("Tahoma", 26, "bold"), width=12).grid(
            row=1, column=0, columnspan=4, sticky="ew", pady=(0, 10))

        buttons = [
            ("C", 2, 0, "fn"), ("⌫", 2, 1, "fn"), ("%", 2, 2, "op"), ("÷", 2, 3, "op"),
            ("7", 3, 0, ""), ("8", 3, 1, ""), ("9", 3, 2, ""), ("×", 3, 3, "op"),
            ("4", 4, 0, ""), ("5", 4, 1, ""), ("6", 4, 2, ""), ("−", 4, 3, "op"),
            ("1", 5, 0, ""), ("2", 5, 1, ""), ("3", 5, 2, ""), ("+", 5, 3, "op"),
            ("0", 6, 0, ""), (".", 6, 1, ""), ("=", 6, 2, "eq"),
        ]
        colors = {
            "": ("#9AFFEC", "#1F6256"),
            "op": ("#69AEA1", "#184C43"),
            "fn": ("#6E7E7B", "#000000"),
            "eq": ("#00FFD0", "#184C43"),
        }
        for text, r, c, kind in buttons:
            bg, fg = colors[kind]
            span = 2 if text == "=" else 1
            btn_w = 64 * span + (8 if span == 2 else 0)
            btn = RoundButton(self, text, lambda t=text: self.press(t),
                              bg=bg, fg=fg, width=btn_w)
            btn.grid(row=r, column=c, columnspan=span, padx=4, pady=4)

        self.bind("<Key>", self.on_key)

    # ---------- منطق ----------
    @staticmethod
    def compute(a, op, b):
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            return float("nan") if b == 0 else a / b
        if op == "%":
            return float("nan") if b == 0 else a % b
        return b

    @staticmethod
    def fmt(n):
        if n != n or n in (float("inf"), float("-inf")):
            return "error"
        return f"{n:.12g}"

    def refresh(self):
        self.current_var.set(self.value)
        sym = {"+": "+", "-": "−", "*": "×", "/": "÷", "%": "%"}
        self.history_var.set(f"{self.prev} {sym[self.op]}" if self.op else "")

    def input_num(self, d):
        if self.just_evaluated or self.value == "خطا" or self.awaiting:
            self.value = "0"
            self.just_evaluated = False
            self.awaiting = False
        if d == ".":
            if "." not in self.value:
                self.value += "."
        else:
            self.value = d if self.value == "0" else self.value + d
        self.refresh()

    def choose_op(self, o):
        if self.value == "error":
            return
        if self.op and self.awaiting:

            self.op = o
            self.refresh()
            return
        if self.op and not self.just_evaluated:
            result = self.fmt(self.compute(float(self.prev), self.op, float(self.value)))
            if result == "error":
                self.value, self.op, self.prev = "error", None, None
                self.refresh()
                return
            self.prev = result
            self.value = result
        else:
            self.prev = self.value
        self.op = o
        self.awaiting = True   
        self.just_evaluated = False
        self.refresh()

    def equals(self):
        if not self.op:
            return
        sym = {"+": "+", "-": "−", "*": "×", "/": "÷", "%": "%"}
        res = self.fmt(self.compute(float(self.prev), self.op, float(self.value)))
        self.history_var.set(f"{self.prev} {sym[self.op]} {self.value} =")
        self.value = res
        self.op = self.prev = None
        self.awaiting = False
        self.just_evaluated = True
        self.current_var.set(self.value)

    def clear(self):
        self.value, self.prev, self.op = "0", None, None
        self.just_evaluated = False
        self.awaiting = False
        self.refresh()

    def backspace(self):
        if self.awaiting:
            return
        if self.just_evaluated or self.value == "خطا":
            return self.clear()
        self.value = self.value[:-1] or "0"
        self.refresh()

    # ---------- رویدادها ----------
    def press(self, t):
        ops = {"÷": "/", "×": "*", "−": "-", "+": "+", "%": "%"}
        if t.isdigit() or t == ".":
            self.input_num(t)
        elif t in ops:
            self.choose_op(ops[t])
        elif t == "=":
            self.equals()
        elif t == "C":
            self.clear()
        elif t == "⌫":
            self.backspace()

    def on_key(self, e):
        if e.char and (e.char.isdigit() or e.char == "."):
            self.input_num(e.char)
        elif e.char in ("+", "-", "*", "/", "%"):
            self.choose_op(e.char)
        elif e.keysym in ("Return", "KP_Enter") or e.char == "=":
            self.equals()
        elif e.keysym == "BackSpace":
            self.backspace()
        elif e.keysym == "Escape":
            self.clear()


if __name__ == "__main__":
    Calculator().mainloop()