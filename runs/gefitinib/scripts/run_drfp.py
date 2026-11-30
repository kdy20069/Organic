import json
import numpy as np
import xgboost as xgb
from drfp import DrfpEncoder

model_path = "skill/drfp/models/buchwald-hartwig-xgb-model.json"
route = json.load(open("runs/gefitinib/results/route_reactions.json"))

rxns = [
    ("Step 1 (Gefitinib C-N)", route["selected_steps"][0]["forward_smiles"], True),
    ("Step 2 (Gefitinib O-alkylation)", route["selected_steps"][1]["forward_smiles"], False),
    ("Positive Control (Buchwald-Hartwig)", "Cc1ccc(N)cc1.Brc1ccccc1>>Cc1ccc(Nc2ccccc2)cc1", True),
]

X = np.array(DrfpEncoder.encode([r[1] for r in rxns], n_folded_length=2048, radius=3, rings=True))
booster = xgb.Booster()
booster.load_model(model_path)
preds = booster.predict(xgb.DMatrix(X))

out = {"model": "DRFP + XGBoost", "model_path": model_path, "fp_settings": {"n_folded_length": 2048, "radius": 3, "rings": True}, "predictions": []}
print("\n=== DRFP + XGBoost 예측 결과 ===")
for (label, smi, in_dom), val in zip(rxns, preds):
    v = float(val)
    pct = v * 100.0 if v <= 1.5 else v
    note = "적용 범위 내(C-N 커플링 계열)" if in_dom else "참고용·적용 범위 밖(수율 미채택)"
    print(f"  {label:38s} | raw={v:.4f} ({pct:.1f}%) | {note}")
    out["predictions"].append({
        "label": label, "reaction_smiles": smi, "in_domain": in_dom,
        "raw_output": v, "percent_estimate": round(pct, 2), "note": note
    })

json.dump(out, open("runs/gefitinib/results/drfp_route_results.json", "w"), indent=2, ensure_ascii=False)
print("저장 완료: runs/gefitinib/results/drfp_route_results.json")
