from .service import ThoughtService
from .storage import DEFAULT_STORAGE_PATH, JsonThoughtStorage, StorageError


class ThoughtManager:
    """Compatibility facade for callers that still use the original manager API."""

    def __init__(self, storage=None):
        self.storage = storage or JsonThoughtStorage(DEFAULT_STORAGE_PATH)
        self.service = ThoughtService(self.storage)

    @property
    def thoughts(self):
        return self.storage.thoughts

    @property
    def next_id(self):
        return self.storage.next_id

    def create_thought(self, title, content):
        return self.service.create_thought(title, content)

    def view_thought(self, thought_id):
        return self.service.view_thought(thought_id)

    def edit_thought(self, thought_id, title, content):
        return self.service.edit_thought(thought_id, title, content)

    def delete_thought(self, thought_id):
        return self.service.delete_thought(thought_id)

    def list_thoughts(self):
        return self.service.list_thoughts()

    def save_thoughts(self, filename):
        self.storage.save(filename)

    def load_thoughts(self, filename):
        self.storage.load(filename)
