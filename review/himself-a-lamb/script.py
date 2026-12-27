import sys,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'tools'))
import re, find_corrections as fc
KJV=fc.load_kjv()
def V(ref,b,c,vs,frag=None):
    t=' '.join(KJV[(b,c,v)] for v in vs); t=re.sub(r'[\[\]¶*]','',t).strip()
    mid=bool(frag) and not t.lower().startswith(frag.lower())   # starts partway through the verse
    if frag:
        assert frag.lower() in t.lower(),(ref,frag,t); t=frag
    return dict(k='v',ref=ref,t=t,mid=mid)
def S(t): return dict(k='s',t=t)
# Verses on screen that are only part of the verse get "…" unless the reference is listed here.
NAME="God Will Provide Himself a Lamb"; WHOLE={'Hebrews 11:17','Hebrews 11:18'}; TITLE_AFTER=1   # the title card comes after this many scenes
# Built from the author's posts: Genesis 22 (7116, 7117), Genesis 14 (6814), Luke 23 (9803), 1 Kings 6 (14421), 2 Chronicles 3 (15082),
# Leviticus 14 (11252), Galatians 3 (4437), the Genesis 12, 15, 16, 18, 21 and 22 decks, Isaiah 62 (15965), Psalm 8 (17685), Psalm 48 (17969). M(...) marks a joining sentence that isn't his.
def M(t): return dict(k='s',t=t,mine=True)
SHOTS=[
('01','Opening','The place',[S("Zion, Mount Moriah, Jerusalem, is the place God chose to place His holy name.")]),
('T1','Act I','The Promise',[]),
('02','Act I','Out of his country',[S("Abram was seventy-five years old, and childless, when God called him to go to a different land."),V('Genesis 12:3','Genesis',12,[3],"in thee shall all families of the earth be blessed.")]),
('03','Act I','The King of Salem',[S("There Melchizedek, High Priest and King of Salem, took tithes and offerings from Abram. The king of peace. A picture of Jesus Christ.")]),
('04','Act I','The stars',[S("The word of God brings him forth to tell the stars."),V('Genesis 15:5','Genesis',15,[5],"So shall thy seed be."),V('Genesis 15:6','Genesis',15,[6])]),
('05','Act I','Hagar and Ishmael',[S("But ten years passed. Impatient with God, Sarai gave Abram her bondservant, Hagar. And Ishmael was born, in place of the promised son.")]),
('06','Act I','Sarah laughed',[S("The Lord reiterated the promise. Sarah, now ninety years old, will have a son. And Sarah laughed."),V('Genesis 18:14','Genesis',18,[14],"Is any thing too hard for the LORD?")]),
('07','Act I','The child of promise',[S("At the set time, Isaac was born. The son by faith, as promised to Abraham by God."),V('Genesis 21:6','Genesis',21,[6],"God hath made me to laugh, so that all that hear will laugh with me.")]),
('T2','Act II','The Son',[]),
('08','Act II','Thine only son',[M("Then God called to Abraham again."),V('Genesis 22:2','Genesis',22,[2],"Take now thy son, thine only son Isaac, whom thou lovest, and get thee into the land of Moriah"),S("Isaac isn’t Abraham’s only son. God is being precise for a reason. This is a picture of Jesus.")]),
('09','Act II','On the third day',[V('Genesis 22:4','Genesis',22,[4],"on the third day Abraham lifted up his eyes, and saw the place afar off."),S("Abraham had no doubt that even if he slay his son, God would resurrect him.")]),
('10','Act II','The wood',[V('Genesis 22:6','Genesis',22,[6],"And Abraham took the wood of the burnt offering, and laid it upon Isaac his son"),S("Isaac, the sacrifice, carried the wood up the hill.")]),
('11','Act II','Where is the lamb?',[V('Genesis 22:7','Genesis',22,[7],"Behold the fire and the wood: but where is the lamb for a burnt offering?"),V('Genesis 22:8','Genesis',22,[8],"My son, God will provide himself a lamb for a burnt offering"),S("God literally is providing himself as the lamb. That’s carefully phrased. Don’t miss it!")]),
('12','Act II','Lay not thine hand upon the lad',[M("And Abraham built an altar there, and stretched forth his hand. And the angel of the LORD called unto him out of heaven."),V('Genesis 22:12','Genesis',22,[12],"Lay not thine hand upon the lad")]),
('13','Act II','The ram in the thicket',[S("A ram without blemish, caught in a thicket of thorns, offered in place of the son by God."),V('Genesis 22:14','Genesis',22,[14])]),
('13H','Act II','By faith Abraham',[V('Hebrews 11:17','Hebrews',11,[17]),V('Hebrews 11:18','Hebrews',11,[18])]),
('13I','Act II','Received him in a figure',[V('Hebrews 11:19','Hebrews',11,[19])]),
('T3','Act III','The Lamb',[]),
('14','Act III','The house of the LORD',[S("On that same mount, the LORD appeared to David."),V('2 Chronicles 3:1','2 Chronicles',3,[1],"Then Solomon began to build the house of the LORD at Jerusalem in mount Moriah")]),
('15','Act III','Scarlet and hyssop',[S("Everything in the law was a picture of Him to come. The cedar, the wood of the cross. The scarlet of the blood. And the hyssop, the same used to give Jesus the vinegar to drink.")]),
('16','Act III','The only begotten Son',[V('John 19:17','John',19,[17],"And he bearing his cross went forth"),S("The wood, carried up the mount. The thorns. The only begotten Son."),V('John 1:29','John',1,[29],"Behold the Lamb of God, which taketh away the sin of the world.")]),
('17','Act III','He rose again',[M("And on the third day, He rose again.")]),
('18','Act III','He shall return',[S("And here Christ will return, to rule and reign."),V('Zechariah 14:4','Zechariah',14,[4],"And his feet shall stand in that day upon the mount of Olives, which is before Jerusalem on the east"),V('Revelation 14:1','Revelation',14,[1],"And I looked, and, lo, a Lamb stood on the mount Sion")]),
('19','Act III','All nations',[S("All nations are blessed by Abraham’s seed, that is Christ."),V('Galatians 3:29','Galatians',3,[29]),S("We only need faith.")]),
('20','Act III','Jehovahjireh',[V('Genesis 22:14','Genesis',22,[14],"In the mount of the LORD it shall be seen."),S("Jehovahjireh.")]),
]
SAY=[('AD 70','ay-dee seventy'),('lawgiver','law giver'),('sceptre','scepter'),('Sceptre','Scepter')]
def voice(t):
    for a,b in SAY: t=t.replace(a,b)
    return t
