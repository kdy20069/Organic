# 게피티닙 AI 합성 경로·조건 평가 보고서

**대상:** 게피티닙 (CAS 184475-35-2) · **분자량:** 446.91 g/mol · **InChIKey:** XGALLCVXEZPNRQ-UHFFFAOYSA-N  
**분석 기준일:** 2026-11-27

![게피티닙 구조](../bonus/gefitinib_target_2d.png)

## 요약

AiZynthFinder는 아릴염화물의 친핵성 방향족 치환(SNAr)으로 4-(3-클로로-4-플루오로아닐리노)-7-메톡시퀴나졸린-6-올을 만든 뒤, 페놀의 O-알킬화로 게피티닙에 도달하는 2단계 경로를 제시했다. 탐색된 7개 해결 경로 중 1위 경로의 상태 점수는 0.9940이며, 세 전구체는 모두 ZINC 재고로 표시됐다. 재고 표시는 실험 가능성이나 수율을 보증하지 않는다.

첫 단계에서 ASKCOS와 Parrot의 1순위 용매는 모두 아이소프로판올이다. 두 번째 단계의 1순위 조건은 DMF/K₂CO₃이며, Parrot은 별도 보조 시약을 추가로 제시하지 않았다. ASKCOS는 두 번째 단계에서 360.24 K(87.09 °C)를 제안했다. Yield-BERT와 DRFP는 Buchwald–Hartwig 교차결합 자료로 학습돼 두 단계의 실제 반응 유형인 SNAr와 O-알킬화에 적용 범위 밖이므로 예측값을 수율로 채택하지 않았다. 따라서 이 경로는 합성 가설이며, 조건 최적화와 실험 검증이 필요하다.

## 1. 대상 분자와 경로 선정

게피티닙은 퀴나졸린 골격에 3-클로로-4-플루오로아닐리노기, 메톡시기 및 3-모폴리노프로폭시기를 갖는다. 분석 대상 SMILES는 `COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1`이다. AiZynthFinder의 1위 경로는 2단계이며 전구체 3종이 모두 재고로 분류됐다. 경로 검색은 10.90초가 걸렸고 총 181개 경로를 생성해 7개를 해결했다.

![게피티닙 합성 경로](../bonus/forward_reaction_scheme.png)

| 단계 | 전구체 | 변환 및 생성물 |
|---|---|---|
| 1 | 3-클로로-4-플루오로아닐린 + 4-클로로-7-메톡시퀴나졸린-6-올 | SNAr형 C–N 결합 형성 → 4-(3-클로로-4-플루오로아닐리노)-7-메톡시퀴나졸린-6-올 |
| 2 | 위 페놀 중간체 + 4-(3-클로로프로필)모폴린 | O-알킬화(에터 형성) → 게피티닙 |

## 2. 역합성 모델 비교

| 모델 | 결과 | 평가 |
|---|---|---|
| AiZynthFinder | 해결 경로 7개; 1위는 2단계, 상태 점수 0.9940 | 본 보고서의 주 경로로 선정 |
| SynthEx | 전략 생성 완료; 경로 단계 실패, 종료 코드 2 | 경로 완성 결과 없음 |

SynthEx가 생성한 두 전략은 2,3-다이아미노피리도[2,3-d]피리미딘-4(3H)-온 골격을 구성하는 방향이었다. 이는 목표물의 퀴나졸린 골격과 일치하지 않는다. 또한 경로 작성기는 첫 단계에서 원자 8과 4 사이에 결합이 없는데 결합차수를 변경하려 해 `ValueError`로 종료됐다. 따라서 SynthEx 결과를 완성된 경로로 간주할 수 없다.

AiZynthFinder의 세 전구체인 3-클로로-4-플루오로아닐린, 4-클로로-7-메톡시퀴나졸린-6-올, 4-(3-클로로프로필)모폴린은 모두 ZINC 재고로 표시됐다. 상업적 재고 상태는 실제 공급 가능성, 순도, 반응성 또는 합성 성공을 의미하지 않는다.

## 3. 반응 조건 모델 비교

ASKCOS 온도는 원자료의 K에서 273.15를 빼 °C로 환산했다. ASKCOS 점수와 Parrot 점수는 모델 순위화 지표이며 수율이 아니다. 표의 시약은 모델의 1순위 조건에 포함된 모든 보조 시약을 기록했다.

| 단계·반응 | ASKCOS 1순위 조건 | Parrot 1순위 조건 | 비교 및 화학적 검토 |
|---|---|---|---|
| 1 · SNAr C–N 결합 형성 | 아이소프로판올; 323.75 K (50.60 °C); 점수 0.3848 | 아이소프로판올; 점수 −0.4903 | 1순위 용매 일치. ASKCOS 2위에는 아이소프로판올과 염화수소(Cl)가, 3위에는 아이소프로판올과 다이에틸 에터가 포함된다. 4위는 염화수소·아이소프로판올·다이에틸 에터, 5위는 p-톨루엔설폰산·아이소프로판올이다. Parrot 상위 후보에는 에탄올, 염화수소, 트라이에틸아민, DMF 및 다이아이소프로필에틸아민도 나타난다. 퀴나졸린의 활성화된 C–Cl에 아닐린이 친핵성 방향족 치환을 하는 경로로 해석한다. 모델이 상위 조건에서 산성 보조제를 함께 제시하므로 이를 강염기와 임의로 조합하지 않는다. |
| 2 · 페놀 O-알킬화 | DMF, K₂CO₃, TBAI; 360.24 K (87.09 °C); 점수 0.0844 | DMF, K₂CO₃; 점수 −0.6723 | 주 용매와 염기 일치. ASKCOS 2위는 물, K₂CO₃, TBAI를 더 포함하고, 3위는 DMF/K₂CO₃, 4위는 DMF/K₂CO₃/DCM/TBAI, 5위는 DMF/에틸 아세테이트/K₂CO₃/TBAI이다. Parrot 상위 후보에도 물, 염화수소, DCM, DMAc가 나타난다. K₂CO₃가 페놀을 탈양성자화해 알콕사이드 친핵체를 만들고 1차 알킬 염화물을 치환하는 Williamson형 에터 형성으로 볼 수 있다. 모델의 상위 조건 간 보조 시약 구성이 다르므로 염화수소·물을 한 조건에 추가하면 염기 중화 및 친핵체 비활성화 가능성을 따져야 한다. |

## 4. 제안 경로의 화학적 해석

첫 단계의 친핵체는 3-클로로-4-플루오로아닐린이고, 친전자체는 염소가 결합된 퀴나졸린이다. 전자 부족한 퀴나졸린 고리의 염소 자리를 아닐린으로 치환하면 목표 페놀 중간체를 얻는다. 두 번째 단계에서는 페놀 산소가 친핵체이고, 4-(3-클로로프로필)모폴린의 말단 1차 탄소가 친전자체다. K₂CO₃ 존재하에 에터 결합을 형성해 목표물의 3-모폴리노프로폭시 곁사슬을 도입한다.

첫 단계의 ASKCOS 1순위 온도는 50.60 °C로, 3-클로로-4-플루오로아닐린에 대해 기록된 융점 근거값 45.5 °C보다 높다. 두 번째 단계의 운전 온도 87.09 °C는 페놀 중간체의 EPI Suite 추정 융점 194.2 °C보다 낮다. 따라서 해당 온도에서 고체 상태로 존재할 수 있어 용매 내 용해도와 현탁 상태를 확인해야 한다. 목표물과 나머지 출발물질의 상전이는 아래 6.1절의 추정치로만 비교 가능하며, 실험 측정치로 해석하지 않는다.

## 5. 수율 예측과 통합 결론

| 검토 항목 | 결과 | 합성 판단 |
|---|---|---|
| 경로 탐색 | AiZynthFinder 1위 경로, 2단계 | 실험 후보 경로로 검토 가능; 재고 정보는 실험성을 보장하지 않음 |
| 조건 일치 | 1단계 아이소프로판올, 2단계 DMF/K₂CO₃가 두 모델의 1순위에서 일치 | 반응 유형과 보조 시약의 호환성 검토 후 실험 최적화 필요 |
| Yield-BERT | 대조군 MAE 4.86%p; 두 단계 모두 적용 범위 밖 | 참고 출력은 수율로 미채택 |
| DRFP + XGBoost | 대조군 MAE 1.65%p; 두 단계 모두 적용 범위 밖 | 참고 출력은 수율로 미채택 |
| SynthEx | 목표와 다른 피리도피리미딘 전략; 경로 작성 단계 실패(종료 코드 2) | 합성 경로 근거로 사용하지 않음 |
| 종합 | 모델 경로와 조건 후보는 확보됐으나 실험 자료와 적용 가능한 수율 예측은 없음 | 용해도·슬러리, 반응 진행 및 분리 정제를 실험으로 검증해야 함 |

두 수율 모델은 Buchwald–Hartwig 팔라듐 촉매 C–N 결합 형성 반응의 고처리량 자료로 학습됐다. 본 경로의 첫 단계는 SNAr이고 둘째 단계는 O-알킬화이므로 학습 반응 유형과 다르다. 대조군에서 Yield-BERT의 z-점수 역변환 MAE는 4.86%p였으며, DRFP + XGBoost의 대조군 MAE는 1.65%p였다. 이 검증은 해당 반응 범위 밖의 게피티닙 단계에 적용 가능성을 부여하지 않는다.

| 단계 | Yield-BERT 참고값 | DRFP 참고값 | 채택 여부 |
|---|---:|---:|---|
| 1 · SNAr C–N 결합 형성 | 13.24% | 60.75% | 참고용·적용 범위 밖(수율 미채택) |
| 2 · O-알킬화 | 17.41% | 54.31% | 참고용·적용 범위 밖(수율 미채택) |

## 6. 보너스 분석

### 6.1 EPI Suite 물성 예측

EPI Suite 결과에서 EVIDENCE는 근거 자료가 포함된 값, ESTIMATED는 추정값이다. 3-클로로-4-플루오로아닐린은 두 유형이 모두 있어 병기했다. 다른 물질의 값은 추정치만 존재한다. 끓는점은 상압에서의 예측 지표이며 반응 온도에서의 증발 여부를 직접 보증하지 않는다.

| 물질 | CAS | 융점 (°C) | 끓는점 (°C) | 자료 유형 |
|---|---|---:|---:|---|
| 게피티닙 | 184475-35-2 | 238.7 | 555.9 | ESTIMATED |
| 4-(3-클로로-4-플루오로아닐리노)-7-메톡시퀴나졸린-6-올 | 184475-71-6 | 194.2 | 460.6 | ESTIMATED |
| 3-클로로-4-플루오로아닐린 | 367-21-5 | 45.5 (EVIDENCE); 35.4 (ESTIMATED) | 227.5 (EVIDENCE); 231.1 (ESTIMATED) | EVIDENCE 및 ESTIMATED |
| 4-클로로-7-메톡시퀴나졸린-6-올 | 574745-97-4 | 137.9 | 357.4 | ESTIMATED |
| 4-(3-클로로프로필)모폴린 | 7357-67-7 | 31.4 | 241.1 | ESTIMATED |

첫 단계 운전 온도 50.60 °C는 아닐린의 EVIDENCE 융점 45.5 °C보다 높지만 ESTIMATED 융점 35.4 °C와도 차이가 있다. 두 번째 단계의 87.09 °C는 페놀 중간체 추정 융점보다 낮다. 해당 고체 출발물질 또는 중간체는 운전 온도에서 고체 상태로 존재하므로 용매 내 용해도·현탁(슬러리) 확인이 필요하다. 이 자료만으로 반응 혼합물의 실제 용해도나 상을 확정할 수 없다.

### 6.2 MOPAC 계산

페놀 중간체의 PM6 pKa 계산은 정상 종료됐고 하이드록실 수소의 계산 pKa는 8.225였다. 이는 실험 측정값이 아니다. 페놀의 산성도에 관한 계산 단서로서 K₂CO₃를 이용한 O-알킬화 조건 검토에 참고할 수 있으나, 용매 효과와 반응 혼합물의 실제 평형을 대신하지 않는다. 중간체 전하 확인 계산(CHARGES)에서도 순전하를 갖는 원자는 없었고 작업은 정상 종료됐다.

| 계산 항목 | 결과 |
|---|---|
| 방법 | MOPAC 23.2.5; PM6 pKa CHARGE=0 |
| 계산 pKa | 8.225 (하이드록실 수소) |
| 최종 생성열 | −51.88054 kcal/mol (−217.06819 kJ/mol) |
| HOMO / LUMO | −8.789 / −1.128 eV |
| 작업 상태 | JOB ENDED NORMALLY |

### 6.3 구조 이미지와 3차원 접근성

RDKit으로 생성한 2차원 구조 이미지와 순방향 반응식은 경로 설명에 사용했다. 출발물질·중간체·목표물의 3차원 SDF 파일이 준비돼 있으나 Discovery Studio Visualizer에서 수행하는 CPK 시각화 캡처는 없다. 따라서 3차원 입체 접근성 분석은 미수행이며, 결합 거리나 주변 원자 수를 해석하지 않았다.

![출발물질과 중간체 구조](../bonus/gefitinib_components_2d.png)

## 7. 한계

이 보고서의 경로는 AiZynthFinder 탐색 결과이며 실험으로 입증되지 않았다. ASKCOS와 Parrot의 조건은 후보 순위이므로 최적 조건이나 수율을 뜻하지 않는다. EPI Suite 값은 대부분 추정치이며, MOPAC pKa는 계산값이다. 두 수율 모델은 반응 유형이 학습 범위와 달라 단계별 수율 예측을 채택할 수 없다. 따라서 출발물질의 실구매 가능성, 반응 선택성, 용해도, 전환율, 분리·정제 및 최종 구조 확인이 추가로 필요하다.

## 8. 재현성 및 모델 출처

| 역할 | 모델 및 공식 저장소 | 실행·검증 상태 |
|---|---|---|
| 합성 경로 | AiZynthFinder · [저장소](https://github.com/MolecularAI/aizynthfinder) | 성공; 해결 경로 7개 |
| 합성 경로 | SynthEx submission · [저장소](https://github.com/schwallergroup/synthex/tree/submission) | 실패(exit_code=2) |
| 합성 조건 | ASKCOS v2 context_recommender · [저장소](https://gitlab.com/mlpds_mit/askcosv2/context_recommender) | 성공 |
| 합성 조건 | Parrot · [저장소](https://github.com/wangxr0526/Parrot) | 성공; USPTO 추론 설정에서 온도 예측 미사용 |
| 산출율 | Yield-BERT · [저장소](https://github.com/rxn4chemistry/rxn_yields) | 대조군 MAE 4.86%p; 대상 단계 적용 범위 밖 |
| 산출율 | DRFP + XGBoost · [저장소](https://github.com/reymond-group/drfp) | 대조군 MAE 1.65%p; 대상 단계 적용 범위 밖 |

사용 환경 기록에는 AiZynthFinder 4.4.1, SynthEx 0.1.0, Parrot 환경의 Python 3.9.23·RDKit 2025.03.5·PyTorch 1.13.1·Transformers 4.18.0, AiZynthFinder 환경의 Python 3.10.22·RDKit 2023.09.6이 기재돼 있다. Yield-BERT와 DRFP 검증에는 모두 Dreher–Doyle Buchwald–Hartwig FullCV_01 자료의 로컬 체크포인트를 사용했다. DRFP는 2048비트, 반경 3, 고리 정보를 사용했다. Parrot의 USPTO 설정은 온도를 예측하지 않는다.

### 부록 A. 대상 폴더 내 근거 파일

- AiZynthFinder: `runs/gefitinib/aizynthfinder/routes.json`, `stats.json`, `config-course.yml`, `run.log`
- SynthEx: `runs/gefitinib/synthex/run1/manifest.json`, `strategies.json`, `execution.log`, `exit_code.txt`
- 조건·경로: `runs/gefitinib/results/route_reactions.json`, `askcos_raw.json`, `parrot_raw.csv`, `parrot_input.txt`, `parrot_execution.log`
- 수율 검증: `runs/gefitinib/results/yieldbert_validation_results.json`, `yieldbert_route_results.json`, `drfp_validation_results.json`, `drfp_route_results.json`
- 환경: `runs/gefitinib/results/environment_status.json`
- EPI Suite: `runs/gefitinib/bonus/episuite_summary.json`, `runs/gefitinib/bonus/episuite_raw/`
- MOPAC: `runs/gefitinib/bonus/mopac/`
- 구조 파일: `runs/gefitinib/bonus/`의 2차원 PNG 및 3차원 SDF
