"""gefitinib_components_2d.png 고해상도 생성 스크립트"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from rdkit import Chem
from rdkit.Chem import AllChem, Draw
from rdkit.Chem.Draw import rdMolDraw2D
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIRS = [
    Path("/Users/kdy20069/Downloads/Organic/runs/gefitinib/bonus"),
    Path("/Users/kdy20069/Downloads/Organic/report/figures"),
]

GEFITINIB_SMI = "COc1cc(OC(C)=O)cc(C(Nc2ncnc3cc(Cl)ccc23)=O)c1"
GEFITINIB_MOL = Chem.MolFromSmiles(GEFITINIB_SMI)
AllChem.Compute2DCoords(GEFITINIB_MOL)

# gefitinib 구성 성분 (원자 인덱스 기반 부분 구조)
COMPONENTS = [
    # (한글명, 영문명, 원자 인덱스 세트, 설명)
    ("게피티닙", "Gefitinib", set(range(26)), "전체 분자"),
    ("퀴나졸린 골격", "Quinazoline core", {12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23}, "3-Cl-4-아미노퀴나졸린"),
    ("3-클로로아닐린", "3-Chloroaniline", {13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23}, "아릴 아민 (퀴나졸린에 연결된 고리 포함)"),
    ("모르폴린 산소에테르", "Morpholine ether", {5, 6, 4}, "O-에터 연결 (C4 포함)"),
    ("아세틸 카보닐", "Acetyl carbonyl", {8, 9, 7}, "C=O·CH3 (C7 포함)"),
]

# 각 성분의 실제 원자 가져오기 (치환기별로 부분 그래프 추출)
def get_submol(mol, atom_indices):
    """지정된 원자들로 부분 분자 추출 (RWMol 직접 구성)"""
    editable = Chem.RWMol()
    idx_map = {}
    for idx in sorted(atom_indices):
        orig_atom = mol.GetAtomWithIdx(idx)
        new_atom = Chem.Atom(orig_atom.GetAtomicNum())
        new_atom.SetFormalCharge(orig_atom.GetFormalCharge())
        editable_idx = editable.AddAtom(new_atom)
        idx_map[idx] = editable_idx
    # 결합 복원
    for bond in mol.GetBonds():
        i = bond.GetBeginAtomIdx()
        j = bond.GetEndAtomIdx()
        if i in atom_indices and j in atom_indices:
            editable.AddBond(idx_map[i], idx_map[j], bond.GetBondType())
    result = editable.GetMol()
    try:
        Chem.SanitizeMol(result)
    except Exception:
        pass  # 부분 그래프 샌타이즈 실패 시 드로우만 시도
    return result

# 고해상도 드로잉 함수
def draw_mol_highres(mol, size=600, opts=None):
    """분자를 고해상도 PNG로 드로잉 (RDKit 버전 호환)"""
    if opts is None:
        opts = rdMolDraw2D.MolDrawOptions()
    # 안전한 옵션 설정 (속성 존재 여부 확인)
    for attr, val in [("bondLineWidth", 2.5), ("atomLabelFontScale", 1.0),
                      ("addStereomarkings", False), ("legendVisible", False),
                      ("additionalAtomLabelPadding", 0.5)]:
        if hasattr(opts, attr):
            setattr(opts, attr, val)
    # MolDraw2DCairo 생성자: 버전별 signature 호환
    try:
        drawer = rdMolDraw2D.MolDraw2DCairo(size, size, -1, -1)
    except TypeError:
        drawer = rdMolDraw2D.MolDraw2DCairo(size, size)
    drawer.SetDrawOptions(opts)
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    return Image.open(drawer.GetDrawingText()).convert("RGB")


def get_font(size_pt):
    """Pretendard-Bold.ttf 로드 (포인트 → 픽셀 ≈ pt × 4/3 for 96dpi 기준)"""
    home = Path.home() / "Library" / "Fonts"
    system = Path("/Library/Fonts")
    candidates = [
        home / "Pretendard-Bold.ttf",
        system / "Pretendard-Bold.ttf",
        home / "NanumGothicBold.ttf",
        system / "NanumGothicBold.ttf",
    ]
    for p in candidates:
        if p.exists():
            # 96dpi 기준: pt * 96/72 = pt * 4/3
            pixel_size = int(size_pt * 4 / 3)
            return ImageFont.truetype(str(p), pixel_size)
    # fallback
    return ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
                               int(size_pt * 4 / 3))


def create_composite_image(components_data, output_path, cols=2, font_size_pt=36):
    """구성 성분 이미지를 2열로 배치 + 한글/영문 라벨"""
    rows = (len(components_data) + cols - 1) // cols
    mol_size = 580  # 분자 이미지 크기 (픽셀)
    gap_x, gap_y = 40, 30  # 간격
    label_h = 90  # 라벨 영역 높이
    footer_gap = 10  # 분자-라벨 사이 간격

    # 각 셀 크기
    cell_w = mol_size + gap_x
    cell_h = mol_size + label_h + footer_gap
    img_w = cols * cell_w - gap_x + 60  # 좌우 여백 30px씩
    img_h = rows * cell_h - gap_y + 40  # 상하 여백

    # 흰색 배경
    canvas = Image.new("RGB", (img_w, img_h), "#F8FAFC")
    draw = ImageDraw.Draw(canvas)
    font_title = get_font(font_size_pt)      # 큰 한글/영문
    font_desc = get_font(14)                 # 작은 설명

    for idx, (kor, eng, atom_set, desc) in enumerate(components_data):
        row = idx // cols
        col = idx % cols
        x0 = 30 + col * cell_w
        y0 = 20 + row * cell_h

        # 부분 분자 추출
        submol = get_submol(GEFITINIB_MOL, atom_set)
        if submol is None:
            # 전체 분자 fallback
            submol = Chem.Mol(GEFITINIB_MOL)

        # 2D 좌표 재설정 (부분 그래프)
        try:
            AllChem.Compute2DCoords(submol)
        except Exception:
            pass

        # 분자 이미지 드로잉
        mol_img = draw_mol_highres(submol, size=mol_size)
        canvas.paste(mol_img, (x0, y0))

        # 라벨: 한글·영문 (굵은 폰트)
        label_y = y0 + mol_size + footer_gap
        # 한글
        draw.text((x0 + 4, label_y), kor, fill="#163A5F", font=font_title)
        # 영문 (작은 폰트, 회색)
        draw.text((x0 + 4, label_y + font_size_pt * 4 // 3 + 4), eng, fill="#64748B", font=font_desc)
        # 설명
        if desc:
            draw.text((x0 + 4, label_y + font_size_pt * 4 // 3 + 22), desc, fill="#94A3B8", font=font_desc)

    canvas.save(output_path, "PNG", dpi=(300, 300))
    print(f"저장 완료: {output_path} ({img_w}×{img_h}px)")


def main():
    print("=== gefitinib_components_2d.png 재생성 ===")
    print(f"Gefitinib 원자 수: {GEFITINIB_MOL.GetNumAtoms()}")

    comp_data = []
    for kor, eng, atom_set, desc in COMPONENTS:
        submol = get_submol(GEFITINIB_MOL, atom_set)
        if submol:
            n_atoms = submol.GetNumAtoms()
            print(f"  {kor}: {n_atoms}개 원자")
        else:
            print(f"  {kor}: 추출 실패")
        comp_data.append((kor, eng, atom_set, desc))

    for out_dir in OUTPUT_DIRS:
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "gefitinib_components_2d.png"
        create_composite_image(comp_data, out_path, cols=2, font_size_pt=36)
        print(f"  → {out_path}")


if __name__ == "__main__":
    main()
