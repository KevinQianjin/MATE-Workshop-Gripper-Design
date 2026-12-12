"""R3 geometry layered on the committed R2 baseline; all dimensions are mm.

Keep the original four-bar datums and gear rims. Add a side-loading support,
registered cover, inward gripping faces, and a positive closing stop.
"""
import json
import math
from functools import lru_cache
from pathlib import Path

import cadquery as cq
import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Surface
from motion import posed, turn, angle, AXIS_L

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'output'
OUT = BASE / 'r3'
P = json.loads((ROOT / 'parameters.json').read_text())
R = json.loads((ROOT / 'parameters_r3.json').read_text())
D = json.loads((BASE / 'validation/datums.json').read_text())
SX, SZ = D['gripper_drive_axis_xz']


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1-x0, y1-y0, z1-z0, cq.Vector(x0,y0,z0))


def cylinder(radius, length, origin, direction=(0,1,0)):
    return cq.Solid.makeCylinder(radius, length, cq.Vector(*origin), cq.Vector(*direction))


def read_base(name):
    return cq.Shape.importBrep(str(BASE / 'brep' / f'{name}.brep'))


def read_r3(name):
    return cq.Shape.importBrep(str(OUT / 'brep' / f'{name}.brep'))


def gripper_frame(s):
    g=P['gripper']
    return s.rotate((0,0,0),(1,0,0),90).translate((g['assembly_offset_x'],g['assembly_offset_y']+P['yaw']['axis_offset_y'],g['assembly_offset_z']))


def local_frame(s):
    g=P['gripper']
    return s.translate((-g['assembly_offset_x'],-g['assembly_offset_y']-P['yaw']['axis_offset_y'],-g['assembly_offset_z'])).rotate((0,0,0),(1,0,0),-90)


@lru_cache(maxsize=1)
def source_gripper():
    return cq.importers.importStep(str(ROOT/'upstream/cad/step/assembled-gripper.step')).solids().vals()


def original_pose(opening, gear_angles=None):
    return posed(source_gripper(),read_base('M02_drive_gear_horn_adapter'),P,opening,gear_angles=gear_angles)[0]


def jaw_axes(shape):
    centers=[]
    for f in shape.Faces():
        if f.geomType()!='CYLINDER': continue
        c=BRepAdaptor_Surface(f.wrapped).Cylinder()
        if abs(c.Radius()-1.525)>1e-4: continue
        p=c.Location();point=np.array([p.X(),p.Z()])
        if all(np.linalg.norm(point-q)>1e-3 for q in centers): centers.append(point)
    assert len(centers)==2,centers
    return sorted(centers,key=lambda p:-p[1])


def place_jaw(shape, reference, target):
    a,b=jaw_axes(reference);c,d=jaw_axes(target)
    rotation=angle(d-c)-angle(b-a)
    return turn(shape,a,rotation).translate((c[0]-a[0],0,c[1]-a[1]))


def make_support():
    s=R['support'];closing=R['closing']
    palm=read_base('M01_palm_IPX896HV')
    # Captive nuts let all four servo-ear screws be driven from the motor side.
    # Their pockets are loaded before the motor and the side cover are fitted.
    for x,z in ear_centers():
        front=D['gripper_carrier_front_y']
        palm=palm.fuse(box(x-3.7,x+3.7,front-.1,front+2.8,z-4.2,z+4.2))
        palm=palm.cut(hex_prism((x,front,z),3.0,5.9,rotation=30))
        palm=palm.cut(cylinder(1.7,10,(x,front-6,z)))
    # Add material for the two transverse tie bolts, away from moving gears.
    palm=palm.fuse(box(SX-15,SX+15,6.527,14.527,SZ-17,SZ+22.5))
    palm=palm.cut(cylinder(6.4,40,(SX,-1,SZ)))
    palm=palm.cut(cylinder(7.3,2.2,(SX,14.3,SZ)))
    # Preserve the relocated idler bores and their rear counterbores.
    for key in ['idler_left_xz','idler_right_xz']:
        x,z=P['gear_alignment'][key]
        palm=palm.cut(cylinder(1.525,30,(x,0,z)))
        palm=palm.cut(cylinder(3.5,1.65,(x,6.477,z)))
    # A fixed contact face stops the drive arm before the original jaw bosses.
    z0,z1=closing['stop_z_range']
    drive_at_stop=original_pose(closing['hard_stop_opening_deg'])['drive_gear']
    band=drive_at_stop.intersect(box(SX-20,SX+20,18.6,20.4,z0,z1))
    assert band.Volume()>0
    stop_x=band.BoundingBox().xmax
    stop=box(stop_x,stop_x+5,6.527,21.527,z0,z1)
    palm=palm.fuse(stop).clean()
    cut_x=SX-s['split_gap']/2
    main=palm.intersect(box(SX+s['split_gap']/2,100,-100,100,-150,100))
    cover=palm.intersect(box(-100,cut_x,-100,100,-150,100))
    joints=[]
    for dz in s['tie_bolt_z_offsets']:
        y=s['tie_bolt_y'];z=SZ+dz
        locator=cylinder(s['locator_diameter']/2,s['locator_length']+.2,(SX-s['locator_length'],y,z),(1,0,0))
        main=main.fuse(locator)
        recess=cylinder(s['locator_diameter']/2+s['locator_radial_clearance'],s['locator_length']+.5,(SX-s['locator_length']-.2,y,z),(1,0,0))
        cover=cover.cut(recess)
        bore=cylinder(s['tie_bolt_clearance_diameter']/2,120,(SX-60,y,z),(1,0,0))
        main=main.cut(bore);cover=cover.cut(bore)
        # Washer/head enter from the open outer side; no tool behind the motor.
        cover=cover.cut(cylinder(4.0,85,(SX-100,y,z),(1,0,0)))
        nx=SX+s['nut_center_x_offset']
        main=main.cut(box(nx-s['nut_slot_thickness']/2,nx+s['nut_slot_thickness']/2,y-3.5,100,z-s['nut_slot_width']/2,z+s['nut_slot_width']/2))
        joints.append({'y':y,'z':z,'head_bearing_x':SX-15,'nut_center_x':nx})
    main=main.clean();cover=cover.clean()
    assert main.isValid() and len(main.Solids())==1,'Main support is disconnected'
    assert cover.isValid() and len(cover.Solids())==1,'Side cover is disconnected'
    return main,cover,{'joints':joints,'stop_contact_x':stop_x,'stop_z_range':[z0,z1]}


def make_jaws():
    """Add material to the fingers; preserve both pivot axes and their rims.

    The two new gripping faces share a plane at the reference closing pose.
    Actual contact can occur earlier/later within backlash; validation finds it.
    """
    closing=R['closing'];ref=original_pose(closing['jaw_reference_opening_deg'])
    z0,z1=closing['gripping_face_z_range'];y0,y1=closing['gripping_face_y_range']
    # The center plane follows the two finger surfaces at the middle of the pad.
    sample=box(-100,100,y0,y1,(z0+z1)/2-.02,(z0+z1)/2+.02)
    lb=ref['claw_left'].intersect(sample).BoundingBox()
    rb=ref['claw_right'].intersect(sample).BoundingBox()
    middle=(lb.xmax+rb.xmin)/2
    result={}
    for side in ['left','right']:
        old=ref['claw_'+side]
        # Reach 1 mm into the existing finger along the full new contact length.
        slices=[old.intersect(box(-100,100,y0,y1,z-.01,z+.01)).BoundingBox() for z in np.linspace(z0,z1,16)]
        if side=='left':
            back=min(b.xmax for b in slices)-1.0
            pad=box(back,middle,y0,y1,z0,z1)
        else:
            back=max(b.xmin for b in slices)+1.0
            pad=box(middle,back,y0,y1,z0,z1)
        new=old.fuse(pad).clean()
        assert new.isValid() and len(new.Solids())==1,side
        result[side]=new
    return result,{'reference_angle':closing['jaw_reference_opening_deg'],'gripping_plane_x':middle,'face_z_range':[z0,z1]}


def gear_with_clearance(name,center):
    return read_base(name).cut(cylinder(R['gear_through_bore_diameter']/2,40,(center[0],0,center[1]))).clean()


@lru_cache(maxsize=1)
def new_parts():
    return {'left':read_r3('M07_left_jaw_clearance'),'right':read_r3('M08_right_jaw_clearance'),
            'right_gear':read_r3('M05_right_gear_involute'),'idler':read_r3('M06_small_gear_involute_PRINT_2')}


def moving(opening,gear_angles=None):
    updated=new_parts()
    result,error=posed(source_gripper(),read_base('M02_drive_gear_horn_adapter'),P,opening,
                       gear_parts={'right':updated['right_gear'],'idler':updated['idler']},gear_angles=gear_angles)
    reference=original_pose(R['closing']['jaw_reference_opening_deg'])
    for side in ['left','right']:
        key='claw_'+side
        result[key]=place_jaw(updated[side],reference[key],result[key])
    return result,error


def washer(x,y,z,thickness=.5,outer=3.5,axis=(0,1,0)):
    return cylinder(outer,thickness,(x,y,z),axis).cut(cylinder(1.6,thickness,(x,y,z),axis))


def hex_prism(origin, thickness, across_flats, axis='y', rotation=0):
    x,y,z=origin;radius=across_flats/math.sqrt(3)
    points=[]
    for a in range(0,360,60):
        u=radius*math.cos(math.radians(a+rotation));v=radius*math.sin(math.radians(a+rotation))
        points.append(cq.Vector(x+u,y,z+v) if axis=='y' else cq.Vector(x,y+u,z+v))
    wire=cq.Wire.makePolygon(points,close=True)
    direction=(0,1,0) if axis=='y' else (1,0,0)
    return cq.Solid.extrudeLinear(wire,[],cq.Vector(*(thickness*t for t in direction)))


def hex_nut(origin, thickness, axis='y', rotation=0):
    direction=(0,1,0) if axis=='y' else (1,0,0)
    shape=hex_prism(origin,thickness,5.5,axis,rotation)
    return shape.cut(cylinder(1.6,thickness,origin,direction))


def ear_centers():
    servo=P['servo'];cx=SX+servo['body_length']/2-servo['axis_from_short_end']
    return [(x,z) for x in [cx-servo['ear_hole_pitch_length']/2,cx+servo['ear_hole_pitch_length']/2]
            for z in [SZ-servo['ear_hole_pitch_width']/2,SZ+servo['ear_hole_pitch_width']/2]]


def servo_hardware():
    servo=local_frame(read_base('assembly_REF_gripper_servo'));result={}
    front=D['gripper_carrier_front_y']
    rear=D['gripper_ear_front_y']-(P['servo']['ear_top_height']-P['servo']['ear_bottom_height'])
    for i,(x,z) in enumerate(ear_centers(),1):
        seat=rear-.5
        result[f'REF_servo_ear_screw_{i}']=cylinder(1.5,12,(x,seat,z)).fuse(cylinder(2.75,3,(x,seat-3,z)))
        result[f'REF_servo_ear_washer_{i}']=washer(x,seat,z)
        result[f'REF_servo_ear_nut_{i}']=hex_nut((x,front,z),2.4,rotation=30)
        servo=servo.cut(cylinder(1.6,10,(x,rear-1,z)))
    return servo,result


def tie_hardware(datums):
    result={}
    for i,joint in enumerate(datums['joints'],1):
        x=joint['head_bearing_x'];y=joint['y'];z=joint['z'];seat=x-.5
        screw=cylinder(1.5,R['support']['tie_screw_length'],(seat,y,z),(1,0,0)).fuse(cylinder(2.75,3,(seat-3,y,z),(1,0,0)))
        result[f'REF_cover_screw_{i}']=screw
        result[f'REF_cover_washer_{i}']=washer(seat,y,z,axis=(1,0,0))
        result[f'REF_cover_nut_{i}']=hex_nut((joint['nut_center_x']-1.2,y,z),2.4,'x')
    return result


def jaw_hardware(parts):
    result={}
    for side in ['left','right']:
        for index,point in enumerate(jaw_axes(parts['claw_'+side])):
            x,z=point;label=f'{side}_{"gear" if index==0 else "link"}'
            top=20.5269450694323 if index==0 else 22.1269450694323
            seat=top+.5;bottom=14.2269450694323
            result[f'REF_jaw_screw_{label}']=cylinder(1.5,16,(x,seat-16,z)).fuse(cylinder(2.75,3,(x,seat,z)))
            result[f'REF_jaw_top_washer_{label}']=washer(x,top,z)
            result[f'REF_jaw_lower_washer_{label}']=washer(x,bottom-.5,z)
            result[f'REF_jaw_locknut_{label}']=hex_nut((x,bottom-4.5,z),4.0)
            gap=.3 if index==0 else 1.9
            result[f'REF_jaw_spacer_{label}']=washer(x,18.2269450694323,z,gap,2.5)
    return result
