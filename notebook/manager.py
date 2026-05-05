from typing import List, Dict, Any, Optional
from .models import Note, TextNote, VoiceNote, ChecklistNote, note_factory
from .storage import JSONStorage
from .undo_stack import UndoStack, Command

class AddNoteCommand(Command):
    def __init__(self, manager: 'NoteManager', note: Note):
        self.manager = manager
        self.note = note

    def execute(self):
        self.manager._notes.append(self.note)

    def undo(self):
        self.manager._notes = [n for n in self.manager._notes if n.id != self.note.id]

    @property
    def description(self) -> str:
        return f"Добавление заметки: «{self.note.title}»"

class DeleteNoteCommand(Command):
    def __init__(self, manager: 'NoteManager', note: Note):
        self.manager = manager
        self.note = note

    def execute(self):
        self.manager._notes = [n for n in self.manager._notes if n.id != self.note.id]

    def undo(self):
        self.manager._notes.append(self.note)

    @property
    def description(self) -> str:
        return f"Удаление заметки: «{self.note.title}»"

class UpdateNoteCommand(Command):
    def __init__(self, manager: 'NoteManager', old_note: Note, new_note: Note):
        self.manager = manager
        self.old_note = old_note
        self.new_note = new_note

    def execute(self):
        for i, n in enumerate(self.manager._notes):
            if n.id == self.old_note.id:
                self.manager._notes[i] = self.new_note
                break

    def undo(self):
        for i, n in enumerate(self.manager._notes):
            if n.id == self.new_note.id:
                self.manager._notes[i] = self.old_note
                break

    @property
    def description(self) -> str:
        return f"Обновление заметки: «{self.old_note.title}»"

class NoteManager:
    """Класс-фасад для управления заметками."""
    
    def __init__(self, storage_path: str = "notes.json"):
        self.storage = JSONStorage(storage_path)
        self.undo_stack = UndoStack()
        self._notes: List[Note] = []
        self.load()

    def add_note(self, note: Note):
        command = AddNoteCommand(self, note)
        command.execute()
        self.undo_stack.push(command)
        self.save()

    def delete_note(self, note_id: str) -> bool:
        note = self.get_note(note_id)
        if note:
            command = DeleteNoteCommand(self, note)
            command.execute()
            self.undo_stack.push(command)
            self.save()
            return True
        return False

    def update_note(self, note_id: str, **kwargs) -> bool:
        old_note = self.get_note(note_id)
        if not old_note:
            return False
        
        # Создаем копию данных для обновления
        data = old_note.to_dict()
        # Обновляем поля (кроме id и type)
        for key, value in kwargs.items():
            if key not in ["id", "type"]:
                data[key] = value
        
        new_note = note_factory(data)
        command = UpdateNoteCommand(self, old_note, new_note)
        command.execute()
        self.undo_stack.push(command)
        self.save()
        return True

    def get_note(self, note_id: str) -> Optional[Note]:
        for note in self._notes:
            if note.id == note_id:
                return note
        return None

    def get_all_notes(self) -> List[Note]:
        return self._notes

    def save(self):
        data = [note.to_dict() for note in self._notes]
        self.storage.save(data)

    def load(self):
        data = self.storage.load()
        self._notes = [note_factory(item) for item in data]

    def undo(self) -> Optional[str]:
        desc = self.undo_stack.undo()
        if desc:
            self.save()
        return desc

    def redo(self) -> Optional[str]:
        desc = self.undo_stack.redo()
        if desc:
            self.save()
        return desc
