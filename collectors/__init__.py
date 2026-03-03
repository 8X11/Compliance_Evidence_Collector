import os
import importlib
from typing import Dict, Any

COLLECTORS = {}

def register_collector(name: str, module):
    COLLECTORS[name] = module

def get_available_collectors() -> Dict[str, Any]:
    return COLLECTORS.copy()

def auto_register_collectors():
    current_dir = os.path.dirname(__file__)
    
    for file in os.listdir(current_dir):
        if (file.endswith('.py') and 
            file != '__init__.py' and 
            not file.startswith('__') and 
            not (file.endswith('.pyc') or file == '__pycache__')):
            
            module_name = file[:-3]
            try:
                module = importlib.import_module(f'.{module_name}', package=__name__)
                register_collector(module_name, module)
            except Exception as e:
                pass

DEFAULT_COLLECTORS = {
    'database': 'database_backup',
    'backup': 'database_backup', 
    'access': 'access_logs',
    'security': 'access_logs',
    'authentication': 'access_logs',
    'audit': 'access_logs'
}

def get_default_collector(control_description: str) -> str:
    description_lower = control_description.lower()
    
    for keyword, collector in DEFAULT_COLLECTORS.items():
        if keyword in description_lower:
            return collector
    
    return 'database_backup'

__all__ = [
    'COLLECTORS',
    'register_collector', 
    'get_available_collectors',
    'auto_register_collectors',
    'get_default_collector',
    'DEFAULT_COLLECTORS'
]

auto_register_collectors()
