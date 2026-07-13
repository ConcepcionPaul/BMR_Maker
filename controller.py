# cosmetics_bmr/controller.py
import os
from tkinter import filedialog
from model import Client
from config import Config
from services import ExcelService, DocxService
from view import BMRHeaderForm

class BMRController:
    def __init__(self, root):
        self.root = root
        self.config = Config()
        self.excel = ExcelService()
        self.docx = DocxService()
        self.view = BMRHeaderForm(root, self)

        if self.config.template_path:
            self.view.update_template_label(os.path.basename(self.config.template_path))
        else:
            self.view.update_template_label("No template selected")

        if self.config.excel_folder:
            self._load_clients()
        
    def select_template(self):
        file = filedialog.askopenfilename(
            title="Select Template",
            filetypes=[("Word Documents", "*.docx")]
        )
        if file:
            if self._update_config(template_path=file):
                self.view.update_template_label(os.path.basename(file))
   
    def _load_clients(self):
        clients = self.excel.get_client_names(self.config.excel_folder)
        self.view.update_client_dropdown(clients)
        self.view.update_folder_label(self.config.excel_folder)
        
        if clients and clients[0] != "No clients found":
            self.view.client_var.trace_add('write', self._on_client_select)
    
    def on_client_entry_change(self, client_name):
        if client_name not in ["Select client folder first", "No clients found", ""]:
            excel_path = os.path.join(self.config.excel_folder, f"{client_name}.xlsx")
            if os.path.exists(excel_path):
                sheets = self.excel.get_sheet_names(excel_path)
                self.view.update_product_dropdown(sheets)
            else:
                self.view.update_product_dropdown(["No products found"])
        else:
            self.view.update_product_dropdown(["No products found"])

    def select_folder(self):
        folder = filedialog.askdirectory(
            title="Select Client Folder",
            initialdir=self.config.excel_folder or os.path.expanduser("~")
        )
        
        if folder and self._update_config(excel_folder=folder):
            self._load_clients()
    
    def _update_config(self, **kwargs):
        self.config.data.update(kwargs)
        return self.config.save()
    
    def _on_client_select(self, *args):
        client = self.view.client_var.get()
        if client not in ["Select client folder first", "No clients found"]:
            excel_path = os.path.join(self.config.excel_folder, f"{client}.xlsx")
            if os.path.exists(excel_path):
                sheets = self.excel.get_sheet_names(excel_path)
                self.view.update_product_dropdown(sheets)
    
    def generate_bmr(self):
        if not self.config.template_path:
            self.view.show_error("Please select a template first!")
            return

        data = self.view.get_form_data()
        if not data["name"] or not data["product_name"]:
            self.view.show_error("Client and Product fields are required!")
            return

        client = Client(**data)

        materials = self.excel.get_raw_materials(
            os.path.join(self.config.excel_folder, f"{client.name}.xlsx"),
            client.product_name
        )

        procedures = self.excel.get_procedure(
            os.path.join(self.config.excel_folder, f"{client.name}.xlsx"),
            client.product_name
        )

        save_path = filedialog.asksaveasfilename(
            title="Save BMR",
            defaultextension=".docx",
            filetypes=[("Word Documents", "*.docx")]
        )

        if save_path and self.docx.generate(
            self.config.template_path,
            save_path,
            client,
            materials or [],
            procedures or []
        ):
            self.view.show_success(f"BMR saved successfully at:\n{save_path}")