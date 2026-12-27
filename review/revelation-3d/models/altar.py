# The skin of the golden altar, cut from the front view of the author's own sheet: python altar.py <sheet> -> altar.jpg
# Its shape (the crown, the mouldings, four horns, rings and staves) is measured on the same sheet and built in src/kit.js.
import sys,os
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');k=im.width/2000
im.crop([round(v*k) for v in (170,470,582,950)]).resize((824,960),Image.LANCZOS).save(os.path.dirname(os.path.abspath(__file__))+'/altar.jpg',quality=86)
