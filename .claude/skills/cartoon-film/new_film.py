"""Starts a new film: python3 .claude/skills/cartoon-film/new_film.py <film-id>   -> review/<film-id>/ with the starter files."""
import sys,re,shutil,pathlib
id=sys.argv[1]; assert re.fullmatch('[a-z0-9-]+',id),'use small letters, numbers and dashes'
here=pathlib.Path(__file__).parent; out=here.parents[2]/'review'/id; assert not out.exists(),f'{out} is already there'
shutil.copytree(here/'starter',out); (out/'sheets').mkdir(); shutil.move(out/'style-sheet.png',out/'sheets'/'style-sheet.png'); print('made',out)
