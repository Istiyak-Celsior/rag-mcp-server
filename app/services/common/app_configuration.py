from app.models.app_config import AppConfig
from pathlib import Path
import os


class AppConfiguration:
    def __init__(self):
        self.config_file = "application.yml"
        self.root = Path(__file__).resolve().parent.parent.parent.parent
        self.config = self.load_config()

    def load_config(self):
        file_path = os.path.join(self.root, "assets", "application.yml")
        print(f"Loading application file from path: {file_path}")

        # Load application.yml configuration
        self.config = AppConfig.from_yaml(file_path) 
        print(f"Application configuration loaded successfully")

    def get(self, key: str, default=None):
        return self.config.get(key, default)
    
    def get_collection(self):
        return self.config