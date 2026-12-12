"""Create exploded workshop views from the exported assembly STEP."""
from r3 import gripper_frame, jaw_hardware, moving
from r4 import OUT, read_assembly, SPLIT_X, SZ, R3_BUILD
from validate_r4 import cable_gauge
import check_and_render as renderer

renderer.OUT = OUT
parts = read_assembly()
blue,orange,green = (.10,.56,.65),(.97,.57,.12),(.16,.64,.4)
colors = {'base_wall':blue, 'cable':green, 'idler_left':orange, 'idler_right':orange,
          'right_gear':orange,'bridge':orange}


def draw(group,file,angle,elevation,title,subtitle,key,note):
    renderer.render(group,file+'.png',angle,subtitle,note,key,
                    title=title,elevation=elevation,colors=colors)


def subset(names,prefixes):
    return {n:s for n,s in parts.items() if n in names or n.startswith(prefixes)}


def offset(group,prefix,vector):
    for name in group:
        if name.startswith(prefix):
            group[name]=group[name].translate(vector)


opened,_ = moving(30)
full = {**parts,**{n:gripper_frame(s) for n,s in {**opened,**jaw_hardware(opened)}.items()}}
for key in full:
    if key.startswith(('REF_gripper_button_','REF_gripper_metal_horn')):
        full[key]=full[key].rotate((SPLIT_X,42.5-SZ,0),(SPLIT_X,42.5-SZ,1),30-R3_BUILD['display_opening_deg'])
draw(full,'assembly_open',45,27,'R4  /  Two-axis gripper','IPX896HV     |     Horizontal yaw and opening / closing',
     'Teal   support and cable wall        Orange   drive and mounting interfaces        Green   jaws',
     'Shown open at 30 degrees of relative travel. Verify actual servo, cable and horn fit before powered operation.')

wall = subset(['base','base_wall','REF_yaw_servo'],('REF_wall_','REF_yaw_ear_'))
wall['cable'] = cable_gauge(0)
offset(wall,'base_wall',(0,-19,0))
offset(wall,('REF_wall_screw_','REF_wall_washer_'),(0,-32,0))
offset(wall,'REF_wall_nut_',(0,0,16))
draw(wall,'yaw_wall',-67,27,'01  /  Yaw motor and cable wall','M03 base     +     M09 removable wall',
     'Drop the two wall nuts in from above. Fit the bare servo through the front and secure its ears.',
     'The green line represents one possible cable route. Route through the nearest arch before closing M09.')

motor = subset(['palm','palm_side_cover','drive_gear','REF_gripper_servo','REF_gripper_metal_horn'],
               ('REF_cover_','REF_servo_ear_','REF_gripper_button_','REF_pivot_locknut_idler','REF_pivot_locknut_right_gear'))
offset(motor,('palm_side_cover','REF_servo_ear_nut_1','REF_servo_ear_nut_2','REF_servo_ear_screw_1',
              'REF_servo_ear_screw_2','REF_servo_ear_washer_1','REF_servo_ear_washer_2'),(-37,0,0))
offset(motor,('REF_cover_screw_','REF_cover_washer_'),(-50,0,0))
draw(motor,'motor_access',222,26,'02  /  Opening servo and side cover','M01 palm     +     N03 side cover     +     M02 drive',
     'Load the three gear locknuts from below and the two cover nuts from above. Fit the four ear nuts.',
     'Slide the assembled servo, horn and drive in from the open side. Seat both locating sleeves before tightening.')

gear = subset(['palm','palm_side_cover','drive_gear','idler_left','idler_right','right_gear'],
              ('REF_pivot_screw_idler','REF_pivot_washer_idler','REF_pivot_locknut_idler',
               'REF_pivot_screw_right_gear','REF_pivot_washer_right_gear','REF_pivot_locknut_right_gear'))
offset(gear,('idler_left','idler_right'),(0,0,14))
offset(gear,'right_gear',(0,0,7))
offset(gear,'REF_pivot_washer_',(0,0,20))
offset(gear,'REF_pivot_screw_',(0,0,33))
draw(gear,'gear_drop',49,32,'03  /  Install the gear train','M05 first     /     M06 pair second     /     three M3 x 16 screws',
     'Keep the same tooth alignment as the full STEP. Lower each gear vertically onto its boss.',
     'Use a 0.5 mm washer under each screw head. Leave the gears free to turn. The nuts sit inside M01.')

joint = subset(['palm','bridge','waist','idler_left','idler_right','right_gear','drive_gear'],
               ('REF_mount_','REF_bridge_','REF_pivot_screw_idler','REF_pivot_washer_idler'))
for name in joint:
    if name.startswith(('REF_mount_screw_','REF_mount_washer_')):
        joint[name]=joint[name].translate((0,54,0))
    elif not name.startswith(('REF_mount_','REF_bridge_')) and name not in ['bridge','waist']:
        joint[name]=joint[name].translate((0,24,0))
draw(joint,'bridge_mount',20,19,'04  /  Mount the palm to the bridge','N02 bridge     +     M01 palm     /     four M2.5 x 14 through-bolts',
     'Secure N02 to the waist first. The four smaller bolts sit above the gears in two rows.',
     'Enter from the gear side. Fit washers and nuts behind N02. Add the jaws and passive links last.')
print('R4_PREVIEWS_WRITTEN')
