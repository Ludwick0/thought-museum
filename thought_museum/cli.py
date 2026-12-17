import argparse
import os

from .core import ThoughtManager


class ThoughtCLI:
    def __init__(self):
        self.manager = ThoughtManager()

    def load(self):
        if os.path.exists("thoughts.txt"):
            self.manager.load_thoughts("thoughts.txt")

    def save(self):
        self.manager.save_thoughts("thoughts.txt")

    def create_thought(self, args):
        thought_title = input("Enter thought title: ")
        thought_body = input("Enter your thought: ")
        self.manager.create_thought(thought_title, thought_body)
        self.save()

    def list_thoughts(self, args):
        thoughts = self.manager.list_thoughts()
        print("Here lies your thoughts.\n")
        for thought in thoughts:
            print(f"{thought['id']}. {thought['title']}")

    def view_thought(self, args):
        thought = self.manager.view_thought(args.open)
        if thought:
            print(f"Title:{thought['title']}\n{thought['content']}")
        else:
            print("Thought doesn't exist.")

    def edit_thought(self, args):
        self.manager.edit_thought(args.edit)

    def delete_thought(self, args):
        self.manager.delete_thought(args.delete)
        self.save()

    def create_parser(self):
        parser = argparse.ArgumentParser(description="Thought Museum")
        self.load()
        subparsers = parser.add_subparsers(dest="command", required=True)

        create_parser = subparsers.add_parser("create", description="Create thought")
        create_parser.add_argument("-c", "--create", action="store_true")
        create_parser.set_defaults(func=self.create_thought)

        list_parser = subparsers.add_parser("list", description="List thoughts")
        list_parser.add_argument("-l", "--list", action="store_true")
        list_parser.set_defaults(func=self.list_thoughts)

        open_parser = subparsers.add_parser("open", description="Open thought")
        open_parser.add_argument("-o", "--open", required=True, type=int)
        open_parser.set_defaults(func=self.view_thought)

        delete_parser = subparsers.add_parser("delete", description="Delete thought")
        delete_parser.add_argument("-d", "--delete", type=int)
        delete_parser.set_defaults(func=self.delete_thought)

        edit_parser = subparsers.add_parser("edit", description="Edit thought")
        edit_parser.add_argument("-e", "--edit", type=int)
        edit_parser.set_defaults(func=self.edit_thought)

        args = parser.parse_args()
        if hasattr(args, "func"):
            args.func(args)


def main():
    ThoughtCLI().create_parser()


if __name__ == "__main__":
    main()
