import argparse

from .core import DEFAULT_STORAGE_PATH, StorageError, ThoughtManager
from .ui.editor import prefilled_input


class ThoughtCLI:
    def __init__(self, storage_path=DEFAULT_STORAGE_PATH):
        self.manager = ThoughtManager()
        self.storage_path = storage_path

    def load(self):
        try:
            self.manager.load_thoughts(self.storage_path)
            return True
        except StorageError as error:
            print(f"Error loading thoughts: {error}")
            return False

    def save(self):
        try:
            self.manager.save_thoughts(self.storage_path)
            return True
        except StorageError as error:
            print(f"Error saving thoughts: {error}")
            return False

    def create_thought(self, _args):
        thought_title = input("Enter thought title: ")
        thought_body = input("Enter your thought: ")

        try:
            created = self.manager.create_thought(thought_title, thought_body)
        except ValueError as error:
            print(f"Could not create thought: {error}")
            return

        if created and self.save():
            print("Thought created.")

    def list_thoughts(self, _args):
        thoughts = self.manager.list_thoughts()
        print("Here lies your thoughts.\n")
        for thought in thoughts:
            print(f"{thought['id']}. {thought['title']}")

    def view_thought(self, args):
        thought = self.manager.view_thought(args.open)
        if thought:
            print(
                f"Title:{thought['title']}\n"
                f"{thought['content']}\n"
                f"Created At: {thought['created_at']}\n"
                f"Edited At: {thought['edited_at']}"
            )
        else:
            print("Thought doesn't exist.")

    def edit_thought(self, args):
        thought = self.manager.view_thought(args.edit)
        if thought is None:
            print("Thought doesn't exist.")
            return

        title = prefilled_input("Enter new title: ", thought["title"])
        content = prefilled_input("Enter new content: ", thought["content"])

        try:
            edited = self.manager.edit_thought(args.edit, title, content)
        except ValueError as error:
            print(f"Could not edit thought: {error}")
            return

        if edited is None:
            print("Thought doesn't exist.")
            return

        if self.save():
            print("Thought edited.")

    def delete_thought(self, args):
        if not self.manager.delete_thought(args.delete):
            print("Thought doesn't exist.")
            return

        if self.save():
            print("Thought deleted.")

    def build_parser(self):
        parser = argparse.ArgumentParser(description="Thought Museum")
        subparsers = parser.add_subparsers(dest="command", required=True)

        create_parser = subparsers.add_parser("create", description="Create thought")
        create_parser.set_defaults(func=self.create_thought)

        list_parser = subparsers.add_parser("list", description="List thoughts")
        list_parser.set_defaults(func=self.list_thoughts)

        open_parser = subparsers.add_parser("open", description="Open thought")
        open_parser.add_argument("-o", "--open", required=True, type=int)
        open_parser.set_defaults(func=self.view_thought)

        delete_parser = subparsers.add_parser("delete", description="Delete thought")
        delete_parser.add_argument("-d", "--delete", required=True, type=int)
        delete_parser.set_defaults(func=self.delete_thought)

        edit_parser = subparsers.add_parser("edit", description="Edit thought")
        edit_parser.add_argument("-e", "--edit", required=True, type=int)
        edit_parser.set_defaults(func=self.edit_thought)

        return parser

    def create_parser(self, argv=None):
        parser = self.build_parser()
        self.load()
        args = parser.parse_args(argv)
        args.func(args)


def main():
    ThoughtCLI().create_parser()


if __name__ == "__main__":
    main()
