"""Definicija strana: kopija iz šablona. Primer sa 28 tabli: .claude/skills/comic-layout/examples_pages_def_gagi.py"""
import os, sys
def _scripts():                      # nalazi .claude/skills/comic-layout/scripts penjući se uz foldere
    p = os.path.abspath(os.path.dirname(__file__))
    for _ in range(8):
        c = os.path.join(p, ".claude", "skills", "comic-layout", "scripts")
        if os.path.isdir(c): return c
        p = os.path.dirname(p)
    return os.path.expanduser("~/.claude/skills/comic-layout/scripts")
sys.path.insert(0, _scripts())
from comic_pages import I, B, CAP, run

PAGES = {
    # "T01": ([I("T01-K1"), I("T01-K2")],
    #         [B("T01-K1", "Tekst kaiša.", (0.25, 0.14), kind=CAP),
    #          B("T01-K2", "Replika.", (0.30, 0.12), (0.40, 0.35))]),
}

if __name__ == "__main__":
    run(PAGES)
