"""Create the English R3 assembly guide from the checked model previews."""
import json
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/r3'
report = json.loads((OUT / 'validation/r3_checks.json').read_text())
assert report['passed'], 'Validate R3 before generating the guide'
doc = fitz.open()
BLUE, GREY, ORANGE = (.09, .21, .29), (.30, .37, .42), (.75, .32, .04)
fonts = {False: fitz.Font('helv'), True: fitz.Font('hebo')}


def wrapped(value, width, size, bold=False):
    lines = []
    for paragraph in str(value).split('\n'):
        line = ''
        for word in paragraph.split():
            candidate = (line + ' ' + word).strip()
            if line and fonts[bold].text_length(candidate, fontsize=size) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    return lines


def text(page, value, y, size=10.5, bold=False, color=BLUE, x=36, width=523):
    for line in wrapped(value, width, size, bold):
        assert y < 785, ('Page overflow', len(doc), line)
        assert fonts[bold].text_length(line, fontsize=size) <= width + .01, line
        page.insert_text((x, y), line, fontname='hebo' if bold else 'helv', fontsize=size, color=color)
        y += size * 1.38
    return y


def page(title, subtitle):
    p = doc.new_page(width=595, height=842)
    p.draw_rect(fitz.Rect(0, 0, 595, 8), color=BLUE, fill=BLUE)
    text(p, title, 51, size=21, bold=True)
    text(p, subtitle, 76, size=10, color=GREY)
    p.draw_line((36, 795), (559, 795), color=(.8, .83, .85), width=.5)
    p.insert_text((36, 815), 'MATE Workshop | R3 CAD-checked prototype | Physical fit and load unverified', fontsize=9, color=GREY)
    p.insert_text((545, 815), str(len(doc)), fontsize=9, color=GREY)
    return p


def picture(p, name, top, bottom):
    p.insert_image(fitz.Rect(26, top, 569, bottom), filename=str(OUT / 'preview' / name), keep_proportion=True)


def table(p, rows, widths, y):
    for i, row in enumerate(rows):
        height = 10 + 12 * max(len(wrapped(value, width-12, 9, i == 0)) for value, width in zip(row, widths))
        assert y + height < 785
        p.draw_rect(fitz.Rect(36, y, 559, y+height), color=None, fill=BLUE if i == 0 else ((.95, .97, .98) if i % 2 == 0 else (1, 1, 1)))
        x = 36
        for value, width in zip(row, widths):
            text(p, value, y+14, size=9, bold=i == 0, color=(1, 1, 1) if i == 0 else BLUE, x=x+6, width=width-12)
            x += width
        y += height
    return y


p = page('R3 two-axis gripper', 'Opening / closing + horizontal yaw | GDW IPX896HV reference servo')
picture(p, 'assembly_open.png', 94, 478)
y = text(p, 'Two assembly faults corrected', 502, size=16, bold=True)
for value in [
    'The opening servo, metal horn and one-piece drive enter through a removable side cover. Captive nuts let the motor screws be tightened from beside the motor body.',
    'Revised jaw gripping faces meet before the upper screw-hole bosses. The original pivot positions and link lengths are retained. A fixed stop backs up the calibrated closing limit.',
    'Use output/r3/ for the current STL, STEP, BOM and validation files. The complete assembly includes reference hardware; do not print REF objects.'
]:
    y = text(p, value, y+11)
y = text(p, 'Before printing the complete set', y+17, size=13, bold=True)
text(p, 'Measure the actual servo and horn. The case opening is 41.1 x 21.6 mm; the provisional ear pitch is 48.5 x 10 mm. Check the existing horn coupon, the new cover fit and the captive nuts. Physical compatibility and payload have not been established.', y+6, color=ORANGE)

p = page('Install the opening motor', 'Keep the side cover off until the complete servo / horn / drive package is seated')
picture(p, 'side_cover_exploded.png', 91, 393)
y = 414
steps = [
    ('1  Center, then disconnect', 'Center the bare servo using the firmware guide. Remove servo power before fitting the metal horn.'),
    ('2  Assemble the drive outside', 'Attach the matching 25T horn to M02 at the opposed radius-9 mm M3 holes. Button heads: diameter <=5.7 mm, height <=1.7 mm. Fit the supplied center screw.'),
    ('3  Load all six plain nuts', 'Load two cover nuts before the idlers. Slide the four ear nuts under the palm through the open side, then lower them into their pockets.'),
    ('4  Slide in the motor package', 'Insert the servo, horn and M02 from the open side with the drive arm slightly open. Seat the shaft and ears; keep the arm clear of the closing stop.'),
    ('5  Fit and fasten the cover', 'Seat both locating sleeves and the cover face flush. Fit two M3 x 30 screws and washers from outside N03. Tighten evenly without crushing the print.'),
    ('6  Secure the ears and linkage', 'Fit four M3 x 12 ear screws and washers from the motor-body side. Install gears, links and jaws with the R3 spacers and fasteners shown in the STEP.')
]
for title, body in steps:
    y = text(p, title, y, size=11, bold=True)
    y = text(p, body, y+2, size=10) + 9
text(p, 'Detailed order, removal instructions and base/bridge attachment: docs/r3_assembly.md.', y+3, size=9, color=GREY)

p = page('Jaw contact and calibration', 'M07 / M08 replace the original jaws; the new gripping faces are integral')
picture(p, 'jaw_contact_comparison.png', 91, 439)
y = text(p, 'Contact at the fingers, clearance at the pivots', 465, size=13, bold=True)
y = text(p, 'The nominal gripping faces meet at 2 degrees of relative mechanism opening. Sampled contact lies between 1 and 3 degrees across the two gear backlash limits, with at least 5.0 mm clearance between the original jaw bodies in those contact brackets.', y+5)
y = text(p, 'The fixed stop is at 0.5 degrees. These are mechanism angles, not servo or Arduino commands. The stop is a backup; do not drive the motor continuously against it.', y+8, bold=True, color=ORANGE)
for value in [
    '1. Inspect unpowered movement, screw ends, spacers and cables. Use four M3 x 16 jaw screws; approximately 0.3 mm spacers at gear links and 1.9 mm at passive links. Keep rotating joints free.',
    '2. Start visibly open and unloaded. Change pulses in small steps, find first finger contact and set the closed endpoint before the motor forces rigid contact.',
    '3. Set the open endpoint within the checked 36-degree relative opening range. Recheck both directions and recalibrate after changing any horn, gear phase, spacer or lining.'
]:
    y = text(p, value, y+8, size=10)
text(p, 'Controller: Arduino Uno R4 WiFi, D9 horizontal yaw, D10 opening / closing. Use firmware/README.md for external servo power and calibration.', y+10, size=10)

p = page('Print inventory and checks', '13 part types / 15 pieces | Print PRINT_2 files twice')
rows = [
    ('ID', 'Part', 'Qty', 'R3 treatment'),
    ('M01', 'Palm / motor carrier', '1', 'Side opening, stop and nut pockets'),
    ('N03', 'Removable side cover', '1', 'New located, bolted cover'),
    ('M07 / M08', 'Left / right jaw', '1 each', 'Integral inward gripping faces'),
    ('M02', 'Driving gear / horn adapter', '1', 'R2 file retained'),
    ('M05', 'Right gear link', '1', 'Through-bore enlarged to 3.2 mm'),
    ('M06', 'Idler gear', '2', 'Through-bore enlarged to 3.2 mm'),
    ('U03', 'Passive link', '2', 'R2 file retained'),
    ('M03', 'Fixed base', '1', 'R2 file retained'),
    ('M04', 'Rotating waist', '1', 'R2 file retained'),
    ('N01', 'Yaw horn coupler', '1', 'R2 file retained'),
    ('N02', 'Gripper-to-waist bridge', '1', 'R2 file retained'),
    ('U06', 'Base side wall', '1', 'R2 file retained')
]
y = table(p, rows, [73, 167, 45, 238], 102)
y = text(p, 'Print and upgrade', y+26, size=13, bold=True)
y = text(p, 'Start with a 0.4 mm nozzle, 0.2 mm layers and 4-6 walls. Inspect overhangs in the slicer. Make pivot rims, the support joint and the stop locally solid. Test 6.0 mm locating sleeves in the 6.4 mm recesses before final assembly.', y+5)
y = text(p, 'For an existing R2 build, print M01, N03, M07 and M08. Reprint M05 and M06 x2, or finish their through-bores accurately to 3.2 mm. Add the two M3 x 30 cover screws, plain nuts and washers. Apply BOM_R3.csv to the baseline BOM.', y+8)
y = text(p, 'Recorded CAD validation', y+17, size=13, bold=True)
y = text(p, f"Passed: 13 closed STL meshes, 11 part STEPs and the 57-solid assembly; {len(report['installation'])} side-insertion / closure samples; six nut / tool paths; {len(report['motion'])} opening poses across three gear phases; and {len(report['yaw'])} yaw poses. Working gear rims remain unchanged.", y+5)
text(p, 'These are sampled rigid-geometry checks. Print tolerance, actual servo fit, cable motion, gripping force, stop strength, durability and payload require physical testing.', y+9, color=ORANGE)

target = OUT / 'R3_assembly_guide.pdf'
doc.set_metadata({'title': 'MATE Workshop R3 assembly guide', 'author': 'KevinQianjin', 'subject': 'Opening-servo access and jaw-clearance repair'})
doc.save(target, garbage=4, deflate=True)
print(f'R3_GUIDE_WRITTEN {target} ({len(doc)} pages)')
