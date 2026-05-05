import json
import os
import shutil
from typing import List, Dict, Any

class JSONStorage:
    """Класс для сохранения и загрузки заметок в формате JSON."""
    
    def __init__(self, file_path: str):
        self.file_path = os.path.expanduser(file_path)
        self.backup_path = self.file_path + ".bak"
        
        # Создаем директорию, если она не существует
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

    def save(self, data: List[Dict[str, Any]]):
        """Сохраняет данные в JSON файл с созданием временного файла и бэкапа."""
        # Если основной файл существует, создаем бэкап
        if os.path.exists(self.file_path):
            shutil.copy2(self.file_path, self.backup_path)
            
        temp_path = self.file_path + ".tmp"
        try:
            with open(temp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            
            # Атомарная замена файла
            os.replace(temp_path, self.file_path)
        except Exception as e:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise IOError(f"Ошибка при сохранении файла: {e}")

    def load(self) -> List[Dict[str, Any]]:
        """Загружает данные из JSON файла."""
        if not os.path.exists(self.file_path):
            return []
            
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            # Если основной файл поврежден, пробуем загрузить бэкап
            if os.path.exists(self.backup_path):
                try:
                    with open(self.backup_path, 'r', encoding='utf-8') as f:
                        return json.load(f)
                except Exception:
                    pass
            return []
