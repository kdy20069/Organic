---
name: ai-synthesis-evidence-report
description: Prepare a reproducible AI-assisted organic-synthesis evidence report from molecule inputs, six synthesis models, raw run records, and optional bonus analyses. Use for chemistry-course projects that need evidence-linked DOCX or PDF deliverables. Skill is stored at skill/ai-synthesis-evidence-report/SKILL.md.
---

# AI-Assisted Organic Synthesis Evidence Report

Use this skill to execute, verify, and document an AI-assisted organic synthesis project from target structure to final report (DOCX/PDF). Treat saved model outputs, raw API/CSV/JSON responses, logs, and environment manifests under `runs/<target-id>/` as the sole ground truth. Never copy numbers, molecule names, routes, dates, "미수행" claims, or failure messages from other target directories (e.g., `runs/acetaminophen/`) or prior draft comparisons (e.g., `harness_codex/`).

## Recommended Execution Settings

Validated with OpenCode (`upstage/solar-pro4`):

- Model: `upstage/solar-pro4`
- Context limit: `524288`
- Output limit: `131072`
- Reasoning effort: `max`

When modifying or writing `report/report.md`, use full-file writes cleanly without leaving read-tool footers (such as `(End of file ...)`).

## 1. Inputs and Directory Layout

1. Confirm target name, CAS/InChIKey, molecular weight, and canonical/isomeric SMILES. Save a one-line `target.smi`.
2. Store target artifacts under `runs/<target-id>/` and final deliverables in root `report/`:

    runs/<target-id>/
      target.smi
      aizynthfinder/               # routes.json, stats.json, config-course.yml, run.log
      synthex/run<N>/              # manifest.json, strategies.json, routes.json (if any), execution.log, exit_code.txt
      results/
        route_reactions.json
        askcos_raw.json
        parrot_raw.csv
        parrot_execution.log
        yieldbert_route_results.json
        drfp_route_results.json
        yieldbert_full_holdout_validation.json   # if present
        drfp_full_holdout_validation.json        # if present
        harness_comparison.md                    # if present
        environment_status.json
      bonus/
        episuite_raw/              # raw API JSON & HTTP status
        episuite_summary.json
        mopac/                     # *.mop, *.out, *.arc
        *_2d.png, forward_reaction_scheme.png
        *_3d.sdf
        *_cpk*.png, *_stick*.png   # actual 3D capture images if present
    report/                        # final submission Markdown, PDF, DOCX (max 20 pages)
      figures/                     # PNG images copied for report rendering

3. Never store or print API keys/tokens in configs, manifests, logs, or reports. Never hardcode personal absolute paths (such as `/Users/<name>/...`) in reports or scripts.

## 2. Six Required Synthesis Models and Repositories

Include all six official repositories in the Section 8 reproducibility table:

| 역할 | 모델 | 공식 저장소 |
|---|---|---|
| 합성 경로 (템플릿 기반) | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로 (LLM 에이전트) | SynthEx (submission) | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 조건 (온도 포함) | ASKCOS v2 context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 합성 조건 (시퀀스 기반) | Parrot | https://github.com/wangxr0526/Parrot |
| 수율 (트랜스포머 회귀) | Yield-BERT (rxn_yields) | https://github.com/rxn4chemistry/rxn_yields |
| 수율 (반응 지문 + 회귀) | DRFP + XGBoost | https://github.com/reymond-group/drfp |

### Operating & Verification Rules by Model Family

- Retrosynthesis (AiZynthFinder, SynthEx):
  - Always parse `aizynthfinder/routes.json` programmatically to inspect all solved routes (step counts, state scores, precursor counts, ZINC stock status, protecting groups, and reaction order). Never assume alternative solved routes are identical without checking each tree.
  - Convert each step of the selected primary route into forward reaction SMILES (`reactants>>product`) in `route_reactions.json`. Note that ZINC stock membership does not guarantee experimental feasibility or reaction yield.
  - For SynthEx (submission branch), preserve `manifest.json`, `strategies.json`, `routes.json` (if produced), `execution.log`, and `exit_code.txt`. Always inspect `strategies.json` chemically against the true target scaffold: if the LLM proposed an unrelated heterocyclic core or impossible starting materials (화학 환각), document that exact discrepancy alongside any Route Builder execution error and `exit_code`. Never fabricate a completed route when SynthEx failed.
- Reaction Conditions (ASKCOS v2 FP, Parrot):
  - Run both models on identical forward reaction SMILES for every selected step.
  - Preserve raw Kelvin temperatures (K) and convert explicitly via `°C = K - 273.15` for ASKCOS. Note that Parrot's USPTO inference config (`use_temperature: false`) does not predict temperature.
  - Model scores (ASKCOS probability-like scores, Parrot log-likelihood beam scores) are not yields.
  - Evaluate cross-model consensus (whether both recommend the same solvent/base) and chemical compatibility, including lower-rank candidates that mix incompatible reagents (e.g., water in moisture-sensitive O-alkylation, or acid + base co-occurrence causing neutralization/salt formation).
- Yield Prediction (Yield-BERT, DRFP + XGBoost):
  - Both local checkpoints are trained on the Dreher-Doyle Buchwald-Hartwig HTE dataset (`FullCV_01`).
  - Pipeline & scale verification: Verify preprocessing and inverse scaling on held-out in-domain test rows from `FullCV_01` (with experimental yields). For Yield-BERT, verify z-score inverse transformation (`pred = clip(raw * std + mean, 0, 100)` using training split mean/std) and report control MAE. For DRFP + XGBoost (2048 bits, radius 3, rings enabled), report control MAE on the same held-out controls. If full holdout validation JSON files (`*_full_holdout_validation.json`) exist in `results/`, report both the 6-row representative control MAE and the full holdout MAE.
  - Domain applicability judgment: Before adopting any yield for the target molecule, judge the reaction mechanism chemically (e.g., catalyst-free/acid-mediated SNAr vs. Pd-catalyzed Buchwald-Hartwig C-N coupling, or Williamson O-alkylation). If a step falls outside the Buchwald-Hartwig Pd-catalyzed HTE domain, record `applicable_as_yield_prediction: false` and label any reference inference strictly as `참고용·적용 범위 밖(수율 미채택)`. Never present out-of-domain numbers as expected laboratory yields. When two out-of-domain models diverge sharply on the same target step, cite that gap directly as evidence that out-of-domain predictions cannot be trusted.

## 3. Bonus Analyses Rules

- EPI Suite (물리화학적 상태 분석): Query `https://episuite.dev/api` (CAS or SMILES) and save raw JSON/HTTP status. Prioritize `EXPERIMENTAL` over `EVIDENCE` and `ESTIMATED`. Always label data classes explicitly; when `ESTIMATED` and `EVIDENCE` both exist, report both side by side. When only `ESTIMATED` values exist, explicitly state that phase judgments are pre-experiment reference estimates (`실험 전 참고용 판정`). Compare MP/BP against ASKCOS operating temperatures to assess whether reactants, intermediates, or products are solid/liquid/volatile at operating temperatures.
- MOPAC (양자화학 계산): Prepare 3D coordinates (RDKit ETKDGv3/MMFF94), run formal charge check (`CHARGES`) and, for acidic O-H intermediates, `PM6 pKa CHARGE=0`. Save `.mop` and `.out`, report exit status (`JOB ENDED NORMALLY`), heat of formation, HOMO-LUMO, and calculated pKa, clearly distinguishing calculated PM6 values from experimental measurements. Cite the exact `.out` scope (e.g., `"pKa for hydroxyl hydrogens"`, atom number, and bonded O/N atom) and interpret the chemical implication for base selection (e.g., comparing phenol pKa with `HCO3-` pKa ~10.3 for `K2CO3`).
- RDKit 2D Structures & Reaction Scheme: Generate clear, high-resolution 2D structure images of the target and key reactants/intermediates plus a 2D forward reaction scheme in `bonus/` and copy to `report/figures/`.
- 3D Structural Accessibility (Discovery Studio Visualizer CPK/Stick): Always inspect `runs/<target-id>/bonus/` and `report/figures/` on disk before writing Section 6.3. A 3D SDF file alone is only a structure input, not a completed accessibility analysis; however, if actual `*_cpk*.png` or `*_stick*.png` capture images exist on disk, embed every relevant capture image and describe steric exposure qualitatively without fabricating unmeasured distances (Å), coordinates, or neighbor counts. Only report "미수행" when no 3D capture PNG files exist on disk.
- Harness Comparison (동일 SKILL.md 기반 하네스 비교): If `results/harness_comparison.md` exists, include Section 6.4 comparing report structure, evidence fidelity, table/image completeness, formatting compliance, and runtime/model differences objectively.

## 4. Report Structure, Style, and Evidence Standards

Write the final report in natural, concise, publication-grade Korean suitable for a university chemistry final project (maximum 20 pages in PDF/DOCX). Use this canonical structure:

- 표지/상단 식별자(대상 분자, CAS, MW, InChIKey, Canonical SMILES) 및 요약(불릿 3~5개)
- 1장. 대상 물질 선정 배경 및 구조 특성 (2D 구조 이미지 포함)
- 2장. 역합성 경로 탐색 (2.1 AiZynthFinder: 실행 통계, 1순위 정반응 SMILES, 2D 구성·반응식 이미지, 해결 경로 비교표 / 2.2 SynthEx: 실패 로그·환각 분석)
- 3장. 합성 조건 예측 비교 (3.1 1단계 표 / 3.2 2단계 표 / 3.3 화학 적합성 검토)
- 4장. 수율 모델 검증 및 도메인 판정 (4.1 Yield-BERT / 4.2 DRFP + XGBoost: 대조군 6행 표, 전체 홀드아웃 MAE, 참조 추론 및 도메인 밖 판정, 분할 미문서화 한계)
- 5장. 통합 합성 전략 및 최종 1순위 권장안 (단계별 통합 요약표)
- 6장. 가산점 심화 분석 (6.1 EPI Suite 물성·상 상태 표 / 6.2 MOPAC 양자화학 분석 / 6.3 3D 입체 접근성 분석 및 실제 캡처 이미지 / 6.4 하네스별 결과 비교 분석)
- 7장. AI 모델 성능 평가 및 한계점 종합 (7.1 AI 모델별 성능 평가 및 한계 — 문헌 보호기 전략 대비, 조건 모델 비호환 후보, 수율 괴리 포함 / 7.2 시행착오 및 개선 이력 표)
- 8장. 재현성 정보 (사용한 모델과 저장소 5열 표)
- 부록 (Appendix): A. 원본 데이터 파일 목록, B. 환경·패키지 요약, C. 모델 실행 상태 요약, D. 보너스 실행 상태 요약

### Writing & Readability Rules (본문 경량화 및 문체)

- 요약(Summary)은 장문 한 문단 대신 핵심 결론을 담은 불릿 3~5개로 간결하게 작성한다. 불필요한 메타 서술을 포함하지 않는다.
- 1장에는 실제 약물·표적의 의의, 문헌 합성 경로와의 비교 가능성, 포함된 반응 유형의 다양성을 구체적으로 서술한다. 최종 보고서 저장 위치는 루트 `report/` 및 `report/figures/`로 통일한다.
- 2장에는 1순위 경로 선정 근거(점수, 단계 수, 전구체 수, stock 상태)와 함께 `routes.json` 파싱 근거에 기반한 해결 경로 비교표(`경로 | 단계 수 | 전구체 수 | State Score | 핵심 전략 및 차이`)를 제시하고, 표와 동일한 내용의 불릿을 중복 나열하지 않는다.
- 4장에는 검증에 사용한 행이 학습 분할인지 홀드아웃 테스트 분할인지 명시한다. 사전학습 모델의 원본 학습 분할 정보가 문서화되어 있지 않아 데이터 누수 가능성을 배제할 수 없는 경우 MAE 해석 한계를 투명하게 기재한다.
- 6.1장은 반드시 `화합물 | CAS/조회방식 | 융점(EVIDENCE) | 융점(ESTIMATED) | 끓는점(EVIDENCE) | 끓는점(ESTIMATED) | 운전 온도 | 예상 상태`를 포함하는 마크다운 표로 정리하고, MP가 운전 온도보다 높으면 "운전 온도에서 고체 상태로 존재하므로 용매 내 용해도·현탁(슬러리) 확인 필요"로 일관되게 기술한다.
- 6.2장은 `.out` 원문의 계산 대상 범위와 원자 번호를 정확히 기재하고, 구조와 모순되는 주장을 쓰지 않는다.
- 최종본 및 부록에는 "캡처 대기", "추후 수행" 같은 미완성 문구를 남기지 않는다.
- 6.4장에서는 초기 기준본 분량과 SKILL.md 보강·재생성 최종본 분량을 명확히 구분한다.
- Write natural Korean academic prose. Avoid awkward translationese, raw variable/code tokens in Korean sentences, and typos in chemical names (e.g., 아이소프로판올, 에틸 아세테이트, 탄산칼륨).
- Move verbose artifact file paths, package version dumps, and environment logs into 부록 (Appendix).
- Keep table cells clean and concise without raw Markdown syntax leakage.
- Every numeric claim, error message, and status must come directly from saved files under `runs/<target-id>/`. Never invent literature yields, experimental MP/BP, or missing model outputs.

### 메타 서술 금지 및 용어 통일 규칙

보고서는 SKILL.md의 작성 지침이나 규칙을 자기언급 형태로 서술하지 않는다(예: "캡션에 위치를 임의로 적지 않았다", "fabricated하지 않는다", "유니코드 기호를 쓰지 않고 작성했다" 등 금지). 본문의 모든 서술은 실제 데이터와 화학 내용만을 근거로 직접 기술한다.
- '환각'을 사용하고 '허손', '화학 허상'은 사용하지 않는다.
- '대조군'을 사용하고 '제어군', '대립군'은 사용하지 않는다.
- '로컬 체크포인트'를 사용하고 '국지 체크포인트'는 사용하지 않는다.
- '전구체' 또는 '출발물질'을 사용하고 '선행물질'은 사용하지 않는다.
- '수율'로 통일하며 '산출율', '수득율'은 사용하지 않는다.
- 불필요한 영단어 혼용(`fabricated`, `fragments` 등)을 피하고, 한국어 학술 용어로 서술한다.

### 화합물 치환기 및 표 규칙

- 모든 장에서 동일한 화합물 명칭을 일관되게 사용한다. 명칭, 치환기 위치, 결합 상태는 실제 SMILES와 일치해야 한다.
- 3장 조건 비교표에는 ASKCOS·Parrot 원본 응답의 모든 보조 시약(예: 물 H2O, TBAI, HCl 등)을 누락 없이 표기한다.
- 최종 생성물의 치환기·에터 명칭에는 반응 중 떨어진 이탈기(예: 클로로)를 중복 표기하지 말고 실제 생성물 SMILES 구조와 일치시킨다.
- 1쪽 상단 식별자와 1장 본문은 중복되지 않게 간결히 구성한다.

### 범용 공통 용매·시약 SMILES 표준 명칭 사전

아래 공통 용매·시약 명칭은 지정된 SMILES로만 표기하며, 출발물질·중간체 명칭은 실제 SMILES 구조 및 RDKit 라벨과 일치시킨다.

- `CC(C)O` = 아이소프로판올(i-PrOH)
- `CCO` = 에탄올(EtOH)
- `CCOCC` = 다이에틸 에터(Et2O)
- `CCOC(C)=O` = 에틸 아세테이트(EtOAc)
- `ClCCl` = 다이클로로메테인(DCM)
- `CN(C)C=O` = N,N-다이메틸폼아마이드(DMF, 극성 비양성자성 용매)
- `CC(=O)N(C)C` = N,N-다이메틸아세트아마이드(DMAc)
- `O` = 물(H2O)
- `Cl` = 염화수소/염산(HCl)
- `O=C(O[K])O[K]` 또는 `O=C([O-])[O-].[K+].[K+]` = 탄산칼륨(K2CO3)
- `CCCC[N+](CCCC)(CCCC)CCCC.[I-]` = 테트라뷰틸암모늄 아이오다이드(TBAI)
- `Cc1ccc(S(=O)(=O)O)cc1` = 파라-톨루엔설폰산(p-TsOH)

### 화학 논리 및 교정 규칙

- 친전자체와 친핵체를 혼동하지 말 것.
- 두 조건 모델의 1순위 용매/염기가 동일하면 "일치"로 명확히 기술하고, 조건 모델과 상충하는 시약을 임의로 추가하지 말 것.
- 이미지 캡션은 실제 이미지 구성과 정확히 일치시킬 것.
- 5장 통합 결론표와 8장 재현성 표는 셀 텍스트를 간결하게 작성하고, 8장 "실행" 열에는 실행 상태만 기재하며 파일 경로 목록은 부록에 모을 것.
- 부록 파일 목록에는 PDF 폰트 깨짐을 유발하는 유니코드 트리 기호(`├`, `└`, `│`)를 쓰지 말고 일반 불릿 목록으로 작성할 것.
- 최종 저장 전 오탈자(화합물명·모델명·영문 혼합 오타)를 전수 점검할 것.

## 5. Rendering and Post-Render Verification

Render final PDF and DOCX using the repository's single canonical script:

    python3 skill/scripts/export_report_local.py SOURCE.md DEST.pdf DEST.docx

- 최종 보고서는 루트 `report/report.md`, `report/report.pdf`, `report/report.docx` 및 `report/figures/`에 저장한다.
- `SOURCE.md`가 루트 `report/report.md`일 때 이미지 경로는 `figures/<파일>.png`와 같이 루트의 `figures/`를 기준으로 지정한다.
- 예시:

    python3 skill/scripts/export_report_local.py report/report.md report/report.pdf report/report.docx

- Verify every referenced image file exists on disk before rendering. Never insert non-existent image paths.
- Ensure Markdown table header pipe count and separator pipe count match identically on every table.
- Mandatory 4-point audit after rendering:
  1. Confirm PDF page count is 20 pages or fewer.
  2. Extract PDF text to confirm zero broken Korean characters.
  3. Confirm zero `[이미지 없음]` placeholders and that all referenced images rendered cleanly.
  4. Confirm no raw Markdown table separator lines appear as table body cells.
