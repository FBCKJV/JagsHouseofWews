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
NAME="Film Name"; WHOLE=set(); TITLE_AFTER=1   # the title card comes after this many scenes
# (id, act, name, [segments]). S("the author's words"), V(ref, book, chapter, [verses], "exact words from it, or leave out").
# An act card is ('T1','Act I','The Act Title',[]). A verse that doesn't match the KJV stops the build.
SHOTS=[
('01','Opening','Example picture',[S("Replace this with the opening line.")]),
('T1','Act I','The First Act',[]),
('02','Act I','Example verse',[S("Here is a line that leads into the verse."),V('Genesis 22:8','Genesis',22,[8],"God will provide himself a lamb for a burnt offering")]),
]
SAY=[('AD 70','ay-dee seventy'),('lawgiver','law giver'),('sceptre','scepter'),('Sceptre','Scepter')]
def voice(t):
    for a,b in SAY: t=t.replace(a,b)
    return t
