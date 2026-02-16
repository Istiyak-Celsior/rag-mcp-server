from pathlib import Path
import os

from app.services.common.app_configuration import AppConfiguration

class PromptManager:
    def __init__(self, app_configuration: AppConfiguration):
        self.prompts = {}
        self.app_configuration = app_configuration
        # get application root folder path
        self.root = Path(__file__).resolve().parent.parent.parent.parent
        self.root = os.path.join(self.root, "assets", "prompts")

    def add_prompt(self, name, prompt):
        self.prompts[name] = prompt

    def get_prompt(self, section: str, prompt_name: str) -> str:
        file_path = os.path.join(self.root, section, f"{prompt_name}.txt")
        try:
            with open(file_path, "r") as f:
                return f.read()
        except FileNotFoundError:
            raise ValueError(f"Prompt file not found: {file_path}")

    def build_prompt(self, name, user_input=None):
        base_prompt = self.get_prompt(name)
        if user_input:
            return f"{base_prompt}\nUser input: {user_input}"
        return base_prompt
    
    def build_single_input(self, instruction, prompt) -> str:
        return f"""
            System Instructions:
            {instruction}

            User Prompt:
            {prompt}
        """
    
    def validation_check_input(self, instruction, prompt, check_instruction) -> str:
        return f"""
            System Instructions:
            {instruction}

            User Prompt:
            {prompt}

            Validation Check Instruction:
            {instruction}
        """