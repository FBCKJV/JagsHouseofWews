# The four beasts, the angels with the trumpets and vials, the two witnesses, John and the woman clothed with the sun, carved from the author's own sheets.
#   python figures2.py <woman> <witnesses> <vial> <trumpet> <man> <calf> <eagle> <pouring vial> <sounding trumpet> <John> <John astonished> <John in wonder> <John kneeling>   ->  figures2.json, figures2.jpg
# Every outline is measured on a sheet 2000 across.
from plain import *
WOMAN,WIT,VIAL,TRUMP,MAN,CALF,EAGLE,POUR,SOUND,JOHN,JOHNA,JOHNW,JOHNK=range(13)
exec(open(HERE+'figures2_measured.py').read())
finish('figures2',82)
