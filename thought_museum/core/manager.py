import datetime

from .note import Note


class ThoughtManager:
    def __init__(self):
        self.thoughts = {}
        self.next_id = 1

    def create_thought(self, title, content):
        thought = Note(self.next_id, title, content)
        self.thoughts[self.next_id] = thought
        self.next_id += 1
        return thought.to_dict()

    def view_thought(self, thought_id):
        thought = self.thoughts.get(thought_id)
        if thought:
            return thought.to_dict()
        return None

    def edit_thought(self, thought):
        old_thought = self.thoughts.get(thought.id)
        self.thoughts[thought.id] = thought
        return old_thought != self.thoughts.get(thought.id)

    def delete_thought(self, thought_id):
        if thought_id in self.thoughts:
            del self.thoughts[thought_id]
            return True
        return False

    def list_thoughts(self):
        return [thought.to_dict() for thought in self.thoughts.values()]

    def save_thoughts(self, filename):
        with open(filename, "w") as file:
            for thought in self.thoughts.values():
                file.write(
                    f"{thought.id}|{thought.title}|"
                    f"{thought.content}|{thought.created_at}\n"
                )

    def load_thoughts(self, filename):
        try:
            with open(filename, "r") as file:
                for line in file:
                    id_str, title, content, created_at_str = line.strip().split("|")
                    thought_id = int(id_str)
                    created_at = datetime.datetime.fromisoformat(created_at_str)
                    thought = Note(thought_id, title, content, created_at)
                    self.thoughts[thought_id] = thought
                    if thought_id >= self.next_id:
                        self.next_id = thought_id + 1
        except FileNotFoundError:
            pass
