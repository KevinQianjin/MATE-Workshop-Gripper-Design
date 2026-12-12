"""Build the R3 repair set and complete assembly without replacing R2 baseline files."""
import hashlib
import json
import shutil
import cadquery as cq
from r3 import (ROOT,BASE,OUT,P,R,D,read_base,gripper_frame,make_support,
                make_jaws,gear_with_clearance,moving,tie_hardware,jaw_hardware,servo_hardware)

for folder in ['step','stl','brep','preview','validation']:
    (OUT/folder).mkdir(parents=True,exist_ok=True)


def bed(shape,axis='y',flip=True):
    if axis=='y':shape=shape.rotate((0,0,0),(1,0,0),-90 if flip else 90)
    if axis=='x':shape=shape.rotate((0,0,0),(0,1,0),90)
    b=shape.BoundingBox()
    return shape.translate((-(b.xmin+b.xmax)/2,-(b.ymin+b.ymax)/2,-b.zmin))


main,cover,support_datums=make_support()
jaws,jaw_datums=make_jaws()
changed={
    'M01_palm_IPX896HV':(main,'y',True),
    'N03_palm_side_cover':(cover,'x',False),
    'M07_left_jaw_clearance':(jaws['left'],'y',False),
    'M08_right_jaw_clearance':(jaws['right'],'y',False),
    'M05_right_gear_involute':(gear_with_clearance('M05_right_gear_involute',(11.4856,-13.7218)),'y',True),
    'M06_small_gear_involute_PRINT_2':(gear_with_clearance('M06_small_gear_involute_PRINT_2',(-10.808355,-1.9993)),'y',True)
}
inventory={}
for name,(s,axis,flip) in changed.items():
    assert s.isValid() and len(s.Solids())==1,name
    cq.exporters.export(s,str(OUT/'step'/f'{name}.step'))
    cq.exporters.export(bed(s,axis,flip),str(OUT/'stl'/f'{name}.stl'),tolerance=.01,angularTolerance=.06)
    s.exportBrep(str(OUT/'brep'/f'{name}.brep'))
    inventory[name]={'quantity':2 if name.endswith('PRINT_2') else 1,'treatment':'R3 modified/new','volume_mm3':s.Volume()}

unchanged=['M02_drive_gear_horn_adapter','M03_base_IPX896HV','M04_original_waist_horn_interface','N01_yaw_horn_coupler','N02_gripper_to_waist_bridge','U03_linkage_PRINT_2','U06_base_wall']
for name in unchanged:
    for suffix,folder in [('stl','stl'),('step','step'),('brep','brep')]:
        source=BASE/folder/f'{name}.{suffix}'
        if source.exists():shutil.copy2(source,OUT/folder/source.name)
    inventory[name]={'quantity':2 if name.endswith('PRINT_2') else 1,'treatment':'Unchanged R2 file','stl_sha256':hashlib.sha256((BASE/'stl'/f'{name}.stl').read_bytes()).hexdigest()}

moving_parts,_=moving(R['closing']['display_opening_deg'])
parts={name:read_base('assembly_'+name) for name in ['base','base_wall','yaw_coupler','waist','bridge','REF_yaw_servo','REF_gripper_servo','REF_yaw_metal_horn','REF_gripper_metal_horn']}
parts.update({'palm':gripper_frame(main),'palm_side_cover':gripper_frame(cover)})
parts.update({name:gripper_frame(s) for name,s in moving_parts.items()})
servo,ear_hardware=servo_hardware()
parts['REF_gripper_servo']=gripper_frame(servo)
hardware={**tie_hardware(support_datums),**jaw_hardware(moving_parts),**ear_hardware}
parts.update({name:gripper_frame(s) for name,s in hardware.items()})

assembly=cq.Assembly(name='IPX896HV_2DOF_R3_FIT_CHECK')
for name,s in parts.items():
    color=(.16,.55,.65) if name=='palm' else (.22,.66,.48) if 'claw' in name else (.92,.58,.15) if name in ['palm_side_cover','drive_gear','bridge','yaw_coupler'] else (.65,.68,.72) if name.startswith('REF_') else (.35,.41,.48)
    assembly.add(s,name=name,color=cq.Color(*color))
    s.exportBrep(str(OUT/'brep'/f'assembly_{name}.brep'))
assembly.save(str(OUT/'IPX896HV_2DOF_R3_assembly.step'))

baseline_paths=[ROOT/'parameters.json',BASE/'validation/gear_engagement.json',BASE/'validation/datums.json']+sorted((BASE/'brep').glob('*.brep'))
baseline_hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in baseline_paths if not p.name.startswith('DEBUG_')}
report={'revision':R['revision'],'baseline_commit':R['baseline_commit'],'baseline_inputs_sha256':baseline_hashes,
        'main_part_types':len(inventory),'printed_pieces':sum(v['quantity'] for v in inventory.values()),
        'assembly_solids':len(parts),'reference_solids':sum(n.startswith('REF_') for n in parts),
        'inventory':inventory,'support':support_datums,'jaws':jaw_datums,
        'display_opening_deg':R['closing']['display_opening_deg']}
(OUT/'validation/build.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:report[k] for k in ['revision','main_part_types','printed_pieces','assembly_solids','reference_solids']},indent=2))
