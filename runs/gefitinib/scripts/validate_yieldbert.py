import json, sys, importlib.util
import numpy as np
import pandas as pd
from rxnfp.models import SmilesClassificationModel

spec = importlib.util.spec_from_file_location("rxn_data", "skill/rxn_yields/rxn_yields/data.py")
rxn_data = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rxn_data)

EXCEL = "skill/rxn_yields/data/Buchwald-Hartwig/Dreher_and_Doyle_input_data.xlsx"
CKPT = "skill/rxn_yields/trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10"

df = pd.read_excel(EXCEL, sheet_name="FullCV_01")
df["rxn"] = rxn_data.generate_buchwald_hartwig_rxns(df)

mean = float(df.iloc[:2767]["Output"].mean())
std = float(df.iloc[:2767]["Output"].std())

test_sorted = df.iloc[2768:].sort_values("Output").reset_index()
controls = test_sorted.iloc[np.linspace(0, len(test_sorted) - 1, 6, dtype=int)]

route = json.load(open("runs/gefitinib/results/route_reactions.json"))
gef_steps = [
    ("Step 1 (Gefitinib SNAr C-N)", route["selected_steps"][0]["forward_smiles"]),
    ("Step 2 (Gefitinib O-alkylation)", route["selected_steps"][1]["forward_smiles"]),
]

import torch
model = SmilesClassificationModel(
    "bert", CKPT, num_labels=1, use_cuda=False,
    args={"regression": True, "use_multiprocessing": False, "use_multiprocessing_for_evaluation": False, "process_count": 1, "silent": True},
)
all_rxns = controls["rxn"].tolist() + [s for _, s in gef_steps]
model.model.eval()
raws = []
with torch.no_grad():
    for smi in all_rxns:
        enc = model.tokenizer(smi, return_tensors="pt", truncation=True, max_length=512)
        raws.append(float(model.model(**enc).logits.squeeze().item()))

ctrl_raws, gef_raws = raws[:len(controls)], raws[len(controls):]
ctrl_records = []
for (_, row), raw in zip(controls.iterrows(), ctrl_raws):
    actual = float(row["Output"])
    z_inv = float(np.clip(raw * std + mean, 0, 100))
    x100 = float(np.clip(raw * 100.0, 0, 100))
    ctrl_records.append({
        "excel_row": int(row["index"]),
        "rxn_smiles": row["rxn"],
        "actual_percent": round(actual, 2),
        "raw": round(raw, 6),
        "zscore_inverted_percent": round(z_inv, 2),
        "err_zscore": round(abs(z_inv - actual), 2),
        "x100_percent": round(x100, 2),
        "err_x100": round(abs(x100 - actual), 2),
    })

mae_z = float(np.mean([r["err_zscore"] for r in ctrl_records]))
mae_100 = float(np.mean([r["err_x100"] for r in ctrl_records]))
best_mode = "zscore" if mae_z < mae_100 else "x100"

gef_records = []
for (label, smi), raw in zip(gef_steps, gef_raws):
    val = float(np.clip(raw * std + mean, 0, 100)) if best_mode == "zscore" else float(np.clip(raw * 100.0, 0, 100))
    gef_records.append({
        "label": label,
        "reaction_smiles": smi,
        "applicable_as_yield_prediction": False,
        "status": "참고용·적용 범위 밖(수율 미채택)",
        "raw_output": round(raw, 6),
        "converted_percent_reference_only": round(val, 2),
    })

out = {
    "model": "Yield-BERT (rxn_yields)",
    "checkpoint": CKPT,
    "dataset": EXCEL,
    "sheet": "FullCV_01",
    "train_split_n": 2767,
    "train_mean": round(mean, 6),
    "train_std": round(std, 6),
    "detected_scale": best_mode,
    "control_mae_zscore": round(mae_z, 2),
    "control_mae_x100": round(mae_100, 2),
    "in_domain_controls": ctrl_records,
    "gefitinib_out_of_domain_reference": gef_records,
}
json.dump(out, open("runs/gefitinib/results/yieldbert_validation_results.json", "w"), indent=2, ensure_ascii=False)

print(f"\n=== [1] Yield-BERT 검증 (mean={mean:.2f}, std={std:.2f} | MAE z={mae_z:.2f} vs x100={mae_100:.2f} -> {best_mode}) ===")
for r in ctrl_records:
    print(f"row={r['excel_row']:4d} | 실측={r['actual_percent']:6.2f}% | raw={r['raw']:+.4f} | z역변환={r['zscore_inverted_percent']:6.2f}% (오차 {r['err_zscore']:5.2f}) | x100={r['x100_percent']:6.2f}%")
for r in gef_records:
    print(f"{r['label']:32s} | raw={r['raw_output']:+.4f} | 환산={r['converted_percent_reference_only']:6.2f}% | {r['status']}")
