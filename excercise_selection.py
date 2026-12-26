import tkinter as tk
from tkinter import ttk, messagebox

# ============================================================
# DATABASE
# ============================================================

from database import get_all_patients


# ============================================================
# EXERCISE INFORMATION
# ============================================================

EXERCISES = {

    "Arm Raise": {
        "description":
            "Raise the arm upward and return it to the starting position.",

        "instructions": [
            "Sit or stand in a comfortable position.",
            "Keep your back straight.",
            "Raise your arm slowly upward.",
            "Keep the movement controlled.",
            "Return your arm slowly to the starting position.",
            "Repeat the movement as instructed."
        ]
    },

    "Knee Extension": {
        "description":
            "Extend the knee from a bent position and return it slowly.",

        "instructions": [
            "Sit comfortably on a chair.",
            "Keep your back straight.",
            "Start with your knee bent.",
            "Slowly extend your leg forward.",
            "Hold the position briefly.",
            "Slowly return to the starting position."
        ]
    },

    "Sit To Stand": {
        "description":
            "Move from a seated position to standing and return safely.",

        "instructions": [
            "Sit comfortably on a stable chair.",
            "Keep your feet firmly on the floor.",
            "Keep your back reasonably straight.",
            "Lean slightly forward.",
            "Stand up slowly and maintain balance.",
            "Sit down slowly and safely."
        ]
    }
}


# ============================================================
# COLORS
# ============================================================

BG_COLOR = "#F4F7FB"
HEADER_COLOR = "#172554"
PRIMARY_COLOR = "#2563EB"
SECONDARY_COLOR = "#64748B"
DANGER_COLOR = "#DC2626"
TEXT_COLOR = "#172033"
LIGHT_TEXT = "#475569"
WHITE = "#FFFFFF"
BORDER_COLOR = "#CBD5E1"


# ============================================================
# EXERCISE SELECTION CLASS
# ============================================================

class ExerciseSelection:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "AI Physiotherapy Rehabilitation System - Exercise Selection"
        )

        self.root.geometry("1100x700")
        self.root.minsize(900, 600)

        self.root.configure(
            bg=BG_COLOR
        )

        self.selected_exercise = None
        self.selected_patient = None

        # Store database patients
        self.patient_data = {}

        self.create_interface()

        # Load saved patients
        self.load_patients()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_window
        )

    # ========================================================
    # CREATE INTERFACE
    # ========================================================

    def create_interface(self):

        # ====================================================
        # HEADER
        # ====================================================

        header = tk.Frame(
            self.root,
            bg=HEADER_COLOR,
            height=90
        )

        header.pack(
            fill="x"
        )

        header.pack_propagate(False)

        tk.Label(
            header,
            text="AI Physiotherapy Rehabilitation System",
            font=("Times New Roman", 22, "bold"),
            bg=HEADER_COLOR,
            fg=WHITE
        ).pack(
            pady=(12, 2)
        )

        tk.Label(
            header,
            text="Exercise Selection Module",
            font=("Times New Roman", 13),
            bg=HEADER_COLOR,
            fg=WHITE
        ).pack()

        # ====================================================
        # MAIN CONTAINER
        # ====================================================

        container = tk.Frame(
            self.root,
            bg=BG_COLOR
        )

        container.pack(
            fill="both",
            expand=True
        )

        # ====================================================
        # CANVAS
        # ====================================================

        self.canvas = tk.Canvas(
            container,
            bg=BG_COLOR,
            highlightthickness=0
        )

        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        # ====================================================
        # SCROLLBAR
        # ====================================================

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )

        # ====================================================
        # SCROLLABLE FRAME
        # ====================================================

        self.scrollable_frame = tk.Frame(
            self.canvas,
            bg=BG_COLOR
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )

        self.scrollable_frame.bind(
            "<Configure>",
            self.update_scroll_region
        )

        self.canvas.bind(
            "<Configure>",
            self.resize_canvas_frame
        )

        self.canvas.bind_all(
            "<MouseWheel>",
            self.mouse_wheel
        )

        # ====================================================
        # CONTENT
        # ====================================================

        self.create_content()

    # ========================================================
    # CREATE CONTENT
    # ========================================================

    def create_content(self):

        main_frame = tk.Frame(
            self.scrollable_frame,
            bg=BG_COLOR
        )

        main_frame.pack(
            fill="both",
            expand=True,
            padx=40,
            pady=25
        )

        # ====================================================
        # PATIENT SELECTION
        # ====================================================

        patient_frame = tk.LabelFrame(
            main_frame,
            text="  Patient Selection  ",
            font=("Times New Roman", 15, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR,
            padx=25,
            pady=20
        )

        patient_frame.pack(
            fill="x",
            pady=(0, 20)
        )

        patient_frame.grid_columnconfigure(
            1,
            weight=1
        )

        # ----------------------------------------------------
        # Patient Label
        # ----------------------------------------------------

        tk.Label(
            patient_frame,
            text="Select Patient:",
            font=("Times New Roman", 13, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        ).grid(
            row=0,
            column=0,
            padx=(10, 20),
            pady=10,
            sticky="w"
        )

        # ----------------------------------------------------
        # Patient Dropdown
        # ----------------------------------------------------

        self.patient_combo = ttk.Combobox(
            patient_frame,
            state="readonly",
            font=("Times New Roman", 13)
        )

        self.patient_combo.grid(
            row=0,
            column=1,
            padx=10,
            pady=10,
            sticky="ew"
        )

        self.patient_combo.bind(
            "<<ComboboxSelected>>",
            self.patient_selected
        )

        # ----------------------------------------------------
        # Patient Status
        # ----------------------------------------------------

        self.patient_status_label = tk.Label(
            patient_frame,
            text="Only registered patients can perform exercises.",
            font=("Times New Roman", 11, "italic"),
            bg=BG_COLOR,
            fg=LIGHT_TEXT
        )

        self.patient_status_label.grid(
            row=1,
            column=0,
            columnspan=2,
            padx=10,
            pady=(5, 0),
            sticky="w"
        )

        # ====================================================
        # EXERCISE SELECTION
        # ====================================================

        exercise_frame = tk.LabelFrame(
            main_frame,
            text="  Select Exercise  ",
            font=("Times New Roman", 15, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR,
            padx=25,
            pady=20
        )

        exercise_frame.pack(
            fill="x",
            pady=(0, 20)
        )

        exercise_frame.grid_columnconfigure(
            1,
            weight=1
        )

        tk.Label(
            exercise_frame,
            text="Exercise:",
            font=("Times New Roman", 13, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        ).grid(
            row=0,
            column=0,
            padx=(10, 20),
            pady=10,
            sticky="w"
        )

        self.exercise_combo = ttk.Combobox(
            exercise_frame,
            values=list(EXERCISES.keys()),
            state="readonly",
            font=("Times New Roman", 13)
        )

        self.exercise_combo.grid(
            row=0,
            column=1,
            padx=10,
            pady=10,
            sticky="ew"
        )

        self.exercise_combo.bind(
            "<<ComboboxSelected>>",
            self.show_exercise
        )

        # ====================================================
        # EXERCISE INFORMATION
        # ====================================================

        info_frame = tk.LabelFrame(
            main_frame,
            text="  Exercise Instructions  ",
            font=("Times New Roman", 15, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR,
            padx=25,
            pady=20
        )

        info_frame.pack(
            fill="x",
            pady=(0, 20)
        )

        # ----------------------------------------------------
        # Exercise Name
        # ----------------------------------------------------

        self.exercise_name_label = tk.Label(
            info_frame,
            text="Select an exercise",
            font=("Times New Roman", 18, "bold"),
            bg=BG_COLOR,
            fg=PRIMARY_COLOR
        )

        self.exercise_name_label.pack(
            pady=(5, 8)
        )

        # ----------------------------------------------------
        # Description
        # ----------------------------------------------------

        self.description_label = tk.Label(
            info_frame,
            text="Exercise description will appear here.",
            font=("Times New Roman", 12),
            bg=BG_COLOR,
            fg=LIGHT_TEXT,
            wraplength=850,
            justify="center"
        )

        self.description_label.pack(
            fill="x",
            pady=(0, 12)
        )

        # ----------------------------------------------------
        # Instructions
        # ----------------------------------------------------

        instructions_container = tk.Frame(
            info_frame,
            bg=WHITE,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )

        instructions_container.pack(
            fill="x",
            padx=5,
            pady=5
        )

        self.instructions_text = tk.Text(
            instructions_container,
            font=("Times New Roman", 12),
            height=8,
            wrap="word",
            bg=WHITE,
            fg=TEXT_COLOR,
            relief="flat",
            padx=15,
            pady=10
        )

        self.instructions_text.pack(
            fill="x"
        )

        self.instructions_text.config(
            state="disabled"
        )

        # ====================================================
        # BUTTON SECTION
        # ====================================================

        button_frame = tk.LabelFrame(
            main_frame,
            text="  Exercise Controls  ",
            font=("Times New Roman", 15, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR,
            padx=20,
            pady=20
        )

        button_frame.pack(
            fill="x",
            pady=(0, 20)
        )

        button_frame.grid_columnconfigure(
            0,
            weight=1
        )

        button_frame.grid_columnconfigure(
            1,
            weight=1
        )

        button_frame.grid_columnconfigure(
            2,
            weight=1
        )

        # ----------------------------------------------------
        # Start Button
        # ----------------------------------------------------

        self.start_button = tk.Button(
            button_frame,
            text="START EXERCISE",
            command=self.start_exercise,
            font=("Times New Roman", 13, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE,
            activebackground="#1D4ED8",
            activeforeground=WHITE,
            relief="flat",
            width=20,
            height=2,
            cursor="hand2",
            bd=0
        )

        self.start_button.grid(
            row=0,
            column=0,
            padx=10,
            pady=5
        )

        # ----------------------------------------------------
        # Clear Button
        # ----------------------------------------------------

        clear_button = tk.Button(
            button_frame,
            text="CLEAR",
            command=self.clear_selection,
            font=("Times New Roman", 13, "bold"),
            bg=SECONDARY_COLOR,
            fg=WHITE,
            activebackground="#475569",
            activeforeground=WHITE,
            relief="flat",
            width=20,
            height=2,
            cursor="hand2",
            bd=0
        )

        clear_button.grid(
            row=0,
            column=1,
            padx=10,
            pady=5
        )

        # ----------------------------------------------------
        # Exit Button
        # ----------------------------------------------------

        exit_button = tk.Button(
            button_frame,
            text="EXIT",
            command=self.close_window,
            font=("Times New Roman", 13, "bold"),
            bg=DANGER_COLOR,
            fg=WHITE,
            activebackground="#B91C1C",
            activeforeground=WHITE,
            relief="flat",
            width=20,
            height=2,
            cursor="hand2",
            bd=0
        )

        exit_button.grid(
            row=0,
            column=2,
            padx=10,
            pady=5
        )

        # ====================================================
        # BOTTOM INFORMATION
        # ====================================================

        tk.Label(
            main_frame,
            text=(
                "Select a registered patient and an exercise, "
                "then click START EXERCISE."
            ),
            font=("Times New Roman", 12, "italic"),
            bg=BG_COLOR,
            fg=LIGHT_TEXT
        ).pack(
            pady=(0, 25)
        )

    # ========================================================
    # LOAD SAVED PATIENTS
    # ========================================================

    def load_patients(self):

        try:

            patients = get_all_patients()

            self.patient_data.clear()

            display_values = []

            for patient in patients:

                patient_id = str(
                    patient.get("patient_id", "")
                ).strip()

                patient_name = str(
                    patient.get("patient_name", "")
                ).strip()

                if not patient_id:
                    continue

                if patient_name:

                    display_text = (
                        f"{patient_id} - {patient_name}"
                    )

                else:

                    display_text = patient_id

                display_values.append(
                    display_text
                )

                self.patient_data[
                    display_text
                ] = patient_id

            self.patient_combo["values"] = display_values

            # ------------------------------------------------
            # No patients
            # ------------------------------------------------

            if not display_values:

                self.patient_combo.set(
                    ""
                )

                self.patient_status_label.config(
                    text=(
                        "No registered patients found. "
                        "Please add a patient in Patient Management."
                    ),
                    fg=DANGER_COLOR
                )

                self.start_button.config(
                    state="disabled"
                )

            else:

                self.patient_status_label.config(
                    text=(
                        f"{len(display_values)} registered "
                        f"patient(s) available."
                    ),
                    fg="#16A34A"
                )

                self.start_button.config(
                    state="normal"
                )

        except Exception as e:

            self.patient_combo["values"] = []

            self.patient_status_label.config(
                text="Unable to load patients.",
                fg=DANGER_COLOR
            )

            self.start_button.config(
                state="disabled"
            )

            messagebox.showerror(
                "Database Error",
                f"Unable to load saved patients.\n\n{e}"
            )

    # ========================================================
    # PATIENT SELECTED
    # ========================================================

    def patient_selected(self, event=None):

        selected = self.patient_combo.get()

        if not selected:
            self.selected_patient = None
            return

        # Get actual Patient ID
        self.selected_patient = self.patient_data.get(
            selected
        )

        if self.selected_patient:

            self.patient_status_label.config(
                text=(
                    f"Selected Patient ID: "
                    f"{self.selected_patient}"
                ),
                fg=PRIMARY_COLOR
            )

    # ========================================================
    # SHOW EXERCISE
    # ========================================================

    def show_exercise(self, event=None):

        exercise = self.exercise_combo.get()

        if not exercise:
            return

        self.selected_exercise = exercise

        data = EXERCISES.get(
            exercise
        )

        if not data:
            return

        self.exercise_name_label.config(
            text=exercise
        )

        self.description_label.config(
            text=data["description"]
        )

        self.instructions_text.config(
            state="normal"
        )

        self.instructions_text.delete(
            "1.0",
            tk.END
        )

        for index, instruction in enumerate(
            data["instructions"],
            start=1
        ):

            self.instructions_text.insert(
                tk.END,
                f"{index}. {instruction}\n\n"
            )

        self.instructions_text.config(
            state="disabled"
        )

    # ========================================================
    # START EXERCISE
    # ========================================================

    def start_exercise(self):

        # ----------------------------------------------------
        # Get selected patient
        # ----------------------------------------------------

        selected_patient_display = (
            self.patient_combo.get().strip()
        )

        if not selected_patient_display:

            messagebox.showwarning(
                "Patient Required",
                (
                    "Please select a registered patient "
                    "from the Patient Selection dropdown."
                )
            )

            return

        patient_id = self.patient_data.get(
            selected_patient_display
        )

        if not patient_id:

            messagebox.showerror(
                "Patient Error",
                "Invalid patient selection."
            )

            return

        # ----------------------------------------------------
        # Get exercise
        # ----------------------------------------------------

        exercise = (
            self.exercise_combo.get().strip()
        )

        if not exercise:

            messagebox.showwarning(
                "Exercise Required",
                "Please select an exercise."
            )

            return

        self.selected_patient = patient_id
        self.selected_exercise = exercise

        # ----------------------------------------------------
        # Disable button
        # ----------------------------------------------------

        self.start_button.config(
            state="disabled"
        )

        try:

            from live_detection import start_detection

            # Hide selection window
            self.root.withdraw()

            # ------------------------------------------------
            # Start live detection
            # ------------------------------------------------

            result = start_detection(
                patient_id,
                exercise
            )

            # Show selection window
            self.root.deiconify()

            self.root.lift()
            self.root.focus_force()

            # ------------------------------------------------
            # Session Result
            # ------------------------------------------------

            if isinstance(result, dict):

                try:

                    score = float(
                        result.get(
                            "performance_score",
                            0
                        )
                    )

                except Exception:

                    score = 0

                messagebox.showinfo(
                    "Session Complete",
                    (
                        f"Patient ID: "
                        f"{result.get('patient_id', patient_id)}\n\n"
                        f"Exercise: "
                        f"{result.get('exercise', exercise)}\n\n"
                        f"Total Repetitions: "
                        f"{result.get('repetitions', 0)}\n\n"
                        f"Correct Repetitions: "
                        f"{result.get('correct_repetitions', 0)}\n\n"
                        f"Incorrect Repetitions: "
                        f"{result.get('incorrect_repetitions', 0)}\n\n"
                        f"Performance Score: "
                        f"{score:.1f}%"
                    )
                )

            # ------------------------------------------------
            # Reload patients
            # ------------------------------------------------

            self.load_patients()

        except ImportError:

            self.root.deiconify()

            messagebox.showerror(
                "Module Error",
                (
                    "live_detection.py was not found "
                    "or start_detection() is missing."
                )
            )

        except Exception as e:

            self.root.deiconify()

            messagebox.showerror(
                "Live Detection Error",
                (
                    "Unable to start exercise detection.\n\n"
                    f"{e}"
                )
            )

        finally:

            self.start_button.config(
                state="normal"
            )

    # ========================================================
    # CLEAR
    # ========================================================

    def clear_selection(self):

        self.patient_combo.set("")

        self.exercise_combo.set("")

        self.selected_patient = None
        self.selected_exercise = None

        self.exercise_name_label.config(
            text="Select an exercise"
        )

        self.description_label.config(
            text="Exercise description will appear here."
        )

        self.instructions_text.config(
            state="normal"
        )

        self.instructions_text.delete(
            "1.0",
            tk.END
        )

        self.instructions_text.config(
            state="disabled"
        )

        # Reload saved patients
        self.load_patients()

        self.canvas.yview_moveto(0)

    # ========================================================
    # UPDATE SCROLL REGION
    # ========================================================

    def update_scroll_region(self, event=None):

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    # ========================================================
    # RESIZE CANVAS FRAME
    # ========================================================

    def resize_canvas_frame(self, event):

        self.canvas.itemconfig(
            self.canvas_window,
            width=event.width
        )

    # ========================================================
    # MOUSE WHEEL
    # ========================================================

    def mouse_wheel(self, event):

        if event.delta:

            self.canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )

    # ========================================================
    # CLOSE
    # ========================================================

    def close_window(self):

        answer = messagebox.askyesno(
            "Exit",
            "Are you sure you want to exit?"
        )

        if answer:

            try:

                self.canvas.unbind_all(
                    "<MouseWheel>"
                )

            except Exception:
                pass

            self.root.destroy()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = ExerciseSelection(
        root
    )

    root.mainloop()

