import uuid
from datetime import datetime
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from .validators import NoteValidator

class Note(ABC):
    """Абстрактный базовый класс для всех типов заметок."""
    
    def __init__(self, title: str, tags: List[str] = None, 
                 date: Optional[datetime] = None, id: Optional[str] = None):
        self.id = id or str(uuid.uuid4())
        self._title = NoteValidator.validate_title(title)
        self._tags = NoteValidator.validate_tags(tags or [])
        self._date = NoteValidator.validate_date(date or datetime.now())

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str):
        self._title = NoteValidator.validate_title(value)

    @property
    def tags(self) -> List[str]:
        return self._tags

    @tags.setter
    def tags(self, value: List[str]):
        self._tags = NoteValidator.validate_tags(value)

    @property
    def date(self) -> datetime:
        return self._date

    @date.setter
    def date(self, value: datetime):
        self._date = NoteValidator.validate_date(value)

    @property
    @abstractmethod
    def note_type(self) -> str:
        pass

    @abstractmethod
    def preview(self) -> str:
        """Краткое превью содержимого заметки."""
        pass

    def to_dict(self) -> Dict[str, Any]:
        """Сериализация в словарь."""
        return {
            "id": self.id,
            "type": self.note_type,
            "title": self.title,
            "tags": self.tags,
            "date": self.date.isoformat()
        }

    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Note':
        """Десериализация из словаря."""
        pass

class TextNote(Note):
    """Обычная текстовая заметка."""
    
    def __init__(self, title: str, text: str = "", **kwargs):
        super().__init__(title, **kwargs)
        self._text = NoteValidator.validate_text(text)

    @property
    def text(self) -> str:
        return self._text

    @text.setter
    def text(self, value: str):
        self._text = NoteValidator.validate_text(value)

    @property
    def note_type(self) -> str:
        return "text"

    def preview(self) -> str:
        clean_text = self.text.replace('\n', ' ')
        return clean_text[:50] + "..." if len(clean_text) > 50 else clean_text

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data["text"] = self.text
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TextNote':
        return cls(
            id=data.get("id"),
            title=data["title"],
            text=data.get("text", ""),
            tags=data.get("tags", []),
            date=datetime.fromisoformat(data["date"])
        )

class VoiceNote(Note):
    """Голосовая заметка (метаданные)."""
    
    def __init__(self, title: str, duration: float = 0.0, transcription: str = "", **kwargs):
        super().__init__(title, **kwargs)
        self._duration = NoteValidator.validate_duration(duration)
        self._transcription = NoteValidator.validate_text(transcription)

    @property
    def duration(self) -> float:
        return self._duration

    @duration.setter
    def duration(self, value: float):
        self._duration = NoteValidator.validate_duration(value)

    @property
    def transcription(self) -> str:
        return self._transcription

    @transcription.setter
    def transcription(self, value: str):
        self._transcription = NoteValidator.validate_text(value)

    @property
    def note_type(self) -> str:
        return "voice"

    def preview(self) -> str:
        mins, secs = divmod(int(self.duration), 60)
        return f"🎤 [{mins:02d}:{secs:02d}] {self.transcription[:40]}..."

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            "duration": self.duration,
            "transcription": self.transcription
        })
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VoiceNote':
        return cls(
            id=data.get("id"),
            title=data["title"],
            duration=data.get("duration", 0.0),
            transcription=data.get("transcription", ""),
            tags=data.get("tags", []),
            date=datetime.fromisoformat(data["date"])
        )

class ChecklistNote(Note):
    """Заметка-чеклист."""
    
    def __init__(self, title: str, items: List[Dict[str, Any]] = None, **kwargs):
        super().__init__(title, **kwargs)
        self._items = NoteValidator.validate_checklist_items(items or [])

    @property
    def items(self) -> List[Dict[str, Any]]:
        return self._items

    @items.setter
    def items(self, value: List[Dict[str, Any]]):
        self._items = NoteValidator.validate_checklist_items(value)

    @property
    def note_type(self) -> str:
        return "checklist"

    def preview(self) -> str:
        total = len(self.items)
        done = sum(1 for item in self.items if item.get("done"))
        return f"☑️ {done}/{total} пунктов выполнено"

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data["items"] = self.items
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChecklistNote':
        return cls(
            id=data.get("id"),
            title=data["title"],
            items=data.get("items", []),
            tags=data.get("tags", []),
            date=datetime.fromisoformat(data["date"])
        )

def note_factory(data: Dict[str, Any]) -> Note:
    """Фабрика для создания объектов заметок из словаря."""
    ntype = data.get("type", "text")
    if ntype == "text":
        return TextNote.from_dict(data)
    elif ntype == "voice":
        return VoiceNote.from_dict(data)
    elif ntype == "checklist":
        return ChecklistNote.from_dict(data)
    else:
        raise ValueError(f"Неизвестный тип заметки: {ntype}")
