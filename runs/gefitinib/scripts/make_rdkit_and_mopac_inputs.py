import os
from rdkit import Chem
from rdkit.Chem import AllChem, Draw, rdChemReactions
from PIL import Image, ImageDraw, ImageFont

OUT = "runs/gefitinib/bonus"
MOPAC_DIR = os.path.join(OUT, "mopac")
os.makedirs(MOPAC_DIR, exist_ok=True)

mols_info = [
    ("gefitinib_target", "Gefitinib (Target, MW 446.91)", "COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1"),
    ("reactant1_aniline", "S1-R1: 3-Chloro-4-fluoroaniline", "Nc1ccc(F)c(Cl)c1"),
    ("reactant2_quinazoline", "S1-R2: 4-Chloro-7-methoxyquinazolin-6-ol", "COc1cc2ncnc(Cl)c2cc1O"),
    ("intermediate_phenol", "Intermediate: 6-Hydroxyquinazoline", "COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1O"),
    ("reactant3_morpholine", "S2-R1: 4-(3-Chloropropyl)morpholine", "ClCCCN1CCOCC1"),
]

mol_objs, legends = [], []
for key, label, smi in mols_info:
    m = Chem.MolFromSmiles(smi)
    AllChem.Compute2DCoords(m)
    mol_objs.append(m)
    legends.append(label)
    if key == "gefitinib_target":
        Draw.MolToImage(m, size=(1200, 680), legend=label).save(os.path.join(OUT, "gefitinib_target_2d.png"))

Draw.MolsToGridImage(mol_objs, molsPerRow=2, subImgSize=(900, 540), legends=legends).save(
    os.path.join(OUT, "gefitinib_components_2d.png")
)

rxn_s1 = rdChemReactions.ReactionFromSmarts(
    "Nc1ccc(F)c(Cl)c1.COc1cc2ncnc(Cl)c2cc1O>>COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1O", useSmiles=True
)
rxn_s2 = rdChemReactions.ReactionFromSmarts(
    "ClCCCN1CCOCC1.COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1O>>COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1", useSmiles=True
)
img1 = Draw.ReactionToImage(rxn_s1, subImgSize=(600, 420))
img2 = Draw.ReactionToImage(rxn_s2, subImgSize=(600, 420))

canvas = Image.new("RGB", (max(img1.width, img2.width) + 60, img1.height + img2.height + 180), "white")
draw = ImageDraw.Draw(canvas)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 36)
except Exception:
    font = ImageFont.load_default()

draw.text((30, 20), "Step 1 (SNAr C-N Coupling): i-PrOH (ASKCOS 50.6 C / Parrot top-1)", fill="black", font=font)
canvas.paste(img1, (30, 65))
y2 = 65 + img1.height + 30
draw.text((30, y2), "Step 2 (Williamson O-Alkylation): DMF, K2CO3 (+TBAI, ASKCOS 87.1 C / Parrot top-1)", fill="black", font=font)
canvas.paste(img2, (30, y2 + 50))
canvas.save(os.path.join(OUT, "forward_reaction_scheme.png"))

for key, label, smi in mols_info:
    m3d = Chem.AddHs(Chem.MolFromSmiles(smi))
    params = AllChem.ETKDGv3()
    params.randomSeed = 42
    AllChem.EmbedMolecule(m3d, params)
    AllChem.MMFFOptimizeMolecule(m3d, maxIters=500)
    m3d.SetProp("_Name", label)
    w = Chem.SDWriter(os.path.join(OUT, f"{key}_3d.sdf"))
    w.write(m3d)
    w.close()

    if key == "intermediate_phenol":
        conf = m3d.GetConformer()
        geom = "\n".join(
            f"{a.GetSymbol():2s}  {conf.GetAtomPosition(a.GetIdx()).x:11.6f} 1  "
            f"{conf.GetAtomPosition(a.GetIdx()).y:11.6f} 1  {conf.GetAtomPosition(a.GetIdx()).z:11.6f} 1"
            for a in m3d.GetAtoms()
        ) + "\n"
        open(os.path.join(MOPAC_DIR, "intermediate_charges.mop"), "w").write(
            "CHARGES\nGefitinib phenolic intermediate formal charge check\n\n" + geom
        )
        open(os.path.join(MOPAC_DIR, "intermediate_pka.mop"), "w").write(
            "PM6 pKa CHARGE=0\nGefitinib phenolic intermediate PM6 pKa calculation\n\n" + geom
        )

print("=== [1] RDKit 2D PNG (3종) + 3D SDF (5종) + MOPAC 입력 (2종) 완료 ===")
