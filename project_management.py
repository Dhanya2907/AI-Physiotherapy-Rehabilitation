import tkinter as tk
from tkinter import ttk, messagebox

# ============================================================
# PROJECT MODULES
# ============================================================

from database import (
    initialize_database,
    add_patient,
    get_patient,
    get_all_patients
)

# IMPORTANT:
# Your actual filename is "excercise_selection.py"
from excercise_selection import ExerciseSelection

from progress_monitoring import open_progress_monitoring


# ============================================================
# COLORS
# ============================================================

BG_COLOR = "#F4F7FB"
SIDEBAR_COLOR = "#172554"
SIDEBAR_HOVER = "#1E3A8A"
PRIMARY_COLOR = "#2563EB"
WHITE = "#FFFFFF"
TEXT_COLOR = "#172033"
LIGHT_TEXT = "#64748B"
BORDER_COLOR = "#E2E8F0"


# ============================================================
# MAIN APPLICATION
# ============================================================

class PhysiotherapySystem:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "AI Powered Intelligent Physiotherapy Rehabilitation System"
        )

        self.root.geometry("1250x760")
        self.root.minsize(1100, 680)
        self.root.configure(bg=BG_COLOR)

        # ----------------------------------------------------
        # Initialize database
        # ----------------------------------------------------

        try:
            initialize_database()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                f"Unable to initialize database.\n\n{e}"
            )

        # ----------------------------------------------------
        # Configure ttk style
        # ----------------------------------------------------

        self.configure_styles()

        # ----------------------------------------------------
        # Create layout
        # ----------------------------------------------------

        self.create_layout()

        # ----------------------------------------------------
        # Show dashboard
        # ----------------------------------------------------

        self.show_dashboard()

    # ========================================================
    # TTK STYLES
    # ========================================================

    def configure_styles(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except Exception:
            pass

        # Treeview
        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT_COLOR,
            rowheight=38,
            fieldbackground=WHITE,
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground=TEXT_COLOR,
            font=("Arial", 10, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[
                ("selected", "#DBEAFE")
            ],
            foreground=[
                ("selected", TEXT_COLOR)
            ]
        )

        # Combobox
        style.configure(
            "TCombobox",
            padding=7,
            font=("Arial", 10)
        )

    # ========================================================
    # MAIN LAYOUT
    # ========================================================

    def create_layout(self):

        # ----------------------------------------------------
        # SIDEBAR
        # ----------------------------------------------------

        self.sidebar = tk.Frame(
            self.root,
            bg=SIDEBAR_COLOR,
            width=250
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        # ----------------------------------------------------
        # MAIN CONTENT
        # ----------------------------------------------------

        self.content_container = tk.Frame(
            self.root,
            bg=BG_COLOR
        )

        self.content_container.pack(
            side="right",
            fill="both",
            expand=True
        )

        # ----------------------------------------------------
        # Sidebar Header
        # ----------------------------------------------------

        logo_frame = tk.Frame(
            self.sidebar,
            bg=SIDEBAR_COLOR
        )

        logo_frame.pack(
            fill="x",
            padx=22,
            pady=(28, 22)
        )

        tk.Label(
            logo_frame,
            text="AI",
            font=("Arial", 30, "bold"),
            fg=WHITE,
            bg=SIDEBAR_COLOR
        ).pack(anchor="w")

        tk.Label(
            logo_frame,
            text="Physiotherapy",
            font=("Arial", 17, "bold"),
            fg=WHITE,
            bg=SIDEBAR_COLOR
        ).pack(anchor="w")

        tk.Label(
            logo_frame,
            text="Rehabilitation System",
            font=("Arial", 10),
            fg="#CBD5E1",
            bg=SIDEBAR_COLOR
        ).pack(
            anchor="w",
            pady=(3, 0)
        )

        # ----------------------------------------------------
        # Separator
        # ----------------------------------------------------

        tk.Frame(
            self.sidebar,
            bg="#334155",
            height=1
        ).pack(
            fill="x",
            padx=18,
            pady=(0, 18)
        )

        # ----------------------------------------------------
        # Navigation
        # ----------------------------------------------------

        self.create_menu_button(
            "🏠   Dashboard",
            self.show_dashboard
        )

        self.create_menu_button(
            "👤   Patient Management",
            self.open_patient_management
        )

        self.create_menu_button(
            "🏃   Exercise Selection",
            self.open_exercise_selection
        )

        self.create_menu_button(
            "📊   Progress Monitoring",
            self.open_progress_monitoring
        )

        # ----------------------------------------------------
        # Spacer
        # ----------------------------------------------------

        tk.Frame(
            self.sidebar,
            bg=SIDEBAR_COLOR
        ).pack(
            fill="both",
            expand=True
        )

        # ----------------------------------------------------
        # Exit
        # ----------------------------------------------------

        self.create_menu_button(
            "❌   Exit",
            self.exit_application
        )

    # ========================================================
    # MENU BUTTON
    # ========================================================

    def create_menu_button(self, text, command):

        button = tk.Button(
            self.sidebar,
            text=text,
            command=command,
            font=("Arial", 10, "bold"),
            fg=WHITE,
            bg=SIDEBAR_COLOR,
            activeforeground=WHITE,
            activebackground=SIDEBAR_HOVER,
            relief="flat",
            anchor="w",
            padx=22,
            pady=14,
            cursor="hand2",
            bd=0
        )

        button.pack(
            fill="x",
            padx=10,
            pady=3
        )

        button.bind(
            "<Enter>",
            lambda event: button.config(
                bg=SIDEBAR_HOVER
            )
        )

        button.bind(
            "<Leave>",
            lambda event: button.config(
                bg=SIDEBAR_COLOR
            )
        )

    # ========================================================
    # CONTENT AREA
    # ========================================================

    def create_content_area(self):

        for widget in self.content_container.winfo_children():
            widget.destroy()

        self.content = tk.Frame(
            self.content_container,
            bg=BG_COLOR
        )

        self.content.pack(
            fill="both",
            expand=True
        )

    # ========================================================
    # PAGE HEADER
    # ========================================================

    def create_page_header(self, title, subtitle=""):

        header = tk.Frame(
            self.content,
            bg=BG_COLOR
        )

        header.pack(
            fill="x",
            padx=40,
            pady=(30, 20)
        )

        tk.Label(
            header,
            text=title,
            font=("Arial", 25, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR
        ).pack(anchor="w")

        if subtitle:

            tk.Label(
                header,
                text=subtitle,
                font=("Arial", 10),
                fg=LIGHT_TEXT,
                bg=BG_COLOR
            ).pack(
                anchor="w",
                pady=(6, 0)
            )

    # ========================================================
    # DASHBOARD
    # ========================================================

    def show_dashboard(self):

        self.create_content_area()

        # ----------------------------------------------------
        # Header
        # ----------------------------------------------------

        self.create_page_header(
            "Dashboard",
            "AI Powered Intelligent Physiotherapy Rehabilitation System"
        )

        # ----------------------------------------------------
        # Welcome Card
        # ----------------------------------------------------

        welcome = tk.Frame(
            self.content,
            bg=PRIMARY_COLOR
        )

        welcome.pack(
            fill="x",
            padx=40,
            pady=(0, 20)
        )

        tk.Label(
            welcome,
            text="Welcome to AI Physiotherapy Assistant",
            font=("Arial", 19, "bold"),
            fg=WHITE,
            bg=PRIMARY_COLOR
        ).pack(
            anchor="w",
            padx=25,
            pady=(22, 5)
        )

        tk.Label(
            welcome,
            text=(
                "Monitor exercises, evaluate movements "
                "and track patient rehabilitation progress."
            ),
            font=("Arial", 10),
            fg=WHITE,
            bg=PRIMARY_COLOR
        ).pack(
            anchor="w",
            padx=25,
            pady=(0, 22)
        )

        # ----------------------------------------------------
        # Module Cards Container
        # ----------------------------------------------------

        cards_frame = tk.Frame(
            self.content,
            bg=BG_COLOR
        )

        cards_frame.pack(
            fill="both",
            expand=True,
            padx=40,
            pady=(0, 20)
        )

        # Proper equal-width columns
        cards_frame.grid_columnconfigure(
            0,
            weight=1,
            uniform="cards"
        )

        cards_frame.grid_columnconfigure(
            1,
            weight=1,
            uniform="cards"
        )

        cards_frame.grid_rowconfigure(
            0,
            weight=1,
            uniform="cards"
        )

        cards_frame.grid_rowconfigure(
            1,
            weight=1,
            uniform="cards"
        )

        # ----------------------------------------------------
        # Cards
        # ----------------------------------------------------

        self.create_module_card(
            cards_frame,
            "👤",
            "Patient Management",
            "Add, view and manage patient information.",
            self.open_patient_management,
            0,
            0
        )

        self.create_module_card(
            cards_frame,
            "🏃",
            "Exercise Selection",
            "Select an exercise and start AI analysis.",
            self.open_exercise_selection,
            0,
            1
        )

        self.create_module_card(
            cards_frame,
            "📹",
            "Live Detection",
            "Camera-based pose estimation and real-time feedback.",
            self.open_exercise_selection,
            1,
            0
        )

        self.create_module_card(
            cards_frame,
            "📊",
            "Progress Monitoring",
            "View exercise history and rehabilitation performance.",
            self.open_progress_monitoring,
            1,
            1
        )

    # ========================================================
    # MODULE CARD
    # ========================================================

    def create_module_card(
        self,
        parent,
        icon,
        title,
        description,
        command,
        row,
        column
    ):

        card = tk.Frame(
            parent,
            bg=WHITE,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )

        card.grid(
            row=row,
            column=column,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        # ----------------------------------------------------
        # Card Content
        # ----------------------------------------------------

        inner = tk.Frame(
            card,
            bg=WHITE
        )

        inner.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=18
        )

        tk.Label(
            inner,
            text=icon,
            font=("Arial", 26),
            bg=WHITE
        ).pack(anchor="w")

        tk.Label(
            inner,
            text=title,
            font=("Arial", 14, "bold"),
            fg=TEXT_COLOR,
            bg=WHITE
        ).pack(
            anchor="w",
            pady=(8, 4)
        )

        tk.Label(
            inner,
            text=description,
            font=("Arial", 9),
            fg=LIGHT_TEXT,
            bg=WHITE,
            wraplength=360,
            justify="left"
        ).pack(
            anchor="w",
            fill="x"
        )

        # ----------------------------------------------------
        # Button at bottom
        # ----------------------------------------------------

        tk.Button(
            inner,
            text="Open Module",
            command=command,
            font=("Arial", 9, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE,
            activebackground=SIDEBAR_HOVER,
            activeforeground=WHITE,
            relief="flat",
            padx=18,
            pady=7,
            cursor="hand2",
            bd=0
        ).pack(
            anchor="w",
            pady=(15, 0)
        )

    # ========================================================
    # PATIENT MANAGEMENT
    # ========================================================

    def open_patient_management(self):

        self.create_content_area()

        self.create_page_header(
            "Patient Management",
            "Register and manage patient information"
        )

        # ====================================================
        # FORM CARD
        # ====================================================

        form = tk.Frame(
            self.content,
            bg=WHITE,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )

        form.pack(
            fill="x",
            padx=40,
            pady=(0, 18)
        )

        # ----------------------------------------------------
        # Configure columns
        # ----------------------------------------------------

        form.grid_columnconfigure(
            0,
            weight=1
        )

        form.grid_columnconfigure(
            1,
            weight=1
        )

        form.grid_columnconfigure(
            2,
            weight=1
        )

        form.grid_columnconfigure(
            3,
            weight=1
        )

        # ----------------------------------------------------
        # Title
        # ----------------------------------------------------

        tk.Label(
            form,
            text="Add New Patient",
            font=("Arial", 15, "bold"),
            fg=TEXT_COLOR,
            bg=WHITE
        ).grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            padx=25,
            pady=(20, 15)
        )

        # ----------------------------------------------------
        # Variables
        # ----------------------------------------------------

        self.patient_id_var = tk.StringVar()
        self.patient_name_var = tk.StringVar()
        self.age_var = tk.StringVar()
        self.gender_var = tk.StringVar()
        self.phone_var = tk.StringVar()

        # ----------------------------------------------------
        # Row 1
        # ----------------------------------------------------

        self.create_form_field(
            form,
            "Patient ID",
            self.patient_id_var,
            1,
            0
        )

        self.create_form_field(
            form,
            "Patient Name",
            self.patient_name_var,
            1,
            2
        )

        # ----------------------------------------------------
        # Row 2
        # ----------------------------------------------------

        self.create_form_field(
            form,
            "Age",
            self.age_var,
            3,
            0
        )

        # Gender
        tk.Label(
            form,
            text="Gender",
            bg=WHITE,
            fg=TEXT_COLOR,
            font=("Arial", 10, "bold")
        ).grid(
            row=3,
            column=2,
            sticky="w",
            padx=25,
            pady=(10, 4)
        )

        gender_box = ttk.Combobox(
            form,
            textvariable=self.gender_var,
            values=[
                "Male",
                "Female",
                "Other"
            ],
            state="readonly",
            font=("Arial", 10)
        )

        gender_box.grid(
            row=4,
            column=2,
            padx=25,
            pady=(0, 10),
            sticky="ew"
        )

        # ----------------------------------------------------
        # Phone
        # ----------------------------------------------------

        self.create_form_field(
            form,
            "Phone",
            self.phone_var,
            3,
            0,
            second_row=True
        )

        # ----------------------------------------------------
        # Add Button
        # ----------------------------------------------------

        button_frame = tk.Frame(
            form,
            bg=WHITE
        )

        button_frame.grid(
            row=5,
            column=0,
            columnspan=4,
            sticky="w",
            padx=25,
            pady=(5, 20)
        )

        tk.Button(
            button_frame,
            text="Add Patient",
            command=self.add_new_patient,
            font=("Arial", 10, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE,
            activebackground=SIDEBAR_HOVER,
            activeforeground=WHITE,
            relief="flat",
            padx=25,
            pady=9,
            cursor="hand2",
            bd=0
        ).pack(side="left")

        # ====================================================
        # PATIENT LIST
        # ====================================================

        list_frame = tk.Frame(
            self.content,
            bg=WHITE,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1
        )

        list_frame.pack(
            fill="both",
            expand=True,
            padx=40,
            pady=(0, 25)
        )

        # ----------------------------------------------------
        # List Header
        # ----------------------------------------------------

        tk.Label(
            list_frame,
            text="Registered Patients",
            font=("Arial", 15, "bold"),
            fg=TEXT_COLOR,
            bg=WHITE
        ).pack(
            anchor="w",
            padx=25,
            pady=(18, 12)
        )

        # ----------------------------------------------------
        # Treeview Container
        # ----------------------------------------------------

        tree_container = tk.Frame(
            list_frame,
            bg=WHITE
        )

        tree_container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 20)
        )

        columns = (
            "id",
            "name",
            "age",
            "gender",
            "phone"
        )

        self.patient_tree = ttk.Treeview(
            tree_container,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "Patient ID",
            "name": "Patient Name",
            "age": "Age",
            "gender": "Gender",
            "phone": "Phone"
        }

        widths = {
            "id": 140,
            "name": 260,
            "age": 100,
            "gender": 150,
            "phone": 200
        }

        for column in columns:

            self.patient_tree.heading(
                column,
                text=headings[column]
            )

            self.patient_tree.column(
                column,
                width=widths[column],
                minwidth=80,
                anchor="center"
            )

        # Name left aligned
        self.patient_tree.column(
            "name",
            anchor="w"
        )

        # ----------------------------------------------------
        # Scrollbar
        # ----------------------------------------------------

        scrollbar = ttk.Scrollbar(
            tree_container,
            orient="vertical",
            command=self.patient_tree.yview
        )

        self.patient_tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.patient_tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.load_patient_list()

    # ========================================================
    # FORM FIELD
    # ========================================================

    def create_form_field(
        self,
        parent,
        label,
        variable,
        row,
        column,
        second_row=False
    ):

        tk.Label(
            parent,
            text=label,
            bg=WHITE,
            fg=TEXT_COLOR,
            font=("Arial", 10, "bold")
        ).grid(
            row=row,
            column=column,
            sticky="w",
            padx=25,
            pady=(5, 4)
        )

        entry = tk.Entry(
            parent,
            textvariable=variable,
            font=("Arial", 10),
            relief="solid",
            bd=1
        )

        entry.grid(
            row=row + 1,
            column=column,
            padx=25,
            pady=(0, 10),
            sticky="ew"
        )

    # ========================================================
    # ADD PATIENT
    # ========================================================

    def add_new_patient(self):

        patient_id = self.patient_id_var.get().strip()
        name = self.patient_name_var.get().strip()
        age = self.age_var.get().strip()
        gender = self.gender_var.get().strip()
        phone = self.phone_var.get().strip()

        # ----------------------------------------------------
        # Validation
        # ----------------------------------------------------

        if not patient_id:

            messagebox.showwarning(
                "Validation",
                "Please enter Patient ID."
            )

            return

        if not name:

            messagebox.showwarning(
                "Validation",
                "Please enter Patient Name."
            )

            return

        if not age:

            messagebox.showwarning(
                "Validation",
                "Please enter Age."
            )

            return

        try:

            age = int(age)

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Age must be a number."
            )

            return

        if age <= 0 or age > 120:

            messagebox.showwarning(
                "Validation",
                "Please enter a valid age."
            )

            return

        if not gender:

            messagebox.showwarning(
                "Validation",
                "Please select Gender."
            )

            return

        # ----------------------------------------------------
        # Duplicate Check
        # ----------------------------------------------------

        try:

            existing = get_patient(patient_id)

            if existing:

                messagebox.showwarning(
                    "Duplicate Patient",
                    "Patient ID already exists."
                )

                return

        except Exception:
            pass

        # ----------------------------------------------------
        # Add Patient
        # ----------------------------------------------------

        try:

            add_patient(
                patient_id,
                name,
                age,
                gender,
                phone
            )

            messagebox.showinfo(
                "Success",
                "Patient added successfully."
            )

            # Clear fields
            self.patient_id_var.set("")
            self.patient_name_var.set("")
            self.age_var.set("")
            self.gender_var.set("")
            self.phone_var.set("")

            self.load_patient_list()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # ========================================================
    # LOAD PATIENT LIST
    # ========================================================

    def load_patient_list(self):

        if not hasattr(
            self,
            "patient_tree"
        ):
            return

        for item in self.patient_tree.get_children():

            self.patient_tree.delete(item)

        try:

            patients = get_all_patients()

            for patient in patients:

                self.patient_tree.insert(
                    "",
                    "end",
                    values=(
                        patient.get("patient_id", ""),
                        patient.get("patient_name", ""),
                        patient.get("age", ""),
                        patient.get("gender", ""),
                        patient.get("phone", "")
                    )
                )

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Unable to load patients.\n\n{e}"
            )

    # ========================================================
    # EXERCISE SELECTION
    # ========================================================

    def open_exercise_selection(self):

        try:

            exercise_window = tk.Toplevel(
                self.root
            )

            exercise_window.title(
                "Exercise Selection"
            )

            exercise_window.geometry(
                "900x650"
            )

            exercise_window.minsize(
                800,
                600
            )

            exercise_window.configure(
                bg=BG_COLOR
            )

            exercise_window.transient(
                self.root
            )

            ExerciseSelection(
                exercise_window
            )

        except Exception as e:

            messagebox.showerror(
                "Exercise Selection Error",
                f"Unable to open Exercise Selection.\n\n{e}"
            )

    # ========================================================
    # PROGRESS MONITORING
    # ========================================================

    def open_progress_monitoring(self):

        try:

            open_progress_monitoring(
                self.root
            )

        except Exception as e:

            messagebox.showerror(
                "Progress Monitoring Error",
                f"Unable to open Progress Monitoring.\n\n{e}"
            )

    # ========================================================
    # EXIT
    # ========================================================

    def exit_application(self):

        answer = messagebox.askyesno(
            "Exit",
            "Are you sure you want to exit?"
        )

        if answer:

            self.root.destroy()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = PhysiotherapySystem(
        root
    )

    root.mainloop()