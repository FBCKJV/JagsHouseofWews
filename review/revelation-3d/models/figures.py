# The beasts, the great whore, the mighty angel and the winged lion, carved from the author's own turnaround sheets.
#   python figures.py <beasts sheet.jpg> <babylon sheet.jpg> <abaddon and lucifer sheet.jpg> <locust sheet.jpg>   ->  figures.json, figures.jpg (one skin).  Needs numpy pillow scikit-image scipy opencv-python-headless
from carve import *
exec(open(HERE+'figures_measured.py').read())
finish('figures')
