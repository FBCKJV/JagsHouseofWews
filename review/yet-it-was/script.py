import sys,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'tools'))
import re, find_corrections as fc
KJV=fc.load_kjv()
def V(ref,b,c,vs,frag=None):
    t=' '.join(KJV[(b,c,v)] for v in vs); t=re.sub(r'[\[\]¶*]','',t).strip()
    if frag:
        assert frag.lower() in t.lower(),(ref,frag,t); t=frag
    return dict(k='v',ref=ref,t=t)
def S(t): return dict(k='s',t=t)
# (id, act, name, [segments])
SHOTS=[
('01','Opening','Herod burns the records',[S("Shortly before the birth of Jesus, Herod the Great, the Edomite king of the Jews, destroyed the recorded genealogies, both Judah and Levite.")]),
('02','Opening','A crown and a mitre',[S("It is providence, leaving only Christ to be both heir to David, through Nathan to Mary, and the High Priest of a better covenant.")]),
('T1','Act I','The King',[]),
('03','Act I','The judgment on Jeconiah',[S("In the Old Testament, God pronounced a severe judgment on King Jeconiah, of the royal line of Solomon."),
   V('Jeremiah 22:30','Jeremiah',22,[30],"Write ye this man childless, a man that shall not prosper in his days: for no man of his seed shall prosper, sitting upon the throne of David, and ruling any more in Judah.")]),
('04','Act I','The legal claim',[S("The legal claim. Joseph’s lineage runs through Solomon and Jeconiah, passing the legal title to the throne to Jesus as Joseph’s adopted son, while bypassing the bloodline curse, because Jesus was born of a virgin.")]),
('05','Act I','The blood claim',[S("The blood claim. Mary’s lineage runs back to David through his son Nathan, rather than Solomon. This fulfills God’s covenant with David,"),
   V('Psalm 132:11','Psalms',132,[11],"Of the fruit of thy body"),S("without passing through Jeconiah’s cursed line.")]),
('06','Act I','The archives in flames',[S("With the public Judean archives destroyed, first under Herod’s paranoia, and ultimately incinerated in AD 70, no later claimant could ever prove Davidic descent, leaving the Gospel records as the sole preserved lineage of the King.")]),
('07','Act I','Endless genealogies',[S("As for all other genealogies, Paul wrote to Timothy,"),V('1 Timothy 1:4','1 Timothy',1,[4])]),
('T2','Act II','The Priest',[]),
('08','Act II','Not found in the register',[S("Under the Mosaic Law, proving Levitical and Aaronic descent was mandatory to serve at the altar, and those whose names were not found in the register were,"),
   V('Ezra 2:62','Ezra',2,[62],"as polluted, put from the priesthood."),S("No genealogy, no priests.")]),
('09','Act II','After the order of Melchisedec',[S("Because Jesus sprang out of Judah,"),V('Hebrews 7:14','Hebrews',7,[14],"of which tribe Moses spake nothing concerning priesthood"),
   S("His priesthood did not depend on Levitical heritage. Instead, He became a High Priest forever,"),V('Hebrews 5:6','Hebrews',5,[6],"after the order of Melchisedec.")]),
('10','Act II','The cold altar',[V('Hebrews 7:12','Hebrews',7,[12]),S("Without surviving Levitical records, the sacrificial system could not be legitimately restored, leaving Jesus as the sole High Priest forever.")]),
('T3','Act III','The Sceptre',[]),
('11','Act III','Judah is a lion’s whelp',[V('Genesis 49:9','Genesis',49,[9])]),
('12','Act III','Until Shiloh come',[V('Genesis 49:10','Genesis',49,[10])]),
('13','Act III','An Edomite on the throne',[S("An Edomite on the throne of Judah, at the exact moment of Christ’s birth, adds a final layer of prophetic irony. Roman removal of the Sanhedrin’s power at the same time left Jesus as the fulfillment of the Scepter prophecy.")]),
('14','Act III','The shadow of Rome',[S("The rise of Antipater and Herod the Great, descendants of Esau, and the province being taken over by Rome, marked the final departure of native Judean sovereignty, right as Shiloh arrived in Bethlehem.")]),
('15','Act III','The road to Bethlehem',[S("The culminating prophecies, from Jacob to Judah, through David and the prophets, all leading to the birth of Christ Jesus in Bethlehem, to a virgin maid, and the removal of political and priestly power, is an unprecedented and impossible set of circumstances.")]),
('16','Act III','Yet it was',[S("Yet it was.")]),
]
SAY=[('AD 70','ay-dee seventy'),('lawgiver','law giver'),('sceptre','scepter'),('Sceptre','Scepter')]
def voice(t):
    for a,b in SAY: t=t.replace(a,b)
    return t
