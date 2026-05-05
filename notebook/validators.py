import re
from datetime import datetime
from typing import List, Dict, Any, Union

class NoteValidator:
    """Класс для валидации данных заметок."""

    @staticmethod
    def validate_title(title: str) -> str:
        if not isinstance(title, str):
            raise TypeError("Заголовок должен быть строкой.")
        title = title.strip()
        if not title:
            raise ValueError("Заголовок не может быть пустым.")
        if len(title) > 200:
            raise ValueError("Заголовок не может превышать 200 символов.")
        return title

    @staticmethod
    def validate_tags(tags: List[str]) -> List[str]:
        if not isinstance(tags, list):
            raise TypeError("Теги должны быть списком строк.")
        
        processed_tags = []
        for tag in tags:
            if not isinstance(tag, str):
                raise TypeError(f"Тег '{tag}' должен быть строкой.")
            tag = tag.strip().lower()
            if not tag:
                continue
            if not re.match(r"^[a-zA-Z0-9а-яА-Я_-]+$", tag):
                raise ValueError(f"Тег '{tag}' содержит недопустимые символы.")
            if tag not in processed_tags:
                processed_tags.append(tag)
        
        if len(processed_tags) > 20:
            raise ValueError("Нельзя добавить более 20 тегов.")
        return processed_tags

    @staticmethod
    def validate_date(date_val: Union[datetime, str]) -> datetime:
        if isinstance(date_val, datetime):
            return date_val
        if isinstance(date_val, str):
            try:
                return datetime.fromisoformat(date_val)
            except ValueError:
                try:
                    return datetime.strptime(date_val, "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    raise ValueError("Неверный формат даты. Используйте ISO формат или YYYY-MM-DD HH:MM:SS")
        raise TypeError("Дата должна быть объектом datetime или строкой.")

    @staticmethod
    def validate_text(text: str) -> str:
        if not isinstance(text, str):
            raise TypeError("Текст должен быть строкой.")
        if len(text) > 10000:
            raise ValueError("Текст не может превышать 10000 символов.")
        return text

    @staticmethod
    def validate_duration(duration: Union[int, float]) -> float:
        try:
            val = float(duration)
        except (ValueError, TypeError):
            raise TypeError("Длительность должна быть числом.")
        if val < 0:
            raise ValueError("Длительность не может быть отрицательной.")
        if val > 86400: # 24 часа
            raise ValueError("Длительность не может превышать 24 часа.")
        return val

    @staticmethod
    def validate_checklist_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not isinstance(items, list):
            raise TypeError("Пункты чеклиста должны быть списком.")
        
        if len(items) > 100:
            raise ValueError("Чеклист не может содержать более 100 пунктов.")
            
        validated = []
        for item in items:
            if not isinstance(item, dict):
                raise TypeError("Каждый пункт чеклиста должен быть словарем.")
            
            text = item.get("text", "")
            if not isinstance(text, str) or not text.strip():
                raise ValueError("Текст пункта чеклиста не может быть пустым.")
            
            validated.append({
                "text": text.strip(),
                "done": bool(item.get("done", False))
            })
        return validated
