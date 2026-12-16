"""Pravi novi strip projekat iz šablona:   python scripts/new_project.py moj-strip"""
import os, shutil, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 2:
    sys.exit("Upotreba: python scripts/new_project.py <ime-projekta>")
dst = os.path.join(root, "projects", sys.argv[1])
if os.path.exists(dst):
    sys.exit(f"Već postoji: {dst}")
shutil.copytree(os.path.join(root, "projects", "_template"), dst)
print("Napravljen:", dst)
print("Sledeće: otvori ComicMaker u Claude Code i napiši, npr. 'Napravi strip o ... (vidi comic-pipeline)'; radni folder:", dst)
