import os

from ..core import DEFAULT_STORAGE_PATH, StorageError, ThoughtManager
from . import views
from .editor import prefilled_input


class ThoughtApp:
    def __init__(self, storage_path=DEFAULT_STORAGE_PATH):
        self.manager = ThoughtManager()
        self.storage_path = storage_path

    def load_thoughts(self):
        try:
            self.manager.load_thoughts(self.storage_path)
        except StorageError as error:
            print(f"Error loading thoughts: {error}")

    def save_thoughts(self):
        try:
            self.manager.save_thoughts(self.storage_path)
            return True
        except StorageError as error:
            print(f"Error saving thoughts: {error}")
            return False

    def run(self):
        while True:
            os.system("cls" if os.name == "nt" else "clear")
            print(views.generate_home_menu())
            action = input("Select an option: ")

            if action == "1":
                os.system("cls" if os.name == "nt" else "clear")
                self.create_thought()
            elif action == "2":
                os.system("cls" if os.name == "nt" else "clear")
                self._browse_thoughts()
            elif action == "3":
                os.system("cls" if os.name == "nt" else "clear")
                if self.list_thoughts() and not self.save_thoughts():
                    print("Thoughts could not be saved.")
                print("Exiting...")
                break
            else:
                print("Invalid option selected.")

    def _browse_thoughts(self):
        print(views.generate_thoughts_list_view(self.list_thoughts()))

        while True:
            thought_id = input("Enter thought ID to view or B for back: ")
            if thought_id.lower() == "b":
                return

            try:
                parsed_id = int(thought_id)
            except ValueError:
                print("Invalid thought ID. Enter a number or B to go back.")
                continue

            self.view_thought(parsed_id)
            return

    def create_thought(self):
        title = input("Enter thought title: ")
        content = input("Enter thought content: ")

        try:
            created = self.manager.create_thought(title, content)
        except ValueError as error:
            print(f"Could not create thought: {error}")
            return

        if created and self.save_thoughts():
            print(views.generate_create_thought_view())

    def view_thought(self, thought_id):
        thought = self.manager.view_thought(thought_id)
        if thought is None:
            print("Thought not found.")
            return

        print(views.generate_thought_view(thought))
        options = input("Select an option: ")
        if options == "1":
            self.edit_thought(thought_id)
        elif options == "2":
            self.delete_thought(thought_id)
        elif options == "3":
            return
        else:
            print("Invalid option selected.")

    def edit_thought(self, thought_id):
        thought = self.manager.view_thought(thought_id)
        if thought is None:
            print("Thought not found.")
            return

        title = prefilled_input("Enter new title: ", thought["title"])
        content = prefilled_input("Enter new content: ", thought["content"])

        try:
            edited = self.manager.edit_thought(thought_id, title, content)
        except ValueError as error:
            print(f"Could not edit thought: {error}")
            return

        if edited is not None and self.save_thoughts():
            print("Thought saved.")

    def delete_thought(self, thought_id):
        if not self.manager.delete_thought(thought_id):
            print("Thought not found.")
            return

        if self.save_thoughts():
            print("Thought deleted.")

    def list_thoughts(self):
        return self.manager.list_thoughts()


def main():
    app = ThoughtApp()
    app.load_thoughts()
    app.run()


if __name__ == "__main__":
    main()
