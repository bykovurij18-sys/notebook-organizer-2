import argparse
import os
from notebook.cli import CLI

def main():
    parser = argparse.ArgumentParser(description="Notebook Organizer CLI")
    parser.add_argument(
        "--storage", 
        default="notes.json",
        help="Путь к файлу JSON для хранения заметок (по умолчанию: notes.json)"
    )
    args = parser.parse_args()

    # Если путь не абсолютный, сохраняем в домашней директории пользователя для надежности
    storage_path = args.storage
    if not os.path.isabs(storage_path):
        home_dir = os.path.expanduser("~/.notebook_organizer")
        os.makedirs(home_dir, exist_ok=True)
        storage_path = os.path.join(home_dir, storage_path)

    cli = CLI(storage_path)
    try:
        cli.show_menu()
    except KeyboardInterrupt:
        print("\nВыход из программы...")
    except Exception as e:
        print(f"\nКритическая ошибка: {e}")

if __name__ == "__main__":
    main()
