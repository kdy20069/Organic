import json, os, urllib.request, urllib.parse

OUT = "runs/gefitinib/bonus/episuite"
os.makedirs(OUT, exist_ok=True)

targets = [
    ("gefitinib", "184475-35-2", "COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1"),
    ("intermediate_phenol", "184475-71-6", "COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1O"),
    ("reactant1_aniline", "367-21-5", "Nc1ccc(F)c(Cl)c1"),
    ("reactant2_quinazoline", "574745-97-4", "COc1cc2ncnc(Cl)c2cc1O"),
    ("reactant3_morpholine", "7357-67-7", "ClCCCN1CCOCC1"),
]

def query_epi(cas, smi):
    last_err = ""
    for mode, param in [("cas", cas), ("smiles", smi)]:
        url = f"https://episuite.dev/EpiWebSuite/api/submit?{mode}={urllib.parse.quote(param)}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = resp.read().decode("utf-8")
                data = json.loads(raw)
                if data and isinstance(data, dict) and not data.get("error"):
                    return mode, url, raw, data
        except Exception as e:
            last_err = str(e)
    return "failed", url, None, {"error": last_err}

def extract_mp_bp(data):
    found = {"mp": [], "bp": []}
    def walk(obj, path=""):
        if isinstance(obj, dict):
            lp = path.lower()
            if "value" in obj and any(k in lp for k in ["melting", "boiling"]):
                bucket = "mp" if "melting" in lp else "bp"
                found[bucket].append({
                    "path": path,
                    "type": obj.get("type") or obj.get("valueType") or obj.get("source"),
                    "value": obj.get("value"),
                    "units": obj.get("units"),
                })
            for k, v in obj.items():
                walk(v, f"{path}.{k}" if path else k)
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{path}[{i}]")
    walk(data)
    return found

summary = {}
print("\n=== [2] EPI Suite API 조회 결과 ===")
for name, cas, smi in targets:
    mode, url, raw, data = query_epi(cas, smi)
    if raw:
        open(os.path.join(OUT, f"{name}.json"), "w").write(raw)
    mpbp = extract_mp_bp(data)
    summary[name] = {"cas": cas, "query_mode": mode, "url": url, "mp_bp": mpbp}
    mp_str = ", ".join(f"{x['type']}:{x['value']}" for x in mpbp["mp"][:4]) or "없음"
    bp_str = ", ".join(f"{x['type']}:{x['value']}" for x in mpbp["bp"][:4]) or "없음"
    print(f"{name:22s} ({mode:6s}) | MP: {mp_str} | BP: {bp_str}")

json.dump(summary, open(os.path.join(OUT, "episuite_summary.json"), "w"), indent=2, ensure_ascii=False)
