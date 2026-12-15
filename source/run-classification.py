import sys
from pathlib import Path
import os

# resolves imports and files
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))   
os.chdir(ROOT) 

import json
import subprocess

# load the mode
corpus_path = r'/home/alex/Projects/VSpython/IntuitionDetector/data/b651-2026-12-12.json'
prompts_path = "data/test_prompts.json"

models_to_test = ['gliner2.5-decide.py', 'gliclass-modern-large-v3.0.py']


for model in models_to_test:
    subprocess.run([sys.executable, f"source/models/{model}", corpus_path, prompts_path], check=True)
