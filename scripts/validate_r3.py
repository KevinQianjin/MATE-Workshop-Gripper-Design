"""Validate R3 exchange files, installation, fastener access and closing contact.

Rigid CAD checks do not establish printed strength or actual servo compatibility.
"""
import hashlib
import itertools
import json
import math
import struct
import numpy as np
import cadquery as cq
from r3 import (ROOT,BASE,OUT,P,R,SX,SZ,read_base,read_r3,local_frame,original_pose,
                moving,tie_hardware,jaw_hardware,hex_nut,cylinder,box,ear_centers,servo_hardware,D)

build=json.loads((OUT/'validation/build.json').read_text())
input_paths=[ROOT/rel for rel in build['baseline_inputs_sha256']]
input_paths += [ROOT/rel for rel in ['parameters_r3.json','scripts/r3.py','scripts/motion.py','scripts/validate_r3.py','upstream/cad/step/assembled-gripper.step']]
input_paths += [OUT/'validation/build.json',OUT/'IPX896HV_2DOF_R3_assembly.step']
input_paths += [p for folder in ['brep','step','stl'] for p in sorted((OUT/folder).glob('*')) if p.is_file()]
input_hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in input_paths}
report={'revision':R['revision'],'scope':'Rigid reference geometry; nominal purchased hardware. Sampled paths and motion, no load, tolerance stack, cable sweep or physical fit validation.',
        'baseline_hashes_verified':0,'exchange':{},'static_intersections':[],
        'installation':[],'fastener_access':[],'closing':{},'motion':[],'yaw':[]}
failures=[]


def bounds_overlap(a,b):
    a,b=a.BoundingBox(),b.BoundingBox()
    return all(min(x1,x3)-max(x0,x2)>1e-5 for x0,x1,x2,x3 in [(a.xmin,a.xmax,b.xmin,b.xmax),(a.ymin,a.ymax,b.ymin,b.ymax),(a.zmin,a.zmax,b.zmin,b.zmax)])


def intersections(parts,skip=None):
    result=[]
    for (na,a),(nb,b) in itertools.combinations(parts.items(),2):
        if skip and skip(na,nb): continue
        if not bounds_overlap(a,b): continue
        volume=a.intersect(b).Volume()
        if volume>.01: result.append({'a':na,'b':nb,'volume_mm3':round(volume,6)})
    return result


for rel,digest in build['baseline_inputs_sha256'].items():
    assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==digest,rel
    report['baseline_hashes_verified']+=1

for path in sorted((OUT/'step').glob('*.step'))+[OUT/'IPX896HV_2DOF_R3_assembly.step']:
    solids=cq.importers.importStep(str(path)).solids().vals()
    expected=build['assembly_solids'] if 'assembly' in path.stem else 1
    assert len(solids)==expected and all(s.isValid() for s in solids),path.name
    report['exchange'][path.relative_to(OUT).as_posix()]={'valid_solids':len(solids)}

for path in sorted((OUT/'stl').glob('*.stl')):
    raw=path.read_bytes();count=struct.unpack_from('<I',raw,80)[0]
    assert len(raw)==84+50*count,path.name
    data=np.frombuffer(raw,dtype=np.dtype([('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')]),offset=84,count=count)
    v=data['v'].astype(float)
    assert np.isfinite(v).all() and abs(v[:,:,2].min())<1e-4,path.name
    _,inverse=np.unique(np.round(v.reshape(-1,3),5),axis=0,return_inverse=True)
    f=inverse.reshape(-1,3)
    directed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    _,edge,counts=np.unique(np.sort(directed,axis=1),axis=0,return_inverse=True,return_counts=True)
    winding=np.bincount(edge,weights=np.where(directed[:,0]<directed[:,1],1,-1))
    volume=np.einsum('ij,ij->i',v[:,0],np.cross(v[:,1],v[:,2])).sum()/6
    assert np.all(counts==2) and np.all(winding==0) and volume>0,path.name
    report['exchange'][path.relative_to(OUT).as_posix()]={'closed_oriented_manifold':True,'triangles':count,'volume_mm3':volume}
    item=build['inventory'][path.stem]
    if 'stl_sha256' in item: assert hashlib.sha256(raw).hexdigest()==item['stl_sha256'],path.name

# Enlarging only the three gear through-bores must not change the gear rims.
report['gear_changes']={}
for name,center in [('M05_right_gear_involute',(11.4856,-13.7218)),('M06_small_gear_involute_PRINT_2',(-10.808355,-1.9993))]:
    old,new=read_base(name),read_r3(name)
    core=cylinder(2,40,(center[0],0,center[1]))
    difference=old.cut(core).cut(new.cut(core)).Volume()+new.cut(core).cut(old.cut(core)).Volume()
    assert difference<.001,name
    report['gear_changes'][name]={'outside_bore_difference_mm3':difference,'through_bore_mm':R['gear_through_bore_diameter']}

assembled={p.stem.removeprefix('assembly_'):cq.Shape.importBrep(str(p)) for p in (OUT/'brep').glob('assembly_*.brep')}
report['static_intersections']=intersections(assembled)
if report['static_intersections']:failures.append('Static assembly interference')
print('STATIC',len(report['static_intersections']),flush=True)

main=read_r3('M01_palm_IPX896HV');cover=read_r3('N03_palm_side_cover')
pack={'drive':moving(R['closing']['display_opening_deg'])[0]['drive_gear'],
      'servo':local_frame(read_base('assembly_REF_gripper_servo')),
      'horn':local_frame(read_base('assembly_REF_gripper_metal_horn'))}
for dx in [-60,-45,-30,-20,-15,-10,-5,-3,-2,-1,0]:
    row={'translation_x_mm':dx,
         'pack_into_main_mm3':{n:main.intersect(s.translate((dx,0,0))).Volume() for n,s in pack.items()},
         'cover_closure_mm3':{n:cover.translate((dx,0,0)).intersect(s).Volume() for n,s in {**pack,'main':main}.items()}}
    report['installation'].append(row)
    if max([*row['pack_into_main_mm3'].values(),*row['cover_closure_mm3'].values()])>.01:failures.append(f'Installation at {dx}')
print('INSTALLATION',len(report['installation']),flush=True)

# Insert nuts before idlers/links, then fit the cover bolts from its outer face.
for i,joint in enumerate(build['support']['joints'],1):
    y,z=joint['y'],joint['z'];nx=joint['nut_center_x']
    volumes=[]
    for dy in [40,25,15,10,5,2,0]:
        nut=hex_nut((nx-1.2,y+dy,z),2.4,'x')
        volumes.append(max(nut.intersect(s).Volume() for s in [main,cover,*pack.values()]))
    tool=cylinder(2,80,(joint['head_bearing_x']-83.5,y,z),(1,0,0))
    tool_volume=max(tool.intersect(s).Volume() for s in [main,cover,*pack.values()])
    row={'joint':i,'max_nut_insertion_overlap_mm3':max(volumes),'driver_overlap_mm3':tool_volume}
    report['fastener_access'].append(row)
    if max(max(volumes),tool_volume)>.01:failures.append(f'Cover tool access {i}')

servo_with_holes,ear_hardware=servo_hardware()
for i,(x,z) in enumerate(ear_centers(),1):
    front=D['gripper_carrier_front_y'];volumes=[]
    # Slide under the palm at Y=-5, then lower into the pocket. A straight
    # approach from above the palm is blocked, so it is not an assembly step.
    path=[(px,-5) for px in np.linspace(-60,x,12)]
    path += [(x,py) for py in np.linspace(-5,front,9)]
    for px,py in path:
        nut=hex_nut((px,py,z),2.4,rotation=30)
        volumes.append(max(nut.intersect(s).Volume() for s in [main,cover]))
    rear=D['gripper_ear_front_y']-(P['servo']['ear_top_height']-P['servo']['ear_bottom_height'])
    tool=cylinder(2,50,(x,rear-53.5,z))
    tool_volume=max(tool.intersect(s).Volume() for s in [main,cover,*pack.values()])
    report['fastener_access'].append({'servo_ear':i,'max_nut_insertion_overlap_mm3':max(volumes),'driver_overlap_mm3':tool_volume})
    if max(max(volumes),tool_volume)>.01:failures.append(f'Servo-ear tool access {i}')

gear_samples=json.loads((BASE/'validation/gear_engagement.json').read_text())['chain_samples']
lookup={round(sample['input_opening_deg'],6):sample for sample in gear_samples}


def contact_angles(opening,direction):
    if direction=='ideal':return None
    sample=lookup[round(opening,6)]
    g=next(p['gear_angles_2d'] for p in sample['contact_poses'] if p['direction']==direction)
    return {'drive':g['17'],'left':g['7'],'right':g['11'],'output':g['16']}


for direction in ['ideal','opening','closing']:
    samples=[]
    for opening in np.arange(.5,4.01,.5):
        g=contact_angles(float(opening),direction)
        current,_=moving(float(opening),g);original=original_pose(float(opening),g)
        penetration=current['claw_left'].intersect(current['claw_right']).Volume()
        samples.append({'opening_deg':float(opening),'jaw_overlap_mm3':penetration,
                        'jaw_gap_mm':current['claw_left'].distance(current['claw_right']),
                        'original_boss_clearance_mm':original['claw_left'].distance(original['claw_right'])})
    overlapping=[s for s in samples if s['jaw_overlap_mm3']>.01]
    clear=[s for s in samples if s['jaw_overlap_mm3']<=.01]
    assert overlapping and clear,direction
    lower=max(s['opening_deg'] for s in overlapping)
    upper=min(s['opening_deg'] for s in clear if s['opening_deg']>lower)
    clearance=min(s['original_boss_clearance_mm'] for s in samples if lower<=s['opening_deg']<=upper)
    if lower<=R['closing']['hard_stop_opening_deg'] or clearance<1:failures.append(f'Unsafe closing order: {direction}')
    report['closing'][direction]={'pad_contact_bracket_deg':[lower,upper],'minimum_original_boss_clearance_in_bracket_mm':clearance,'samples':samples}
    print('CLOSING',direction,[lower,upper],clearance,flush=True)

# Include full nominal fastener envelopes at the last separated closing sample
# and through the useful opening stroke. Gear rim contacts inherit R2 checks.
unchanged_motion={'drive_gear','right_gear','idler_left','idler_right','link_left','link_right'}
for direction in ['ideal','opening','closing']:
    upper=report['closing'][direction]['pad_contact_bracket_deg'][1]
    angles=sorted({upper,4.,8.,12.,16.,20.,24.,28.,32.,36.})
    for opening in angles:
        g=contact_angles(opening,direction);current,error=moving(opening,g)
        all_parts={'palm':main,'palm_side_cover':cover,**current,**jaw_hardware(current),**tie_hardware(build['support'])}
        hits=intersections(all_parts,lambda a,b:a in unchanged_motion and b in unchanged_motion)
        row={'direction':direction,'opening_deg':opening,'intersections':hits,'linkage_error_mm':error}
        report['motion'].append(row)
        if hits:failures.append(f'Motion {direction} {opening}')
        print('MOTION',direction,opening,'hits',len(hits),flush=True)

# The fixed stop must stop additional closing but not obstruct normal opening.
report['hard_stop']={}
for opening in [0.,R['closing']['hard_stop_opening_deg'],1.,4.,36.]:
    volume=main.intersect(moving(opening)[0]['drive_gear']).Volume()
    report['hard_stop'][str(opening)]=volume
    if (opening==0 and volume<.01) or (opening>0 and volume>.01):failures.append(f'Stop {opening}')

fixed={n:assembled[n] for n in ['base','base_wall']}
for yaw in [-45,0,45]:
    hits=[]
    for name,s in assembled.items():
        if name in ['base','base_wall','REF_yaw_servo']:continue
        rotated=s.rotate((0,P['yaw']['axis_offset_y'],0),(0,P['yaw']['axis_offset_y'],1),yaw)
        for other,b in fixed.items():
            if bounds_overlap(rotated,b):
                volume=rotated.intersect(b).Volume()
                if volume>.01:hits.append({'a':name,'b':other,'volume_mm3':volume})
    report['yaw'].append({'degrees':yaw,'intersections':hits})
    if hits:failures.append(f'Yaw {yaw}')

report['passed']=not failures;report['failures']=failures
assert all(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==digest for rel,digest in input_hashes.items()),'Inputs changed during validation'
report['validated_inputs_sha256']=input_hashes
(OUT/'validation/r3_checks.json').write_text(json.dumps(report,indent=2))
assert not failures,failures
print('R3_VALIDATION_PASS',flush=True)
