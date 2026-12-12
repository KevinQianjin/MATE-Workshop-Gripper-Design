"""Publish the illustrated workshop guide from the same text as the assembly page."""
import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'output/r4'
guide = (ROOT/'docs/r4_assembly.md').read_text()
checks = json.loads((OUT/'validation/r4_checks.json').read_text())
if not checks['passed']:
    raise ValueError('R4 checks did not pass')

pdf = fitz.open()
navy, teal, muted, ice = (.08,.20,.28),(.02,.40,.45),(.28,.37,.43),(.92,.96,.97)
fonts = {tag:fitz.Font(tag) for tag in ['helv','hebo']}


def label(x,y,s,size=10.5,bold=False,c=navy,width=519):
    tag = 'hebo' if bold else 'helv'
    assert fonts[tag].text_length(s,fontsize=size)<=width+.1 and y<785,s
    page.insert_text((x,y),s,fontsize=size,fontname=tag,color=c)


def block(y,body,size=10.6):
    line = ''
    for word in body.split():
        trial = (line+' '+word).strip()
        if fonts['helv'].text_length(trial,fontsize=size)>519:
            label(38,y,line,size)
            y += 14
            line = word
        else:
            line = trial
    label(38,y,line,size)
    return y+14


def start(title):
    pg = pdf.new_page(width=595,height=842)
    pg.draw_rect((0,0,595,7),fill=teal,color=None)
    pg.insert_text((38,32),'MATE WORKSHOP     /     R4 ASSEMBLY GUIDE',fontsize=9.5,fontname='hebo',color=teal)
    pg.insert_text((38,65),title,fontsize=21,fontname='hebo',color=navy)
    pg.draw_line((38,797),(557,797),color=(.78,.83,.85),width=.7)
    pg.insert_text((38,818),'IPX896HV     /     CAD fit check     /     Confirm physical fit and load on the bench',fontsize=9,color=muted)
    pg.insert_text((530,818),f'{len(pdf)} / 6',fontsize=9,color=muted)
    return pg


for section in guide.split('\n## ')[1:]:
    title,rest = section.split('\n',1)
    page = start(title)
    image = re.search(r'!\[.*?\]\((.*?)\)',rest).group(1)
    # Crop redundant image titles and captions in the PDF view only.
    imgdoc = fitz.open(ROOT/'docs'/image)
    picture = fitz.open('pdf',imgdoc.convert_to_pdf())
    r = picture[0].rect
    page.show_pdf_page(fitz.Rect(36,82,559,368),picture,0,
                       clip=fitz.Rect(.10*r.width,.14*r.height,.90*r.width,.918*r.height))
    y = 394
    for header,body in re.findall(r'\*\*(.+?)\*\* (.+)',rest):
        label(38,y,header,12,True,teal)
        y = block(y+17,body)+12
    assert y<808,(title,y)
page = start('Print list and final checks')
label(38,93,'Print 15 pieces from 13 STL files. Only the four highlighted rows change from R3.',11,True,teal)
rows = [('M01','Palm and opening-servo carrier','1','Reprint'),
        ('N02','Bridge to rotating waist','1','Reprint'),
        ('M03','Yaw base','1','Reprint'),
        ('M09','Cable wall','1','Replaces U06'),
        ('N03','Removable side cover','1','Reuse'),
        ('M02','Input gear and horn adapter','1','Reuse'),
        ('M05','Right gear arm','1','Reuse'),
        ('M06','Idler gear','2','Reuse'),
        ('U03','Passive link','2','Reuse'),
        ('M07','Left jaw','1','Reuse'),
        ('M08','Right jaw','1','Reuse'),
        ('M04','Rotating waist','1','Reuse'),
        ('N01','Yaw horn coupler','1','Reuse')]
for i,row in enumerate([('ID','Part','Qty','R3 upgrade')]+rows):
    y = 112+24*i
    page.draw_rect((38,y,557,y+24),color=None,fill=navy if not i else ice if i<=4 else (1,1,1))
    for x,w,v in zip([46,105,364,417],[52,250,47,135],row):
        label(x,y+16,v,10.3,i==0 or (0<i<5 and x==46),(1,1,1) if not i else navy,w)
    page.draw_line((38,y+24),(557,y+24),color=(.8,.85,.86),width=.4)

y = 478
for title,body in [
    ('Select screws by joint',
     'M3 x 16 at the three fixed gears, four jaw joints, four yaw ears and two wall screws. M3 x 20 only at the two fixed passive links. Use the full BOM_R4.csv for washers, spacers, nuts and the remaining screws.'),
    ('Verified on the exported geometry',
     f"The {checks['exchange']['assembly_solids']}-solid assembly passed the static check. The review sampled {sum(x['samples'] for x in checks['paths'].values())} assembly positions, {len(checks['motion'])} opening poses and {len(checks['yaw'])} yaw angles. The 5 mm lead gauge cleared each wall arch by 3.5 mm. The actual cable may differ."),
    ('First powered test',
     'Use an external regulated servo supply and shared ground. Follow firmware/README.md for centering and calibration. Check the physical cable, tooth mesh, nut retention and free motion under no load. The stop and printed parts have no verified load rating.')]:
    label(38,y,title,12,True,teal)
    y = block(y+18,body)+18
pdf.set_metadata({'title':'R4 gripper assembly and print guide','author':'KevinQianjin'})
assert len(pdf)==6
pdf.save(OUT/'R4_assembly_guide.pdf',garbage=4,deflate=True)
print('R4_GUIDE_PASS',len(pdf))
