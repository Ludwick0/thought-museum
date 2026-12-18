def generate_home_menu():
    return (
        "Welcome to the Thought Management System!\n"
        "1. Create New Thought\n"
        "2. View Thoughts\n"
        "3. Exit\n"
    )


def generate_thought_view(thought):
    return (
        f"Thought View:\nTitle: {thought['title']}\n"
        f"Thought: {thought['content']}\n\n"
        f"Created At: {thought['created_at']}\n"
        f"Edited At: {thought['edited_at']}\n"
        "1. Edit Thought | 2. Delete Thought | 3. Back to Home\n"
    )


def generate_create_thought_view():
    return "Thought successfully created!"


def generate_thoughts_list_view(thoughts):
    thought_items = "Thoughts List:\n"

    for thought in thoughts:
        thought_items += f"{thought['id']} - {thought['title']}\n"

    return thought_items
