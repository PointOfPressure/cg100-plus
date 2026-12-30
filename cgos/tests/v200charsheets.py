#!/usr/bin/env python3
"""V200CHARS: the pictures of docs/shots/v200chars: tests/v200charsheets.py SIM_BEFORE [OUT]
note.png: a note before (SIM_BEFORE: a simulator without the change) and after, light and Femboy Dark; ours.png: the characters we drew
beside CASIO's own, 4 times as big; chars.png: the two in one."""
import io, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
import v200animlib as L
HERE = os.path.dirname(os.path.abspath(__file__))
NOTE = """# La santé
**Élève, déjà, cœur**: déjà vu.
- λ = h/mv, Δx, Ω, μm
- żółw, Straße, naïve
## Respiration
Glucose + O₂ → CO₂ + H₂O; N₂ + 3H₂ ⇌ 2NH₃
x ∈ ℝ, ½mv², eˣ, aₙ ≤ ⅔, Mg²⁺ ✓ ✗ 😀
"""
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def shot(sim, theme, text=NOTE):
    L.SIM = sim
    r = L.run('HOME CATALOG 7 MINUS EXE OK', 0, theme, files={'My files/My note.txt': text.encode()})
    return Image.open(io.BytesIO(r.raw)).convert('RGB')


def glyphs(texts):
    """[(columns, [the 18 rows' bits, 48 wide])]"""
    p = subprocess.run([HERE + '/../sim/build/sim', '--cudb-chars'], input=('\n'.join(texts) + '\n').encode(), capture_output=True)
    out = []
    for l in p.stdout.decode('latin-1').splitlines():
        _, w, rows, _ = l.split('|', 3)
        out.append((int(w), [int(r, 16) for r in rows.split()]))
    return out


def sheet(groups, scale=4, wide=1180):
    """[(title, [characters])]: each group a title and its characters"""
    f = ImageFont.truetype(FONT, 20)
    im = Image.new('RGB', (wide, 6000), 'white')
    d, y = ImageDraw.Draw(im), 10
    for title, chars in groups:
        d.text((14, y), title, font=f, fill=(200, 0, 90))
        x, y = 14, y + 30
        for w, rows in glyphs(chars):
            if x + w * scale > wide - 10: x, y = 14, y + 19 * scale
            for r, v in enumerate(rows):
                for i in range(48):
                    if v >> (47 - i) & 1: d.rectangle((x + i * scale, y + r * scale, x + i * scale + scale - 1, y + r * scale + scale - 1), fill='black')
            x += (w + 2) * scale
        y += 19 * scale + 8
    return im.crop((0, 0, wide, y))


OURS = [("CASIO's, for comparison", list('Aghnx125éÉÔŻŁ²₂ₙ→≈≤√ΠЖ«%⑤')),
        ('Ours', list('⇌½⅓⅔¼¾⅕⅛⅞ℝℤℕℚℂ∛∜')), ('', list('⟨x⟩⌊y⌋⌈z⌉ħℓ✓✗‰∘★†‡¶™—…⇐↦≃♀♂')),
        ('', list('ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷʸᶻ⁽⁾⁼ᵀ')), ('', list('ₐₑₕᵢⱼₖₗₘₒₚᵣₛₜᵤᵥₓ₍₎₌')),
        ("CASIO's letters with our accents", list('ğĞşŞıİșȘțȚґҐŵŴŷŶāĀēĒīĪōŌūŪ')), ('', list('ģĢķļņįĮųėĖĝĉĥĵŝŭħĦŋŊľĽŕŗẃẅǎǒўЎ'))]


def main():
    out = sys.argv[2] if len(sys.argv) > 2 else HERE + '/../../docs/shots/v200chars'
    os.makedirs(out, exist_ok=True)
    now = HERE + '/../sim/build/sim'
    f = ImageFont.truetype(FONT, 20)
    note = Image.new('RGB', (2 * 792 + 30, 2 * (448 + 36) + 10), (60, 60, 60))
    d = ImageDraw.Draw(note)
    for i, (sim, name) in enumerate(((sys.argv[1], 'Before'), (now, 'After'))):
        for j, theme in enumerate(('Light', 'Femboy Dark')):
            x, y = 10 + i * 802, 6 + j * 484
            d.text((x, y), name + ', ' + theme, font=f, fill='white')
            note.paste(shot(sim, theme).resize((792, 448), 0), (x, y + 28))
    note.save(out + '/note.png')
    ours = sheet(OURS)
    ours.save(out + '/ours.png')
    both = Image.new('RGB', (note.width, note.height + ours.height), 'white')
    both.paste(note, (0, 0)); both.paste(ours, (0, note.height))
    both.save(out + '/chars.png')

    # the other places, before and after
    tab, fiche = 'Élève;Größe;O₂ ⇌\nZoé;1,5 µm;½\nŁukasz;2 kΩ;ℝ\nŞule;−3 °C;x²\n', '## Énergie\n$λ = h/(mv)$\n$E = ½mv²$\n$x ≤ √(μ/ε)$\n'
    py = '# été, λ, 漢\nprint("λ = 5 µm, é, O₂")\nprint("⇌ ½ ℝ żółw 😀")\n'
    F = {'My files/Élève.csv': tab.encode(), 'My files/Fiche.md': fiche.encode(), 'module.py': py.encode(), 'Été.txt': NOTE.encode()}
    keys = ('HOME CATALOG 7 MINUS EXE', 'HOME CATALOG 7 MINUS EXE OK', 'HOME CATALOG 7 MINUS EXE DOWN OK', 'POW', 'POW TOOLS 4')
    im = Image.new('RGB', (2 * 402 + 6, 6 * 230 + 4), (60, 60, 60))
    for i, sim in enumerate((sys.argv[1], now)):
        L.SIM = sim
        rs = [L.run(k, 0, 'Light', files=F).raw for k in keys]
        rs.append(L.run('NEXTTAB DOWN DOWN OK', 0, 'Light', files=F, SIM_APP='memory').raw)
        for j, r in enumerate(rs): im.paste(Image.open(io.BytesIO(r)).convert('RGB'), (4 + i * 402, 4 + j * 230))
    im.save(out + '/places.png')


if __name__ == '__main__': main()
