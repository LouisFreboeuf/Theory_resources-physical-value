"""Rework slide 1 of Louis' exergy deck: keep the left schema, replace the derivation by an animated path diagram."""
import copy, re, sys
from lxml import etree

SRC = sys.argv[1]          # unpacked dir
slide_path = f"{SRC}/ppt/slides/slide1.xml"
NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
}
P = "{%s}" % NS["p"]
EMU = 914400
INK = "1F2D3A"
GREY = "595959"
C_PHYS = "257DE0"     # physical exergy (heat δQ)
C_CHEM = "00A383"     # chemical exergy (matter δN_k)
C_THERMO = "E8692A"   # thermochemical exergy
C_ELEM = "595959"     # standard reference exergy of the elements
C_HILITE = "6B2E8A"   # deck purple

tree = etree.parse(slide_path)
root = tree.getroot()
spTree = root.find(".//p:cSld/p:spTree", NS)

# ---------------------------------------------------------------- 1. remove the derivation shapes
REMOVE = {"18", "22", "3", "19", "20", "23"}
for child in list(spTree):
    ids = {e.get("id") for e in child.iter(P + "cNvPr")} | {e.get("id") for e in child.iter("{%s}cNvPr" % NS["p"])}
    if ids & REMOVE:
        spTree.remove(child)

# ---------------------------------------------------------------- 2. helpers to add shapes
next_id = [200]
def nid():
    next_id[0] += 1
    return next_id[0]

def E(v):
    return int(round(v * EMU))

def frag(xml):
    wrapped = ('<root xmlns:p="%s" xmlns:a="%s" xmlns:r="%s">' % (NS["p"], NS["a"], NS["r"])) + xml + "</root>"
    return etree.fromstring(wrapped)[0]

def run(text, size=10, color=INK, bold=False, italic=False, baseline=None):
    if text == "\u000b":
        return "<a:br/>"
    bl = f' baseline="{baseline}"' if baseline else ""
    t = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'<a:r><a:rPr lang="en-GB" sz="{int(size*100)}" b="{1 if bold else 0}" i="{1 if italic else 0}"{bl} dirty="0">'
            f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Calibri"/><a:cs typeface="Calibri"/></a:rPr>'
            f'<a:t>{t}</a:t></a:r>')

def para(runs, align="l", spc_after=0):
    return f'<a:p><a:pPr algn="{align}"><a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="{spc_after}"/></a:spcAft></a:pPr>{"".join(runs)}</a:p>'

def textbox(name, x, y, w, h, paras, fill=None, line=None, anchor="t", geom="rect", ins=0.03, lw=12700):
    i = nid()
    fill_xml = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else "<a:noFill/>"
    ln_xml = f'<a:ln w="{lw}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln>' if line else "<a:ln><a:noFill/></a:ln>"
    av = '<a:avLst><a:gd name="adj" fmla="val 8000"/></a:avLst>' if geom == "roundRect" else "<a:avLst/>"
    xml = (f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{name}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
           f'<p:spPr><a:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>'
           f'<a:prstGeom prst="{geom}">{av}</a:prstGeom>{fill_xml}{ln_xml}</p:spPr>'
           f'<p:txBody><a:bodyPr wrap="square" lIns="{E(ins)}" tIns="{E(0.02)}" rIns="{E(ins)}" bIns="{E(0.02)}" rtlCol="0" anchor="{anchor}"><a:noAutofit/></a:bodyPr>'
           f'<a:lstStyle/>{"".join(paras)}</p:txBody></p:sp>')
    spTree.append(frag(xml))
    return str(i)

def rect(name, x, y, w, h, fill, line=None):
    i = nid()
    ln_xml = f'<a:ln w="9525"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln>' if line else "<a:ln><a:noFill/></a:ln>"
    xml = (f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{name}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
           f'<p:spPr><a:xfrm><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>'
           f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>{ln_xml}</p:spPr></p:sp>')
    spTree.append(frag(xml))
    return str(i)

def line(name, x1, y1, x2, y2, color, w_pt=2.0, dash=None, head=True):
    i = nid()
    flipH = ' flipH="1"' if x2 < x1 else ""
    flipV = ' flipV="1"' if y2 < y1 else ""
    dash_xml = f'<a:prstDash val="{dash}"/>' if dash else ""
    head_xml = '<a:tailEnd type="triangle" w="med" len="med"/>' if head else ""
    xml = (f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{i}" name="{name}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
           f'<p:spPr><a:xfrm{flipH}{flipV}><a:off x="{E(min(x1,x2))}" y="{E(min(y1,y2))}"/>'
           f'<a:ext cx="{E(abs(x2-x1))}" cy="{E(abs(y2-y1))}"/></a:xfrm><a:prstGeom prst="straightConnector1"><a:avLst/></a:prstGeom>'
           f'<a:ln w="{int(w_pt*12700)}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>{dash_xml}{head_xml}</a:ln></p:spPr></p:cxnSp>')
    spTree.append(frag(xml))
    return str(i)

# ---------------------------------------------------------------- 3. the path diagram (right panel)
X0, X1 = 7.45, 13.05
Y_E, Y_R = 1.78, 2.55
Y_ZERO, SCALE = 5.05, 0.27          # bottom zone: kJ/mol -> inches
B = {"E": 1587.06, "R": 69.84, "J": 4.82, "J'": 6.26, "K": 3.79, "D": 0.0}
def yb(v):
    return Y_ZERO - SCALE * v
Y = {"E": Y_E, "R": Y_R, "J": yb(B["J"]), "J'": yb(B["J'"]), "K": yb(B["K"]), "D": Y_ZERO}
COLS = {"E": 7.7, "R": 8.65, "J": 9.55, "J'": 10.45, "K": 11.35, "D": 12.25}
BW = 0.62
LBL = {
    "E": [("2Al + 1.5O", False), ("2", "sub"), (" (T", False), ("0", "sub"), (")", False)],
    "R": [("Al", False), ("2", "sub"), ("O", False), ("3", "sub"), (" at 1273 K", False)],
    "J": [("Al", False), ("2", "sub"), ("O", False), ("3", "sub"), (" (T", False), ("0", "sub"), (")", False)],
    "J'": [("Al", False), ("2", "sub"), ("O", False), ("3", "sub"), (" + SiO", False), ("2", "sub")],
    "K": [("Al", False), ("2", "sub"), ("SiO", False), ("5", "sub"), (" pure", False)],
    "D": [("Al", False), ("2", "sub"), ("SiO", False), ("5", "sub"), (" in env.", False)],
}

def chem_runs(parts, size=9, color=INK, bold=False):
    out = []
    for txt, kind in parts:
        out.append(run(txt, size, color, bold, baseline="-25000" if kind == "sub" else None))
    return out

def level(key, color=INK):
    x = COLS[key]; y = Y[key]
    bar = rect(f"level {key}", x, y - 0.025, BW, 0.05, color)
    val = f"{B[key]:.1f}" if B[key] < 100 else f"{B[key]:.0f}"
    if key == "R":
        lab = textbox(f"label {key}", x + BW + 0.05, y - 0.3, 1.0, 0.4,
                      [para(chem_runs(LBL[key], 9, GREY), "l"), para([run(val, 10, INK, True)], "l")], anchor="b")
    else:
        lab = textbox(f"label {key}", x - 0.16, y - 0.42, BW + 0.32, 0.4,
                      [para(chem_runs(LBL[key], 9, GREY), "ctr"), para([run(val, 10, INK, True)], "ctr")], anchor="b")
    return [bar, lab]

title = textbox("paths title", X0, 1.22, X1 - X0, 0.3,
                [para([run("Paths back to the environment ", 12, INK, True),
                       run("(exergy B, kJ mol", 11, GREY), run("−1", 11, GREY, baseline="30000"),
                       run(" Al", 11, GREY), run("2", 11, GREY, baseline="-25000"), run("O", 11, GREY),
                       run("3", 11, GREY, baseline="-25000"), run(")", 11, GREY)])])
axis = line("axis", 7.5, 1.55, 7.5, Y_ZERO + 0.02, "A6A6A6", 1.0, head=False)
brk = []
for yy in (2.12, 2.9):
    rect_id = rect("axis break mask", 7.42, yy - 0.04, 0.16, 0.08, "FFFFFF")
    brk += [rect_id, line("break a", 7.41, yy + 0.03, 7.59, yy - 0.01, "7F7F7F", 1.0, head=False),
            line("break b", 7.41, yy + 0.07, 7.59, yy + 0.03, "7F7F7F", 1.0, head=False)]
zero = line("dead-state line", 7.5, Y_ZERO, 12.25, Y_ZERO, "D9D9D9", 0.75, "dash", head=False)

lv = {k: level(k, C_HILITE if k == "R" else INK) for k in ["R", "J", "J'", "K", "D", "E"]}

def arrow_label(name, x, y, w, h, runs_, color):
    return textbox(name, x, y, w, h, [para(runs_, "ctr")], fill="FFFFFF", line=color, geom="roundRect", anchor="ctr", lw=9525)

# path 1, step 1: physical exergy R -> J  (heat δQ)
a1 = line("arrow physical", COLS["R"] + BW, Y["R"], COLS["J"] + 0.05, Y["J"] - 0.04, C_PHYS, 2.25)
l1 = arrow_label("label physical", 8.25, 3.2, 1.15, 0.42,
                 [run("physical  −65.0", 9, INK, True), run("\u000b", 9), run("δQ, δW", 9, C_PHYS, True, True),
                  run("b", 9, C_PHYS, True, True, "-25000")], C_PHYS)
# path 1, steps 2-4: chemical exergy (matter δN_k)
a2 = line("arrow SiO2 in", COLS["J"] + BW, Y["J"], COLS["J'"] + 0.02, Y["J'"] + 0.03, C_CHEM, 2.25)
l2 = arrow_label("label SiO2 in", 9.42, 3.95, 1.05, 0.42,
                 [run("+1.4  δN", 9, INK, True), run("SiO2", 8, INK, True, False, "-25000"),
                  run("\u000b", 9), run("SiO₂ taken from env.", 8, C_CHEM)], C_CHEM)
a3 = line("arrow reaction", COLS["J'"] + BW, Y["J'"], COLS["K"] + 0.02, Y["K"] - 0.03, C_CHEM, 2.25)
l3 = arrow_label("label reaction", 10.45, 4.45, 1.2, 0.42,
                 [run("−2.5  reaction", 9, INK, True), run("\u000b", 9), run("Al₂O₃ + SiO₂ → Al₂SiO₅", 8, C_CHEM)], C_CHEM)
a4 = line("arrow Al2SiO5 out", COLS["K"] + BW, Y["K"], COLS["D"] + 0.03, Y["D"] - 0.04, C_CHEM, 2.25)
l4 = arrow_label("label Al2SiO5 out", 11.98, 4.05, 0.92, 0.42,
                 [run("−3.8  δN", 9, INK, True), run("Al2SiO5", 8, INK, True, False, "-25000"),
                  run("\u000b", 9), run("dilution, ΔH = 0", 8, C_CHEM)], C_CHEM)
sum1 = textbox("total path 1", 7.62, 4.25, 1.72, 0.62,
               [para([run("B(R) = b", 10, INK, True), run("ph", 10, INK, True, False, "-25000"),
                      run(" + b", 10, INK, True), run("ch", 10, INK, True, False, "-25000")], "l"),
                para([run("= 65.0 + 4.8 = 69.8", 10, INK, True)], "l")],
               fill="F2F2F2", geom="roundRect", anchor="ctr", ins=0.06)

# path 2: thermochemical exergy R -> E, then standard reference exergy E -> D
a5 = line("arrow thermochemical", COLS["R"] + 0.05, Y["R"] - 0.04, COLS["E"] + BW - 0.05, Y["E"] + 0.04, C_THERMO, 2.25, "dash")
l5 = arrow_label("label thermochemical", 9.05, 1.98, 1.75, 0.3,
                 [run("thermochemical  +1517", 9, INK, True)], C_THERMO)
a6a = line("arrow elements h", COLS["E"] + BW, Y["E"], 12.95, Y["E"], C_ELEM, 1.75, "sysDash", head=False)
a6b = line("arrow elements v", 12.95, Y["E"], 12.95, Y["D"] - 0.06, C_ELEM, 1.75, "sysDash")
l6 = arrow_label("label elements", 10.95, 1.6, 1.95, 0.3,
                 [run("std. reference  −Σn", 9, INK, True), run("i", 8, INK, True, False, "-25000"),
                  run("b", 9, INK, True), run("ch,i", 8, INK, True, False, "-25000"), run(" = −1587", 9, INK, True)], C_ELEM)
sum2 = textbox("total path 2", 10.4, 2.4, 2.45, 0.32,
               [para([run("same total:  +1517 − 1587 = −69.8", 10, C_THERMO, True)], "ctr")],
               fill="FDF0E8", geom="roundRect", anchor="ctr", ins=0.06)

# ---------------------------------------------------------------- 4. reference-species comparison (under the schema)
cmp_box = textbox("species comparison", 1.37, 4.42, 5.85, 1.02, [
    para([run("Same data, other reference species ", 11, INK, True), run("(chemical exergy of Al₂O₃, kJ mol⁻¹)", 10, GREY)], "l"),
], fill="F7F2FA", line="C9B3D9", geom="roundRect", ins=0.08)
row1 = textbox("row sillimanite", 1.45, 4.74, 4.75, 0.27,
               [para([run("Szargut:  ", 11, INK, True), run("Al₂O₃ + SiO₂ → Al₂SiO₅ (sillimanite)", 11, INK)])])
row2 = textbox("row kaolinite", 1.45, 5.04, 4.75, 0.27,
               [para([run("De Meester:  ", 11, C_HILITE, True), run("Al₂O₃ + 2SiO₂ + 2H₂O → Al₂Si₂O₅(OH)₄", 11, C_HILITE, True)])])
val_sil = textbox("value sillimanite", 6.2, 4.72, 0.95, 0.3, [para([run("4.8", 14, INK, True)], "r")])
val_kao = textbox("value kaolinite", 6.2, 5.02, 0.95, 0.3, [para([run("38.2", 14, C_HILITE, True)], "r")])

# ---------------------------------------------------------------- 5. animation
timing = root.find("p:timing", NS)
mainSeq = timing.find(".//p:cTn[@nodeType='mainSeq']", NS)
clicks = mainSeq.find("p:childTnLst", NS)
# drop clicks that target removed shapes only
for par in list(clicks):
    tg = {e.get("spid") for e in par.iter("{%s}spTgt" % NS["p"])}
    if tg and tg <= REMOVE:
        clicks.remove(par)
    elif tg & REMOVE:
        raise SystemExit(f"mixed click {tg}")

def click_par(ids):
    effects = []
    for k, sid in enumerate(ids):
        node = "clickEffect" if k == 0 else "withEffect"
        effects.append(
            f'<p:par><p:cTn id="0" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="{node}">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr>'
            f'<p:cTn id="0" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
            f'</p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set></p:childTnLst></p:cTn></p:par>')
    xml = ('<p:par><p:cTn id="0" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
           '<p:par><p:cTn id="0" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
           + "".join(effects) + '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')
    return frag(xml)

new_clicks = [
    [title, axis, zero] + brk + lv["R"] + lv["J"] + lv["D"],      # states
    [a1, l1],                                                      # path 1: physical
    lv["J'"] + [a2, l2],                                           # SiO2 in
    lv["K"] + [a3, l3],                                            # reaction
    [a4, l4, sum1],                                                # Al2SiO5 out, total
    lv["E"] + [a5, l5],                                            # path 2: thermochemical
    [a6a, a6b, l6, sum2],                                          # standard reference exergy
    [cmp_box, row1, row2, val_sil, val_kao],                 # species comparison
]
# insert before the click that shows the limitations (spid 57)
anchor_idx = next(i for i, par in enumerate(clicks) if "57" in {e.get("spid") for e in par.iter("{%s}spTgt" % NS["p"])})
for k, ids in enumerate(new_clicks):
    clicks.insert(anchor_idx + k, click_par(ids))

# every shape in an entrance effect starts hidden: shapes with text need a bldP
bld = timing.find("p:bldLst", NS)
for b in list(bld):
    if b.get("spid") in REMOVE:
        bld.remove(b)
text_ids = [title, l1, l2, l3, l4, sum1, l5, l6, sum2, cmp_box, row1, row2, val_sil, val_kao] + [lv[k][1] for k in lv]
for sid in text_ids:
    bld.append(frag(f'<p:bldP spid="{sid}" grpId="0"/>'))

# renumber cTn ids
for n, ctn in enumerate(timing.iter("{%s}cTn" % NS["p"]), start=1):
    ctn.set("id", str(n))

tree.write(slide_path, xml_declaration=True, encoding="UTF-8", standalone=True)
print("ok; new shape ids up to", next_id[0])

# ---------------------------------------------------------------- 6. speaker notes
NOTES = [
    "SCRIPT (≈ 1 min 45)",
    "[Clicks 1–6] Alumina in the technosphere, at its own enthalpy, entropy and composition; the ecosphere at T_env, p_env holds the reference species, here sillimanite and silica. Going back to the environment exchanges heat δQ, boundary work δW_b and matter δN_k; the maximum work δW_max is the exergy.",
    "[Click 7] Example: alumina leaving a calciner at 1273 K. Each level is an exergy; the dead state is Al2SiO5 dispersed in the crust.",
    "[Click 8] Path 1, physical part: cooling to T0 exchanges heat (δQ; δW_b is negligible for a solid): −65.0 kJ/mol.",
    "[Click 9] Chemical part, exchanging matter δN_k: SiO2 is taken from the environment, +1.4.",
    "[Click 10] Reaction Al2O3 + SiO2 → Al2SiO5, −2.5.",
    "[Click 11] Al2SiO5 is released at its crustal concentration, −3.8, a purely entropic step. Total B = b_ph + b_ch = 65.0 + 4.8 = 69.8 kJ/mol.",
    "[Click 12] Path 2, thermochemical: from the hot alumina up to the elements at standard state, +1517.",
    "[Click 13] Then down with the standard reference exergy of the elements, −1587. Same total, −69.8: exergy is a state property; the path only changes which potentials become visible.",
    "[Click 14] But the dead state is a choice. With the same thermodynamic data, kaolinite instead of sillimanite gives 38.2 instead of 4.8 kJ/mol: another reaction (Al2O3 + 2SiO2 + 2H2O → kaolinite) and other crustal concentrations, all assumed to mix ideally.",
    "[Click 15, ⚠️] Major assumptions: ideal mixing in the crust, one reference species per element, no uncertainty on crustal composition; and the thermodynamic data source.",
    "[Click 16, 🔎] Perspective: Gibbs free energy minimisation with complete thermodynamic databases.",
    "Backup (derivation, for questions): b_ph = (H − H°) − T0(S − S°), with ΔH along a reversible path at p0; b_ch = ΔfG° + Σ n_i b_ch,i = −ΔrG° + Σ_created b_k − Σ_used b_k; b_k = −RT ln x_k (Szargut, 1989). Thermochemical exergy: H − T0S − Σ n_i (h°_i − T0 s°_i). Data: USGS Bulletin 1544 (ΔfH°, ΔfG°, S°), NIST Shomate fit for Cp of corundum; notebook 5 in Theory_resources-physical-value.",
    "Sign convention (backup): in De Meester et al. (2006), \"used\" and \"created\" reference species are defined with respect to the decomposition of resource j into the environment: b_j = ΔG_rf + Σ_created |ν| b_k − Σ_used |ν| b_k (SiO2 used, Al2SiO5 created).",
]
npath = f"{SRC}/ppt/notesSlides/notesSlide1.xml"
ntree = etree.parse(npath); nroot = ntree.getroot()
for sp in nroot.iter(P + "sp"):
    ph = sp.find(".//p:nvPr/p:ph", NS)
    if ph is not None and ph.get("type") == "body":
        txb = sp.find("p:txBody", NS)
        for para_el in txb.findall("a:p", NS):
            txb.remove(para_el)
        for line_ in NOTES:
            t = line_.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            txb.append(frag(f'<a:p><a:r><a:rPr lang="en-GB" dirty="0"/><a:t>{t}</a:t></a:r></a:p>'))
ntree.write(npath, xml_declaration=True, encoding="UTF-8", standalone=True)
print("notes updated")
