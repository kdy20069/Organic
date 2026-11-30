# 게피티닙 AI 유기합성 기말 프로젝트

대상 분자: 게피티닙(Gefitinib, CAS 184475-35-2), SMILES `COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1`

이 저장소는 Skill의 규칙에 따라 합성 경로·반응 조건·수율 예측 모델을 실행하고, 그 결과만 근거로 합성 보고서를 재현할 수 있도록 정리한 제출물 예시다. 교수는 제출된 Skill로 보고서를 재현해 본다. 최종 제출 대상은 루트 `report/`와 `runs/gefitinib/`이며, `runs/acetaminophen/`은 초기 파이프라인 검증용 파일럿 기록이다.

## 구성

| 위치 | 내용 |
|------|------|
| `skill/ai-synthesis-evidence-report/SKILL.md` | 대상 물질 정보를 받아 6개 모델(경로·조건·수율)을 실행하고 보고서를 쓰게 하는 지침. 사용하는 모델 6종의 저장소, 입력·실행·출력·해석 주의, 수율 적용 판정, 보고서 구성, 문체 규칙을 담았다. 스킬 이름은 `ai-synthesis-evidence-report`이며, `skill/SKILL.md`는 중복 혼선 방지를 위한 이전 위치 사본이다. |
| `skill/scripts/` | 후처리·렌더링 스크립트: `export_report_local.py`(SOURCE.md → PDF/DOCX, 한글 폰트 임시 경로 탐지 포함), `export_report.sh`(pandoc + LibreOffice 기반 렌더링) |
| `skill/synthex/` | SynthEx submission 브랜치 코드(미실행 상태). 실행 환경이 필요할 때만 `.env` 등을 별도로 구성한다. |
| `runs/gefitinib/` | 입력·모델 원본 출력·정리 결과·보고서가 모이는 대상별 폴더 |
| `runs/gefitinib/results/` | `route_reactions.json`, `askcos_raw.json`, `parrot_raw.csv`, `yieldbert_route_results.json`, `drfp_route_results.json`, `environment_status.json`, 실행 로그와 검증 결과 |
| `runs/gefitinib/bonus/` | 보너스 분석 원본: EPI Suite raw JSON/요약, MOPAC 입력·출력, RDKit 2D·3D 구조 이미지·SDF, 반응식 이미지, CPK·스틱 캡처 이미지 |
| `runs/gefitinib/harness_codex/` | 비교용 Codex 보고서 원고·결과물 (REPORT_codex.md, gefitinib_report_codex.pdf, gefitinib_report_codex.docx) |
| `runs/gefitinib/scripts/` | 대상별 실행 스크립트 (fetch_episuite.py, make_rdkit_and_mopac_inputs.py, run_drfp.py, run_yieldbert.py, validate_drfp.py, validate_yieldbert.py) |
| `report/` | 최종 제출 보고서: `report.md`, `report.pdf`, `report.docx`, `figures/`(PNG 6종). 루트의 최종 게피티닙 보고서 전용 폴더 |
| `runs/acetaminophen/` | 초기 파이프라인 검증용 파일럿 기록: 조건 모델(ASKCOS v2 FP, Parrot) 실행 원본과 환경 점검 기록, 보너스 분석(MOPAC, EPI Suite, RDKit 2D/3D), 파일럿 보고서. 본 제출물 정리 과정에서 개인 절대경로는 상대 경로로 정리했으며, 최종 제출 대상은 루트 `report/`와 `runs/gefitinib/`이다. |

## 이 제출물의 출처와 범위

- **보고서 작성자** 보고서는 Skill의 규칙에 맞춰 작성한 Markdown이며, 같은 입력으로 다시 생성해도 채택 경로·조건 후보·수율 판정·결론이 같아야 한다. 문체가 어색하거나 결과가 달라지면 `report.md`를 직접 고치지 않고 `skill/SKILL.md`의 규칙을 고쳐서 다시 생성한다.
- **모델 출력** AiZynthFinder, ASKCOS, Parrot, Yield-BERT, DRFP의 실제 실행 결과에서 가져온 값만 쓴다. SynthEx는 전략 생성 이후 Route Builder 단계에서 실패했으므로 완성된 경로를 만들지 않았고, 실패 사유와 exit_code를 그대로 기록한다.
- **실행 코드** 모델 실행 코드는 이 저장소의 실행 기록을 재현하는 용도로만 참고한다. 학생은 수업에서 코딩 에이전트로 만든 실행 코드를 `skill/scripts/` 또는 대상별 실행 기록 폴더에 둔다.
- **수율** 두 수율 모델 모두 Buchwald–Hartwig Pd-촉매 C–N 커플링 도메인으로 학습했고, 본 경로의 단계(SNAr C–N, Williamson O-알킬화)는 적용 범위 밖이어서 수율을 채택하지 않았다.
- **보너스** EPI Suite 물성, MOPAC PM6 pKa, RDKit 2D·3D 구조는 포함한다. Discovery Studio Visualizer의 수동 CPK 캡처는 미수행이다.
- **하지 않은 것** 3D CPK 수동 캡처, 추가 점수 항목 중 아직 실행하지 않은 분석.

## 사용한 모델(6개 공식 저장소)

| 역할 | 모델 | 공식 저장소 |
|---|---|---|
| 합성 경로(템플릿 기반) | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder |
| 합성 경로(LLM 에이전트) | SynthEx (submission) | https://github.com/schwallergroup/synthex/tree/submission |
| 합성 조건(온도 포함) | ASKCOS v2 context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender |
| 합성 조건(시퀀스 기반) | Parrot | https://github.com/wangxr0526/Parrot |
| 산출율(트랜스포머 회귀) | Yield-BERT (rxn_yields) | https://github.com/rxn4chemistry/rxn_yields |
| 산출율(반응 지문+회귀) | DRFP + XGBoost | https://github.com/reymond-group/drfp |

보고서 7절의 표에는 여섯 모델을 모두 쓰고, 실행하지 않은 모델은 "실행하지 않음"과 이유를 적는다.

## 재현 실행 방법

1. `skill/SKILL.md`의 대상 물질 정보(이름, SMILES, 선택 이유 메모)를 확인한다.
2. 대상 폴더를 준비한다.
   ```
    runs/gefitinib/
      target.smi
      aizynthfinder/routes.json, stats.json, config-course.yml, run.log
      synthex/run1/ (SynthEx 실행 기록)
      results/ (경로·조건·수율 원본 및 검증 결과, opencode_run.log 포함)
      bonus/ (EPI Suite, MOPAC, RDKit 2D/3D)
      harness_codex/ (비교용 Codex 보고서: REPORT_codex.md, gefitinib_report_codex.pdf, gefitinib_report_codex.docx)
      scripts/ (대상별 실행 스크립트 6종)
   ```
3. 후처리·점검 스크립트를 실행한다(필요한 것만 선택).
   ```
    python3 skill/scripts/export_report_local.py report/report.md report/report.pdf report/report.docx
   ```
    4. `export_report_local.py`는 SOURCE.md 기준 디렉터리에서 이미지를 상대 경로로 찾는다. 이미지 경로는 루트 `report/report.md` 기준일 때 `figures/<파일>.png`처럼 루트의 figures/를 기준으로 지정한다.
5. 렌더링 후에는 PDF 20쪽 이하, 한글 깨짐 없음, 이미지 누락 없음, 표 구분선 누수 없음을 확인한다.

## 게피티닙 결과물과 보고서 배치 계획

예시 폴더 구조를 참고해 아래처럼 배치한다.

- `runs/gefitinib/results/`에는 모델 원본 출력과 검증 결과만 두고, 정리된 표·요약은 보고서에서 직접 참조한다.
- `runs/gefitinib/bonus/`에는 EPI Suite raw/요약, MOPAC 입력·출력, RDKit 2D/3D 이미지를 둔다.
- `runs/gefitinib/report/REPORT_opencode.md`가 최종 보고서 원고다.
- 최종 제출 시 루트의 `report/` 폴더에 `report.md`, `report.pdf`, `report.docx`와 `figures/`(PNG 3종)를 둔다. 이 루트의 `report/`가 게피티닙 최종 제출 문서 전용 폴더다.
- `skill/SKILL.md`는 이 제출물을 재현하는 기준 규칙이므로, 보고서 본문을 고칠 때는 먼저 `skill/SKILL.md`의 규칙(문체·근거, 보고서 구성, 수율 판정 규칙)을 점검한다.
