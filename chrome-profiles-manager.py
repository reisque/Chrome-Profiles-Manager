import shutil
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

BASE_PROFILE_DIR = Path("chrome_profiles")
START_URL = "https://www.google.com/"
APP_TITLE = "Chrome Profile Manager"

WINDOWS_RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}
WINDOWS_INVALID_CHARS = set('<>:"/\\|?*')


def find_chrome_path() -> str | None:
    """Return the first valid Chrome executable path found on the system."""
    candidates: list[str] = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        str(Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe"),
    ]

    for candidate in candidates:
        if Path(candidate).exists():
            return candidate

    return shutil.which("chrome") or shutil.which("chrome.exe")


def get_existing_profiles(base_dir: Path) -> list[Path]:
    """Return all existing profile directories sorted by name."""
    return sorted(
        [path for path in base_dir.iterdir() if path.is_dir()],
        key=lambda path: path.name.lower(),
    )


def is_valid_profile_name(name: str) -> tuple[bool, str]:
    """Validate a Windows folder name for profile creation."""
    cleaned_name = name.strip()

    if not cleaned_name:
        return False, "Profile name cannot be empty."

    if any(char in WINDOWS_INVALID_CHARS for char in cleaned_name):
        return False, 'Profile name contains invalid characters: <>:"/\\|?*'

    if cleaned_name.endswith((" ", ".")):
        return False, "Profile name cannot end with a space or a dot."

    if cleaned_name.upper() in WINDOWS_RESERVED_NAMES:
        return False, "Profile name uses a reserved Windows name."

    return True, ""


def launch_chrome(chrome_path: str, profile_dir: Path) -> None:
    """Start Chrome using the selected profile directory."""
    args: list[str] = [
        chrome_path,
        f"--user-data-dir={profile_dir.resolve()}",
        "--no-first-run",
        "--new-window",
        START_URL,
    ]
    subprocess.Popen(args)


class ChromeProfileManagerApp:
    """Desktop GUI to manage isolated Chrome profiles."""

    def __init__(self, root: tk.Tk, chrome_path: str) -> None:
        self.root = root
        self.chrome_path = chrome_path
        self.base_dir = BASE_PROFILE_DIR

        self.root.title(APP_TITLE)
        self.root.geometry("900x620")
        self.root.minsize(820, 560)
        self.root.configure(bg="#0f172a")

        self.style = ttk.Style()
        self._configure_styles()

        self.container = ttk.Frame(self.root, style="App.TFrame", padding=24)
        self.container.pack(fill="both", expand=True)

        self.current_view: ttk.Frame | None = None

        self.show_main_menu()

    def _configure_styles(self) -> None:
        """Configure ttk styles for a modern dark UI."""
        self.style.theme_use("clam")

        self.style.configure("App.TFrame", background="#0f172a")
        self.style.configure("Card.TFrame", background="#111827")
        self.style.configure("Section.TFrame", background="#111827")
        self.style.configure(
            "Title.TLabel",
            background="#0f172a",
            foreground="#f8fafc",
            font=("Segoe UI Semibold", 24),
        )
        self.style.configure(
            "Subtitle.TLabel",
            background="#0f172a",
            foreground="#94a3b8",
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "CardTitle.TLabel",
            background="#111827",
            foreground="#e2e8f0",
            font=("Segoe UI Semibold", 14),
        )
        self.style.configure(
            "CardBody.TLabel",
            background="#111827",
            foreground="#cbd5e1",
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "InfoLabel.TLabel",
            background="#111827",
            foreground="#93c5fd",
            font=("Segoe UI Semibold", 10),
        )
        self.style.configure(
            "Status.TLabel",
            background="#0f172a",
            foreground="#cbd5e1",
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "Primary.TButton",
            font=("Segoe UI Semibold", 10),
            padding=(16, 10),
        )
        self.style.map(
            "Primary.TButton",
            background=[
                ("active", "#2563eb"),
                ("!disabled", "#1d4ed8"),
            ],
            foreground=[("!disabled", "#ffffff")],
            bordercolor=[("!disabled", "#1d4ed8")],
            lightcolor=[("!disabled", "#1d4ed8")],
            darkcolor=[("!disabled", "#1d4ed8")],
        )
        self.style.configure(
            "Secondary.TButton",
            font=("Segoe UI", 10),
            padding=(14, 10),
        )
        self.style.map(
            "Secondary.TButton",
            background=[
                ("active", "#334155"),
                ("!disabled", "#1e293b"),
            ],
            foreground=[("!disabled", "#e2e8f0")],
            bordercolor=[("!disabled", "#334155")],
            lightcolor=[("!disabled", "#334155")],
            darkcolor=[("!disabled", "#334155")],
        )
        self.style.configure(
            "Accent.TButton",
            font=("Segoe UI Semibold", 10),
            padding=(16, 10),
        )
        self.style.map(
            "Accent.TButton",
            background=[
                ("active", "#059669"),
                ("!disabled", "#047857"),
            ],
            foreground=[("!disabled", "#ffffff")],
            bordercolor=[("!disabled", "#047857")],
            lightcolor=[("!disabled", "#047857")],
            darkcolor=[("!disabled", "#047857")],
        )
        self.style.configure(
            "App.TEntry",
            fieldbackground="#0b1220",
            background="#0b1220",
            foreground="#f8fafc",
            bordercolor="#334155",
            insertcolor="#f8fafc",
            padding=10,
        )

    def clear_view(self) -> None:
        """Destroy the current view before rendering the next one."""
        if self.current_view is not None:
            self.current_view.destroy()

    def set_view(self, frame: ttk.Frame) -> None:
        """Replace the current screen content."""
        self.clear_view()
        self.current_view = frame
        self.current_view.pack(fill="both", expand=True)

    def build_header(self, parent: ttk.Frame, subtitle: str) -> None:
        """Render the shared page header."""
        ttk.Label(parent, text=APP_TITLE, style="Title.TLabel").pack(anchor="w")
        ttk.Label(parent, text=subtitle, style="Subtitle.TLabel").pack(
            anchor="w",
            pady=(4, 20),
        )

    def build_info_card(self, parent: ttk.Frame) -> None:
        """Render application metadata card."""
        card = ttk.Frame(parent, style="Card.TFrame", padding=18)
        card.pack(fill="x", pady=(0, 20))

        ttk.Label(card, text="Environment", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(
            card,
            text=f"Storage: {self.base_dir.resolve()}",
            style="CardBody.TLabel",
            wraplength=820,
            justify="left",
        ).pack(anchor="w", pady=(12, 4))
        ttk.Label(
            card,
            text=f"Profiles: {len(get_existing_profiles(self.base_dir))}",
            style="CardBody.TLabel",
        ).pack(anchor="w")

    def show_main_menu(self) -> None:
        """Render the main menu screen."""
        frame = ttk.Frame(self.container, style="App.TFrame")
        self.set_view(frame)

        self.build_header(
            frame,
            "Create or open isolated Chrome profiles without terminal clutter.",
        )
        self.build_info_card(frame)

        card = ttk.Frame(frame, style="Card.TFrame", padding=24)
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="Main Menu", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(
            card,
            text="Choose the next action.",
            style="CardBody.TLabel",
        ).pack(anchor="w", pady=(8, 20))

        button_area = ttk.Frame(card, style="Card.TFrame")
        button_area.pack(fill="x")

        ttk.Button(
            button_area,
            text="Use an Existing Profile",
            style="Primary.TButton",
            command=self.show_existing_profiles,
        ).pack(fill="x", pady=8)

        ttk.Button(
            button_area,
            text="Create a New Profile",
            style="Accent.TButton",
            command=self.show_create_profile,
        ).pack(fill="x", pady=8)

        ttk.Button(
            button_area,
            text="Exit",
            style="Secondary.TButton",
            command=self.root.destroy,
        ).pack(fill="x", pady=8)

    def show_existing_profiles(self) -> None:
        """Render the existing profiles screen."""
        frame = ttk.Frame(self.container, style="App.TFrame")
        self.set_view(frame)

        self.build_header(frame, "Select one profile to launch.")
        self.build_info_card(frame)

        card = ttk.Frame(frame, style="Card.TFrame", padding=24)
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="Available Profiles", style="CardTitle.TLabel").pack(
            anchor="w"
        )

        profiles = get_existing_profiles(self.base_dir)
        if not profiles:
            ttk.Label(
                card,
                text="No existing profiles were found.",
                style="CardBody.TLabel",
            ).pack(anchor="w", pady=(12, 20))

            actions = ttk.Frame(card, style="Card.TFrame")
            actions.pack(fill="x", pady=(8, 0))

            ttk.Button(
                actions,
                text="Create a New Profile",
                style="Accent.TButton",
                command=self.show_create_profile,
            ).pack(side="left")

            ttk.Button(
                actions,
                text="Back to Main Menu",
                style="Secondary.TButton",
                command=self.show_main_menu,
            ).pack(side="right")
            return

        list_frame = ttk.Frame(card, style="Section.TFrame")
        list_frame.pack(fill="both", expand=True, pady=(14, 18))

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        self.profile_listbox = tk.Listbox(
            list_frame,
            bg="#0b1220",
            fg="#f8fafc",
            selectbackground="#1d4ed8",
            selectforeground="#ffffff",
            relief="flat",
            highlightthickness=1,
            highlightbackground="#334155",
            highlightcolor="#60a5fa",
            activestyle="none",
            font=("Segoe UI", 11),
            yscrollcommand=scrollbar.set,
        )
        self.profile_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.profile_listbox.yview)

        for index, profile in enumerate(profiles, start=1):
            self.profile_listbox.insert("end", f"{index} - {profile.name}")

        self.profile_listbox.selection_set(0)
        self.profile_listbox.bind("<Double-Button-1>", lambda _event: self.open_selected_profile())

        actions = ttk.Frame(card, style="Card.TFrame")
        actions.pack(fill="x")

        ttk.Button(
            actions,
            text="Open Selected Profile",
            style="Primary.TButton",
            command=self.open_selected_profile,
        ).pack(side="left")

        ttk.Button(
            actions,
            text="Back to Main Menu",
            style="Secondary.TButton",
            command=self.show_main_menu,
        ).pack(side="right")

    def open_selected_profile(self) -> None:
        """Launch Chrome with the selected existing profile."""
        selection = self.profile_listbox.curselection()
        if not selection:
            messagebox.showwarning(APP_TITLE, "Select a profile first.")
            return

        profiles = get_existing_profiles(self.base_dir)
        selected_profile = profiles[selection[0]]
        launch_chrome(self.chrome_path, selected_profile)

        messagebox.showinfo(
            APP_TITLE,
            f'Chrome started with profile "{selected_profile.name}".',
        )

    def show_create_profile(self) -> None:
        """Render the create profile screen."""
        frame = ttk.Frame(self.container, style="App.TFrame")
        self.set_view(frame)

        self.build_header(frame, "Create a new isolated folder for Chrome.")
        self.build_info_card(frame)

        card = ttk.Frame(frame, style="Card.TFrame", padding=24)
        card.pack(fill="both", expand=True)

        ttk.Label(card, text="Create Profile", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(
            card,
            text="Type the profile folder name.",
            style="CardBody.TLabel",
        ).pack(anchor="w", pady=(8, 16))

        ttk.Label(card, text="Profile Name", style="InfoLabel.TLabel").pack(anchor="w")

        self.profile_name_var = tk.StringVar()
        entry = ttk.Entry(
            card,
            textvariable=self.profile_name_var,
            style="App.TEntry",
            width=42,
        )
        entry.pack(anchor="w", fill="x", pady=(8, 18))
        entry.focus_set()
        entry.bind("<Return>", lambda _event: self.create_profile())

        self.create_status_var = tk.StringVar(value="")
        ttk.Label(
            card,
            textvariable=self.create_status_var,
            style="Status.TLabel",
            wraplength=820,
            justify="left",
        ).pack(anchor="w", pady=(0, 18))

        actions = ttk.Frame(card, style="Card.TFrame")
        actions.pack(fill="x")

        ttk.Button(
            actions,
            text="Create and Launch",
            style="Accent.TButton",
            command=self.create_profile,
        ).pack(side="left")

        ttk.Button(
            actions,
            text="Back to Main Menu",
            style="Secondary.TButton",
            command=self.show_main_menu,
        ).pack(side="right")

    def create_profile(self) -> None:
        """Validate, create, and launch a new profile."""
        profile_name = self.profile_name_var.get().strip()
        is_valid, error_message = is_valid_profile_name(profile_name)

        if not is_valid:
            self.create_status_var.set(error_message)
            return

        profile_dir = self.base_dir / profile_name
        if profile_dir.exists():
            self.create_status_var.set("A profile with this name already exists.")
            return

        profile_dir.mkdir(parents=True, exist_ok=False)
        launch_chrome(self.chrome_path, profile_dir)

        messagebox.showinfo(
            APP_TITLE,
            f'Profile "{profile_name}" created and launched successfully.',
        )
        self.show_main_menu()


def main() -> int:
    """Application entry point."""
    BASE_PROFILE_DIR.mkdir(exist_ok=True)

    chrome_path = find_chrome_path()
    if chrome_path is None:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            APP_TITLE,
            "Google Chrome was not found on this computer.\n"
            "Install Google Chrome or update the executable path in the script.",
        )
        root.destroy()
        return 1

    root = tk.Tk()
    app = ChromeProfileManagerApp(root, chrome_path)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
