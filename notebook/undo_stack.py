from abc import ABC, abstractmethod
from typing import List, Optional, Any

class Command(ABC):
    """Абстрактная команда для Undo/Redo."""
    @abstractmethod
    def execute(self):
        pass

    @abstractmethod
    def undo(self):
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

class UndoStack:
    """Стек для управления отменой и повтором действий."""
    
    def __init__(self, max_depth: int = 50):
        self.undo_stack: List[Command] = []
        self.redo_stack: List[Command] = []
        self.max_depth = max_depth

    def push(self, command: Command):
        """Добавляет новую команду в стек и очищает стек повтора."""
        self.undo_stack.append(command)
        if len(self.undo_stack) > self.max_depth:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def undo(self) -> Optional[str]:
        """Отменяет последнее действие."""
        if not self.undo_stack:
            return None
        
        command = self.undo_stack.pop()
        command.undo()
        self.redo_stack.append(command)
        return command.description

    def redo(self) -> Optional[str]:
        """Повторяет отмененное действие."""
        if not self.redo_stack:
            return None
        
        command = self.redo_stack.pop()
        command.execute()
        self.undo_stack.append(command)
        return command.description

    def clear(self):
        self.undo_stack.clear()
        self.redo_stack.clear()

    def get_history(self) -> List[str]:
        return [cmd.description for cmd in reversed(self.undo_stack)]
