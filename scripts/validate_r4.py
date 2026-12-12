"""Inspect the exported R4 solids, meshes, assembly operations and motion."""
import itertools
import json
import math
import struct

import cadquery as cq
import numpy as np

from r3 import gripper_frame, moving, jaw_hardware, original_pose
from r4 import (ROOT, R3, OUT, PRINTS, CFG, WALL, WALL_SEAT, SPLIT_X, SZ,
                MOUNT, MOUNT_HOLES, GEAR_CENTERS, WAIST_NORMAL,
                X, Y, Z, yc, zc, box, cylinder, digest, read_assembly, signature, waist_bolts)

LIMIT = .01
issues = []
report = {'revision':CFG['revision'], 'threshold_mm3':LIMIT,
          'scope':'Nominal rigid solids. Sampled translations and angles. Hardware uses unthreaded envelopes. The lead is a routing gauge. Printer error, cable stiffness, vendor center screws, loads and wear require bench checks.',
          'meshes':{},'hardware':{},'paths':{},'motion':[],'yaw':[],'failures':issues}


def check(test, detail):
    if not test:
        issues.append(detail)
        print('FAIL',detail,flush=True)


def bounds(obj):
    b = obj.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)


def overlap(a,b):
    return all(min(a[k+3],b[k+3])-max(a[k],b[k]) > 1e-5 for k in range(3))


def interference(movers, obstacles=None):
    """Use a bounding box only for rejection, then measure the common solid."""
    a = {name:bounds(obj) for name,obj in movers.items()}
    if obstacles is None:
        obstacles, b = movers, a
        pairs = itertools.combinations(movers,2)
    else:
        b = {name:bounds(obj) for name,obj in obstacles.items()}
        pairs = itertools.product(movers,obstacles)
    hits = []
    for i,j in pairs:
        if not overlap(a[i],b[j]):
            continue
        v = movers[i].intersect(obstacles[j]).Volume()
        if not math.isfinite(v) or v>LIMIT:
            hits.append([i,j,round(v,6)])
    return hits


def select(*keys):
    return {k:s for k,s in parts.items() if any(k==tag or (tag.endswith('_') and k.startswith(tag)) for tag in keys)}


def path(label, movers, obstacles, translations):
    # Translate each group as one rigid unit; do not count any intentional
    # contacts within it as obstacles to the motion of the whole group.
    obstacle_bounds = {n:bounds(s) for n,s in obstacles.items()}
    initial = {n:bounds(s) for n,s in movers.items()}
    hits = []
    for vec in translations:
        for n,s in movers.items():
            box1 = tuple(v+vec[i%3] for i,v in enumerate(initial[n]))
            close = [k for k,b in obstacle_bounds.items() if overlap(box1,b)]
            if not close:
                continue
            moved = s.translate(vec)
            for k in close:
                v = moved.intersect(obstacles[k]).Volume()
                if v>LIMIT or not math.isfinite(v):
                    hits.append([n,k,list(vec),round(v,6)])
    report['paths'][label] = {'samples':len(translations),'collisions':hits}
    check(not hits,f'{label}: {hits[:2]}')
    print('PATH',label,len(translations),len(hits),flush=True)


def line(vec, offsets):
    return [tuple(float(q*d) for q in vec) for d in offsets]


def mesh_check(p):
    raw = p.read_bytes()
    n = struct.unpack_from('<I',raw,80)[0]
    assert len(raw)==84+n*50,p
    tris = np.frombuffer(raw,dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')],offset=84)['v'].astype(float)
    assert np.isfinite(tris).all() and abs(tris[:,:,2].min())<.0001,p
    _,idx = np.unique(np.round(tris.reshape(-1,3),5),axis=0,return_inverse=True)
    f = idx.reshape(-1,3)
    dirs = np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    _,edge,count = np.unique(np.sort(dirs,axis=1),axis=0,return_inverse=True,return_counts=True)
    winding = np.bincount(edge,weights=np.sign(dirs[:,0]-dirs[:,1]))
    volume = np.einsum('ij,ij->i',tris[:,0],np.cross(tris[:,1],tris[:,2])).sum()/6
    area = np.linalg.norm(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]),axis=1)
    check(np.all(count==2) and np.all(winding==0) and volume>0 and area.min()>1e-9,'STL mesh '+p.name)
    report['meshes'][p.stem] = {'triangles':n,'signed_volume_mm3':round(volume,5)}
    return tris


def ray_hits(tris,x,y):
    # Count the actual triangle surfaces along a ray normal to the print bed.
    a,b,c = np.moveaxis(tris,1,0)
    ab,ac = b-a,c-a
    d = ab[:,0]*ac[:,1] - ab[:,1]*ac[:,0]
    ok = abs(d)>1e-10
    u = ((x-a[:,0])*ac[:,1]-(y-a[:,1])*ac[:,0])/np.where(ok,d,1)
    v = ((y-a[:,1])*ab[:,0]-(x-a[:,0])*ab[:,1])/np.where(ok,d,1)
    hit = ok & (u>=-1e-7) & (v>=-1e-7) & (u+v<=1.0000001)
    return np.unique(np.round((a[:,2]+u*ab[:,2]+v*ac[:,2])[hit],5))


def verify_prints(build):
    assert set(build['inventory'])=={p.stem for p in (OUT/'stl').glob('*.stl')}==set(PRINTS.values())
    assert set(build['inventory'])=={p.stem for p in (OUT/'step').glob('*.step')}
    for name,item in build['inventory'].items():
        p = OUT/'stl'/(name+'.stl')
        tris = mesh_check(p)
        if not item['changed_from_r3']:
            assert p.read_bytes()==(R3/'stl'/p.name).read_bytes(),name
        key = item['installed_as']
        imported = cq.importers.importStep(str(OUT/'step'/(name+'.step'))).solids().vals()
        assert len(imported)==1 and imported[0].isValid(),name
        assert np.allclose(signature(imported[0]),signature(parts[key]),atol=.002,rtol=1e-6),name
        check(abs(report['meshes'][name]['signed_volume_mm3']/parts[key].Volume()-1)<.005,'STL volume '+name)
        # Independently check the printable bolt passages. M01/M09 have the
        # rear/outside face down; N02 is printed on its opposite face.
        if key in ['palm','bridge','base_wall']:
            b = bounds(parts[key])
            sign = 1 if key=='bridge' else -1
            pts = MOUNT_HOLES if key!='base_wall' else [(x,WALL['z']) for x in WALL['x']]
            for x,z in pts:
                for dx,dz in [(0,0),(1.25,0),(-1.25,0),(0,1.25),(0,-1.25)]:
                    hits = ray_hits(tris,x+dx-(b[0]+b[3])/2,sign*(z+dz-(b[2]+b[5])/2))
                    check(not len(hits),f'Blocked STL passage {name} at {x},{z}')
    report['exchange'] = {'part_steps':len(PRINTS),'assembly_solids':len(parts),
                          'printed_pieces':sum(i['quantity'] for i in build['inventory'].values()),
                          'reference_solids':sum(n.startswith('REF_') for n in parts)}
    print('EXCHANGE',report['exchange'],flush=True)


def opening_paths():
    bare = select('palm')
    top_nuts = select('REF_cover_nut_')
    path('preload both cover nuts',top_nuts,bare,line(Z,[42,32,25,20,15,10,5,2,1,0]))
    preload = {}
    for n,(x,y) in GEAR_CENTERS.items():
        key = 'REF_pivot_locknut_'+n
        offsets = [(float(dx),0,-5) for dx in np.linspace(-55,0,23)] + line(Z,[-4,-3,-2,-1,-.5,0])
        path('insert locknut '+n,select(key),{**bare,**top_nuts,**preload},offsets)
        preload[key] = parts[key]
    main = {**bare,**top_nuts,**preload,**select('REF_servo_ear_nut_3','REF_servo_ear_nut_4')}
    cover = select('palm_side_cover','REF_servo_ear_nut_1','REF_servo_ear_nut_2')
    for i in range(1,5):
        key = 'REF_servo_ear_nut_'+str(i)
        x = parts[key].Center().x
        path(f'ear nut {i}',select(key),{**bare,**select('palm_side_cover')},
             [(float(dx),0,7.15) for dx in np.linspace(-60-x,0,20)]+line(Z,[6,5,4,3,2,1,0]))
    pack = select('drive_gear','REF_gripper_servo','REF_gripper_metal_horn','REF_gripper_button_')
    slide = line(X,[*range(-45,1),-.75,-.5,-.25,-.1])
    slide.sort()
    path('opening motor with horn and drive',pack,main,slide)
    path('N03 side cover',cover,{**main,**pack},slide)
    tie = select('REF_cover_screw_','REF_cover_washer_')
    path('cover bolts and washers',tie,{**main,**cover,**pack},line(X,[-37,-30,-24,-17,-9,-4,-1,0]))
    ears = select('REF_servo_ear_screw_','REF_servo_ear_washer_')
    path('opening servo screws from motor side',ears,{**main,**pack,**cover,**tie},line(Z,[-25,-15,-10,-5,-1,0]))
    ready = {**main,**pack,**cover,**tie,**ears}
    # Fit the two larger gears first. Lowering M05 after the idlers can foul their rims.
    for n in ('right_gear','idler_left','idler_right'):
        path('vertical drop '+n,select(n),ready,line(Z,[30,25,22,20,18,16,14,12,10,8,6,5,4,3.5,3,2.5,2,1.5,1,.5,.25,.1,0]))
        ready[n] = parts[n]
    for n in GEAR_CENTERS:
        group = select('REF_pivot_screw_'+n,'REF_pivot_washer_'+n)
        path('top down pivot '+n,group,ready,line(Z,[25,20,15,10,6,3,1,0]))
        ready.update(group)
        x,y = GEAR_CENTERS[n]
        path('pivot driver '+n,{'tool':zc(x,y,2,parts['REF_pivot_screw_'+n].BoundingBox().zmax,170)},ready,[(0,0,0)])
    # The module mounts after the gear pivots and before adding the long links.
    stationary = select('waist','bridge','REF_bridge_','REF_mount_nut_','REF_mount_backwasher_')
    path('module onto N02',ready,stationary,line(Y,[60,40,30,20,10,5,2,1,.5,0]))
    path('four M2.5 through-bolts',select('REF_mount_screw_','REF_mount_washer_'),
         {**stationary,**ready},line(Y,[65,45,30,20,16,14,10,7,5,3,1,0]))
    tools = {f'key_{i}':yc(x,z,2,MOUNT['face_y']+3,165) for i,(x,z) in enumerate(MOUNT_HOLES)}
    path('four straight M2.5 drivers',tools,{**ready,**stationary},[(0,0,0)])
    ready.update(stationary)
    ready.update(select('REF_mount_'))
    jaws = select('claw_left','claw_right')
    path('jaws from below',jaws,ready,line(Z,[-35,-25,-15,-10,-7,-5,-3,-2,-1,0]))
    ready.update(jaws)
    links = select('link_left','link_right')
    path('passive links from above',links,ready,line(Z,[30,20,15,10,7,5,3,2,1,0]))
    ready.update(links)
    path('four jaw screws from above',select('REF_jaw_screw_','REF_jaw_top_washer_'),ready,
         line(Z,[22,17,12,8,5,3,1,0]))
    path('passive link fixed screws',select('REF_pivot_screw_link_left','REF_pivot_screw_link_right'),
         ready,line(Z,[24,20,15,10,7,4,1,0]))
    tip = parts['REF_pivot_screw_idler_left'].BoundingBox().zmin
    flange = parts['drive_gear'].intersect(box(-40,5,35,78,109.99,114.5).cut(zc(SPLIT_X,42.5-SZ,6.1,109,115)))
    gap = tip-flange.BoundingBox().zmax
    report['hardware']['left_idler_tip_to_flange_axial_mm'] = round(gap,4)
    check(gap>=1.5,'Insufficient M02 flange clearance')
    for n in GEAR_CENTERS:
        bolt = parts['REF_pivot_screw_'+n]
        nut = parts['REF_pivot_locknut_'+n]
        extension = nut.BoundingBox().zmin - bolt.BoundingBox().zmin
        check(extension>=.5,'Incomplete gear locknut engagement '+n)
        report['hardware'][n+'_thread_beyond_nut_mm'] = round(extension,4)


def cable_gauge(index):
    """A 5 mm round lead with a 90 degree bend from either short end of the case."""
    x = WALL['cable_exit_x'][index]
    outlet = (-30,10.5)[index]
    sign = (-1,1)[index]
    z = 19.25
    r = WALL['test_lead_diameter']/2
    radius = 5.
    center = x-sign*radius
    tangent = .5-radius
    # Trim the torus to an exact quarter to keep the straight ends tangent.
    elbow = cq.Solid.makeTorus(radius,r,(center,tangent,z),Z)
    xmin,xmax = sorted([center,x+sign*(r+1)])
    elbow = elbow.intersect(box(xmin,xmax,tangent,5,10,30))
    straight = cylinder((outlet,.5,z),(sign,0,0),r,abs(center-outlet))
    return straight.fuse(elbow,yc(x,z,r,-65,tangent)).clean()


def base_paths():
    base = select('base')
    motor = select('REF_yaw_servo')
    wall = select('base_wall')
    wall_nuts = select('REF_wall_nut_')
    path('M03 top nut slots',wall_nuts,base,line(Z,[20,12,9,7,5,3,1,0]))
    path('yaw servo through open front',motor,{**base,**wall_nuts},line(Y,range(-40,1)))
    ears = select('REF_yaw_ear_')
    for i in [2,4,1,3]:
        underside = select('REF_yaw_ear_nut_'+str(i),'REF_yaw_ear_backwasher_'+str(i))
        path(f'yaw ear nut and washer {i}',underside,{**base,**motor,**wall_nuts},line(Y,[-35,-25,-20,-16,-12,-8,-4,-1,0]))
    path('yaw ear screws',select('REF_yaw_ear_screw_','REF_yaw_ear_washer_'),
         {**base,**motor,**select('REF_yaw_ear_nut_','REF_yaw_ear_backwasher_')},line(Z,[30,20,15,10,5,2,0]))
    fixed = {**base,**motor,**ears,**wall_nuts}
    for index,side in enumerate(['left','right']):
        lead = cable_gauge(index)
        assert lead.isValid() and len(lead.Solids())==1
        path('yaw lead '+side,{'routing_gauge':lead},fixed,[(0,0,0)])
        path('close M09 over '+side+' lead',wall,{**fixed,'routing_gauge':lead},line(Y,range(-35,1)))
        clearance = lead.distance(parts['base_wall'])
        check(clearance>2,'Cable notch margin '+side)
        report['hardware'][side+'_lead_to_wall_mm'] = round(clearance,3)
    path('wall screws and washers',select('REF_wall_screw_','REF_wall_washer_'),{**fixed,**wall},line(Y,[-30,-20,-16,-12,-8,-4,-2,-1,0]))
    tools = {f'key_{i}':yc(x,WALL['z'],2,-70,WALL_SEAT-3.5) for i,x in enumerate(WALL['x'])}
    path('wall drivers',tools,{**fixed,**wall},[(0,0,0)])
    waist = select('waist','yaw_coupler','REF_yaw_metal_horn','REF_yaw_button_','REF_waist_')
    path('preassembled yaw rotor onto bare shaft',waist,{**fixed,**wall,**select('REF_wall_')},line(Z,[40,25,15,10,7,5,3,1,0]))
    path('center screw driver through waist',{'driver':zc(0,.5,2.5,54.851,170)},waist,[(0,0,0)])
    bridge = select('bridge')
    path('bridge seats on waist',bridge,waist,line(Y,[50,35,20,10,5,3,2,1.5,1,.75,.5,.25,.1,0]))
    path('M5 bolts before palm',select('REF_bridge_screw_'),{**bridge,**waist,**select('REF_bridge_nut_','REF_bridge_washer_')},
         line(WAIST_NORMAL,[32,25,22,18,15,10,5,3,1,0]))
    keys = {f'M5_{i}':cylinder((cq.Vector(*pt)+cq.Vector(*WAIST_NORMAL)*16).toTuple(),WAIST_NORMAL,2.4,65)
            for i,pt in enumerate(waist_bolts())}
    path('M5 drivers before palm',keys,{**bridge,**waist},[(0,0,0)])


def yaw_and_stroke():
    fixed = select('base','base_wall','REF_wall_','REF_yaw_ear_','REF_yaw_servo')
    rotating = {k:s for k,s in parts.items() if k not in fixed}
    for angle in range(-45,46,5):
        # Pure yaw preserves Z. Reject elevated solids before rotating.
        objects = {k:s.rotate((0,.5,0),(0,.5,1),angle) for k,s in rotating.items()
                   if s.BoundingBox().zmin < 53}
        hits = interference(objects,fixed)
        report['yaw'].append({'degrees':angle,'collisions':hits})
        check(not hits,f'yaw {angle}: {hits}')
    print('YAW',len(report['yaw']),flush=True)
    sample_data = json.loads((ROOT/'output/validation/gear_engagement.json').read_text())
    phases = {float(s['input_opening_deg']):s['contact_poses'] for s in sample_data['chain_samples']}
    def phase(direction,angle):
        if direction=='ideal':
            return None
        row = next(s for s in phases[angle] if s['direction']==direction)['gear_angles_2d']
        return dict(zip(('drive','left','right','output'),[row[k] for k in ('17','7','11','16')]))
    # Keep all fixed fasteners. The unchanged gear teeth and four-bar motions
    # use the R2 gear phases already checked at both backlash limits.
    stationary = select('palm','palm_side_cover','REF_pivot_','REF_cover_','REF_servo_ear_','REF_mount_','bridge','REF_bridge_')
    report['closing'] = {}
    for direction in ['ideal','opening','closing']:
        trial = []
        for t in [1,1.5,2,2.5,3,3.5]:
            angles = phase(direction,t)
            shapes,_ = moving(t,angles)
            overlap_vol = shapes['claw_left'].intersect(shapes['claw_right']).Volume()
            orig = original_pose(t,angles)
            trial.append((t,overlap_vol,orig['claw_left'].distance(orig['claw_right'])))
        lo = max(s[0] for s in trial if s[1]>LIMIT)
        hi = min(s[0] for s in trial if s[0]>lo and s[1]<=LIMIT)
        clearance = min(s[2] for s in trial if lo<=s[0]<=hi)
        report['closing'][direction] = {'bracket_deg':[lo,hi],'original_jaw_clearance_mm':clearance}
        check(lo>.5 and clearance>4.9,'Jaw contact order '+direction)
        for t in [hi,4,8,12,16,20,24,28,32,36]:
            shapes,error = moving(t,phase(direction,t))
            group = {k:gripper_frame(s) for k,s in {**shapes,**jaw_hardware(shapes)}.items()}
            hits = interference(group,stationary)
            # Check the entire moving jaw stack, including the four locknuts.
            jaws = {k:s for k,s in group.items() if 'jaw' in k or 'claw' in k}
            hits += interference(jaws)
            hits += interference(jaws,{k:s for k,s in group.items() if k not in jaws})
            report['motion'].append({'direction':direction,'degrees':t,'link_error_mm':error,'collisions':hits})
            check(not hits and error<.001,f'{direction} {t}: {hits}')
            print('MOTION',direction,t,len(hits),flush=True)
    for t in [0,.5,1]:
        v = parts['palm'].intersect(gripper_frame(moving(t)[0]['drive_gear'])).Volume()
        report.setdefault('stop_mm3',{})[str(t)] = v
        check((v>LIMIT)==(t==0),'Closing stop '+str(t))


def main():
    global parts
    if not __debug__:
        raise RuntimeError('Run without -O to keep geometry assertions active')
    build_file = OUT/'validation/build.json'
    build = json.loads(build_file.read_text())
    hashes = {**build['source_sha256'],**build['exports_sha256']}
    for file in [build_file,ROOT/'scripts/validate_r4.py']:
        hashes[file.relative_to(ROOT).as_posix()] = digest(file)
    assert all(digest(ROOT/p)==h for p,h in hashes.items()),'Stale build'
    parts = read_assembly()
    verify_prints(build)
    report['static_collisions'] = interference(parts)
    check(not report['static_collisions'],str(report['static_collisions']))
    print('STATIC',report['static_collisions'],flush=True)
    base_paths()
    opening_paths()
    yaw_and_stroke()
    assert all(digest(ROOT/p)==h for p,h in hashes.items()),'Inputs changed during run'
    report['validated_inputs_sha256'] = hashes
    report['passed'] = not issues
    (OUT/'validation/r4_checks.json').write_text(json.dumps(report,indent=2)+'\n')
    if issues:
        raise RuntimeError(issues)
    print('R4_VALIDATION_PASS')


if __name__=='__main__':
    main()
