import os
import json
from rdkit import Chem
from rdkit.Chem import AllChem, Draw
from PIL import Image, ImageDraw, ImageFont

# ── 5개 분자 SMILES (route_reactions.json에서 읽음) ──────────────────────────
ROUTE = "runs/gefitinib/results/route_reactions.json"
route = json.load(open(ROUTE))

smiles_map = [
    ("Gefitinib\n(게피티닙)", route["target_smiles"]),
    ("3-클로로-4-플루오로아닐린\n(3-Chloro-4-fluoroaniline)", route["selected_steps"][0]["reactants"][0]),
    ("4-클로로-7-메톡시퀴나졸린-6-올\n(4-Chloro-7-methoxyquinazolin-6-ol)", route["selected_steps"][0]["reactants"][1]),
    ("페놀 중간체\n(Phenol intermediate)", route["selected_steps"][0]["product"]),
    ("4-(3-클로로프로필)모폴린\n(4-(3-Chloropropyl)morpholine)", route["selected_steps"][1]["reactants"][0]),
]

mol_list, names = [], []
for name, smi in smiles_map:
    m = Chem.MolFromSmiles(smi)
    AllChem.Compute2DCoords(m)
    mol_list.append(m)
    names.append(name)

# ── 개별 고해상도 2D 렌더링 ─────────────────────────────────────────────────
all_imgs = []
for name, m in zip(names, mol_list):
    img = Draw.MolToImage(m, size=(1400, 700), legend="")
    all_imgs.append(img)

# ── Pillow 2열 3행 배치 ──────────────────────────────────────────────────────
n_cols, n_rows = 2, 3
cell_w, cell_h = 1400 + 40, 700 + 80

canvas = Image.new("RGB", (cell_w * n_cols + 20, cell_h * n_rows + 20), "white")
draw = ImageDraw.Draw(canvas)

font_path = "/System/Library/Fonts/Helvetica.ttc"
try:
    title_font = ImageFont.truetype(font_path, 36)
except Exception:
    title_font = ImageFont.load_default()

for i, img in enumerate(all_imgs):
    r, c = divmod(i, n_cols)
    x = 10 + c * cell_w
    y = 10 + r * cell_h

    # 분자 이미지
    new_img = Image.new("RGB", (1400, 700), "white")
    new_img.paste(img, (0, 0))
    canvas.paste(new_img, (x, y))

    # 분자명 (36pt 이상 굵게)
    try:
        bold_font = ImageFont.truetype("/System/Library/Fonts/Pretendard-Bold.ttf", 30)
    except Exception:
        try:
            bold_font = ImageFont.truetype(font_path, 30)
        except Exception:
            bold_font = ImageFont.load_default()

    name = names[i].replace("\n", " ")
    bbox = draw.textbbox((0, 0), name, font=bold_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = x + (1400 - tw) // 2
    ty = y + 700 + 10
    draw.text((tx, ty), name, fill="black", font=bold_font)

out_dir = "runs/gefitinib/bonus"
os.makedirs(out_dir, exist_ok=True)
os.makedirs("report/figures", exist_ok=True)

out1 = os.path.join(out_dir, "gefitinib_components_2d.png")
out2 = "report/figures/gefitinib_components_2d.png"
canvas.save(out1, dpi=(300, 300))
canvas.save(out2, dpi=(300, 300))
print(f"저장: {out1}")
print(f"저장: {out2}")
print(f"분자 수: {len(mol_list)} (5개)")
