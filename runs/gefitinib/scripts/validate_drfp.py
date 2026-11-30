import json
import numpy as np
import xgboost as xgb
from drfp import DrfpEncoder

MODEL_PATH = "skill/drfp/models/buchwald-hartwig-xgb-model.json"
yb = json.load(open("runs/gefitinib/results/yieldbert_validation_results.json"))

booster = xgb.Booster()
booster.load_model(MODEL_PATH)

ctrl_rxns = [r["rxn_smiles"] for r in yb["in_domain_controls"]]
gef_rxns = [r["reaction_smiles"] for r in yb["gefitinib_out_of_domain_reference"]]

fps = np.array(DrfpEncoder.encode(ctrl_rxns + gef_rxns, n_folded_length=2048, radius=3, rings=True), dtype=np.float32)
preds = [float(p) for p in booster.predict(xgb.DMatrix(fps))]
ctrl_preds, gef_preds = preds[:len(ctrl_rxns)], preds[len(ctrl_rxns):]

# 모델 출력이 0~1 스케일인지 0~100 스케일인지 자동 판별
scale = 100.0 if max(abs(x) for x in ctrl_preds) <= 1.5 else 1.0

ctrl_records = []
for r, p in zip(yb["in_domain_controls"], ctrl_preds):
    pct = p * scale
    ctrl_records.append({
        "excel_row": r["excel_row"],
        "actual_percent": r["actual_percent"],
        "drfp_raw": round(p, 4),
        "drfp_pred_percent": round(pct, 2),
        "abs_error": round(abs(pct - r["actual_percent"]), 2),
    })

mae = float(np.mean([r["abs_error"] for r in ctrl_records]))
gef_records = []
for r, p in zip(yb["gefitinib_out_of_domain_reference"], gef_preds):
    gef_records.append({
        "label": r["label"],
        "reaction_smiles": r["reaction_smiles"],
        "applicable_as_yield_prediction": False,
        "status": "참고용·적용 범위 밖(수율 미채택)",
        "drfp_raw": round(p, 4),
        "drfp_pred_reference_only": round(p * scale, 2),
    })

out = {
    "model": "DRFP + XGBoost",
    "model_path": MODEL_PATH,
    "drfp_params": {"n_folded_length": 2048, "radius": 3, "rings": True},
    "output_scale_factor": scale,
    "control_mae": round(mae, 2),
    "in_domain_controls": ctrl_records,
    "gefitinib_out_of_domain_reference": gef_records,
}
json.dump(out, open("runs/gefitinib/results/drfp_validation_results.json", "w"), indent=2, ensure_ascii=False)

print(f"\n=== [2] DRFP + XGBoost 검증 (scale={scale}, MAE={mae:.2f}) ===")
for r in ctrl_records:
    print(f"row={r['excel_row']:4d} | 실측={r['actual_percent']:6.2f}% | 예측={r['drfp_pred_percent']:6.2f}% (오차 {r['abs_error']:5.2f})")
for r in gef_records:
    print(f"{r['label']:32s} | 예측={r['drfp_pred_reference_only']:6.2f}% | {r['status']}")
