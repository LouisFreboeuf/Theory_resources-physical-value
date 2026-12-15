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
dfG_sil, dfG_SiO2 = -2441.0134, -856.3182         # FactSage GTOX ΔfG° (sillimanite, quartz)
dG_sil = -2.3887                                 # Al2O3 + SiO2 -> Al2SiO5 (sillimanite), FactSage GTOX
dfG = -1582.3066                                 # formation of Al2O3
bk_sil = 3.79 - 1.44                             # Σν_k b_k (Al2SiO5 created, SiO2 used), Szargut
b_ch = -dG_sil + bk_sil
sum_nb = b_ch - dfG                              # Σ n_i b_ch,i consistent with the same data
B_R = b_ph + b_ch
dfG_h2o_l, dfG_h2o_g, dfG_kao_half = -237.1900, -228.6066, -1899.8204   # FactSage GTOX (kaolinite per AlSiO2.5(OH)2)
dG_kao = 2 * dfG_kao_half - (dfG + 2 * dfG_SiO2 + 2 * dfG_h2o_l)
b_h2o_l = 9.49 + (dfG_h2o_l - dfG_h2o_g)
b_kao = -dG_kao + 12.26 - 2 * 1.37 - 2 * b_h2o_l
print(f"check ΔrG sil={dfG_sil - dfG - dfG_SiO2:.4f} ΔrG kao={dG_kao:.4f} b_h2o_l={b_h2o_l:.4f}")
print(f"b_ph={b_ph:.2f} b_ch={b_ch:.2f} sum_nb={sum_nb:.2f} B_R={B_R:.2f} kaolinite={b_kao:.2f}")

C_SZ = "6A4CE2"        # Szargut direct (De Meester) chemical path (violet)
C_IND = "00A383"       # Szargut indirect (formation + elements) (teal)
C_DIRECT = "1F2D3A"

X0, X1 = 7.45, 13.05
AX = 7.75
Y_E, Y_R = 1.75, 2.6
Y_ZERO, SCALE = 5.05, 0.2
BRK = (2.14, 2.95)
B = {"E": sum_nb, "R": B_R, "J": b_ch, "K": bk_sil, "D": 0.0}
def yb(v):
    return Y_ZERO - SCALE * v
Y = {"E": Y_E, "R": Y_R, "J": yb(B["J"]), "K": yb(B["K"]), "D": Y_ZERO}
COLS = {"R": 8.1, "J": 9.2, "K": 10.75, "D": 12.2, "E": 10.9}
BW = 0.62
BWE = 0.8
LBL = {
    "E": [("2Al + 1.5O", False), ("2", "sub"), (" (T", False), ("0", "sub"), (", p", False), ("0", "sub"), (")", False)],
    "R": [("Al", False), ("2", "sub"), ("O", False), ("3", "sub"), (", 1000 K", False)],
    "J": [("Al", False), ("2", "sub"), ("O", False), ("3", "sub"), (" (T", False), ("0", "sub"), (", p", False), ("0", "sub"), (")", False)],
    "K": [("Σν", False), ("k", "sub"), (" k° (pure)", False)],
    "D": [("Σν", False), ("k", "sub"), (" k", False), ("env", "sup")],
}

def chem_runs(parts, size=9, color=INK, bold=False):
    return [run(t, size, color, bold, baseline={"sub": "-25000", "sup": "30000"}.get(k)) for t, k in parts]

def level(key, color=INK):
    x = COLS[key]; y = Y[key]; w = BWE if key == "E" else BW
    bar = rect(f"level {key}", x, y - 0.025, w, 0.05, color)
    val = f"{B[key]:.1f}" if B[key] < 100 else f"{B[key]:.0f}"
    if key == "D":
        lab = textbox("label D", x - 0.2, y + 0.04, BW + 0.4, 0.36,
                      [para([run(val, 10, INK, True), run("  ", 9)] + chem_runs(LBL[key], 9, GREY), "ctr")], anchor="t")
    else:
        pad = 0.25 if key in ("E", "R") else 0.16
        lab = textbox(f"label {key}", x - pad, y - 0.42, w + 2 * pad, 0.4,
                      [para(chem_runs(LBL[key], 9, GREY), "ctr"), para([run(val, 10, INK, True)], "ctr")], anchor="b")
    return [bar, lab]

def arrow_label(name, x, y, w, h, runs_, color):
    return textbox(name, x, y, w, h, [para(runs_, "ctr")], fill="FFFFFF", line=color, geom="roundRect", anchor="ctr", lw=9525)
sb = lambda t, c=INK: run(t, 8, c, True, False, "-25000")

title = textbox("paths title", X0, 0.98, X1 - X0, 0.3,
                [para([run("Paths back to the environment ", 12, INK, True),
                       run("(1 mol Al", 11, GREY), run("2", 11, GREY, baseline="-25000"), run("O", 11, GREY),
                       run("3", 11, GREY, baseline="-25000"), run(", FactSage GTOX)", 11, GREY)])])

# --- y axis with units, ticks and two breaks
axis_parts = [line("axis", AX, 1.45, AX, Y_ZERO + 0.02, "7F7F7F", 1.0, head=False)]
AX_TXT = []
axis_parts.append(textbox("axis unit", 7.3, 1.26, 1.2, 0.2,
                          [para([run("B  [kJ mol", 9, GREY, True), run("−1", 9, GREY, True, baseline="30000"), run("]", 9, GREY, True)], "l")]))
AX_TXT.append(axis_parts[-1])
ticks = [(v, yb(v)) for v in (0, 2, 4, 6, 8)] + [(45, Y_R - SCALE * (45 - B_R)), (1588, Y_E + SCALE * (sum_nb - 1588))]
for v, yy in ticks:
    axis_parts.append(line(f"tick {v}", AX - 0.06, yy, AX, yy, "7F7F7F", 1.0, head=False))
    axis_parts.append(textbox(f"tick label {v}", 7.0, yy - 0.09, 0.64, 0.18, [para([run(str(v), 8, GREY)], "r")], ins=0.0))
    AX_TXT.append(axis_parts[-1])
for yy in BRK:
    axis_parts += [rect("axis break mask", AX - 0.08, yy - 0.04, 0.16, 0.08, "FFFFFF"),
                   line("break a", AX - 0.09, yy + 0.0, AX + 0.09, yy - 0.04, "7F7F7F", 1.0, head=False),
                   line("break b", AX - 0.09, yy + 0.04, AX + 0.09, yy + 0.0, "7F7F7F", 1.0, head=False)]
zero = line("dead-state line", AX, Y_ZERO, COLS["D"], Y_ZERO, "D9D9D9", 0.75, "dash", head=False)
lv = {k: level(k, C_HILITE if k == "R" else INK) for k in ["R", "J", "K", "D", "E"]}

xR1 = COLS["R"] + BW; xJ0 = COLS["J"]; xJ1 = COLS["J"] + BW
# --- physical step, shared by both Szargut paths: R -> J
a_ph = line("arrow physical", xR1, Y["R"] + 0.03, xJ0 + 0.04, Y["J"] - 0.04, C_PHYS, 2.25)
l_ph = arrow_label("label physical", 8.4, 3.14, 1.15, 0.42,
                   [run(f"physical  −{b_ph:.1f}", 9, INK, True), run("\u000b", 9), run("δQ (δW", 9, C_PHYS, True, True),
                    run("b", 9, C_PHYS, True, True, "-25000"), run(" ≈ 0)", 9, C_PHYS, True, True)], C_PHYS)
# --- Szargut direct (De Meester): J -> Σk° (ΔrG°), Σk° -> D (Σν_k b_k)
a_rx = line("arrow reaction", xJ1, Y["J"], COLS["K"] + 0.03, Y["K"] - 0.04, C_SZ, 2.25)
l_rx = arrow_label("label reaction", 8.45, 4.33, 1.45, 0.42,
                   [run(f"ΔrG° = {dG_sil:.1f}  δN", 9, INK, True), sb("k"),
                    run("\u000b", 9), run("Al₂O₃ + SiO₂ → Al₂SiO₅", 8, C_SZ)], C_SZ)
a_bk = line("arrow reference exergy", COLS["K"] + BW, Y["K"], COLS["D"] + 0.04, Y["D"] - 0.04, C_SZ, 2.25)
l_bk = arrow_label("label reference exergy", 10.0, 4.66, 1.25, 0.28,
                   [run("−Σν", 9, INK, True), sb("k"), run("b", 9, INK, True), sb("k"), run(f" = −{bk_sil:.2f}", 9, INK, True)], C_SZ)
# --- Szargut indirect: J -> elements (−ΔfG°), elements -> D (Σn_i b_ch,i)
xE_ind = COLS["E"] + 0.4
a_fm = line("arrow formation", xJ1, Y["J"] - 0.04, xE_ind, Y["E"] + 0.04, C_IND, 2.25)
l_fm = arrow_label("label formation", 10.15, 2.43, 1.3, 0.25,
                   [run("−Δ", 9, INK, True), sb("f"), run(f"G° = +{-dfG:.0f}", 9, INK, True)], C_IND)
xEv = 12.98
a_el_h = line("arrow elements h", COLS["E"] + BWE, Y["E"], xEv, Y["E"], C_IND, 2.0, "sysDash", head=False)
a_el_v = line("arrow elements v", xEv, Y["E"], xEv, Y["D"] - 0.06, C_IND, 2.0, "sysDash")
l_el = arrow_label("label elements", 10.95, 2.85, 1.95, 0.28,
                   [run("std. reference  −Σn", 9, INK, True), sb("i"), run("b", 9, INK, True), sb("ch,i"),
                    run(f" = −{sum_nb:.0f}", 9, INK, True)], C_IND)
# --- thermochemical: R -> elements (then the same std reference step)
a_tc = line("arrow thermochemical", xR1, Y["R"] - 0.04, COLS["E"] + 0.05, Y["E"] + 0.04, C_THERMO, 2.25, "dash")
l_tc = arrow_label("label thermochemical", 9.0, 2.1, 1.4, 0.24,
                   [run(f"thermochemical  +{sum_nb - B_R:.0f}", 9, INK, True)], C_THERMO)
# --- direct: R -> D (down the left, then along the dead state)
a_dir_v = line("arrow direct v", COLS["R"] + 0.05, Y["R"] + 0.03, COLS["R"] + 0.05, Y["D"], C_DIRECT, 1.5, "dash", head=False)
a_dir_h = line("arrow direct h", COLS["R"] + 0.05, Y["D"], COLS["D"] - 0.03, Y["D"], C_DIRECT, 1.5, "dash")
l_dir = arrow_label("label direct", 8.4, 4.92, 1.2, 0.26, [run(f"direct  −{B_R:.1f}", 9, INK, True)], C_DIRECT)

# --- equation rows (under the schema)
EQY = [4.40, 4.73, 5.06, 5.39]
def eq_row(name, y, color, runs_):
    return textbox(name, 1.37, y, 5.85, 0.29, [para(runs_, "l")], fill="FFFFFF", line=color, geom="roundRect",
                   anchor="ctr", ins=0.08, lw=12700)
sub = lambda t, c=INK: run(t, 9.5, c, False, False, "-25000")
sup = lambda t, c=INK: run(t, 9.5, c, False, False, "30000")
r = lambda t, c=INK, b=False: run(t, 10, c, b)
eq_szd = eq_row("equation Szargut direct", EQY[0], C_SZ, [
    r("Szargut direct:  ", C_SZ, True), r("B = b"), sub("ph"), r(" − Δ"), sub("r"), r("G° + Σν"), sub("k"), r("b"), sub("k"),
    r(f"  = {b_ph:.1f} + {-dG_sil:.1f} + {bk_sil:.2f} = "), r(f"{B_R:.1f}", INK, True)])
eq_szi = eq_row("equation Szargut indirect", EQY[1], C_IND, [
    r("Szargut indirect:  ", C_IND, True), r("B = b"), sub("ph"), r(" + Δ"), sub("f"), r("G° + Σn"), sub("i"), r("b"), sub("ch,i"),
    r(f"  = {b_ph:.1f} − {-dfG:.1f} + {sum_nb:.1f} = "), r(f"{B_R:.1f}", INK, True)])
eq_tc = eq_row("equation thermochemical", EQY[2], C_THERMO, [
    r("Thermochemical:  ", C_THERMO, True), r("B = [H − T"), sub("0"), r("S − Σn"), sub("i"), r("(h°"), sub("i"),
    r(" − T"), sub("0"), r("s°"), sub("i"), r(")] + Σn"), sub("i"), r("b"), sub("ch,i"), r(" = "), r(f"{B_R:.1f}", INK, True)])
eq_dir = eq_row("equation direct", EQY[3], C_DIRECT, [
    r("Direct:  ", C_DIRECT, True), r("B = (H − T"), sub("0"), r("S)"), sub("Al2O3"), r(" − Σν"), sub("k"), r("G"),
    sub("k"), sup("env"), r(" = "), r(f"{B_R:.1f}", INK, True)])
EQS = (eq_szd, eq_szi, eq_tc, eq_dir)

# --- the determining step (replaces the equations at the end)
R_ = lambda t, c=INK, b=False: run(t, 11, c, b)
S_ = lambda t, c=INK, b=False: run(t, 10, c, b, False, "-25000")
U_ = lambda t, c=INK, b=False: run(t, 10, c, b, False, "30000")
chal = textbox("determining step", 1.37, EQY[0], 5.85, EQY[3] + 0.29 - EQY[0], [
    para([R_("Determining step:  G", C_HILITE, True), S_("k", C_HILITE, True), U_("env", C_HILITE, True),
          R_(" of the reference species", C_HILITE, True)], "l", 300),
    para([R_("Databases give G°"), S_("k"), R_("; exergy needs b"), S_("k"), R_(" = G°"), S_("k"), R_(" − G"), S_("k"), U_("env"),
          R_(" = −RT"), S_("0"), R_(" ln a"), S_("k"), R_(" ≈ −RT"), S_("0"), R_(" ln x"), S_("k"), U_("crust")], "l", 300),
    para([R_("Sillimanite as reference:  "), R_("Al₂O₃ + SiO₂ → Al₂SiO₅  b"), S_("ch"),
          R_(f" = {b_ch:.1f}", INK, True)], "l"),
    para([R_("Kaolinite as reference:  "), R_("Al₂O₃ + 2SiO₂ + 2H₂O → kaolinite  b", C_HILITE, True),
          S_("ch", C_HILITE, True), R_(f" = {b_kao:.1f}", C_HILITE, True), R_(f"   (+{b_kao - b_ch:.0f} kJ/mol)", C_HILITE, True)], "l"),
], fill="F7F2FA", line=C_HILITE, geom="roundRect", ins=0.08, lw=19050)
ring = textbox("determining step ring", 11.58, 4.62, 1.66, 0.9, [para([run("", 8)])],
               line=C_HILITE, geom="roundRect", lw=28575)

# --- resize the limitation and perspective panels
def restyle(name, y, h, sizes):
    for sp in spTree.iter(P + "sp"):
        c = sp.find(".//p:cNvPr", NS)
        if c is None or c.get("name") != name:
            continue
        off = sp.find(".//a:xfrm/a:off", NS); ext = sp.find(".//a:xfrm/a:ext", NS)
        off.set("y", str(E(y))); ext.set("cy", str(E(h)))
        for k, p_ in enumerate(sp.find("p:txBody", NS).findall("a:p", NS)):
            sz = str(sizes[min(k, len(sizes) - 1)] * 100)
            for rp in p_.iter("{%s}rPr" % NS["a"], "{%s}endParaRPr" % NS["a"]):
                rp.set("sz", sz)
PANEL_Y, PANEL_H = 5.82, 1.1
restyle("Limitations 17", PANEL_Y, PANEL_H, [13])
restyle("Result", PANEL_Y, PANEL_H, [16, 15])


for sp in spTree.iter(P + "sp"):
    c = sp.find(".//p:cNvPr", NS)
    if c is not None and c.get("name") == "Limitations 17":
        for t_ in sp.iter("{%s}t" % NS["a"]):
            if t_.text and "300 kJ/mol" in t_.text:
                t_.text = t_.text.replace("≈ 300 kJ/mol", f"≈ {b_kao - b_ch:.0f} kJ/mol")
# ---------------------------------------------------------------- 4. references
for sp in spTree.iter(P + "sp"):
    c = sp.find(".//p:cNvPr", NS)
    if c is not None and c.get("name") == "References":
        for t in sp.iter("{%s}t" % NS["a"]):
            if "De Meester" in (t.text or ""):
                t.text = ("De Meester et al., 2006; Hack and Reuter, 2025; Szargut, 1989; van Schaik et al., 2026"
                          "  ·  Data: FactSage (GTOX database); sensitivity analysis deposited on Zenodo")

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
    ([title, zero] + axis_parts + lv["R"] + lv["J"] + lv["D"], ()),       # 7 states + axis
    ([a_ph, l_ph, eq_szd], ()),                                           # 8 physical (+ Szargut direct equation)
    (lv["K"] + [a_rx, l_rx], ()),                                         # 9 Szargut direct: reaction to Σk°
    ([a_bk, l_bk], ()),                                                   # 10 Szargut direct: Σk° -> env
    (lv["E"] + [a_fm, l_fm, eq_szi], ()),                                 # 11 Szargut indirect: formation (+ equation)
    ([a_el_h, a_el_v, l_el], ()),                                         # 12 Szargut indirect: std reference exergy
    ([a_tc, l_tc, eq_tc], ()),                                            # 13 thermochemical (+ equation)
    ([a_dir_v, a_dir_h, l_dir, eq_dir], ()),                              # 14 direct (+ equation)
    ([chal, ring], EQS),                                                  # 15 determining step
]
anchor_idx = next(i for i, par in enumerate(clicks) if "57" in {e.get("spid") for e in par.iter("{%s}spTgt" % NS["p"])})
for k, (ids, ex) in enumerate(new_clicks):
    clicks.insert(anchor_idx + k, click_par(ids, ex))

bld = timing.find("p:bldLst", NS)
for b in list(bld):
    if b.get("spid") in REMOVE:
        bld.remove(b)
text_ids = [title, l_ph, l_rx, l_bk, l_fm, l_tc, l_el, l_dir, chal, ring] + list(EQS) + AX_TXT + [lv[k][1] for k in lv]
for sid in text_ids:
    bld.append(frag(f'<p:bldP spid="{sid}" grpId="0"/>'))
for sid in EQS:
    bld.append(frag(f'<p:bldP spid="{sid}" grpId="1"/>'))
for n, ctn in enumerate(timing.iter("{%s}cTn" % NS["p"]), start=1):
    ctn.set("id", str(n))
tree.write(slide_path, xml_declaration=True, encoding="UTF-8", standalone=True)

# ---------------------------------------------------------------- 6. speaker notes
NOTES = [
    "SCRIPT (≈ 2 min)",
    "[Clicks 1–6] Alumina in the technosphere, at its own enthalpy, entropy and composition; the ecosphere at T_env, p_env holds the reference species, here sillimanite and silica. Going back to the environment exchanges heat δQ, boundary work δW_b and matter δN_k; the maximum work δW_max is the exergy.",
    "[Click 7] Example: 1 mol of alumina at 1000 K (FactSage, GTOX database). Each level is an exergy in kJ/mol, read on the broken axis; the dead state is the reference species dispersed in the environment.",
    f"[Click 8] Both Szargut paths start with the physical part: cooling to T0 by exchanging heat (δW_b is negligible for a solid): ΔH − T0ΔS = −{b_ph:.1f} kJ/mol.",
    f"[Click 9] Szargut direct path, as used by De Meester et al. (2006): Al2O3 reacts with SiO2 into Al2SiO5, all at standard state: ΔrG° = {dG_sil:.1f} kJ/mol.",
    f"[Click 10] The reference species are then brought to their environmental state: −Σν_k b_k = −{bk_sil:.2f}. Total B = {b_ph:.1f} + {-dG_sil:.1f} + {bk_sil:.2f} = {B_R:.1f} kJ/mol.",
    f"[Click 11] Szargut indirect path (Szargut, 1989): from Al2O3 at T0 up to its elements at standard state, −ΔfG° = +{-dfG:.0f}.",
    f"[Click 12] Then down with the standard chemical exergy of the elements, −Σn_i b_ch,i = −{sum_nb:.0f}. One step more than the thermochemical path; same total, {B_R:.1f}.",
    f"[Click 13] Thermochemical path (Hack and Reuter, 2025; van Schaik et al., 2026): from the hot alumina straight to the elements at T0, p0, +{sum_nb - B_R:.0f}, then the same standard reference step.",
    f"[Click 14] Or directly: the Gibbs-type difference between the resource and the environment reference species, B = (H − T0S) − Σν_k G_k^env = {B_R:.1f}. Exergy is a state property; the path only changes which potentials become visible.",
    f"[Click 15] Every path ends with the same step: the Gibbs energy of the reference species in the environment. Databases give G°_k; the exergy needs G°_k − G_k^env = −RT0 ln a_k, approximated by a crustal mole fraction. That is the determining step: with the same FactSage data, kaolinite instead of sillimanite gives {b_kao:.1f} instead of {b_ch:.1f} kJ/mol.",
    "[Click 16, ⚠️] Major assumptions: ideal mixing in the crust, one reference species per element, no uncertainty on crustal composition; and the thermodynamic data source.",
    "[Click 17, 🔎] Perspective: Gibbs free energy minimisation with complete thermodynamic databases.",
    f"Backup (FactSage GTOX, J/mol): Al2O3 1000 K → 298.15 K: ΔG = 87 059.8, ΔH = −77 971.9, ΔS = −129.279 J/mol/K, so b_ph = −(ΔH − T0ΔS) = {b_ph:.2f} kJ/mol (the ΔG of that step is not an exergy: the temperature changes). ΔfG°: Al2O3 −1 582 306.6, SiO2 (quartz) −856 318.2, sillimanite −2 441 013.4, kaolinite −1 899 820.4 per AlSiO2.5(OH)2, H2O(l) −237 190.0, H2O(g) −228 606.6. Al2O3 + SiO2 → sillimanite: ΔrG° = −2 388.7. Al2O3 + 2SiO2 + 2H2O(l) → kaolinite: ΔrG° = {dG_kao*1000:,.0f}. Reference-species exergies only: Szargut (SiO2 1.44, Al2SiO5 3.79), De Meester (SiO2 1.37, kaolinite 12.26, H2O(l) {b_h2o_l:.2f} from 9.49 for vapour with the FactSage ΔfG° difference). Σn_i b_ch,i = {sum_nb:.1f} is the value consistent with these data.",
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
