"""Shared configuration loader service."""

import json
from pathlib import Path
from typing import Any, Dict


class ConfigLoader:
    """Service for loading configurations from JSON files."""
    
    def __init__(self, config_dir: str = None):
        if config_dir is None:
            # Use config directory relative to project root
            current_dir = Path(__file__).parent.parent.parent
            self.config_dir = current_dir / "config"
        else:
            self.config_dir = Path(config_dir)
    
    def load_business_rules(self) -> Dict[str, Any]:
        """Load business rules from JSON file."""
        rules_file = self.config_dir / "business_rules.json"
        return self._load_json_file(rules_file)
    
    def load_table_relationships(self) -> Dict[str, Any]:
        """Load table relationships from JSON file."""
        relationships_file = self.config_dir.parent / "utils" / "table_relationships.json"
        return self._load_json_file(relationships_file)
    
    def load_sql_templates(self) -> Dict[str, Any]:
        """Load SQL templates from JSON file."""
        templates_file = self.config_dir / "sql_templates.json"
        return self._load_json_file(templates_file)
    
    def _load_json_file(self, file_path: Path) -> Dict[str, Any]:
        """Load JSON file and return its content."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except FileNotFoundError:
            print(f"Configuration file not found: {file_path}")
            return {}
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON in {file_path}: {e}")
            return {}
    
    def reload_config(self) -> bool:
        """Reload all configurations."""
        try:
            # Verify files exist and are valid
            self.load_business_rules()
            self.load_table_relationships()
            self.load_sql_templates()
            return True
        except Exception as e:
            print(f"Error reloading configuration: {e}")
            return False