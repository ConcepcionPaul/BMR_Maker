# cosmetics_bmr/view.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class BMRHeaderForm:
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller
        self.client_var = tk.StringVar()
        self.product_var = tk.StringVar()
        self.clients = []
        
        self._setup_ui()
    
    def _levenshtein_distance(self, s1, s2):
        """Calculate Levenshtein distance between two strings"""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    def _setup_ui(self):
        self.root.title("BMR Generator")
        self.root.geometry("400x300")
        self.root.iconbitmap("icons/logo.ico")
        self.root.configure(bg="#d0f5d0")  # Light green window background

        # Style for ttk widgets
        style = ttk.Style()
        style.theme_use('default')
        style.configure("Green.TFrame", background="#d0f5d0")
        style.configure("Green.TLabelframe", background="#b2e6b2")
        style.configure("Green.TLabelframe.Label", background="#b2e6b2", foreground="#000000")
        style.configure("Green.TLabel", background="#d0f5d0", foreground="#000000")
        style.configure("Green.TButton", background="#a3d9a5", foreground="#000000")
        style.map("Green.TButton",
                  background=[('active', '#7fc97f')],
                  foreground=[('active', '#000000')])

        # Main frame
        main_frame = ttk.Frame(self.root, padding=20, style="Green.TFrame")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Template section
        ttk.Label(main_frame, text="Template:", style="Green.TLabel").grid(row=0, column=0, sticky=tk.W)
        self.template_label = ttk.Label(main_frame, text="No template selected", style="Green.TLabel")
        self.template_label.grid(row=0, column=1, sticky=tk.EW)
        ttk.Button(main_frame, text="Select", command=self.controller.select_template, style="Green.TButton").grid(row=0, column=2, padx=5)

        # Client folder section
        ttk.Label(main_frame, text="Client Folder:", style="Green.TLabel").grid(row=1, column=0, sticky=tk.W)
        self.folder_label = ttk.Label(main_frame, text="No folder selected", style="Green.TLabel")
        self.folder_label.grid(row=1, column=1, sticky=tk.EW)
        ttk.Button(main_frame, text="Select", command=self.controller.select_folder, style="Green.TButton").grid(row=1, column=2, padx=5)

        # Form fields
        form_frame = ttk.LabelFrame(main_frame, text="BMR Details", padding=10, style="Green.TLabelframe")
        form_frame.grid(row=2, column=0, columnspan=3, sticky=tk.EW, pady=10)

        # Client search field with dropdown
        ttk.Label(form_frame, text="Client:", style="Green.TLabel").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.client_entry = ttk.Entry(form_frame, foreground="#000000", background="#e6ffe6")
        self.client_entry.grid(row=0, column=1, sticky=tk.EW, pady=5)
        self.client_entry.bind('<KeyRelease>', self._on_client_typing)

        # Create a Toplevel window for the dropdown
        self.dropdown_window = tk.Toplevel(self.root)
        self.dropdown_window.withdraw()
        self.dropdown_window.overrideredirect(True)
        self.dropdown_window.wm_attributes("-topmost", True)
        self.dropdown_window.configure(bg="#d0f5d0")

        # Create the dropdown listbox inside this window
        self.client_dropdown = tk.Listbox(
            self.dropdown_window,
            height=5,
            exportselection=False,
            bg="#b2e6b2",
            fg="#000000",
            selectbackground="#7fc97f",
            selectforeground="#000000",
            highlightbackground="#a3d9a5",
            highlightcolor="#7fc97f"
        )
        self.client_dropdown.pack()

        # Modified dropdown bindings
        self.client_dropdown.bind('<<ListboxSelect>>', self._on_dropdown_select)
        self.client_dropdown.bind('<FocusOut>', lambda e: None)
        self.dropdown_window.bind('<FocusOut>', self._hide_dropdown_safely)

        # Add click-outside detection
        self.root.bind('<Button-1>', self._check_click_outside)

        # Keyboard navigation bindings
        self.client_entry.bind('<Down>', lambda e: self._focus_dropdown())
        self.client_dropdown.bind('<Up>', lambda e: self._handle_dropdown_nav(e))
        self.client_dropdown.bind('<Down>', lambda e: self._handle_dropdown_nav(e))
        self.client_dropdown.bind('<Return>', self._on_dropdown_select)

        # Product dropdown
        ttk.Label(form_frame, text="Product:", style="Green.TLabel").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.product_menu = ttk.OptionMenu(form_frame, self.product_var, "Select client first")
        self.product_menu.grid(row=1, column=1, sticky=tk.EW, pady=5)
        self.product_menu.configure(style="Green.TButton")

        # Generate button
        ttk.Button(main_frame, text="Generate BMR", command=self.controller.generate_bmr, style="Green.TButton").grid(row=3, column=0, columnspan=3, pady=10)

        # Make columns expand
        main_frame.columnconfigure(1, weight=1)
        form_frame.columnconfigure(1, weight=1)
    
    def _hide_dropdown_safely(self, event=None):
        """Hide dropdown only if focus moves to non-related widgets"""
        if not (event.widget in [self.client_entry, self.client_dropdown] or 
                event.widget.winfo_toplevel() == self.dropdown_window):
            self.dropdown_window.withdraw()
    
    def _check_click_outside(self, event):
        """Hide dropdown when clicking outside"""
        if (not self.client_entry.winfo_containing(event.x_root, event.y_root) and
            not self.dropdown_window.winfo_containing(event.x_root, event.y_root)):
            self.dropdown_window.withdraw()
    
    def _focus_dropdown(self):
        """Position and show the dropdown without stealing focus"""
        if self.client_dropdown.size() == 0:
            return
        
        x = self.client_entry.winfo_rootx()
        y = self.client_entry.winfo_rooty() + self.client_entry.winfo_height()
        
        self.dropdown_window.geometry(f"+{x}+{y}")
        self.dropdown_window.deiconify()
        self.client_dropdown.selection_set(0)
        return "break"
    
    def _handle_dropdown_nav(self, event):
        """Handle keyboard navigation in dropdown"""
        if not self.client_dropdown.curselection():
            return
        
        if event.keysym == 'Up' and self.client_dropdown.curselection()[0] == 0:
            self.client_entry.focus_set()
            return 'break'
        elif event.keysym == 'Down' and self.client_dropdown.curselection()[0] == len(self.clients)-1:
            return 'break'
    
    def _on_client_typing(self, event):
        """Handle typing in client search field"""
        if event.keysym in ('Up', 'Down', 'Left', 'Right', 'Return'):
            return

        current_text = self.client_entry.get()

        # If entry is empty, hide dropdown and return
        if not current_text:
            self.dropdown_window.withdraw()
            self.client_dropdown.delete(0, tk.END)
            self.controller.on_client_entry_change("")
            return "break"

        # Calculate matches using Levenshtein distance
        matches = []
        for client in self.clients:
            distance = self._levenshtein_distance(current_text.lower(), client.lower())
            if distance <= 3 or current_text.lower() in client.lower():
                matches.append((distance, client))

        matches.sort()
        filtered = [client for (distance, client) in matches[:5]]

        self.client_dropdown.delete(0, tk.END)
        for item in filtered:
            self.client_dropdown.insert(tk.END, item)

        if filtered:
            self._focus_dropdown()
        else:
            self.dropdown_window.withdraw()
            self.controller.on_client_entry_change(self.client_entry.get())
        return "break"
    
    def _on_dropdown_select(self, event=None):
        """Handle selection from dropdown"""
        if self.client_dropdown.curselection():
            selection = self.client_dropdown.get(self.client_dropdown.curselection())
            self.client_entry.delete(0, tk.END)
            self.client_entry.insert(0, selection)
            self.dropdown_window.withdraw()
            self.client_entry.focus_set()
            self.controller.on_client_entry_change(selection)
    
    def update_client_dropdown(self, clients):
        """Update the available clients list"""
        self.clients = clients
    
    def update_product_dropdown(self, products):
        """Update the product dropdown menu"""
        menu = self.product_menu['menu']
        menu.delete(0, tk.END)
        
        for product in products:
            menu.add_command(label=product, command=lambda p=product: self.product_var.set(p))
        self.product_var.set(products[0] if products else "No products found")
    
    def update_template_label(self, text):
        """Update the template label"""
        self.template_label.config(text=text)
    
    def update_folder_label(self, text):
        """Update the folder label"""
        self.folder_label.config(text=text)

    def get_form_data(self):
        """Get all form data as a dictionary"""
        return {
            "name": self.client_entry.get(),
            "product_name": self.product_var.get()
        }
    
    def show_error(self, message):
        """Show error message"""
        messagebox.showerror("Error", message)
    
    def show_success(self, message):
        """Show success message"""
        messagebox.showinfo("Success", message)