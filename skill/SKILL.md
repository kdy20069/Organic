---
name: ai-synthesis-evidence-report
description: Prepare a reproducible AI-assisted organic-synthesis evidence report from molecule inputs, six synthesis models, raw run records, and optional bonus analyses. Use for chemistry-course projects that need evidence-linked DOCX or PDF deliverables. Skill is stored at skill/ai-synthesis-evidence-report/SKILL.md.
---

# AI-Assisted Organic Synthesis Evidence Report

Use this skill to execute, verify, and document an AI-assisted organic synthesis project from target structure to final report (DOCX/PDF). Treat saved model outputs, raw API/CSV/JSON responses, logs, and environment manifests under runs/<target-id>/ as the sole ground truth. Never copy numbers, molecule names, routes, or failure messages from any other target directory.

## 1. Inputs and Directory Layout

1. Confirm target name, CAS/InChIKey, molecular weight, and canonical/isomeric SMILES. Save a one-line target.smi.
2. Store all artifacts inside a target-specific folder without overwriting prior runs:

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
        environment_status.json
      bonus/
        episuite_raw/              # raw API JSON & HTTP status
        episuite_summary.json
        mopac/                     # *.mop, *.out, *.arc
        *_2d.png, forward_reaction_scheme.png
        *_3d.sdf
        *_cpk*.png                 # optional manual 3D capture, only if present
      report/                      # final Markdown, PDF, DOCX (max 20 pages)
        figures/                  # report용 PNG 이미지 (<target>_2d.png 등)

3. Never store or print API keys/tokens in configs, manifests, logs, or reports. Never hardcode personal absolute paths (such as /Users/<name>/...) in reports or scripts.

## 2. Six Required Synthesis Models and Repositories

Include all six official repositories in the reproducibility table:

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
  - Select the primary synthesis route from saved AiZynthFinder output (routes.json, stats.json) and explicitly convert each retrosynthetic step into forward reaction SMILES (reactants>>product) in route_reactions.json. Note that ZINC stock membership does not guarantee experimental feasibility or reaction yield.
  - For SynthEx (submission branch), preserve manifest.json, strategies.json, routes.json (if produced), execution.log, and exit_code.txt. Always inspect strategies.json chemically against the true target scaffold: if the LLM proposed an unrelated heterocyclic core or impossible starting materials (화학 환각), document that exact discrepancy alongside any Route Builder execution error and exit code. Never fabricate a completed route when SynthEx failed.
- Reaction Conditions (ASKCOS v2 FP, Parrot):
  - Run both models on identical forward reaction SMILES for every selected step.
  - Preserve raw Kelvin temperatures (K) and convert explicitly via °C = K - 273.15 for ASKCOS. Note that Parrot's USPTO inference config (use_temperature: false) does not predict temperature.
  - Model scores (ASKCOS probability-like scores, Parrot log-likelihood beam scores) are not yields.
  - Evaluate cross-model consensus (whether both recommend the same solvent/base) and chemical compatibility (whether recommended reagents/solvents react with substrates or each other, e.g., acid-base neutralization, hydrolysis, or side reactions).
- Yield Prediction (Yield-BERT, DRFP + XGBoost):
  - Both local checkpoints are trained on the Dreher-Doyle Buchwald-Hartwig HTE dataset (FullCV_01).
  - Pipeline & scale verification: Verify preprocessing and inverse scaling on held-out in-domain test rows from FullCV_01 (with experimental yields). For Yield-BERT, verify z-score inverse transformation (pred = clip(raw * std + mean, 0, 100) using training split mean/std) and report control MAE. For DRFP + XGBoost (2048 bits, radius 3, rings enabled), report control MAE on the same held-out controls.
  - Domain applicability judgment: Before adopting any yield for the target molecule, judge the reaction mechanism chemically (e.g., catalyst-free/acid-mediated SNAr vs. Pd-catalyzed Buchwald-Hartwig C-N coupling, or Williamson O-alkylation). If a step falls outside the Buchwald-Hartwig Pd-catalyzed HTE domain, record applicable_as_yield_prediction: false and label any reference inference strictly as 참고용·적용 범위 밖(수율 미채택). Never present out-of-domain numbers as expected laboratory yields.

## 3. Bonus Analyses Rules

- EPI Suite (물리화학적 상태 분석): Query https://episuite.dev/api (CAS or SMILES) and save raw JSON/HTTP status. Prioritize EXPERIMENTAL over EVIDENCE and ESTIMATED. Always label data classes explicitly; when ESTIMATED and EVIDENCE differ noticeably, report both side by side and do not rely solely on ESTIMATED to conclude phase behavior. Compare MP/BP against ASKCOS reaction temperatures to assess whether reactants, intermediates, or products are solid/liquid/volatile at operating temperatures and whether solubility or precipitation issues may arise.
- MOPAC (양자화학 계산): Prepare 3D coordinates (RDKit ETKDGv3/MMFF94), run formal charge check (CHARGES) and, for acidic O-H intermediates, PM6 pKa CHARGE=0. Save .mop and .out, report exit status (JOB ENDED NORMALLY), heat of formation, HOMO-LUMO, and calculated pKa, clearly distinguishing calculated PM6 values from experimental measurements. Interpret the chemical implication for base selection in the relevant synthesis step.
- RDKit 2D Structures & Reaction Scheme: Generate clear, high-resolution 2D structure images of the target and key reactants/intermediates plus a 2D forward reaction scheme in bonus/.
- 3D Structural Accessibility (Discovery Studio Visualizer CPK): A 3D SDF file alone is only a structure input, not a completed accessibility analysis. Embed CPK/stick capture images only if actual image files exist in bonus/. Never fabricate interatomic distances (Å), neighbor counts, or coordinates. If manual capture images are absent, explicitly report "미수행".
- Harness Comparison (동일 SKILL.md 기반 하네스 비교): When the same SKILL.md is executed across two coding-agent harnesses (e.g., OpenCode vs. Codex CLI), compare report structure, evidence fidelity, table/image completeness, formatting compliance, and runtime behavior objectively without inventing unrecorded differences.

## 4. Report Structure, Style, and Evidence Standards

Write the final report in natural, concise, publication-grade Korean suitable for a university chemistry final project (maximum 20 pages in PDF/DOCX).

### Writing & Readability Rules (본문 경량화 및 문체)

- 요약(Summary)은 장문 한 문단 대신 핵심 결론을 담은 불릿 3~4개로 간결하게 작성한다. 각 불릿은 한 줄로 완결되며 불필요한 메타 서술을 포함하지 않는다.
- 1장(대상 물질 선정 배경 및 구조 특성)에는 실제 약물·표적의 의의, 문헌 합성 경로와의 비교 가능성, 포함된 반응 유형(SNAr C–N, Williamson O-알킬화 등)의 다양성을 구체적으로 서술한다. "교육적 사례로 삼았다" 같은 추상 문장은 최소화하고 실제 화학·의학적 근거를 먼저 제시한다. 최종 보고서 저장 위치는 5장과 동일하게 루트 `report/` 및 `report/figures/`로 통일한다.
- 2장(역합성 경로)에는 1순위 경로 선정 근거(점수, 단계 수, 전구체 수, stock 상태)를 명시한다. 해결된 경로가 여럿인 경우 대표 대안 경로 1~2개의 차이(점수, 단계 수, 반응 순서, 전구체 차이)를 간략한 1~2문장으로 요약한다. 판독 불가능한 trees JSON을 과도하게 재귀 분해하지 말고 summary 수준만 기재한다.
- 4장(수율 모델 검증 및 도메인 판정)에는 검증에 사용한 행이 학습 분할(train split)인지 홀드아웃(테스트) 분할인지 반드시 명시한다. 사전학습 모델의 원본 학습 분할 정보가 별도로 문서화되어 있지 않아 데이터 누수 가능성을 완전히 배제할 수 없는 경우, MAE 수치 해석에 한계가 있음을 투명하게 기재한다.
- 6.1장(EPI Suite 물성 및 반응 상태 분석)은 반드시 `화합물 | CAS/조회방식 | 융점(EVIDENCE/ESTIMATED) | 끓는점 | 운전 온도 | 예상 상태` 열이 포함된 상태 표를 작성한다. 모든 반응물·중간체·생성물에 대해 운전 온도 대비 상 상태(고체/액체/ 휘발)를 빠짐없이 판정하고, MP가 운전 온도보다 높으면 "운전 온도에서 고체 상태로 존재하므로 용매 내 용해도·현탁(슬러리) 확인 필요"로 일관되게 기술한다. 반응물 명칭은 보고서 전체에서 통일한다(예: 반응물 3은 실제 SMILES에 기반한 명칭으로 고정하고, 이탈기 중복 표기 예시는 하드코딩하지 않는다).
- 6.2장(MOPAC 양자화학 분석)은 `.out` 파일에서 확인된 가장 산성 수소의 원자 번호와 계산 대상 pKa 범위(예: "pKa for hydroxyl hydrogens")를 정확히 기재하고, 수소가 결합된 산소/질소 원자를 명시적으로 서술한 뒤 해당 pKa와 염기 선택을 연계한다. 출처가 불분명한 좌표 숫자 쌍(예: 원문에 없는 (x, y) 꼴의 숫자 쌍)이나 구조와 모순되는 "수소가 없다" 주장을 쓰지 말고, `.out` 원문의 계산 대상 범위에 근거해 정확하게 서술한다.
- 최종본 및 부록에는 "캡처 대기", "추후 수행", "나머지 분자 수동 캡처 대기" 같은 미완성 문구를 남기지 않는다. 실제로 수행된 범위만 기재한다. 3D CPK 이미지는 실제 존재하는 파일만 삽입하고, 없으면 "미수행"으로 표기하되 대기성 표현은 쓰지 않는다.
- 6.4장(하네스별 결과 비교 분석)에서는 '동일 조건 비교 시점의 기준본 분량'(SKILL.md 보강 및 추가 분석 반영 전의 동일 SKILL.md 실행 결과)과 'SKILL.md 보강 및 추가 분석 반영 후 처음부터 전체 재생성한 최종 제출본 분량'을 명확히 구분해 서술한다. 오류 수정은 수동 편집이 아니라 SKILL.md 보강 후 재생성으로 해결했음을 명시하며, "이 차이를 반영해 수정했다" 같이 수동 편집으로 오해될 문구를 쓰지 않는다.
- Write natural Korean academic prose. Avoid awkward translationese, raw variable/code tokens in Korean sentences (e.g., do not write 조건 모델_input으로, raw_output이), and typos in chemical names (use standard Korean names such as 아이소프로판올, 에틸 아세테이트, 탄산칼륨).
- Keep the main body focused on chemistry, model comparisons, and actionable synthesis conclusions. Move verbose artifact file paths, package version dumps, Docker/OpenMP/pip build logs, and raw control SMILES strings into 부록 (Appendix).
- Keep table cells clean and concise without raw Markdown syntax leakage.
- Every numeric claim, error message, and status must come directly from saved files under runs/<target-id>/. Never invent literature yields, experimental MP/BP, or missing model outputs.

### 메타 서술 금지 및 보고서 작성 원칙

보고서는 SKILL.md의 작성 지침이나 규칙을 자기언급 형태로 서술하지 않는다. 예를 들어 "캡션에 위치를 임의로 적지 않았다", "표 열이 쪼개지지 않게 간결하게 썼다", "fabricated하지 않는다", "유니코드 기호를 쓰지 않고 작성했다" 같은 문장은 보고서 본문에 쓰지 않는다. 본문의 모든 서술은 실제 데이터와 화학 내용만을 근거로 직접 기술한다.
- '환각'을 사용하고 '허손', '화학 허상'은 사용하지 않는다.
- '대조군'을 사용하고 '제어군'은 사용하지 않는다.
- '로컬 체크포인트'를 사용하고 '국지 체크포인트'는 사용하지 않는다.
- '전구체' 또는 '출발물질'을 사용하고 '선행물질'은 사용하지 않는다.
- '수율' 또는 '수득률' 중 하나로 통일하며 '수득율'은 사용하지 않는다.
- 불필요한 영단어 혼용(fabricated, fragments 등)을 피하고, 한국어 학술 용어로 서술한다.

### 화합물 치환기 및 EPI Suite 표 규칙

- 모든 장에서 동일한 화합물 명칭을 일관되게 사용한다. 명칭, 치환기 위치, 결합 상태는 실제 SMILES와 일치해야 한다.
- 6.1 EPI Suite 절은 반드시 마크다운 표로 정리한다. EVIDENCE와 ESTIMATED가 모두 존재하는 물질은 두 값을 빠짐없이 병기한다.
- 3장 조건 비교표에는 ASKCOS·Parrot 원본 응답의 모든 보조 시약(예: 물 H2O, TBAI 등)을 누락 없이 표기한다.
- 최종 생성물의 치환기·에터 명칭에는 반응 중 떨어진 이탈기(예: 클로로)를 중복 표기하지 말고, 실제 생성물 SMILES 구조와 일치시켜야 한다. 예를 들어 최종 생성물 SMILES의 측쇄가 이탈기를 뗀 에터 사슬이면 명칭은 "3-모폴리노프로폭시기"로 적고, 이탈기 염소를 남긴 형태(예: "3-클로로-N-모폴릴프로필")로 서술하지 않는다. 이탈기가 결합된 반응물·중간체 명칭과 이탈기가 떨어진 최종 생성물 명칭은 구분해서 사용한다.

### 1쪽 메타데이터와 1장 식별자 표 구성

1쪽 메타데이터와 1장 식별자 표는 중복되지 않게 간결히 구성한다. 1쪽에 대상 분자의 핵심 식별자를 요약 제시하고, 1장에서 구조 특성과 배경을 서술할 때 동일 정보를 불필요하게 반복하지 않는다. 하드코딩된 특정 분자 예시(예: 특정 2D PNG 파일명, 특정 SMILES 조각, 원점 근거 없는 좌표 숫자 쌍)는 일반화된 표현으로 대체한다.

### 범용 공통 용매·시약 SMILES 표준 명칭 사전 (모델의 SMILES 오역 방지)

모델은 아래 사전의 공통 용매·시약 명칭을 지정된 SMILES로만 표기하고, 출발물질·중간체 명칭은 임의로 추측하지 말고 실제 SMILES의 탄소 사슬 길이·치환기 위치 및 RDKit 이미지 라벨과 반드시 일치시켜야 한다. 특정 분자에 종속된 예(예: 특정 2D 이미지 파일명, 특정 SMILES 조각)를 일반화된 형태로 제시한다. 예를 들어 어떤 최종 생성물의 측쇄 이미지 라벨은 `<target>_2d.png`와 같이 대표 형식으로 서술하고, 이탈기 예시는 특정 클로로 이탈기 예시가 아니라 일반적인 이탈기 예시로 제시하며, 원문에 없는 좌표 숫자 쌍(예: (x, y) 류)은 인용하지 않는다.

- CC(C)O = 아이소프로판올(i-PrOH)
- CCO = 에탄올(EtOH)
- CCOCC = 다이에틸 에터(Et2O)
- CCOC(C)=O = 에틸 아세테이트(EtOAc)
- ClCCl = 다이클로로메테인(DCM)
- CN(C)C=O = N,N-다이메틸폼아마이드(DMF, 극성 비양성자성 용매)
- CC(=O)N(C)C = N,N-다이메틸아세트아마이드(DMAc)
- O = 물(H2O)
- Cl = 염화수소/염산(HCl)
- O=C(O[K])O[K] 또는 O=C([O-])[O-].[K+].[K+] = 탄산칼륨(K2CO3)
- CCCC[N+](CCCC)(CCCC)CCCC.[I-] = 테트라뷰틸암모늄 아이오다이드(TBAI)
- Cc1ccc(S(=O)(=O)O)cc1 = 파라-톨루엔설폰산(p-TsOH)

### 화학 논리 검증 규칙

- 친전자체와 친핵체를 혼동하지 말 것.
- 두 조건 모델(ASKCOS v2 FP, Parrot)의 1순위 용매/염기가 동일하면 "일치"로 명확히 기술하고, 조건 모델이 제안한 조건과 상충하는 시약을 임의로 추가하지 말 것(예: 산 촉매/무촉매 SNAr에서 강염기 임의 추가 금지).
- 물질의 녹는점(MP)이 반응 운전 온도보다 높으면 "운전 온도에서 고체 상태로 존재하므로 용매 내 용해도·현탁(슬러리) 확인 필요"로 일관되게 판정할 것.
- 이미지 캡션에 좌/우/상/하 위치나 분자 개수를 임의로 추측해 적지 말고 실제 이미지 구성과 정확히 일치시킬 것.

### 표·부록·교정 규칙

- 3장에는 단계별로 ASKCOS v2 FP와 Parrot 상위 후보를 한 표에서 나란히 비교하는 표를 배치할 것.
- 5장 통합 결론표와 8장 재현성 표는 셀 텍스트를 간결하게 작성해 열이 과도하게 쪼개지지 않게 하고, 8장의 "실행" 열에는 긴 파일 경로 대신 실행 상태(예: 성공, 실패(exit_code=2), 참고용(적용 범위 밖))만 기재하며 파일 경로 목록은 부록에 모을 것.
- 부록의 파일 목록에는 PDF 폰트 깨짐을 유발하는 유니코드 트리 기호나 코드 블록 트리를 절대 쓰지 말고, 깔끔한 마크다운 표 또는 일반 불릿 목록으로 작성할 것.
- 한국어 오탈자(화합물명·모델명·파일명 오타, 영문 혼합 오타, 번역체)를 최종 저장 전 전수 점검할 것.

## 5. Rendering and Post-Render Verification

Render final PDF and DOCX using the repository's single canonical script:

     python3 skill/scripts/export_report_local.py SOURCE.md DEST.pdf DEST.docx

- 최종 보고서는 루트 `report/report.md`, `report/report.pdf`, `report/report.docx` 및 `report/figures/`에 저장한다.
- `SOURCE.md`가 루트 `report/report.md`일 때 이미지 경로는 `figures/<파일>.png`와 같이 루트의 figures/를 기준으로 지정한다.
- 예시: `python3 skill/scripts/export_report_local.py report/report.md report/report.pdf report/report.docx`

- Image paths: Always specify image paths relative to SOURCE.md (e.g., ../bonus/<filename>.png when SOURCE.md is in runs/<target-id>/report/). Verify every referenced image file exists on disk before rendering. Never insert non-existent image paths.
- Table rules: Ensure header pipe count and separator pipe count match identically on every table.
- Mandatory 4-point audit after rendering:
  1. Confirm PDF page count is 20 pages or fewer.
  2. Extract PDF text to confirm zero broken Korean characters.
  3. Confirm zero [이미지 없음] placeholders and that all referenced images rendered cleanly.
  4. Confirm no raw Markdown table separator lines appear as table body cells.

(End of file - total 165 lines)
