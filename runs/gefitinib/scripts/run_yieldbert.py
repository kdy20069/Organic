import json
from rxnfp.models import SmilesClassificationModel

ckpt = "skill/rxn_yields/trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10"
route = json.load(open("runs/gefitinib/results/route_reactions.json"))

rxns = [
    ("Step 1 (Gefitinib C-N)", route["selected_steps"][0]["forward_smiles"], True),
    ("Step 2 (Gefitinib O-alkylation)", route["selected_steps"][1]["forward_smiles"], False),
    ("Positive Control (Buchwald-Hartwig)", "Cc1ccc(N)cc1.Brc1ccccc1>>Cc1ccc(Nc2ccccc2)cc1", True),
]

model = SmilesClassificationModel(
    "bert", ckpt, num_labels=1, use_cuda=False,
    args={"use_multiprocessing": False, "use_multiprocessing_for_evaluation": False, "process_count": 1, "silent": True}
)
# loss_fct 초기화용 더미 평가
model.eval_model(["CC>>CC"], labels=[0.0], silent=True)
preds, _ = model.predict([r[1] for r in rxns])

out = {"model": "Yield-BERT (rxn_yields)", "checkpoint": ckpt, "predictions": []}
print("\n=== Yield-BERT 예측 결과 ===")
for (label, smi, in_dom), val in zip(rxns, preds):
    v = float(val[0]) if hasattr(val, "__len__") else float(val)
    pct = v * 100.0 if v <= 1.5 else v
    note = "적용 범위 내(C-N 커플링 계열)" if in_dom else "참고용·적용 범위 밖(수율 미채택)"
    print(f"  {label:38s} | raw={v:.4f} ({pct:.1f}%) | {note}")
    out["predictions"].append({
        "label": label, "reaction_smiles": smi, "in_domain": in_dom,
        "raw_output": v, "percent_estimate": round(pct, 2), "note": note
    })

json.dump(out, open("runs/gefitinib/results/yieldbert_route_results.json", "w"), indent=2, ensure_ascii=False)
print("저장 완료: runs/gefitinib/results/yieldbert_route_results.json")
