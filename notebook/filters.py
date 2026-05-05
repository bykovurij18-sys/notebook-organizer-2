from datetime import date, datetime
from typing import List, Optional
from .models import Note

class NoteFilter:
    """Класс для фильтрации и сортировки заметок."""

    @staticmethod
    def by_tag(notes: List[Note], tag: str) -> List[Note]:
        tag = tag.lower().strip()
        return [n for n in notes if tag in n.tags]

    @staticmethod
    def by_date(notes: List[Note], target_date: date) -> List[Note]:
        return [n for n in notes if n.date.date() == target_date]

    @staticmethod
    def by_date_range(notes: List[Note], start: date, end: date) -> List[Note]:
        return [n for n in notes if start <= n.date.date() <= end]

    @staticmethod
    def by_type(notes: List[Note], note_type: str) -> List[Note]:
        return [n for n in notes if n.note_type == note_type.lower()]

    @staticmethod
    def by_title(notes: List[Note], query: str) -> List[Note]:
        query = query.lower().strip()
        return [n for n in notes if query in n.title.lower()]

    @staticmethod
    def sort_by_date(notes: List[Note], descending: bool = True) -> List[Note]:
        return sorted(notes, key=lambda n: n.date, reverse=descending)

    @staticmethod
    def sort_by_title(notes: List[Note]) -> List[Note]:
        return sorted(notes, key=lambda n: n.title.lower())
