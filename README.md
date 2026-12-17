# Thought Museum

Thought Museum is an application designed to facilitate the creation and preservation of thoughts and ideas in an organized manner.

## Table of Contents
- [Application Structure](#application-structure)
- [Features](#features)
- [Usage Instructions](#usage-instructions)

## Application Structure

- **thought_museum/core/**: Domain models and thought persistence.
- **thought_museum/cli.py**: Command-line interface.
- **thought_museum/ui/**: Interactive terminal application and presentation helpers.
- **tests/**: Focused unit tests.

## Features

- **Thought Creation**: Users can create new thoughts and save them to the museum.
- **Organized Storage**: Thoughts are stored in an organized way, making retrieval efficient.
- **Search Functionality**: Users can search for thoughts based on keywords.
- **Export Options**: Thoughts can be exported in various formats for sharing and backup.

## Usage Instructions
### CLI Usage
To interact with the Thought Museum using the CLI:
1. Install the project with `python -m pip install -e .`.
2. Use the following command to create a new thought:
   ```bash
   thought create
   ```
3. To view all thoughts, use:
   ```bash
   thought list
   ```

### GUI Usage
To use the interactive terminal application:
1. Run the module:
   ```bash
   python -m thought_museum.ui.interactive
   ```
2. Use the menu to create, view, and manage your thoughts interactively.

## License
This project is licensed under the MIT License. See the LICENSE file for details.

---

For more information, please refer to the documentation or reach out to the developers.