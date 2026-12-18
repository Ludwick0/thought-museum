try:
    import readline
except ImportError:
    readline = None


def prefilled_input(prompt, initial_text):
    if readline is None:
        return input(f"{prompt} (current: {initial_text}) ")

    def prefill():
        readline.insert_text(initial_text)
        readline.redisplay()

    readline.set_pre_input_hook(prefill)
    try:
        return input(prompt)
    finally:
        readline.set_pre_input_hook(None)
