"""Export R4 as an assembly and 13 individual print/STEP pairs."""
import json
import shutil

import cadquery as cq
from r4 import (ROOT, R3, OUT, CFG, ASSEMBLY, PRINTS, CHANGES, assembly,
                signature, digest, input_paths)


def on_bed(part, name):
    orientation = {'base':0, 'base_wall':90, 'palm':90, 'bridge':-90}
    part = part.rotate((0,0,0),(1,0,0),orientation[name])
    box = part.BoundingBox()
    return part.translate((-(box.xmin+box.xmax)/2,-(box.ymin+box.ymax)/2,-box.zmin))


def main():
    for folder in ('step','stl','preview','validation'):
        (OUT/folder).mkdir(parents=True, exist_ok=True)
    source = {p.relative_to(ROOT).as_posix():digest(p) for p in input_paths()}
    parts = assembly()
    product = cq.Assembly(name='IPX896HV_2DOF_R4')
    inventory = {}
    for name,s in parts.items():
        if len(s.Solids())!=1 or not s.isValid():
            raise ValueError(f'Invalid single part: {name}')
        color = (.32,.42,.52)
        if name in ('palm','base_wall'): color = (.13,.58,.68)
        if name in ('drive_gear','bridge','palm_side_cover','yaw_coupler'): color = (.96,.57,.14)
        if 'claw' in name: color = (.22,.66,.48)
        if name.startswith('REF_'): color = (.24,.27,.31) if 'servo' in name else (.65,.68,.72)
        product.add(s,name=name,color=cq.Color(*color))
        if name not in PRINTS:
            continue
        file = PRINTS[name]
        cq.exporters.export(s,str(OUT/'step'/f'{file}.step'))
        target = OUT/'stl'/f'{file}.stl'
        if name in CHANGES:
            cq.exporters.export(on_bed(s,name),str(target),tolerance=.01,angularTolerance=.06)
        else:
            shutil.copyfile(R3/'stl'/target.name,target)
        inventory[file] = {'installed_as':name,'quantity':2 if file.endswith('_PRINT_2') else 1,
                           'changed_from_r3':name in CHANGES}
    product.export(str(ASSEMBLY))
    files = [ASSEMBLY] + [p for d in ['step','stl'] for p in sorted((OUT/d).glob('*'))]
    report = {'revision':CFG['revision'],'baseline':CFG['baseline'],'source_sha256':source,
              'exports_sha256':{p.relative_to(ROOT).as_posix():digest(p) for p in files},
              'inventory':inventory,'installed':{n:signature(s) for n,s in parts.items()}}
    (OUT/'validation/build.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'R4 exported {len(parts)} assembly solids and {len(inventory)} print types')


if __name__ == '__main__':
    main()
