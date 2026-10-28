"""Central configuration for the whole application.

Values that more than one module needs live here, so they are defined once and
imported where needed instead of being hard-coded in several files.
Model settings (model name, base URL, temperature) will be added here later.
"""

# Words that quit the whole program, from the main menu or from inside a chat.
# A set is used because checking "word in set" is fast and order does not matter.
EXIT_COMMANDS = {"exit", "quit"}

# Words that leave a chat and go back to the main menu.
MENU_COMMANDS = {"menu", "back"}

