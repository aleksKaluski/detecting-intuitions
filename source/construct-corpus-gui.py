"""
This script open a GUI window designed with Tkinter. The pourpuse of the GUI is to facillitate the 
process of creating the corpus by manually adding the entries to via a simple interface. The results are 
saved into a JSON file.
"""

import tkinter as tk
from tkinter import ttk
import json
import os
import uuid
import sys
from pathlib import Path

# resolves imports and files
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))   
os.chdir(ROOT) 


from source.helpers import check_file_existence
import argparse

parser = argparse.ArgumentParser(description="Arguments for construct-corpus-gui.py")
parser.add_argument("json_path",
                    nargs="?",
                    default=None,
                    help="Path to an existing JSON corpus (e.g. from construct-corpus-from-csv.py). If omitted, a new file is created.")
args = parser.parse_args()

if args.json_path:
    check_file_existence(args.json_path)
    file_path = Path(args.json_path)
else:
    file_id = str(uuid.uuid4())[:4]
    file_path=Path("data") / f"raw_data_{file_id}.json"


def select(event) -> None:
    """
    Makes it possible to select a discipline from the range.
    """
    selected_item = combo_box.get()
    label.config(text="Selected Item: " + selected_item)

def quit_app() -> None:
    """
    Quit button.
    """
    root.destroy()

def approve() -> None:
    """
    'Approve' button that:
    1) saves the content
    2) refreshes the window
    3) saves the result in JSON file
    """
    
    doi = doi_entry.get().strip()
    isbn = isbn_entry.get().strip()
    category = combo_box.get()
    text_content = text_field.get("1.0", tk.END).strip()

    # Validate that at least DOI or ISBN is provided
    if not doi and not isbn:
        label.config(text="Error: Please provide either DOI or ISBN!")
        return

    # Load existing data or start with empty list
    if Path(file_path).exists() and Path(file_path).stat().st_size > 0:
        with open(file_path, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
    else:
        existing_data = []
    
    # Create new entry and append
    new_entry = {
        "doi": doi,
        "isbn": isbn,
        "category": category,
        "text": text_content
    }
    existing_data.append(new_entry)
    
    # Save back to file
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(existing_data, f, indent=2, ensure_ascii=False)

    # refresh the window
    doi_entry.delete(0, tk.END)
    isbn_entry.delete(0, tk.END)
    combo_box.set("Ethics")
    text_field.delete("1.0", tk.END)
    label.config(text="Approved and cleared! Ready for new entry.")

root = tk.Tk()
root.geometry("800x700")
root.title("Creating the Corpus")
root.configure(bg='#f0f0f0') 

# grid weights
root.columnconfigure(1, weight=1)
root.rowconfigure(3, weight=1)

style = ttk.Style()
style.theme_use('clam') 

# style for buttons and combobox
style.configure('TCombobox', font=('Arial', 12), padding=5)
style.configure('TButton', font=('Arial', 12), padding=5)
style.configure('TLabel', font=('Arial', 12))

# labels
tk.Label(root, text="DOI:", bg='#f0f0f0', font=('Arial', 12, 'bold')).grid(row=0, column=0, padx=20, pady=(20, 5), sticky='e')
tk.Label(root, text="ISBN:", bg='#f0f0f0', font=('Arial', 12, 'bold')).grid(row=1, column=0, padx=20, pady=5, sticky='e')
tk.Label(root, text="Category:", bg='#f0f0f0', font=('Arial', 12, 'bold')).grid(row=2, column=0, padx=20, pady=5, sticky='e')
tk.Label(root, text="Text:", bg='#f0f0f0', font=('Arial', 12, 'bold')).grid(row=3, column=0, padx=20, pady=(5, 20), sticky='ne')

# DOI entry
doi_entry = tk.Entry(root, font=('Arial', 12), bd=2, relief='groove')
doi_entry.grid(row=0, column=1, padx=5, pady=(20, 5), sticky='ew')

# ISBN entry
isbn_entry = tk.Entry(root, font=('Arial', 12), bd=2, relief='groove')
isbn_entry.grid(row=1, column=1, padx=5, pady=5, sticky='ew')

# category Combobox
combo_box = ttk.Combobox(
    root,
    values=["Ethics", "Epistemology", "Ontology", "Philosophy of Mind", "Philosophy of Language"],
    state="readonly",
    font=('Arial', 12)
)
combo_box.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
combo_box.set("Ethics")

# text field implementation
text_field = tk.Text(root, width=60, height=25, font=('Consolas', 12), bd=2, relief='groove', wrap='word')
text_field.grid(row=3, column=1, padx=5, pady=(5, 20), sticky='nsew')

label = tk.Label(root, text="Selected Item: None", bg='#f0f0f0', font=('Arial', 12))
label.grid(row=4, column=0, columnspan=2, pady=(0, 10))

button_frame = tk.Frame(root, bg='#f0f0f0')
button_frame.grid(row=5, column=0, columnspan=2, pady=10)

# control buttons
approve_button = ttk.Button(button_frame, text="Approve", command=approve)
approve_button.pack(side=tk.LEFT, padx=(0, 10))

quit_button = ttk.Button(button_frame, text="Quit", command=quit_app)
quit_button.pack(side=tk.LEFT, padx=(10, 0))

combo_box.bind("<<ComboboxSelected>>", select)

root.mainloop()
