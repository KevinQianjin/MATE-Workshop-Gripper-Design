"""Render R3 assembly, side-loading access, and the corrected jaw contact."""
import os
os.environ.setdefault('MPLCONFIGDIR','/tmp/ipx896hv-matplotlib')
import math
import numpy as np
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln,gp_Pnt,gp_Dir
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from r3 import OUT,gripper_frame,moving,jaw_hardware,original_pose,R
import check_and_render as renderer

renderer.OUT=OUT
parts={p.stem.removeprefix('assembly_'):cq.Shape.importBrep(str(p)) for p in (OUT/'brep').glob('assembly_*.brep')}
subtitle='R3 side-loading support and revised gripping faces  |  fit-check prototype'
note='Cover and jaw fasteners shown. Reference servo / horn dimensions and printed load capacity require physical verification.'
legend='Blue: main support    Orange: cover / drive interfaces    Green: revised jaws    Grey: retained parts / hardware'
renderer.render(parts,'assembly_front.png',45,subtitle,note,legend)
renderer.render(parts,'assembly_rear.png',225,subtitle,note,legend)
opened,_=moving(30)
all_open={**parts,**{n:gripper_frame(s) for n,s in {**opened,**jaw_hardware(opened)}.items()}}
renderer.render(all_open,'assembly_open.png',45,subtitle,note,legend)

exploded={n:s for n,s in parts.items() if n in ['palm','palm_side_cover','drive_gear','REF_gripper_servo','REF_gripper_metal_horn'] or n.startswith('REF_cover')}
for name in list(exploded):
    if name=='palm_side_cover':exploded[name]=exploded[name].translate((-35,0,0))
    if name.startswith('REF_cover_screw') or name.startswith('REF_cover_washer'):exploded[name]=exploded[name].translate((-45,0,0))
renderer.render(exploded,'side_cover_exploded.png',225,'R3 opening module  |  removable cover and captive nuts','Exploded for clarity. Insert nuts before idlers; load the servo / horn / drive from the open side; close the cover.',legend)


def outline(ax,shape,color):
    op=BRepAlgoAPI_Section(shape.wrapped,gp_Pln(gp_Pnt(0,16.5,0),gp_Dir(0,1,0)),False);op.Build()
    for e in cq.Shape.cast(op.Shape()).Edges():
        if e.Length()<1e-7:continue
        p=np.array([e.positionAt(float(t)).toTuple() for t in np.linspace(0,1,2 if e.geomType()=='LINE' else 35)])
        ax.plot(p[:,0],-p[:,2],color=color,lw=2)


fig,axes=plt.subplots(1,2,figsize=(11,8),facecolor='white')
for ax,pose,title in [(axes[0],original_pose(-3.5),'R2: upper bosses collide first'),(axes[1],moving(R['closing']['jaw_reference_opening_deg'])[0],'R3: gripping faces meet first')]:
    outline(ax,pose['claw_left'],'#278a5d');outline(ax,pose['claw_right'],'#147c92')
    ax.set_aspect('equal');ax.set_xlim(-24,16);ax.set_ylim(44,112)
    ax.set_xlabel('X (mm)');ax.set_ylabel('Toward the jaw tips (mm)');ax.grid(alpha=.15);ax.set_title(title,fontweight='bold',pad=16)
axes[0].annotate('Collision',xy=(-6,79.5),xytext=(8,68),color='#c33535',arrowprops={'arrowstyle':'->','color':'#c33535'})
axes[1].annotate('Flat contact faces',xy=(-6.47,99),xytext=(10,108),ha='right',arrowprops={'arrowstyle':'->'})
axes[1].annotate('Pivot rims retained',xy=(-3,79),xytext=(11,67),ha='right',arrowprops={'arrowstyle':'->'})
fig.suptitle('Jaw correction: contact at the fingers, clearance at the pivots',fontsize=16,fontweight='bold')
fig.text(.06,.025,'Ideal reference poses shown. Actual contact depends on gear backlash and printed fit; calibrate the servo before use.',fontsize=10,color='#536777')
fig.tight_layout(rect=(0,.05,1,.94))
fig.savefig(OUT/'preview/jaw_contact_comparison.png',dpi=160)
fig.savefig(OUT/'preview/jaw_contact_comparison.pdf')
print('R3_PREVIEWS_WRITTEN',flush=True)
