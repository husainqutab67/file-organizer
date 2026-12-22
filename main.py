
import os
import tkinter as tk

from tkinter import ttk, filedialog, messagebox
from pathlib import Path

from core.file_operations import (
    get_category,
    get_file_hash,
    get_available_path,
    convert_image_to_png,
    move_file
)

from core.undo_manager import (
    record_operation,
    undo_last_operation
)


class FileManagementApp:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "File Management System"
        )

        self.root.geometry("1180x760")
        self.root.minsize(900, 600)

        self.selected_folder = None
        self.all_items = []
        self.search_text = tk.StringVar()

        self.create_interface()


    # =================================
    # INTERFACE
    # =================================

    def create_interface(self):

        style = ttk.Style()
        style.theme_use("clam")

        colors = {
            "background": "#F4F7FB",
            "sidebar": "#172033",
            "sidebar_hover": "#24324A",
            "card": "#FFFFFF",
            "text": "#1D2939",
            "muted": "#667085",
            "border": "#DDE4EC",
            "accent": "#5B67F1",
            "accent_dark": "#4652D8",
        }
        self.colors = colors
        self.root.configure(bg=colors["background"])

        style.configure(".", background=colors["background"], foreground=colors["text"],
                        font=("Segoe UI", 10))
        style.configure("Sidebar.TFrame", background=colors["sidebar"])
        style.configure("Brand.TLabel", background=colors["sidebar"], foreground="#FFFFFF",
                        font=("Segoe UI", 15, "bold"))
        style.configure("SidebarSection.TLabel", background=colors["sidebar"],
                        foreground="#98A2B3", font=("Segoe UI", 8, "bold"))
        style.configure("Sidebar.TButton", background=colors["sidebar_hover"], foreground="#FFFFFF",
                        borderwidth=0, focusthickness=0, font=("Segoe UI", 10))
        style.map("Sidebar.TButton",
                  background=[("active", colors["accent"]), ("pressed", colors["accent_dark"])])
        style.configure("Accent.TButton", background=colors["accent"], foreground="#FFFFFF",
                        borderwidth=0, focusthickness=0, padding=(14, 9),
                        font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton",
                  background=[("active", colors["accent_dark"]), ("pressed", "#3541C1")])
        style.configure("Card.TFrame", background=colors["card"])
        style.configure("CardTitle.TLabel", background=colors["card"], foreground=colors["muted"],
                        font=("Segoe UI", 9))
        style.configure("CardValue.TLabel", background=colors["card"], foreground=colors["text"],
                        font=("Segoe UI", 19, "bold"))
        style.configure("Heading.TLabel", background=colors["background"],
                        foreground=colors["text"], font=("Segoe UI", 20, "bold"))
        style.configure("Subheading.TLabel", background=colors["background"],
                        foreground=colors["muted"], font=("Segoe UI", 10))
        style.configure("Status.TLabel", background=colors["background"],
                        foreground=colors["muted"], font=("Segoe UI", 9))
        style.configure("Treeview", background="#FFFFFF", foreground=colors["text"],
                        fieldbackground="#FFFFFF", borderwidth=0, rowheight=34,
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#F8FAFC", foreground=colors["muted"],
                        borderwidth=0, relief="flat", font=("Segoe UI", 9, "bold"))
        style.map("Treeview",
                  background=[("selected", "#E9ECFF")],
                  foreground=[("selected", "#3039A3")])

        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        sidebar = ttk.Frame(self.root, style="Sidebar.TFrame", width=220)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        brand = ttk.Frame(sidebar, style="Sidebar.TFrame")
        brand.pack(fill="x", padx=20, pady=(24, 26))
        ttk.Label(brand, text="FM", style="Brand.TLabel",
                  font=("Segoe UI", 15, "bold")).pack(side="left")
        ttk.Label(brand, text="  File Manager", style="Brand.TLabel").pack(side="left")

        ttk.Label(sidebar, text="WORKSPACE", style="SidebarSection.TLabel").pack(
            anchor="w", padx=20, pady=(0, 8))
        self.add_sidebar_button(sidebar, "Select Folder", self.select_folder)
        self.add_sidebar_button(sidebar, "Refresh", self.refresh)

        ttk.Label(sidebar, text="TOOLS", style="SidebarSection.TLabel").pack(
            anchor="w", padx=20, pady=(20, 8))
        self.add_sidebar_button(sidebar, "Organize Files", self.organize_files)
        self.add_sidebar_button(sidebar, "Rename Files", self.rename_files)
        self.add_sidebar_button(sidebar, "Convert Images", self.convert_images)
        self.add_sidebar_button(sidebar, "Find Duplicates", self.find_duplicates)

        ttk.Separator(sidebar).pack(fill="x", padx=20, pady=18)
        self.add_sidebar_button(sidebar, "Undo Last Action", self.undo)

        content = ttk.Frame(self.root)
        content.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        content.columnconfigure(0, weight=1)
        content.rowconfigure(3, weight=1)

        header = ttk.Frame(content)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="File overview", style="Heading.TLabel").grid(
            row=0, column=0, sticky="w")
        ttk.Label(header, text="Manage, organize and clean your files.",
                  style="Subheading.TLabel").grid(row=1, column=0, sticky="w", pady=(2, 0))

        select_button = ttk.Button(header, text="+  Select folder",
                                   style="Accent.TButton", command=self.select_folder)
        select_button.grid(row=0, column=1, rowspan=2, sticky="e")

        cards = ttk.Frame(content)
        cards.grid(row=1, column=0, sticky="ew", pady=(0, 18))
        cards.columnconfigure((0, 1, 2), weight=1)

        self.folder_label = self.create_card(cards, 0, "CURRENT FOLDER", "No folder selected")
        self.file_card_value = self.create_card(cards, 1, "FILES", "0")
        self.folder_card_value = self.create_card(cards, 2, "SUBFOLDERS", "0")

        toolbar = ttk.Frame(content)
        toolbar.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        toolbar.columnconfigure(0, weight=1)

        search_frame = tk.Frame(toolbar, bg="#FFFFFF", highlightbackground=colors["border"],
                                highlightthickness=1)
        search_frame.grid(row=0, column=0, sticky="ew")
        tk.Label(search_frame, text="  Search", bg="#FFFFFF",
                 fg=colors["muted"], font=("Segoe UI", 10)).pack(side="left", padx=(8, 2))
        search_entry = tk.Entry(search_frame, textvariable=self.search_text,
                                bg="#FFFFFF", fg=colors["text"], relief="flat",
                                insertbackground=colors["text"], font=("Segoe UI", 10))
        search_entry.pack(side="left", fill="x", expand=True, padx=(2, 10), pady=8)
        self.search_text.trace_add("write", lambda *_: self.filter_tree())

        refresh_button = ttk.Button(toolbar, text="Refresh", command=self.refresh)
        refresh_button.grid(row=0, column=1, padx=(10, 0))

        table_frame = tk.Frame(content, bg="#FFFFFF", highlightbackground=colors["border"],
                               highlightthickness=1)
        table_frame.grid(row=3, column=0, sticky="nsew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(table_frame, columns=("name", "type", "size"),
                                 show="headings")
        self.tree.heading("name", text="FILE NAME")
        self.tree.heading("type", text="CATEGORY")
        self.tree.heading("size", text="SIZE")
        self.tree.column("name", width=520, minwidth=220)
        self.tree.column("type", width=220, minwidth=130)
        self.tree.column("size", width=140, minwidth=100, anchor="e")
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.status = ttk.Label(content, text="Ready", style="Status.TLabel")
        self.status.grid(row=4, column=0, sticky="ew", pady=(8, 0))

    def add_sidebar_button(self, parent, text, command):
        button = ttk.Button(parent, text=text, style="Sidebar.TButton", command=command)
        button.pack(fill="x", padx=12, pady=3, ipady=7)

    def create_card(self, parent, column, title, initial_value):
        frame = tk.Frame(parent, bg="#FFFFFF", highlightbackground="#DDE4EC",
                          highlightthickness=1)
        frame.grid(row=0, column=column, sticky="ew", padx=(0, 10 if column < 2 else 0),
                   ipady=10)
        tk.Label(frame, text=title, bg="#FFFFFF", fg="#667085",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=16, pady=(10, 3))
        value = tk.Label(frame, text=initial_value, bg="#FFFFFF", fg="#1D2939",
                         font=("Segoe UI", 11, "bold"), anchor="w")
        value.pack(fill="x", padx=16, pady=(0, 12))
        return value

    def filter_tree(self):
        query = self.search_text.get().strip().lower()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for name, category, size in self.all_items:
            if not query or query in name.lower() or query in category.lower():
                self.tree.insert("", "end", values=(name, category, size))


    # =================================
    # SELECT FOLDER
    # =================================

    def select_folder(self):

        folder = filedialog.askdirectory()

        if not folder:
            return

        self.selected_folder = Path(folder)

        self.folder_label.config(
            text=str(self.selected_folder)
        )

        self.refresh()


    # =================================
    # REFRESH FILE LIST
    # =================================

    def refresh(self):

        if not self.selected_folder:
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        file_count = 0
        folder_count = 0
        self.all_items = []

        for item in self.selected_folder.iterdir():

            if item.name == ".fm_recovery":
                continue

            if item.is_dir():
                folder_count += 1
                continue

            if item.is_file():

                file_count += 1

                category = get_category(item)

                size = item.stat().st_size
                display_size = f"{size / 1024:.1f} KB"
                self.all_items.append((item.name, category, display_size))

        self.all_items.sort(key=lambda row: row[0].lower())
        self.filter_tree()
        self.file_card_value.config(text=str(file_count))
        self.folder_card_value.config(text=str(folder_count))

        self.status.config(
            text="Folder refreshed"
        )


    # =================================
    # ORGANIZE FILES
    # =================================

    def organize_files(self):

        if not self.selected_folder:
            messagebox.showwarning(
                "Warning",
                "Select a folder first."
            )
            return

        if not messagebox.askyesno(
            "Confirm",
            "Organize all files in this folder?"
        ):
            return

        count = 0

        for item in list(self.selected_folder.iterdir()):

            if not item.is_file():
                continue

            category = get_category(item)

            destination_folder = (
                self.selected_folder / category
            )

            destination = get_available_path(
                destination_folder,
                item.name
            )

            try:

                move_file(item, destination)

                record_operation(
                    item,
                    destination,
                    "organize"
                )

                count += 1

            except Exception as error:

                messagebox.showerror(
                    "File error",
                    str(error)
                )

        self.refresh()

        messagebox.showinfo(
            "Complete",
            f"Organized {count} files."
        )


    # =================================
    # RENAME FILES
    # =================================

    def rename_files(self):

        if not self.selected_folder:
            messagebox.showwarning(
                "Warning",
                "Select a folder first."
            )
            return

        files = sorted(
            [
                item
                for item in self.selected_folder.iterdir()
                if item.is_file()
            ],
            key=lambda item: item.name.lower()
        )

        if not files:
            messagebox.showinfo(
                "Rename",
                "No files to rename."
            )
            return

        if not messagebox.askyesno(
            "Confirm",
            "Rename all files sequentially from 0?"
        ):
            return

        # Temporary names avoid collisions
        temporary_files = []

        try:

            for index, item in enumerate(files):

                temporary = item.with_name(
                    f".fm_temp_{index}{item.suffix}"
                )

                if temporary.exists():
                    raise FileExistsError(temporary)

                item.rename(temporary)

                temporary_files.append(
                    (item, temporary)
                )

            completed = []

            for index, (original, temporary) in enumerate(
                temporary_files
            ):

                destination = get_available_path(
                    self.selected_folder,
                    f"{index}{original.suffix.lower()}"
                )

                temporary.rename(destination)

                completed.append(
                    (original, destination)
                )

                record_operation(
                    original,
                    destination,
                    "rename"
                )

            self.refresh()

            messagebox.showinfo(
                "Complete",
                f"Renamed {len(completed)} files."
            )

        except Exception as error:

            messagebox.showerror(
                "Rename error",
                str(error)
            )

            self.refresh()


    # =================================
    # CONVERT IMAGES
    # =================================

    def convert_images(self):

        if not self.selected_folder:
            messagebox.showwarning(
                "Warning",
                "Select a folder first."
            )
            return

        extensions = {
            ".jpg", ".jpeg", ".webp",
            ".bmp", ".tiff", ".png"
        }

        images = [
            item
            for item in self.selected_folder.iterdir()
            if item.is_file()
            and item.suffix.lower() in extensions
        ]

        if not images:
            messagebox.showinfo(
                "Convert",
                "No images found in this folder."
            )
            return

        if not messagebox.askyesno(
            "Confirm",
            "Convert all images to PNG?"
        ):
            return

        recovery_folder = (
            self.selected_folder / ".fm_recovery"
        )

        recovery_folder.mkdir(
            exist_ok=True
        )

        count = 0

        for index, image in enumerate(images):

            destination = get_available_path(
                self.selected_folder,
                f"{index}.png"
            )

            original_backup = (
                recovery_folder / image.name
            )

            if original_backup.exists():
                original_backup = get_available_path(
                    recovery_folder,
                    image.name
                )

            try:

                convert_image_to_png(
                    image,
                    destination
                )

                # Keep the original for undo
                move_file(
                    image,
                    original_backup
                )

                record_operation(
                    original_backup,
                    destination,
                    "convert"
                )

                count += 1

            except Exception as error:

                if destination.exists():
                    destination.unlink()

                messagebox.showerror(
                    "Conversion error",
                    f"{image.name}\n{error}"
                )

        self.refresh()

        messagebox.showinfo(
            "Complete",
            f"Converted {count} images to PNG."
        )


    # =================================
    # FIND DUPLICATES
    # =================================

    def find_duplicates(self):

        if not self.selected_folder:
            messagebox.showwarning(
                "Warning",
                "Select a folder first."
            )
            return

        hashes = {}

        duplicates = []

        for root, folders, filenames in os.walk(
            self.selected_folder
        ):

            folders[:] = [
                folder
                for folder in folders
                if folder != ".fm_recovery"
            ]

            for filename in filenames:

                path = Path(root) / filename

                try:

                    file_hash = get_file_hash(path)

                    if file_hash in hashes:

                        duplicates.append(
                            (path, hashes[file_hash])
                        )

                    else:

                        hashes[file_hash] = path

                except OSError:
                    continue

        if not duplicates:

            messagebox.showinfo(
                "Duplicates",
                "No duplicate files found."
            )

            return

        result = "\n".join(
            f"{duplicate.name} matches {original.name}"
            for duplicate, original in duplicates[:30]
        )

        if len(duplicates) > 30:
            result += "\n... more duplicates found."

        messagebox.showinfo(
            f"{len(duplicates)} duplicates found",
            result
        )


    # =================================
    # UNDO
    # =================================

    def undo(self):

        try:

            result = undo_last_operation()

            if result is None:

                messagebox.showinfo(
                    "Undo",
                    "There are no operations to undo."
                )

                return

            self.refresh()

            messagebox.showinfo(
                "Undo successful",
                (
                    "Reversed operation:\n"
                    f"{result['operation']}"
                )
            )

        except Exception as error:

            messagebox.showerror(
                "Undo failed",
                str(error)
            )


# =====================================
# START APPLICATION
# =====================================

if __name__ == "__main__":

    root = tk.Tk()

    app = FileManagementApp(root)

    root.mainloop()
