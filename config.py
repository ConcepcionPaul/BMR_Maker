# cosmetics_bmr/config.py
import os
import json

class Config:
    def __init__(self):
        self.app_dir = os.path.dirname(os.path.abspath(__file__))
        self.config_file = os.path.join(self.app_dir, "config.json")
        
        # Initialize config
        self.data = self._load_config()
    
    def _load_config(self):
        default = {"excel_folder": "", "template_path": ""}
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file) as f:
                    return json.load(f)
            
            with open(self.config_file, "w") as f:
                json.dump(default, f, indent=4)
            return default
        except Exception as e:
            print(f"Config error: {e}")
            return default
    
    def save(self):
        try:
            with open(self.config_file, "w") as f:
                json.dump(self.data, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    @property
    def excel_folder(self):
        return self.data.get("excel_folder", "")
    
    @property
    def template_path(self):
        return self.data.get("template_path", "")
