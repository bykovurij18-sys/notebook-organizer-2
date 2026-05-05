import os
import sys
from datetime import datetime
from typing import List, Optional
from .manager import NoteManager
from .models import TextNote, VoiceNote, ChecklistNote, Note
from .filters import NoteFilter

class CLI:
    """Класс для управления консольным интерфейсом."""
    
    # Цвета для терминала
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    END = "\033[0m"

    def __init__(self, storage_path: str = "notes.json"):
        self.manager = NoteManager(storage_path)

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def print_header(self, title: str):
        print(f"\n{self.BOLD}{self.BLUE}=== {title} ==={self.END}\n")

    def get_input(self, prompt: str, default: str = "") -> str:
        suffix = f" [{default}]" if default else ""
        val = input(f"{self.BOLD}{prompt}{suffix}:{self.END} ").strip()
        return val if val else default

    def show_menu(self):
        while True:
            self.clear_screen()
            notes_count = len(self.manager.get_all_notes())
            self.print_header(f"NOTEBOOK ORGANIZER ({notes_count} заметок)")
            
            print("1.  Список всех заметок")
            print("2.  Создать текстовую заметку")
            print("3.  Создать голосовую заметку")
            print("4.  Создать чеклист")
            print("5.  Просмотреть заметку")
            print("6.  Редактировать заметку")
            print("7.  Удалить заметку")
            print("-" * 30)
            print("8.  Поиск по тегу")
            print("9.  Поиск по заголовку")
            print("10. Фильтр по типу")
            print("-" * 30)
            print("11. Отменить действие (Undo)")
            print("12. Повторить действие (Redo)")
            print("-" * 30)
            print("0.  Выход")
            
            choice = input(f"\n{self.BOLD}Выберите действие:{self.END} ")
            
            try:
                if choice == "1": self.list_notes()
                elif choice == "2": self.create_text_note()
                elif choice == "3": self.create_voice_note()
                elif choice == "4": self.create_checklist_note()
                elif choice == "5": self.view_note()
                elif choice == "6": self.edit_note()
                elif choice == "7": self.delete_note()
                elif choice == "8": self.filter_by_tag()
                elif choice == "9": self.search_by_title()
                elif choice == "10": self.filter_by_type()
                elif choice == "11": self.undo()
                elif choice == "12": self.redo()
                elif choice == "0": break
                else: input(f"{self.RED}Неверный выбор. Нажмите Enter...{self.END}")
            except Exception as e:
                input(f"{self.RED}Ошибка: {e}. Нажмите Enter...{self.END}")

    def list_notes(self, notes: Optional[List[Note]] = None):
        self.clear_screen()
        target_notes = notes if notes is not None else self.manager.get_all_notes()
        self.print_header("СПИСОК ЗАМЕТОК")
        
        if not target_notes:
            print("Заметок пока нет.")
        else:
            # Сортируем по дате (новые сверху)
            sorted_notes = NoteFilter.sort_by_date(target_notes)
            for i, note in enumerate(sorted_notes, 1):
                date_str = note.date.strftime("%Y-%m-%d %H:%M")
                type_icon = "📝" if note.note_type == "text" else "🎤" if note.note_type == "voice" else "☑️"
                print(f"{i}. {type_icon} {self.BOLD}{note.title}{self.END}")
                print(f"   [{date_str}] {note.preview()}")
                if note.tags:
                    print(f"   Теги: {', '.join(note.tags)}")
                print("-" * 40)
        
        input("\nНажмите Enter, чтобы вернуться в меню...")

    def create_text_note(self):
        self.print_header("НОВАЯ ТЕКСТОВАЯ ЗАМЕТКА")
        title = self.get_input("Заголовок")
        text = self.get_input("Текст")
        tags_str = self.get_input("Теги (через запятую)")
        tags = [t.strip() for t in tags_str.split(",")] if tags_str else []
        
        note = TextNote(title=title, text=text, tags=tags)
        self.manager.add_note(note)
        print(f"\n{self.GREEN}✓ Заметка создана!{self.END}")
        input("\nНажмите Enter...")

    def create_voice_note(self):
        self.print_header("НОВАЯ ГОЛОСОВАЯ ЗАМЕТКА")
        title = self.get_input("Заголовок")
        duration = float(self.get_input("Длительность (сек)", "0"))
        transcription = self.get_input("Транскрипция")
        tags_str = self.get_input("Теги (через запятую)")
        tags = [t.strip() for t in tags_str.split(",")] if tags_str else []
        
        note = VoiceNote(title=title, duration=duration, transcription=transcription, tags=tags)
        self.manager.add_note(note)
        print(f"\n{self.GREEN}✓ Заметка создана!{self.END}")
        input("\nНажмите Enter...")

    def create_checklist_note(self):
        self.print_header("НОВЫЙ ЧЕКЛИСТ")
        title = self.get_input("Заголовок")
        tags_str = self.get_input("Теги (через запятую)")
        tags = [t.strip() for t in tags_str.split(",")] if tags_str else []
        
        items = []
        print("\nВведите пункты чеклиста (пустая строка для завершения):")
        while True:
            item_text = input(f"- ").strip()
            if not item_text:
                break
            items.append({"text": item_text, "done": False})
        
        note = ChecklistNote(title=title, items=items, tags=tags)
        self.manager.add_note(note)
        print(f"\n{self.GREEN}✓ Чеклист создан!{self.END}")
        input("\nНажмите Enter...")

    def view_note(self):
        self.print_header("ПРОСМОТР ЗАМЕТКИ")
        notes = self.manager.get_all_notes()
        if not notes:
            print("Нет заметок для просмотра.")
            input("\nНажмите Enter...")
            return

        for i, n in enumerate(notes, 1):
            print(f"{i}. {n.title}")
        
        idx_str = self.get_input("Введите номер заметки")
        if not idx_str.isdigit():
            print(f"{self.RED}Неверный ввод.{self.END}")
            input("\nНажмите Enter...")
            return
            
        idx = int(idx_str) - 1
        if 0 <= idx < len(notes):
            note = notes[idx]
            self.clear_screen()
            self.print_header(note.title)
            print(f"Тип: {note.note_type}")
            print(f"Дата: {note.date.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Теги: {', '.join(note.tags)}")
            print("-" * 20)
            
            if isinstance(note, TextNote):
                print(note.text)
            elif isinstance(note, VoiceNote):
                print(f"Длительность: {note.duration} сек")
                print(f"Транскрипция: {note.transcription}")
            elif isinstance(note, ChecklistNote):
                for item in note.items:
                    status = "[x]" if item["done"] else "[ ]"
                    print(f"{status} {item['text']}")
            
            print("-" * 20)
            input("\nНажмите Enter...")
        else:
            print(f"{self.RED}Неверный номер.{self.END}")
            input("\nНажмите Enter...")

    def edit_note(self):
        self.print_header("РЕДАКТИРОВАНИЕ ЗАМЕТКИ")
        notes = self.manager.get_all_notes()
        if not notes:
            print("Нет заметок для редактирования.")
            input("\nНажмите Enter...")
            return

        for i, n in enumerate(notes, 1):
            print(f"{i}. {n.title}")
        
        idx_str = self.get_input("Введите номер заметки")
        if not idx_str.isdigit():
            print(f"{self.RED}Неверный ввод.{self.END}")
            input("\nНажмите Enter...")
            return

        idx = int(idx_str) - 1
        if 0 <= idx < len(notes):
            note = notes[idx]
            print(f"\nРедактирование: {note.title} (оставьте пустым, чтобы не менять)")
            
            new_title = self.get_input("Новый заголовок", note.title)
            tags_str = self.get_input("Новые теги (через запятую)", ", ".join(note.tags))
            new_tags = [t.strip() for t in tags_str.split(",")] if tags_str else []
            
            updates = {"title": new_title, "tags": new_tags}
            
            if isinstance(note, TextNote):
                updates["text"] = self.get_input("Новый текст", note.text)
            elif isinstance(note, VoiceNote):
                updates["duration"] = float(self.get_input("Новая длительность", str(note.duration)))
                updates["transcription"] = self.get_input("Новая транскрипция", note.transcription)
            elif isinstance(note, ChecklistNote):
                print("Редактирование пунктов чеклиста пока не поддерживается в CLI.")
            
            self.manager.update_note(note.id, **updates)
            print(f"\n{self.GREEN}✓ Заметка обновлена!{self.END}")
        else:
            print(f"{self.RED}Неверный номер.{self.END}")
        input("\nНажмите Enter...")

    def delete_note(self):
        self.print_header("УДАЛЕНИЕ ЗАМЕТКИ")
        notes = self.manager.get_all_notes()
        if not notes:
            print("Нет заметок для удаления.")
            input("\nНажмите Enter...")
            return

        for i, n in enumerate(notes, 1):
            print(f"{i}. {n.title}")
        
        idx_str = self.get_input("Введите номер заметки")
        if not idx_str.isdigit():
            print(f"{self.RED}Неверный ввод.{self.END}")
            input("\nНажмите Enter...")
            return

        idx = int(idx_str) - 1
        if 0 <= idx < len(notes):
            note = notes[idx]
            self.manager.delete_note(note.id)
            print(f"\n{self.GREEN}✓ Заметка удалена!{self.END}")
        else:
            print(f"{self.RED}Неверный номер.{self.END}")
        input("\nНажмите Enter...")

    def filter_by_tag(self):
        tag = self.get_input("Введите тег для поиска")
        filtered = NoteFilter.by_tag(self.manager.get_all_notes(), tag)
        self.list_notes(filtered)

    def search_by_title(self):
        query = self.get_input("Введите часть заголовка")
        filtered = NoteFilter.by_title(self.manager.get_all_notes(), query)
        self.list_notes(filtered)

    def filter_by_type(self):
        print("Типы: text, voice, checklist")
        ntype = self.get_input("Введите тип")
        filtered = NoteFilter.by_type(self.manager.get_all_notes(), ntype)
        self.list_notes(filtered)

    def undo(self):
        desc = self.manager.undo()
        if desc:
            print(f"\n{self.GREEN}✓ Отменено: {desc}{self.END}")
        else:
            print(f"\n{self.YELLOW}Нет действий для отмены.{self.END}")
        input("\nНажмите Enter...")

    def redo(self):
        desc = self.manager.redo()
        if desc:
            print(f"\n{self.GREEN}✓ Повторено: {desc}{self.END}")
        else:
            print(f"\n{self.YELLOW}Нет действий для повтора.{self.END}")
        input("\nНажмите Enter...")
