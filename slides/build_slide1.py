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

# ---------------------------------------------------------------- 3. numbers (FactSage, Louis 2026-12-15) + Szargut / De Meester b_k
T0 = 298.15
b_ph = -(-77.9719 - T0 * (-0.129279))          # Al2O3 1000 K -> 298.15 K: -(ΔH - T0ΔS)
dG_sil = -6.7967                                 # Al2O3 + SiO2 -> Al2SiO5
dfG = -1582.3066                                 # formation of Al2O3
bk_sil = 3.79 - 1.44                             # Σν_k b_k (Al2SiO5 created, SiO2 used), Szargut
b_ch = -dG_sil + bk_sil
sum_nb = b_ch - dfG                              # Σ n_i b_ch,i consistent with the same data
B_R = b_ph + b_ch
b_h2o_l = 9.49 + (-237.111 + 228.582)
b_kao = 30.318 + 12.26 - 2 * 1.37 - 2 * b_h2o_l
print(f"b_ph={b_ph:.2f} b_ch={b_ch:.2f} sum_nb={sum_nb:.2f} B_R={B_R:.2f} kaolinite={b_kao:.2f}")

C_SZ = "6A4CE2"        # Szargut chemical path (violet)
C_DIRECT = "1F2D3A"

X0, X1 = 7.45, 13.05
Y_E, Y_R = 1.78, 2.55
Y_ZERO, SCALE = 5.05, 0.2
B = {"E": sum_nb, "R": B_R, "J": b_ch, "K": bk_sil, "D": 0.0}
def yb(v):
    return Y_ZERO - SCALE * v
Y = {"E": Y_E, "R": Y_R, "J": yb(B["J"]), "K": yb(B["K"]), "D": Y_ZERO}
COLS = {"E": 7.7, "R": 8.65, "J": 9.6, "K": 11.45, "D": 12.3}
BW = 0.62
LBL = {
    "E": [("2Al + 1.5O", False), ("2", "sub"), (" (T", False), ("0", "sub"), (")", False)],
    "R": [("Al", False), ("2", "sub"), ("O", False), ("3", "sub"), (" at 1000 K", False)],
    "J": [("Al", False), ("2", "sub"), ("O", False), ("3", "sub"), (" (T", False), ("0", "sub"), (", p", False), ("0", "sub"), (")", False)],
    "K": [("Σν", False), ("k", "sub"), (" k° (pure)", False)],
    "D": [("Σν", False), ("k", "sub"), (" k", False), ("env", "sup")],
}

def chem_runs(parts, size=9, color=INK, bold=False):
    return [run(t, size, color, bold, baseline={"sub": "-25000", "sup": "30000"}.get(k)) for t, k in parts]

def level(key, color=INK):
    x = COLS[key]; y = Y[key]
    bar = rect(f"level {key}", x, y - 0.025, BW, 0.05, color)
    val = f"{B[key]:.1f}" if B[key] < 100 else f"{B[key]:.0f}"
    if key == "R":
        lab = textbox("label R", 9.35, y - 0.42, 1.0, 0.4,
                      [para(chem_runs(LBL[key], 9, GREY), "l"), para([run(val, 10, INK, True)], "l")], anchor="b")
    elif key == "D":
        lab = textbox("label D", x - 0.2, y + 0.04, BW + 0.4, 0.36,
                      [para([run(val, 10, INK, True), run("  ", 9)] + chem_runs(LBL[key], 9, GREY), "ctr")], anchor="t")
    else:
        lab = textbox(f"label {key}", x - 0.16, y - 0.42, BW + 0.32, 0.4,
                      [para(chem_runs(LBL[key], 9, GREY), "ctr"), para([run(val, 10, INK, True)], "ctr")], anchor="b")
    return [bar, lab]

def arrow_label(name, x, y, w, h, runs_, color):
    return textbox(name, x, y, w, h, [para(runs_, "ctr")], fill="FFFFFF", line=color, geom="roundRect", anchor="ctr", lw=9525)

title = textbox("paths title", X0, 1.22, X1 - X0, 0.3,
                [para([run("Paths back to the environment ", 12, INK, True),
                       run("(exergy B, kJ mol", 11, GREY), run("−1", 11, GREY, baseline="30000"),
                       run(" Al", 11, GREY), run("2", 11, GREY, baseline="-25000"), run("O", 11, GREY),
                       run("3", 11, GREY, baseline="-25000"), run(", FactSage)", 11, GREY)])])
axis = line("axis", 7.5, 1.55, 7.5, Y_ZERO + 0.02, "A6A6A6", 1.0, head=False)
brk = []
for yy in (2.12, 2.9):
    brk += [rect("axis break mask", 7.42, yy - 0.04, 0.16, 0.08, "FFFFFF"),
            line("break a", 7.41, yy + 0.03, 7.59, yy - 0.01, "7F7F7F", 1.0, head=False),
            line("break b", 7.41, yy + 0.07, 7.59, yy + 0.03, "7F7F7F", 1.0, head=False)]
zero = line("dead-state line", 7.5, Y_ZERO, COLS["D"], Y_ZERO, "D9D9D9", 0.75, "dash", head=False)
lv = {k: level(k, C_HILITE if k == "R" else INK) for k in ["R", "J", "K", "D", "E"]}

# --- Szargut path: R -> J (physical), J -> Σk° (reaction), Σk° -> D (Σν_k b_k)
a_ph = line("arrow physical", COLS["R"] + BW, Y["R"], COLS["J"] + 0.05, Y["J"] - 0.04, C_PHYS, 2.25)
l_ph = arrow_label("label physical", 8.2, 3.05, 1.2, 0.42,
                   [run(f"physical  −{b_ph:.1f}", 9, INK, True), run("\u000b", 9), run("δQ (δW", 9, C_PHYS, True, True),
                    run("b", 9, C_PHYS, True, True, "-25000"), run(" ≈ 0)", 9, C_PHYS, True, True)], C_PHYS)
a_rx = line("arrow reaction", COLS["J"] + BW, Y["J"], COLS["K"] + 0.03, Y["K"] - 0.04, C_SZ, 2.25)
l_rx = arrow_label("label reaction", 9.55, 3.95, 1.45, 0.42,
                   [run(f"ΔrG° = {dG_sil:.1f}  δN", 9, INK, True), run("k", 8, INK, True, False, "-25000"),
                    run("\u000b", 9), run("Al₂O₃ + SiO₂ → Al₂SiO₅", 8, C_SZ)], C_SZ)
a_bk = line("arrow reference exergy", COLS["K"] + BW, Y["K"], COLS["D"] + 0.04, Y["D"] - 0.04, C_SZ, 2.25)
l_bk = arrow_label("label reference exergy", 10.0, 4.72, 1.25, 0.3,
                   [run(f"−Σν", 9, INK, True), run("k", 8, INK, True, False, "-25000"), run("b", 9, INK, True),
                    run("k", 8, INK, True, False, "-25000"), run(f" = −{bk_sil:.2f}", 9, INK, True)], C_SZ)

# --- thermochemical path: R -> E, E -> D
a_tc = line("arrow thermochemical", COLS["R"] + 0.05, Y["R"] - 0.04, COLS["E"] + BW - 0.05, Y["E"] + 0.04, C_THERMO, 2.25, "dash")
l_tc = arrow_label("label thermochemical", 8.45, 1.88, 1.5, 0.24,
                   [run(f"thermochemical  +{-(B_R - sum_nb):.0f}", 9, INK, True)], C_THERMO)
a_el_h = line("arrow elements h", COLS["E"] + BW, Y["E"], 12.98, Y["E"], C_ELEM, 1.75, "sysDash", head=False)
a_el_v = line("arrow elements v", 12.98, Y["E"], 12.98, Y["D"] - 0.06, C_ELEM, 1.75, "sysDash")
l_el = arrow_label("label elements", 10.85, 1.62, 2.05, 0.28,
                   [run("std. reference  −Σn", 9, INK, True), run("i", 8, INK, True, False, "-25000"),
                    run("b", 9, INK, True), run("ch,i", 8, INK, True, False, "-25000"), run(f" = −{sum_nb:.0f}", 9, INK, True)], C_ELEM)

# --- direct path: R -> D (ΔG straight to the environment reference species)
a_dir_h = line("arrow direct h", COLS["R"] + BW, Y["R"], 12.62, Y["R"], C_DIRECT, 1.5, "dash", head=False)
a_dir_v = line("arrow direct v", 12.62, Y["R"], 12.62, Y["D"] - 0.05, C_DIRECT, 1.5, "dash")
l_dir = arrow_label("label direct", 10.45, 2.42, 1.35, 0.26, [run(f"direct  −{B_R:.1f}", 9, INK, True)], C_DIRECT)

# --- equation rows (under the schema)
def eq_row(name, y, color, runs_):
    return textbox(name, 1.37, y, 5.85, 0.31, [para(runs_, "l")], fill="FFFFFF", line=color, geom="roundRect",
                   anchor="ctr", ins=0.08, lw=12700)
sub = lambda t, c=INK: run(t, 10, c, False, False, "-25000")
sup = lambda t, c=INK: run(t, 10, c, False, False, "30000")
r = lambda t, c=INK, b=False: run(t, 10.5, c, b)
eq_sz = eq_row("equation Szargut", 4.42, C_SZ, [
    r("Szargut:  ", C_SZ, True), r("B = b"), sub("ph"), r(" − Δ"), sub("r"), r("G° + Σν"), sub("k"), r("b"), sub("k"),
    r(f"  = {b_ph:.1f} + {-dG_sil:.1f} + {bk_sil:.2f} = "), r(f"{B_R:.1f}", INK, True)])
eq_tc = eq_row("equation thermochemical", 4.77, C_THERMO, [
    r("Thermochemical:  ", C_THERMO, True), r("B = [H − T"), sub("0"), r("S − Σn"), sub("i"), r("(h°"), sub("i"),
    r(" − T"), sub("0"), r("s°"), sub("i"), r(")] + Σn"), sub("i"), r("b"), sub("ch,i"), r(" = "), r(f"{B_R:.1f}", INK, True)])
eq_dir = eq_row("equation direct", 5.12, C_DIRECT, [
    r("Direct:  ", C_DIRECT, True), r("B = (H − T"), sub("0"), r("S)"), sub("Al2O3"), r(" − Σν"), sub("k"), r("G"),
    sub("k"), sup("env"), r(" = "), r(f"{B_R:.1f}", INK, True)])

# --- the determining step (replaces the equations at the end)
chal = textbox("determining step", 1.37, 4.42, 5.85, 1.02, [
    para([run("Determining step:  G", 11, C_HILITE, True), run("k", 10, C_HILITE, True, False, "-25000"),
          run("env", 10, C_HILITE, True, False, "30000"),
          run("  — databases give G°", 10.5, INK), run("k", 10, INK, False, False, "-25000"),
          run(", exergy needs b", 10.5, INK), run("k", 10, INK, False, False, "-25000"),
          run(" = G°", 10.5, INK), run("k", 10, INK, False, False, "-25000"), run(" − G", 10.5, INK),
          run("k", 10, INK, False, False, "-25000"), run("env", 10, INK, False, False, "30000"),
          run(" = −RT", 10.5, INK), run("0", 10, INK, False, False, "-25000"), run(" ln a", 10.5, INK),
          run("k", 10, INK, False, False, "-25000"), run(" ≈ −RT", 10.5, INK), run("0", 10, INK, False, False, "-25000"),
          run(" ln x", 10.5, INK), run("k", 10, INK, False, False, "-25000"), run("crust", 10, INK, False, False, "30000")], "l", 300),
    para([run("Same FactSage data, other reference species:  ", 10.5, INK, True)], "l"),
    para([run("Al₂O₃ + SiO₂ → Al₂SiO₅  ", 10.5, INK), run(f"b", 10.5, INK), run("ch", 10, INK, False, False, "-25000"),
          run(f" = {b_ch:.1f}", 10.5, INK, True), run("     Al₂O₃ + 2SiO₂ + 2H₂O → kaolinite  ", 10.5, C_HILITE, True),
          run("b", 10.5, C_HILITE, True), run("ch", 10, C_HILITE, True, False, "-25000"),
          run(f" = {b_kao:.1f}", 10.5, C_HILITE, True)], "l"),
], fill="F7F2FA", line=C_HILITE, geom="roundRect", ins=0.08, lw=19050)
ring = textbox("determining step ring", 11.35, 4.15, 1.75, 1.3, [para([run("", 8)])],
               line=C_HILITE, geom="roundRect", lw=28575)

# ---------------------------------------------------------------- 4. references
for sp in spTree.iter(P + "sp"):
    c = sp.find(".//p:cNvPr", NS)
    if c is not None and c.get("name") == "References":
        for t in sp.iter("{%s}t" % NS["a"]):
            if "De Meester" in (t.text or ""):
                t.text = ("De Meester et al., 2006; Hack and Reuter, 2025; Szargut, 1989; van Schaik et al., 2026"
                          "  ·  Data: FactSage (FactPS); sensitivity analysis deposited on Zenodo")

# ---------------------------------------------------------------- 5. animation
timing = root.find("p:timing", NS)
mainSeq = timing.find(".//p:cTn[@nodeType='mainSeq']", NS)
clicks = mainSeq.find("p:childTnLst", NS)
for par in list(clicks):
    tg = {e.get("spid") for e in par.iter("{%s}spTgt" % NS["p"])}
    if tg and tg <= REMOVE:
        clicks.remove(par)
    elif tg & REMOVE:
        raise SystemExit(f"mixed click {tg}")

def effect(sid, node, cls="entr"):
    grp = "0" if cls == "entr" else "1"
    val = "visible" if cls == "entr" else "hidden"
    return (f'<p:par><p:cTn id="0" presetID="1" presetClass="{cls}" presetSubtype="0" fill="hold" grpId="{grp}" nodeType="{node}">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:set><p:cBhvr>'
            f'<p:cTn id="0" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>'
            f'</p:cBhvr><p:to><p:strVal val="{val}"/></p:to></p:set></p:childTnLst></p:cTn></p:par>')

def click_par(entr_ids, exit_ids=()):
    effs = []
    for k, sid in enumerate(list(exit_ids) + list(entr_ids)):
        cls = "exit" if sid in exit_ids else "entr"
        effs.append(effect(sid, "clickEffect" if k == 0 else "withEffect", cls))
    xml = ('<p:par><p:cTn id="0" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>'
           '<p:par><p:cTn id="0" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
           + "".join(effs) + '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')
    return frag(xml)

new_clicks = [
    ([title, axis, zero] + brk + lv["R"] + lv["J"] + lv["D"], ()),       # 7 states
    ([a_ph, l_ph, eq_sz], ()),                                            # 8 Szargut: physical (+ equation)
    (lv["K"] + [a_rx, l_rx], ()),                                         # 9 reaction to Σk°
    ([a_bk, l_bk], ()),                                                   # 10 Σk° -> env
    (lv["E"] + [a_tc, l_tc, eq_tc], ()),                                  # 11 thermochemical (+ equation)
    ([a_el_h, a_el_v, l_el], ()),                                         # 12 std reference exergy
    ([a_dir_h, a_dir_v, l_dir, eq_dir], ()),                              # 13 direct ΔG (+ equation)
    ([chal, ring], (eq_sz, eq_tc, eq_dir)),                               # 14 determining step
]
anchor_idx = next(i for i, par in enumerate(clicks) if "57" in {e.get("spid") for e in par.iter("{%s}spTgt" % NS["p"])})
for k, (ids, ex) in enumerate(new_clicks):
    clicks.insert(anchor_idx + k, click_par(ids, ex))

bld = timing.find("p:bldLst", NS)
for b in list(bld):
    if b.get("spid") in REMOVE:
        bld.remove(b)
text_ids = [title, l_ph, l_rx, l_bk, l_tc, l_el, l_dir, eq_sz, eq_tc, eq_dir, chal, ring] + [lv[k][1] for k in lv]
for sid in text_ids:
    bld.append(frag(f'<p:bldP spid="{sid}" grpId="0"/>'))
for sid in (eq_sz, eq_tc, eq_dir):
    bld.append(frag(f'<p:bldP spid="{sid}" grpId="1"/>'))
for n, ctn in enumerate(timing.iter("{%s}cTn" % NS["p"]), start=1):
    ctn.set("id", str(n))
tree.write(slide_path, xml_declaration=True, encoding="UTF-8", standalone=True)

# ---------------------------------------------------------------- 6. speaker notes
NOTES = [
    "SCRIPT (≈ 2 min)",
    "[Clicks 1–6] Alumina in the technosphere, at its own enthalpy, entropy and composition; the ecosphere at T_env, p_env holds the reference species, here sillimanite and silica. Going back to the environment exchanges heat δQ, boundary work δW_b and matter δN_k; the maximum work δW_max is the exergy.",
    f"[Click 7] Example: 1 mol of alumina at 1000 K (FactSage). Each level is an exergy; the dead state is the reference species dispersed in the environment.",
    f"[Click 8] Szargut path. Physical part: cooling to T0, exchanging heat (δW_b is negligible for a solid): ΔH − T0ΔS = −{b_ph:.1f} kJ/mol. The equation box shows the whole Szargut decomposition.",
    f"[Click 9] Chemical part: Al2O3 reacts with SiO2 into Al2SiO5, all at standard state: ΔrG° = {dG_sil:.1f} kJ/mol.",
    f"[Click 10] The reference species are then brought to their environmental state: −Σν_k b_k = −{bk_sil:.2f}. Total B = {b_ph:.1f} + {-dG_sil:.1f} + {bk_sil:.2f} = {B_R:.1f} kJ/mol.",
    f"[Click 11] Thermochemical path (Hack and Reuter, 2025; van Schaik et al., 2026): from the hot alumina up to the elements at standard state, +{-(B_R - sum_nb):.0f}.",
    f"[Click 12] Then down with the standard reference exergy of the elements, −{sum_nb:.0f}. Same total, {B_R:.1f}.",
    f"[Click 13] Or directly: the Gibbs-type difference between the resource and the environment reference species, B = (H − T0S) − Σν_k G_k^env = {B_R:.1f}. Exergy is a state property; the path only changes which potentials become visible.",
    f"[Click 14] Every path ends with the same step: the Gibbs energy of the reference species in the environment. Databases give G°_k; the exergy needs G°_k − G_k^env = −RT0 ln a_k, approximated by a crustal mole fraction. That is the determining step: with the same FactSage data, kaolinite instead of sillimanite gives {b_kao:.1f} instead of {b_ch:.1f} kJ/mol.",
    "[Click 15, ⚠️] Major assumptions: ideal mixing in the crust, one reference species per element, no uncertainty on crustal composition; and the thermodynamic data source.",
    "[Click 16, 🔎] Perspective: Gibbs free energy minimisation with complete thermodynamic databases.",
    f"Backup (FactSage, J/mol): Al2O3 1000 K → 298.15 K: ΔG = 87 059.8, ΔH = −77 971.9, ΔS = −129.279 J/mol/K, so b_ph = −(ΔH − T0ΔS) = {b_ph:.2f} kJ/mol (the ΔG of that step is not an exergy: the temperature changes). Formation: ΔfG° = −1582.31, ΔfH° = −1675.69, ΔfS° = −313.216. Al2O3 + SiO2 → Al2SiO5: ΔrG° = −6.80, ΔrH° = −9.81, ΔrS° = −10.10. Al2O3 + 2SiO2 + 2H2O → kaolinite: ΔrG° = −30.32, ΔrH° = −50.81, ΔrS° = −68.74. Reference-species exergies: Szargut (SiO2 1.44, Al2SiO5 3.79), De Meester (SiO2 1.37, kaolinite 12.26, H2O(l) {b_h2o_l:.2f} from 9.49 for vapour). Σn_i b_ch,i = {sum_nb:.1f} is the value consistent with these data.",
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
print("done")
