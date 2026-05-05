import os
import pytest
from datetime import datetime
from notebook.models import TextNote, VoiceNote, ChecklistNote
from notebook.manager import NoteManager
from notebook.filters import NoteFilter

@pytest.fixture
def manager(tmp_path):
    storage_path = tmp_path / "test_notes.json"
    return NoteManager(str(storage_path))

def test_crud_operations(manager):
    # Create
    note = TextNote(title="Тест", text="Содержимое", tags=["работа"])
    manager.add_note(note)
    assert len(manager.get_all_notes()) == 1
    
    # Read
    retrieved = manager.get_note(note.id)
    assert retrieved.title == "Тест"
    assert retrieved.text == "Содержимое"
    
    # Update
    manager.update_note(note.id, title="Новый заголовок", text="Новый текст")
    updated = manager.get_note(note.id)
    assert updated.title == "Новый заголовок"
    assert updated.text == "Новый текст"
    
    # Delete
    manager.delete_note(note.id)
    assert len(manager.get_all_notes()) == 0

def test_undo_redo(manager):
    note = TextNote(title="Заметка 1")
    manager.add_note(note)
    assert len(manager.get_all_notes()) == 1
    
    # Undo add
    manager.undo()
    assert len(manager.get_all_notes()) == 0
    
    # Redo add
    manager.redo()
    assert len(manager.get_all_notes()) == 1
    
    # Delete and Undo
    manager.delete_note(note.id)
    assert len(manager.get_all_notes()) == 0
    manager.undo()
    assert len(manager.get_all_notes()) == 1
    assert manager.get_all_notes()[0].title == "Заметка 1"

def test_filtering(manager):
    n1 = TextNote(title="Python", tags=["code", "dev"])
    n2 = VoiceNote(title="Встреча", transcription="Обсуждение проекта", tags=["работа"])
    n3 = ChecklistNote(title="Покупки", items=[{"text": "Хлеб"}], tags=["дом"])
    
    manager.add_note(n1)
    manager.add_note(n2)
    manager.add_note(n3)
    
    all_notes = manager.get_all_notes()
    
    # Filter by tag
    work_notes = NoteFilter.by_tag(all_notes, "работа")
    assert len(work_notes) == 1
    assert work_notes[0].title == "Встреча"
    
    # Filter by type
    checklists = NoteFilter.by_type(all_notes, "checklist")
    assert len(checklists) == 1
    assert checklists[0].title == "Покупки"
    
    # Search by title
    py_notes = NoteFilter.by_title(all_notes, "pyth")
    assert len(py_notes) == 1
    assert py_notes[0].title == "Python"

def test_storage_persistence(tmp_path):
    storage_path = tmp_path / "persist.json"
    m1 = NoteManager(str(storage_path))
    m1.add_note(TextNote(title="Сохраненная"))
    
    # Create new manager with same storage
    m2 = NoteManager(str(storage_path))
    assert len(m2.get_all_notes()) == 1
    assert m2.get_all_notes()[0].title == "Сохраненная"

def test_validation_errors():
    with pytest.raises(ValueError):
        TextNote(title="") # Empty title
    
    with pytest.raises(TypeError):
        TextNote(title="Тест", tags="не список") # Invalid tags type
