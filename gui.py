import tkinter as tk
from tkinter import font as tkfont
from initialize import *
from Wordle import *

# ─────────────────────────────────────────────
#  COLOR CYCLE FOR EACH TILE
#  None  → Yellow (wrong position) → Green (correct) → loop
# ─────────────────────────────────────────────
TILE_STATES = [
    {"bg": "#3a3a3c", "fg": "#ffffff", "label": "N"},   # 0 - Not in word
    {"bg": "#f5793a", "fg": "#ffffff", "label": "Y"},   # 1 - Correct
    {"bg": "#85c0f9", "fg": "#ffffff", "label": "W"},   # 2 - Wrong position
]

RESULT_MAP = {0: "n", 1: "y", 2: "w"}          # maps state → Wordle result char

BG_DARK    = "#121213"
BG_PANEL   = "#1a1a1b"
BG_INPUT   = "#262626"
ACCENT     = "#538d4e"
TEXT_MAIN  = "#ffffff"
TEXT_DIM   = "#818384"
BORDER     = "#3a3a3c"


class TileColumn:
    """One letter column: up-arrow | entry box | color-cycle button | down-arrow."""

    def __init__(self, parent, index, app):
        self.index = index
        self.app   = app
        self.state = 0          # cycles through TILE_STATES

        self.frame = tk.Frame(parent, bg=BG_DARK)
        self.frame.pack(side=tk.LEFT, padx=4)

        # ── Up arrow (cycles color upward) ──────────────────────────
        self.up_btn = tk.Button(
            self.frame, text="▲", bg=BG_DARK, fg=TEXT_DIM,
            relief=tk.FLAT, cursor="hand2",
            command=self._cycle_up
        )
        self.up_btn.pack()
        self.up_btn.pack_forget()   # hidden until tile is focused

        # ── Letter entry ─────────────────────────────────────────────
        self.var = tk.StringVar()
        self.var.trace_add("write", self._on_type)

        self.entry = tk.Entry(
            self.frame,
            textvariable=self.var,
            width=3,
            font=tkfont.Font(family="Helvetica", size=22, weight="bold"),
            justify=tk.CENTER,
            bg=BG_INPUT, fg=TEXT_MAIN,
            insertbackground=TEXT_MAIN,
            relief=tk.FLAT,
            highlightthickness=2,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
        )
        self.entry.pack(ipadx=10,ipady=10)
        self.entry.bind("<FocusIn>",  self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        self.entry.bind("<BackSpace>", self._on_backspace)
        self.entry.bind("<Left>", lambda e: (self.app.retreat_focus(self.index), "break"))
        self.entry.bind("<Right>", lambda e: (self.app.advance_focus(self.index), "break"))
        self.entry.bind("<Up>", lambda e: (self._cycle_up(), "break"))
        self.entry.bind("<Down>", lambda e: (self._cycle_down(), "break"))

        # ── Color state label ────────────────────────────────────────
        self.state_label = tk.Label(
            self.frame,
            text=TILE_STATES[self.state]["label"],
            bg=TILE_STATES[self.state]["bg"],
            fg=TILE_STATES[self.state]["fg"],
            font=tkfont.Font(family="Helvetica", size=9, weight="bold"),
            width=3, pady=2,
        )
        self.state_label.pack(fill=tk.X)
        self.state_label.bind("<Button-1>", lambda e: self._cycle_down())

        # ── Down arrow (cycles color downward) ───────────────────────
        self.down_btn = tk.Button(
            self.frame, text="▼", bg=BG_DARK, fg=TEXT_DIM,
            relief=tk.FLAT, cursor="hand2",
            command=self._cycle_down
        )
        self.down_btn.pack()
        self.down_btn.pack_forget()  # hidden until tile is focused

    # ── Cycle helpers ─────────────────────────────────────────────────
    def _cycle_up(self):
        self.state = (self.state - 1) % len(TILE_STATES)
        self._refresh_state()

    def _cycle_down(self):
        self.state = (self.state + 1) % len(TILE_STATES)
        self._refresh_state()

    def _refresh_state(self):
        s = TILE_STATES[self.state]
        self.state_label.config(bg=s["bg"], fg=s["fg"], text=s["label"])

    # ── Focus: show/hide arrows ───────────────────────────────────────
    def _on_focus_in(self, event):
        self.up_btn.pack(before=self.entry)
        self.down_btn.pack(after=self.state_label)

    def _on_focus_out(self, event):
        self.up_btn.pack_forget()
        self.down_btn.pack_forget()

    # ── Auto-advance & enforce single char ───────────────────────────
    def _on_type(self, *args):
        val = self.var.get()
        if len(val) > 1:
            self.var.set(val[-1].upper())   # keep only last typed char
        elif val:
            self.var.set(val.upper())
            self.app.advance_focus(self.index)  # move to next tile

    def _on_backspace(self, event):
        if not self.var.get():
            self.app.retreat_focus(self.index)  # move to previous tile

    # ── Public accessors ─────────────────────────────────────────────
    def get_letter(self):
        return self.var.get().strip()

    def get_result_char(self):
        return RESULT_MAP[self.state]

    def reset(self):
        self.var.set("")
        self.state = 0
        self._refresh_state()


class WordleSolverGUI:
    """Main application window."""

    def __init__(self, root):
        self.root = root
        self.root.title("Christopher Farion's Wordle Solver")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(True, True)
        self.root.bind("<Return>", lambda e: self._on_enter())
        self.root.bind("<Control-r>", lambda e: self._on_reset())
        self.root.bind("<Control-z>", lambda e: self._on_rand())

        # Build on top of the root
        self._build_header()
        self._build_tile_row()
        self._build_buttons()
        self._build_panels()
        # Wordle logic below
        self.wrd = Wordle("gui")

    # ── Header ────────────────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self.root, bg=BG_DARK, pady=12)
        hdr.pack(fill=tk.X)
        tk.Label(
            hdr, text="WORDLE SOLVER",
            bg=BG_DARK, fg=TEXT_MAIN,
            font=tkfont.Font(family="Helvetica", size=18, weight="bold"),
        ).pack()
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill=tk.X, padx=16)

    # ── Five tile columns ─────────────────────────────────────────────
    def _build_tile_row(self):
        wrapper = tk.Frame(self.root, bg=BG_DARK, pady=20)
        wrapper.pack()

        tk.Label(
            wrapper, text="Enter letter  ·  Arrow or click color bar to cycle state",
            bg=BG_DARK, fg=TEXT_DIM,
            font=tkfont.Font(family="Helvetica", size=9),
        ).pack(pady=(0, 8))

        tile_row = tk.Frame(wrapper, bg=BG_DARK)
        tile_row.pack()

        self.tiles = [TileColumn(tile_row, i, self) for i in range(WORDLE_LENGTH)]

    # ── Buttons ──────────────────────────────────────────────────
    def _build_buttons(self):
        enter_frame = tk.Frame(self.root)
        enter_frame.pack()
        self._build_enter_button(enter_frame)
        others_frame = tk.Frame(self.root)
        others_frame.pack()
        self._build_reset_button(others_frame)
        self._build_rand_button(others_frame)

    # ── Enter button ──────────────────────────────────────────────────
    def _build_enter_button(self,parent):
        tk.Button(
            parent,
            text="  ENTER  ",
            bg=ACCENT, fg=ACCENT,
            font=tkfont.Font(family="Helvetica", size=12, weight="bold"),
            relief=tk.FLAT, cursor="hand2",
            padx=10, pady=6,
            command=self._on_enter,
        ).pack(side="left")

    # ── Reset button ──────────────────────────────────────────────────
    def _build_reset_button(self,parent):
        tk.Button(
            parent,
            text="  RESET  ",
            bg=ACCENT, fg=ACCENT,
            font=tkfont.Font(family="Helvetica", size=12, weight="bold"),
            relief=tk.FLAT, cursor="hand2",
            padx=10, pady=6,
            command=self._on_reset,
        ).pack(side="left")

    # ── Rand button ──────────────────────────────────────────────────
    def _build_rand_button(self,parent):
        tk.Button(
            parent,
            text="  RAND  ",
            bg=ACCENT, fg=ACCENT,
            font=tkfont.Font(family="Helvetica", size=12, weight="bold"),
            relief=tk.FLAT, cursor="hand2",
            padx=10, pady=6,
            command=self._on_rand,
        ).pack()

    # ── Bottom panels ─────────────────────────────────────────────────
    def _build_panels(self):
        panels = tk.Frame(self.root, bg=BG_DARK, padx=16, pady=10)
        panels.pack(fill=tk.BOTH, expand=True)

        # ── Command history (left) ────────────────────────────────────
        row1 = tk.Frame(panels)
        row1.pack(side=tk.TOP)
        #left = tk.Frame(panels, bg=BG_PANEL, padx=8, pady=8)
        #left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
        tk.Label(row1,text="Current List of Words").pack()
        self.current_words = tk.Text(
            row1, width=28, height=14,
            bg=BG_INPUT, fg=TEXT_MAIN,
            font=tkfont.Font(family="Courier", size=10),
            relief=tk.FLAT, state=tk.DISABLED,
            wrap=tk.WORD,
        )
        self.current_words.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

        row2 = tk.Frame(panels)
        row2.pack(side=tk.LEFT)

        tk.Label(
            row2, text="Command History",
            bg=BG_PANEL, fg=TEXT_DIM,
            font=tkfont.Font(family="Helvetica", size=9),
            anchor="w",
        ).pack(fill=tk.X)

        self.history_box = tk.Text(
            row2, width=28, height=14,
            bg=BG_INPUT, fg=TEXT_MAIN,
            font=tkfont.Font(family="Courier", size=10),
            relief=tk.FLAT, state=tk.DISABLED,
            wrap=tk.WORD,
        )
        self.history_box.pack(fill=tk.BOTH, expand=True, pady=(4, 0), side=tk.LEFT)

        # ── Suggested words (right) ───────────────────────────────────
        tk.Label(
            row2, text="Suggested Words",
            bg=BG_PANEL, fg=TEXT_DIM,
            font=tkfont.Font(family="Helvetica", size=9),
            anchor="w",
        ).pack(fill=tk.X)

        self.suggest_box = tk.Text(
            row2, width=20, height=14,
            bg=BG_INPUT, fg=ACCENT,
            font=tkfont.Font(family="Courier", size=11, weight="bold"),
            relief=tk.FLAT, state=tk.DISABLED,
            wrap=tk.NONE,
        )
        self.suggest_box.pack(fill=tk.BOTH, expand=True, pady=(4, 0), side=tk.LEFT)

        # ── Status words (current) ───────────────────────────────────

        tk.Label(
            row2, text="Letter Scores",
            bg=BG_PANEL, fg=TEXT_DIM,
            font=tkfont.Font(family="Helvetica", size=9),
            anchor="w",
        ).pack(fill=tk.X)

        self.letters_box = tk.Text(
            row2, width=20, height=14,
            bg=BG_INPUT, fg=ACCENT,
            font=tkfont.Font(family="Courier", size=11, weight="bold"),
            relief=tk.FLAT, state=tk.DISABLED,
            wrap=tk.NONE,
        )
        self.letters_box.pack(fill=tk.BOTH, expand=True, pady=(4, 0), side=tk.LEFT)

    # ── Focus helpers ─────────────────────────────────────────────────
    def advance_focus(self, current_index):
        next_index = current_index + 1
        if next_index < len(self.tiles):
            self.tiles[next_index].entry.focus_set()

    def retreat_focus(self, current_index):
        prev_index = current_index - 1
        if prev_index >= 0:
            self.tiles[prev_index].entry.focus_set()

    # ── Enter handler ─────────────────────────────────────────────────
    def _on_enter(self):
        word   = "".join(t.get_letter() for t in self.tiles)
        result = "".join(t.get_result_char() for t in self.tiles)

        if len(word) < 5 or "?" in result:
            self._log(f"[!] Fill all 5 tiles and set each color before submitting.\n")
            return

        # ── Log the command ───────────────────────────────────────────
        self._log(f"wrd /{word.lower()} /{result}\n")

        self.wrd.exe_command(f"{word.lower()}", f"{result}")
        letter_counts = collect_data(self.wrd.active_words)
        mean,stdev = stats(letter_counts)
        self.wrd.stats = [mean,stdev]
        self.wrd.scores = normalize(letter_counts,mean,stdev)
        suggestions = formulate_tree(self.wrd.all_words,self.wrd.scores,8)
        suggestions_current = formulate_tree(self.wrd.active_words,self.wrd.scores,8)
        sgs = form_top_answers(suggestions.root,[])
        sgc = form_top_answers(suggestions_current.root,[])
        final = []
        final.extend(sgs)
        final.extend("-")
        final.extend(sgc)

        self._write_suggestions(final)
        self._write_letter_scores(self.wrd.scores)
        self._write_current_words(merge_sort(self.wrd.active_words))

        # Reset tiles for next guess
        for tile in self.tiles:
            tile.reset()
        self.tiles[0].entry.focus_set()

    def _on_reset(self):
        self._log(f"Reset\n")
        self._write_suggestions("")
        self._write_current_words(["Full list ready..."])
        self._write_letter_scores(["Letter scores await..."])
        self.wrd.reset()

    def _on_rand(self):
        self._log(f"{self.wrd.random()}\n")

    def _on_status(self):
        self._write_current_words(f"{self.wrd.active_words()}\n")

    # ── Text box helpers ──────────────────────────────────────────────
    def _log(self, message):
        self.history_box.config(state=tk.NORMAL)
        self.history_box.insert(tk.END, message)
        self.history_box.see(tk.END)
        self.history_box.config(state=tk.DISABLED)

    def _write_suggestions(self, word_list):
        self.suggest_box.config(state=tk.NORMAL)
        self.suggest_box.delete("1.0", tk.END)
        for word in word_list:
            self.suggest_box.insert(tk.END, f"{word}\n")
        self.suggest_box.config(state=tk.DISABLED)

    def _write_current_words(self, word_list):
        self.current_words.config(state=tk.NORMAL)
        self.current_words.delete("1.0", tk.END)
        for word in word_list:
            self.current_words.insert(tk.END, f"{word}\n")
        self.current_words.config(state=tk.DISABLED)

    def _write_letter_scores(self, word_list):
        if word_list == ["Letter scores await..."]:
            self.letters_box.insert(tk.END, f"Letter scores await...")
            return
        self.letters_box.config(state=tk.NORMAL)
        self.letters_box.delete("1.0", tk.END)
        dict_sorted = dict(sorted(word_list.items(), key=lambda item: item[1],reverse=True))
        for key,value in dict_sorted.items():
            self.letters_box.insert(tk.END, f"{key} - {value}\n")
        self.letters_box.config(state=tk.DISABLED)
# ── Entry point ───────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = WordleSolverGUI(root)
    root.mainloop()

# abcdeifghjiklmnopqrstuvwyz
# iklmno
