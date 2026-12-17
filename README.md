# 게피티닙(Gefitinib) AI 유기합성 기말 프로젝트

- **대상 분자:** 게피티닙 (Gefitinib, CAS: 184475-35-2, MW: 446.91)
- **Canonical SMILES:** `COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1`
- **최종 제출 보고서:** `report/report.pdf` (14쪽), `report/report.docx`, `report/report.md`
- **재현 실행 설정:** `upstage/solar-pro4` (`reasoning effort: max`, `context: 524288`, `output: 131072`)
- **재현 기준 스킬:** `skill/ai-synthesis-evidence-report/SKILL.md` (`ai-synthesis-evidence-report`)

이 저장소는 `ai-synthesis-evidence-report` 스킬 규칙에 따라 6개 유기합성 AI 모델(역합성·반응 조건·수율 예측)과 보너스 분석(EPI Suite, MOPAC PM6, RDKit 2D/3D, Discovery Studio 3D CPK/스틱, 하네스 비교)을 실행하고, 원본 출력 파일만 근거로 최종 보고서를 재현할 수 있도록 정리한 기말 프로젝트 저장소입니다.

## 저장소 구성

| 위치 | 내용 |
|---|---|
| `report/` | 최종 제출 보고서(`report.md`, `report.pdf`, `report.docx`) 및 삽입 이미지 `figures/`(PNG 7종: RDKit 2D 3종 + Discovery Studio 3D CPK/스틱 4종) |
| `skill/ai-synthesis-evidence-report/SKILL.md` | 6개 모델 실행·검증, 도메인 적용 판정, 보너스 분석, 보고서 구성·문체 규칙을 정의한 스킬 문서 |
| `skill/scripts/` | 보고서 렌더링 스크립트(`export_report_local.py`, `export_report.sh`) |
| `runs/gefitinib/` | 게피티닙 대상 원본 데이터(`target.smi`, `aizynthfinder/`, `synthex/run1/`, `results/`, `bonus/`, `harness_codex/`, `scripts/`) |
| `runs/gefitinib/results/` | 정반응 경로(`route_reactions.json`), ASKCOS·Parrot 원본, Yield-BERT·DRFP 추론 및 FullCV_01 1,187행 전체 홀드아웃 검증 JSON, 환경 상태(`environment_status.json`), 하네스 비교 기록(`harness_comparison.md`) |
| `runs/gefitinib/bonus/` | EPI Suite 원본·요약 JSON, MOPAC PM6 입력·출력(`intermediate_pka.out` 등), RDKit 2D 이미지 3종·3D SDF 5종, Discovery Studio 3D CPK/스틱 캡처 4종 |
| `runs/gefitinib/harness_codex/` | 동일 스킬 기반 하네스 비교용 Codex CLI 기준본(`REPORT_codex.md`, PDF, DOCX) |
| `runs/gefitinib/scripts/` | 실행·검증·시각화 스크립트 7종(`fetch_episuite.py`, `make_rdkit_and_mopac_inputs.py`, `regenerate_gefitinib_components.py`, `run_drfp.py`, `run_yieldbert.py`, `validate_drfp.py`, `validate_yieldbert.py`) |
| `runs/acetaminophen/` | 초기 파이프라인 검증용 파일럿 기록(최종 제출 대상은 루트 `report/` 및 `runs/gefitinib/`) |

## 실행 결과 및 범위 요약

- **보고서 생성 원칙:** `skill/ai-synthesis-evidence-report/SKILL.md` 규칙과 `runs/gefitinib/` 원본 데이터만 근거로 작성했으며, 오류 발견 시 스킬 규칙과 검증 스크립트를 보강한 뒤 재생성했습니다.
- **역합성 경로:** AiZynthFinder는 7개 경로를 해결했으며(Route #1: 무보호 2단계·3전구체, state score 0.9940; Route #2~#7: 보호기·탈메틸화·순서 역전 3단계, score 0.9866), SynthEx(submission 브랜치)는 전략 생성 단계에서 피리도피리미딘계 골격 환각이 발생하고 Route Builder에서 `ValueError(exit_code=2)`로 실패한 기록을 원문 그대로 보존했습니다.
- **합성 조건:** ASKCOS v2 FP와 Parrot을 1단계(SNAr C–N, 1순위 `i-PrOH` 일치)와 2단계(Williamson O-알킬화, 1순위 `DMF / K2CO3` 일치)에 대해 비교하고, 하위 후보의 수분 혼재 및 산·염기 혼재 한계를 검토했습니다.
- **수율 모델:** Yield-BERT(FullCV_01 전체 홀드아웃 1,187행 MAE 4.21%p)와 DRFP+XGBoost(전체 홀드아웃 MAE 2.01%p, 원본 학습 분할 미문서화 한계 명시)를 검증했으나, 표적 반응이 Buchwald–Hartwig Pd-촉매 도메인 밖이므로 참고용·미채택으로 판정했습니다.
- **가산점 심화 분석:** EPI Suite 물성·상 상태 표(5개 화합물), MOPAC PM6 pKa(Atom 33 페놀성 O–H, 8.225), Discovery Studio 3D CPK/스틱 4종(반응물 2 4-Cl 퀴나졸린 CPK, 중간체 페놀 CPK·스틱, 반응물 3 모폴린 CPK), 하네스 비교(OpenCode vs. Codex CLI), 시행착오 및 개선 이력을 모두 포함했습니다.

## 사용한 모델 (6개 공식 저장소)

| 역할 | 모델 | 공식 저장소 | 실행 상태 |
|---|---|---|---|
| 합성 경로 (템플릿 기반) | AiZynthFinder | [https://github.com/MolecularAI/aizynthfinder](https://github.com/MolecularAI/aizynthfinder) | 성공 (Route #1, 2단계, 0.9940) |
| 합성 경로 (LLM 에이전트) | SynthEx (submission) | [https://github.com/schwallergroup/synthex/tree/submission](https://github.com/schwallergroup/synthex/tree/submission) | 실패 (`ValueError`, `exit_code=2`) |
| 합성 조건 (온도 포함) | ASKCOS v2 context_recommender | [https://gitlab.com/mlpds_mit/askcosv2/context_recommender](https://gitlab.com/mlpds_mit/askcosv2/context_recommender) | 성공 |
| 합성 조건 (시퀀스 기반) | Parrot | [https://github.com/wangxr0526/Parrot](https://github.com/wangxr0526/Parrot) | 성공 |
| 수율 (트랜스포머 회귀) | Yield-BERT (rxn_yields) | [https://github.com/rxn4chemistry/rxn_yields](https://github.com/rxn4chemistry/rxn_yields) | 참고용 (적용 범위 밖, 홀드아웃 MAE 4.21%p) |
| 수율 (반응 지문 + 회귀) | DRFP + XGBoost | [https://github.com/reymond-group/drfp](https://github.com/reymond-group/drfp) | 참고용 (적용 범위 밖, 홀드아웃 MAE 2.01%p) |

*상세 설정 및 저장소 표는 보고서 8장, 원본 파일 목록은 부록 A에 정리되어 있습니다.*

## 보고서 재현 렌더링 방법

`skill/ai-synthesis-evidence-report/SKILL.md` 규칙과 `runs/gefitinib/` 원본 출력을 바탕으로 루트 `report/report.md`(이미지는 `report/figures/` 기준 상대 경로 `figures/<파일>.png`)를 생성한 뒤, 아래 명령으로 PDF와 DOCX를 렌더링합니다.

    python3 skill/scripts/export_report_local.py report/report.md report/report.pdf report/report.docx

렌더링 후 PDF 20쪽 이하, 한글 깨짐 0건, `[이미지 없음]` 0건, 표 구분선 누수 없음을 확인합니다.
