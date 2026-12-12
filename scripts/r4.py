"""R4 assembly geometry. All coordinates below are in the installed STEP frame."""
import hashlib
import itertools
import json
import math

import cadquery as cq
from r3 import ROOT, OUT as R3, P, SX, SZ, D, box, read_r3

OUT = ROOT / 'output/r4'
CFG = json.loads((ROOT / 'parameters_r4.json').read_text())
MOUNT = CFG['palm_mount']
GEAR = CFG['fixed_gears']
WALL = CFG['base_wall']
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
SPLIT_X = SX + P['gripper']['assembly_offset_x']
BRIDGE_FRONT = D['gripper_rear_assembly_y']
SLOT = R3 / 'validation/build.json'
R3_BUILD = json.loads(SLOT.read_text())
MOUNT_HOLES = list(itertools.product(MOUNT['x'], MOUNT['z']))
GEAR_CENTERS = {
    'idler_left': (-7.3842608313, 43.313840853),
    'idler_right': (6.8601852276, 43.711655475),
    'right_gear': (14.43563, 56.22179)
}
LINK_CENTERS = {'link_left': (-5.00054, 79.563), 'link_right': (4.99946, 79.563)}
WALL_FRONT = -21.35
WALL_BACK = -10.35
WALL_SEAT = WALL_FRONT + WALL['head_recess_depth']
# The original waist has a slight rotation about Z. Match the real bore axes.
WAIST_ANGLE = math.asin(.017033766838257986)
WAIST_NORMAL = (-math.sin(WAIST_ANGLE), math.cos(WAIST_ANGLE), 0)
CHANGES = {'palm': 'M01_palm_IPX896HV', 'bridge': 'N02_gripper_to_waist_bridge',
           'base': 'M03_base_IPX896HV', 'base_wall': 'M09_cable_wall'}
ASSEMBLY = OUT / 'IPX896HV_2DOF_R4_assembly.step'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def input_paths():
    return [ROOT / p for p in ('parameters.json', 'parameters_r3.json', 'parameters_r4.json',
                              'scripts/r3.py', 'scripts/motion.py', 'scripts/r4.py',
                              'scripts/build_r4.py', 'upstream/cad/step/assembled-gripper.step',
                              'output/validation/datums.json', 'output/validation/gear_engagement.json',
                              'output/brep/M02_drive_gear_horn_adapter.brep')] + [SLOT] + [
        p for d in ('brep', 'stl', 'step') for p in sorted((R3/d).glob('*')) if p.is_file()]


def cylinder(p, axis, r, length):
    return cq.Solid.makeCylinder(r, length, cq.Vector(*p), cq.Vector(*axis))


def zc(x, y, r, z0, z1):
    return cylinder((x, y, z0), Z, r, z1-z0)


def yc(x, z, r, y0, y1):
    return cylinder((x, y0, z), Y, r, y1-y0)


def hexagon(p, axis, af, height, angle=0):
    # A flat faces the nearby cover slot on the Z pivots.
    along = cq.Vector(*axis)
    across = cq.Vector(axis[1], -axis[0], 0) if axis != Z else cq.Vector(1,0,0)
    plane = cq.Plane(cq.Vector(*p), across, along)
    return (cq.Workplane(plane).transformed(rotate=(0,0,angle))
            .polygon(6, 2*af/math.sqrt(3)).extrude(height).val())


def hardware(p, axis, start, end, radius=None, bore=0, af=None, angle=0):
    q = (cq.Vector(*p) + cq.Vector(*axis)*start).toTuple()
    obj = (hexagon(q,axis,af,end-start,angle) if af else cylinder(q,axis,radius,end-start))
    if bore:
        obj = obj.cut(cylinder(q,axis,bore,end-start))
    return obj


def screw(p, axis, seat, length, radius=1.5, head=2.75, height=3):
    return hardware(p,axis,seat-length,seat,radius).fuse(hardware(p,axis,seat,seat+height,head))


def waist_bolts():
    # Points at the inner planar wall, 16 mm from the yaw axis in its local frame.
    s, c = math.sin(WAIST_ANGLE), math.cos(WAIST_ANGLE)
    for x, z in itertools.product([-5, 5], [72.85, 123.85]):
        yield (x*c-16*s, .5+x*s+16*c, z)


def waist_seat(p):
    return (BRIDGE_FRONT-5.52-p[1])/WAIST_NORMAL[1]


def make_palm_and_bridge():
    palm = read_r3('assembly_palm')
    bridge = read_r3('assembly_bridge')
    # Restore the old recessed cross and leave a flat full-height insertion face.
    palm = palm.fuse(box(SPLIT_X,18.2,BRIDGE_FRONT,36.38,127.95,145.1))
    palm = palm.cut(box(SPLIT_X-.1,16.0,MOUNT['face_y'],38.0,126.2,153))
    # Re-open the track for the upper captive cover nut through the new web.
    joint = R3_BUILD['support']['joints'][1]
    cx = joint['nut_center_x'] + P['gripper']['assembly_offset_x']
    cy = 42.5 - joint['z']
    palm = palm.cut(box(cx-1.4,cx+1.4,cy-2.95,cy+2.95,117.027,153))
    for x,z in [(-12,136.527),(12,136.527),(0,130),(0,143)]:
        bridge = bridge.fuse(yc(x,z,1.56,26.5,BRIDGE_FRONT))
    for x,z in MOUNT_HOLES:
        drill = yc(x,z,MOUNT['clearance_diameter']/2,24,39)
        palm = palm.cut(drill)
        bridge = bridge.cut(drill)
    # The old cut against the hollow waist left thin sleeves inside its holes.
    # Finish on the real angled face so the bridge can slide in along +Y/-Y.
    inside = box(-45,45,-40,22.5,45,160).rotate((0,.5,0),(0,.5,1),math.degrees(WAIST_ANGLE))
    bridge = bridge.cut(inside)
    # A normal bearing face allows all four M5 heads to seat without tilting.
    for p in waist_bolts():
        bridge = bridge.cut(hardware(p,WAIST_NORMAL,waist_seat(p),18,4.5))
    for name,(x,y) in GEAR_CENTERS.items():
        # The three nuts enter from below while the motor is out. Their flats
        # are held by the palm, leaving all three screw heads accessible above.
        palm = palm.fuse(zc(x,y,3.55,116.527,118.23))
        palm = palm.cut(hexagon((x,y,116),Z,GEAR['pocket_across_flats'],GEAR['nut_seat_z']-116))
        palm = palm.cut(zc(x,y,GEAR['pivot_bore']/2,116,135))
        if name.startswith('idler'):
            palm = palm.cut(zc(x,y,2.8,129.5269450694323,131))
    return palm.clean(), bridge.clean()


def make_base_and_wall():
    base = read_r3('assembly_base')
    wall = read_r3('assembly_base_wall')
    # Open the remaining front lip at the original 41.1 mm case entrance.
    base = base.cut(box(-30.3,10.8,-18,-9.9,38.99,52))
    for x in WALL['x']:
        z = WALL['z']
        base = base.cut(yc(x,z,2.0,-16,WALL_BACK))
        drill = yc(x,z,WALL['hole_diameter']/2,-25,-.3)
        base = base.cut(drill)
        wall = wall.cut(drill).cut(yc(x,z,WALL['head_recess_diameter']/2,-22,WALL_SEAT))
        y = WALL['nut_center_y']
        w, t = WALL['nut_slot_width']/2, WALL['nut_slot_depth']/2
        base = base.cut(box(x-w,x+w,y-t,y+t,z-3.5,55))
    for x in WALL['cable_exit_x']:
        r, z = WALL['cable_exit_width']/2, WALL['cable_arch_center_z']
        wall = wall.cut(box(x-r,x+r,-25,-8,5,z)).cut(yc(x,z,r,-25,-8))
    return base.clean(), wall.clean()


def opening_fasteners():
    result = {}
    for i,(x,z) in enumerate(MOUNT_HOLES,1):
        p = (x,0,z)
        face = MOUNT['face_y']
        result[f'REF_mount_screw_{i}'] = screw(p,Y,face+.5,MOUNT['screw_length'],1.25,2.25,2.5)
        result[f'REF_mount_washer_{i}'] = hardware(p,Y,face,face+.5,3,1.35)
        result[f'REF_mount_backwasher_{i}'] = hardware(p,Y,26.1,26.5,3,1.35)
        result[f'REF_mount_nut_{i}'] = hardware(p,Y,24.1,26.1,bore=1.35,af=5)
    for name,(x,y) in {**GEAR_CENTERS, **LINK_CENTERS}.items():
        p = (x,y,0)
        gear = name in GEAR_CENTERS
        top = {'right_gear':130.5269450694,'idler_left':131.5269450694,
               'idler_right':131.5269450694}.get(name,132.1269450694)
        length = GEAR['pivot_screw_length'] if gear else 20
        seat = GEAR['nut_seat_z'] if gear else 117.6269450694
        result['REF_pivot_screw_'+name] = screw(p,Z,top+.5,length)
        result['REF_pivot_washer_'+name] = hardware(p,Z,top,top+.5,3.5,1.6)
        result['REF_pivot_locknut_'+name] = hardware(p,Z,seat-GEAR['locknut_height'],seat,bore=1.6,af=5.5)
        if not gear:
            result['REF_pivot_backwasher_'+name] = hardware(p,Z,seat,seat+.5,3.45,1.6)
            result['REF_pivot_spacer_'+name] = hardware(p,Z,top-2.3,top-2.0,2.5,1.6)
    return result


def base_fasteners(yaw_servo):
    result = {}
    for i,x in enumerate(WALL['x'],1):
        p = (x,0,WALL['z'])
        seat = WALL_SEAT-.5
        cy = WALL['nut_center_y']
        result[f'REF_wall_screw_{i}'] = screw(p,(0,-1,0),-seat,16)
        result[f'REF_wall_washer_{i}'] = hardware(p,Y,seat,WALL_SEAT,3.5,1.6)
        result[f'REF_wall_nut_{i}'] = hardware(p,Y,cy-1.2,cy+1.2,bore=1.6,af=5.5,angle=30)
    for i,(x,y) in enumerate(itertools.product([-34,14.5],[-4.5,5.5]),1):
        p = (x,y,0)
        yaw_servo = yaw_servo.cut(zc(x,y,1.6,35,41))
        result[f'REF_yaw_ear_screw_{i}'] = screw(p,Z,48,16)
        result[f'REF_yaw_ear_washer_{i}'] = hardware(p,Z,47.5,48,3.5,1.6)
        result[f'REF_yaw_ear_backwasher_{i}'] = hardware(p,Z,35.7,36.2,3.5,1.6)
        result[f'REF_yaw_ear_nut_{i}'] = hardware(p,Z,33.3,35.7,bore=1.6,af=5.5,angle=30)
    for i,(x,y) in enumerate(itertools.product([-16,16],[-8.5,9.5]),1):
        p = (x,y,0)
        result[f'REF_waist_screw_{i}'] = screw(p,Z,63.85,12)
        result[f'REF_waist_washer_{i}'] = hardware(p,Z,63.35,63.85,3.5,1.6)
        result[f'REF_waist_nut_{i}'] = hardware(p,Z,52.45,54.85,bore=1.6,af=5.5)
    for i,p in enumerate(waist_bolts(),1):
        result[f'REF_bridge_screw_{i}'] = screw(p,WAIST_NORMAL,waist_seat(p),25,2.5,4.25,5)
        result[f'REF_bridge_washer_{i}'] = hardware(p,WAIST_NORMAL,-1,0,4.5,2.7)
        result[f'REF_bridge_nut_{i}'] = hardware(p,WAIST_NORMAL,-5,-1,bore=2.7,af=8,angle=30)
    return yaw_servo, result


def horn_fasteners(parts):
    """Install the four low buttons on each reference horn. The vendor center screw is unspecified."""
    for code,center,seat,phase in [('gripper',(SPLIT_X,42.5-SZ),111.5,R3_BUILD['display_opening_deg']),
                                   ('yaw',(0,.5),56.35,0)]:
        key = f'REF_{code}_metal_horn'
        for i in range(4):
            angle = math.radians(phase+90*i)
            x,y = center[0]+9*math.cos(angle),center[1]+9*math.sin(angle)
            parts[key] = parts[key].cut(zc(x,y,1.6,seat-6.5,seat))
            parts[f'REF_{code}_button_{i+1}'] = screw((x,y,0),Z,seat,6,1.5,2.85,1.7)


def assembly():
    parts = {f.stem[9:]:cq.Shape.importBrep(str(f)) for f in sorted((R3/'brep').glob('assembly_*.brep'))}
    parts['palm'],parts['bridge'] = make_palm_and_bridge()
    parts['base'],parts['base_wall'] = make_base_and_wall()
    parts['REF_yaw_servo'],hardware_set = base_fasteners(parts['REF_yaw_servo'])
    parts.update(hardware_set)
    parts.update(opening_fasteners())
    horn_fasteners(parts)
    return parts


# One installed example of every unique print. U03 and M06 each occur twice.
PRINTS = {**CHANGES, 'palm_side_cover': 'N03_palm_side_cover',
          'drive_gear':'M02_drive_gear_horn_adapter', 'right_gear':'M05_right_gear_involute',
          'idler_left':'M06_small_gear_involute_PRINT_2', 'link_left':'U03_linkage_PRINT_2',
          'waist':'M04_original_waist_horn_interface','yaw_coupler':'N01_yaw_horn_coupler',
          'claw_left':'M07_left_jaw_clearance','claw_right':'M08_right_jaw_clearance'}


def signature(s):
    b = s.BoundingBox()
    return [b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax,*s.Center().toTuple(),s.Volume()]


def read_assembly():
    """Recover the semantic names without relying on STEP entity order."""
    inventory = json.loads((OUT/'validation/build.json').read_text())['installed']
    solids = cq.importers.importStep(str(ASSEMBLY)).solids().vals()
    if len(solids) != len(inventory):
        raise ValueError('Unexpected assembly solid count')
    result = {}
    for solid in solids:
        actual = signature(solid)
        matches = [name for name,ref in inventory.items()
                   if all(abs(a-b) < .002 for a,b in zip(actual[:-1],ref[:-1]))
                   and abs(actual[-1]-ref[-1]) < .01]
        if len(matches)!=1 or matches[0] in result or not solid.isValid():
            raise ValueError(('Unmatched or invalid assembly solid',matches,actual))
        result[matches[0]] = solid
    return result
