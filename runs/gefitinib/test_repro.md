# 게피티닙 AI 유기합성 재현성 테스트 보고서

대상 분자: 게피티닙 (Gefitinib)
CAS: 184475-35-2
MW: 446.91
InChIKey: XGALLCVXEZPNRQ-UHFFFAOYSA-N
Canonical SMILES: COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1

## 요약

- AiZynthFinder(USPTO 정책, 2단계)는 탐색 시간 10.90 s, 첫 해 40회 iteration, 총 노드 636개, 181개 경로 중 7개 해결, top state score 0.9940, 2단계·3전구체(전량 ZINC stock) 경로를 해결했다. 1순위(Route #1, score 0.9940)는 무보호 4-Cl-6-OH 퀴나졸린 SNAr(C–N) → 4-(3-클로로프로필)모폴린 O-알킬화이며, 대안(Route #2~#3, score 0.9866)은 6-OAc 보호·탈보호 또는 6,7-다이메톡시 탈메틸화 3단계 경로다.
- SynthEx(LLM 에이전트, submission 브랜치)는 전략 생성까지 완료했으나 Route Builder에서 ValueError(change_bond_order, 원자 8과 4 사이 결합 없음, exit_code=2)로 실패했으며, 제안된 스캐폴드는 실제 티나졸계 표적과 다른 피리도[2,3-d]피리미딘계여서 화학 환각으로 기록한다.
- ASKCOS v2 FP와 Parrot 조건 예측에서 1단계(4-클로로퀴나졸린 + 아닐린 SNAr)는 두 모델 1순위 모두 아이소프로판올(i-PrOH)로 일치했고, 2단계(중간체 페놀 + 4-(3-클로로프로필)모폴린 Williamson O-알킬화)는 두 모델 1순위 모두 DMF/K2CO3로 일치했다. 2단계에서 ASKCOS top-2(DMF·H2O·K2CO3)와 Parrot top-2(DMF·HCl·K2CO3)는 각각 수분 혼재 및 산·염기 혼재 비호환 후보를 제시했다.
- 수율 모델(Yield-BERT, DRFP+XGBoost)은 Buchwald-Hartwig Pd-촉매 HTE 도메인(FullCV_01) 학습 로컬 체크포인트이며, 본 표적 반응(SNAr, Williamson 에터화)은 도메인 밖이므로 참고용·적용 범위 밖(수율 미채택)으로 판정했다. 1단계 참조 추론값이 Yield-BERT 13.24%와 DRFP+XGBoost 60.75%로 약 47.5%p diverge하여 도메인 밖 예측의 신뢰도 부족을 직접 보여준다.
- 보너스 분석으로 EPI Suite 물성(5개 화합물, 3-클로로-4-플루오로아닐린만 EVIDENCE MP 45.5°C 병기), MOPAC PM6 pKa=8.225(hydroxyl 수소 Atom 33·6번 페놀성 O–H, JOB ENDED NORMALLY), 실제 CPK·스틱 3D 캡처 이미지 4종을 포함했다.

## 1장. 대상 물질 선정 배경 및 구조 특성

게피티닙(Gefitinib, CAS 184475-35-2, MW 446.91)은 경구 투여 가능한 퀴나졸린계 EGFR 티로신 키나제 억제제로, 비소세포폐암(NSCLC) 치료에 사용되는 표적 항암제다. 4-아닐리노퀴나졸린 핵이 EGFR 키나제 도메인의 ATP 결합 부위와 상호작용하며, 3-모폴리노프로폭시 측쇄가 용해도·약동학적 특성 확보에 기여한다.

본 프로젝트에서는 동일 SKILL.md 규칙 아래에서 역합성 경로·반응 조건·수율 예측·물리화학적 보조 전 파이프라인을 실행하고 결과를 증거 중심으로 정리했다. 선정 근거는 다음과 같다.

- 실제 약물·표적의 의의: EGFR 억제를 통한 비소세포폐암 치료제로, 임상 사용 이력이 있어 문헌 합성 경로와의 비교 검증이 가능하다.
- 문헌 경로와의 비교 가능성: 퀴나졸린계 kinase 억제제의 일반적 합성 전략은 4-클로로퀴나졸린 골격 구축 후 아닐린 유도체의 SNAr 아릴아민화, 이후 측쇄 변형을 거치는 방식이 알려져 있어 AI 역합성 제안과 대조할 수 있다.
- 반응 유형 다양성: 본 표적 합성은 1단계 SNAr(C–N) 및 2단계 Williamson O-알킬화(에터 형성)라는 서로 다른 반응 유형을 포함하므로, 조건·수율 모델의 도메인 판정 및 예측 성능을 유형별로 비교하기에 적합하다.

게피티닙은 4-아닐리노퀴나졸린 핵에 3-모폴리노프로폭시 측쇄가 결합된 구조로, 7-메톡시, 6-하이드록시(또는 그 전구체), 4-아닐린, 그리고 측쇄 에터화 단계가 핵심이다. 아래에는 RDKit으로 생성한 2D 구조 이미지를 제시했다.

![게피티닙 2D 구조](figures/gefitinib_target_2d.png)

이미지는 실제 RDKit 2D 좌표에서 생성했으며, 분자 내 치환기 위치와 고리 배치가 SMILES와 일치한다.

## 2장. 역합성 경로 탐색 (AiZynthFinder & SynthEx)

### 2.1 AiZynthFinder (템플릿 기반)

AiZynthFinder는 USPTO 템플릿 정책을 사용해 2단계 경로를 탐색했다. stats.json에서 확인한 주요 실행 결과는 다음과 같다.

- 탐색 종료 시간: 10.90 s
- 첫 번째 해(solution) 도달 반복: 40회
- 총 노드 수: 636
- 경로 수: 181
- 해결된 경로 수: 7
- Top state score: 0.9940
- 단계 수: 2
- 출발물질 수: 3 (전량 ZINC stock 존재)

선정된 1순위 경로의 정반응 SMILES는 route_reactions.json에서 추출했다.

1단계 (C–N 커플링, Ar–Cl):

Nc1ccc(F)c(Cl)c1 + COc1cc2ncnc(Cl)c2cc1O >> COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1O

2단계 (O-알킬화, 에터 형성):

ClCCCN1CCOCC1 + COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1O >> COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1

위 경로의 반응물 및 중간체 2D 구성 이미지를 아래에 제시한다. 이미지 구성은 실제 RDKit 2D 출력물 기준이다.

![역합성 구성 성분 2D](figures/gefitinib_components_2d.png)

또한 2단계 전체 정반응 반응식을 아래와 같이 제시했다.

![정반응 반응식](figures/forward_reaction_scheme.png)

routes.json의 trees 필드에서 파싱한 총 7개 해결 경로 중 상위 3개 경로 요약과 비교표는 아래와 같다. routes.json top3_routes 기준이다.

| 경로 | 단계 수 | 전구체 수 | State Score | 핵심 전략 및 차이 |
|------|--------|-----------|-------------|-------------------|
| Route #1 (rank 1) | 2 | 3 | 0.9940 | 무보호 4-Cl-6-OH 퀴나졸린 SNAr(C–N) → 4-(3-클로로프로필)모폴린 O-알킬화 (최고 점수·최단 단계·전구체 전량 ZINC stock) |
| Route #2 (rank 2) | 3 | 3 | 0.9866 | 6-아세톡시(-OAc) 보호 퀴나졸리논 전구체 커플링 → 탈보호 → O-알킬화 |
| Route #3 (rank 3) | 3 | 3 | 0.9866 | 4-클로로-6,7-다이메톡시퀴나졸린 SNAr → 6번 위치 탈메틸화 → O-알킬화 |

Route #1은 최고 state score(0.9940)와 최단 2단계 구성이며 전구체 3종 모두 ZINC stock에 존재하므로 1순위 기준 경로로 선정했다. stats.json stock_info에서 Route #1 전구체 3종(ClCCCN1CCOCC1, COc1cc2ncnc(Cl)c2cc1O, Nc1ccc(F)c(Cl)c1) 모두 "zinc"로 확인된다. 브로마이드 변형 및 보호기·순서 역전 3단계 대안(Route #2~#3 및 그 이하)은 비교 참고 경로로 정리했다.

### 2.2 SynthEx (LLM 에이전트, submission 브랜치)

SynthEx는 전략 생성(strategies) 단계까지는 완료되었으나, 이후 Route Builder 단계에서 실패했다. manifest.json 및 execution.log에서 확인한 주요 기록은 다음과 같다.

- 실행 상태: failed (manifest.json status 필드)
- 실패 단계: routes (manifest.json current_stage 필드)
- 실패 범주: ValueError (manifest.json failure.category)
- 실패 메시지: "Route Builder exhausted 2 proposals for step 1: ValueError: step S1: execute_ops failed: Op [1] change_bond_order: ValueError: no bond exists between atoms 8 and 4" (manifest.json failure.message 원문)
- 실행 시간: strategies 2.80 s, routes 25.22 s (manifest.json stage_durations_seconds)
- exit_code: 2 (exit_code.txt)

strategies.json에 기록된 두 개의 전략은 다음과 같다.

1. 2,4-다이클로로-5-메톡시피리미딘과 3-아미노-1-(2-(모폴린메틸)에톡시)피리딘의 축합을 통해 2,3-다이아미노피리도[2,3-d]피리미딘-4(3H)-온 핵 형성
2. 2,4-다이클로로-5-메톡시피리미딘과 3-아미노-1-(2-(모폴린메틸)에톡시)피리딘을 염기 존재 하에서 반응시켜 융합 피리미딘 골격 구축

화학 검토 결과, 위 전략은 실제 표적 스캐폴드(퀴나졸린 핵에 4-아닐린, 7-메톡시, 6-하이드록시/에터 측쇄)와 다른 피리도피리미딘계 핵을 제안하고 있어, LLM의 화학 환각이 발생한 것으로 판단된다. 따라서 SynthEx로는 완성된 경로를 생성하지 못했으며, 이 사실을 그대로 기록한다. 오류 메시지와 exit_code도 원본 실행 기록을 그대로 인용했다. strategies.json의 두 전략은 모두 피리도[2,3-d]피리미딘 골격을 제안하므로, 실제 퀴나졸린 표적과 스캐폴드 수준에서 불일치한다.

## 3장. 합성 조건 예측 비교 (ASKCOS v2 FP vs. Parrot)

본 장에서는 1단계(C–N 커플링)와 2단계(O-알킬화) 각각에 대해 ASKCOS v2 FP와 Parrot 상위 후보를 한 표에서 나란히 비교하고, 화학 적합성을 검토한다. ASKCOS raw 응답은 askcos_raw.json, Parrot raw 응답은 parrot_raw.csv에서 추출했다. Parrot은 USPTO 추론 설정(use_temperature: false)으로 온도를 예측하지 않으며, 모델 점수는 수율이 아니다.

### 3.1 1단계 (C–N 커플링, Ar–Cl) 조건 비교

정반응 SMILES:

Nc1ccc(F)c(Cl)c1 + COc1cc2ncnc(Cl)c2cc1O >> COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1O

ASKCOS v2 FP top-1 온도 323.75 K → °C = 323.75 - 273.15 = 50.6°C. top-2 온도 320.07 K → 46.9°C. top-3 온도 321.77 K → 48.6°C.

| 단계 | 모델 | 용매 | 시약/촉매/염기 | 온도 | 모델 점수 | 일치 여부 |
|------|------|------|----------------|------|-----------|-----------|
| 1 | ASKCOS v2 FP top-1 | 아이소프로판올(i-PrOH, CC(C)O) | 없음 | 50.6°C (323.75 K) | 0.3848 | 하단 참고 |
| 1 | Parrot top-1 | 아이소프로판올(i-PrOH, CC(C)O) | 없음 | 온도 미예측 | -0.4903 | 용매 일치 |
| 1 | ASKCOS v2 FP top-2 | 아이소프로판올(i-PrOH) | 염화수소(HCl, Cl) | 46.9°C (320.07 K) | 0.1628 | 하단 참고 |
| 1 | Parrot top-2 | 에탄올(EtOH, CCO) | 없음 | 온도 미예측 | -2.405 | 용매 불일치 |
| 1 | ASKCOS v2 FP top-3 | 아이소프로판올(i-PrOH) | 없음, 다이에틸 에터(Et2O, CCOCC) 보조 | 48.6°C (321.77 K) | 0.0271 | 하단 참고 |

ASKCOS v2 FP는 정반응 조건 예측 단계에서 온도와 시약을 함께 제시하고, Parrot은 USPTO enhance 체크포인트로 용매를 예측하되 온도 설정은 꺼져 있어 온도를 출력하지 않는다. 두 모델 모두 1순위 용매로 아이소프로판올을 제시했으므로 1단계 용매는 "일치"로 기술한다.

4-클로로퀴나졸린과 아닐린의 SNAr 반응은 별도 염기 없이 아이소프로판올에서 진행되며, 반응 중 생성되는 HCl이 생성물과 염을 형성할 수 있다. ASKCOS 2순위의 염화수소(HCl, Cl) 제시는 이러한 반응 관행과 부합한다. Parrot top-1과 ASKCOS top-1이 용매를 아이소프로판올로 공유하므로, 1단계 1순위 용매는 아이소프로판올로 정리한다.

### 3.2 2단계 (O-알킬화, 에터 형성) 조건 비교

정반응 SMILES:

ClCCCN1CCOCC1 + COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1O >> COc1cc2ncnc(Nc3ccc(F)c(Cl)c3)c2cc1OCCCN1CCOCC1

ASKCOS v2 FP top-1 온도 360.24 K → °C = 360.24 - 273.15 = 87.1°C. top-2 온도 358.50 K → 85.3°C. top-3 온도 357.98 K → 84.8°C.

| 단계 | 모델 | 용매 | 시약/촉매/염기 | 온도 | 모델 점수 | 일치 여부 |
|------|------|------|----------------|------|-----------|-----------|
| 2 | ASKCOS v2 FP top-1 | N,N-다이메틸폼아마이드(DMF, CN(C)C=O) | 탄산칼륨(K2CO3, O=C(O[K])O[K]), 테트라뷰틸암모늄 아이오다이드(TBAI, CCCC[N+](CCCC)(CCCC)CCCC.[I-]) | 87.1°C (360.24 K) | 0.0844 | 용매·염기 일치 |
| 2 | Parrot top-1 | N,N-다이메틸폼아마이드(DMF, CN(C)C=O) | 탄산칼륨(K2CO3, O=C([O-])[O-].[K+].[K+]) | 온도 미예측 | -0.6723 | 용매·염기 일치 |
| 2 | ASKCOS v2 FP top-2 | DMF | K2CO3, 물(H2O, O) | 85.3°C (358.50 K) | 0.0211 | 하단 참고 |
| 2 | Parrot top-2 | DMF | 염화수소(HCl, Cl), K2CO3 | 온도 미예측 | -1.8656 | 용매 일치, 염기 혼재 |
| 2 | ASKCOS v2 FP top-3 | DMF | K2CO3 | 84.8°C (357.98 K) | 0.0162 | 하단 참고 |

ASKCOS v2 FP top-1과 Parrot top-1은 모두 DMF를 용매로, K2CO3를 염기로 제시하여 2단계 1순위 용매·염기가 "일치"한다. ASKCOS top-1에는 위상 전이 촉매 TBAI도 포함된다.

ASKCOS top-2에는 추가로 물(H2O)이 있는데, 이 조합은 극성 비양성자성 용매(DMF)와 물이 혼재된 조건으로, O-알킬화에서 수분 존재 시 가수분해·부반응 가능성을 검토해야 한다. Parrot top-2에는 DMF 용매에 염화수소(HCl)와 K2CO3가 함께 등장하는데, 이는 산과 염기가 혼합된 조건으로 실제 반응 혼합물에서는 중화·염 형성 가능성이 있어 화학적 호환성 검토가 필요하다. 본 보고서는 두 조건 모델의 1순위 조합이 일치하는 점을 우선 고려하여 2단계 권장 조건의 기준점으로 DMF/K2CO3를 정리한다.

### 3.3 화학 적합성 검토

- 1단계: 친전자체는 4-클로로-7-메톡시퀴나졸린-6-올 유도체의 아릴 클로라이드 탄소, 친핵체는 3-클로로-4-플루오로아닐린의 아미노기로 볼 수 있으며, 친핵성 방향족 치환(SNAr) 성격이 강하다. 4-클로로퀴나졸린과 아닐린의 SNAr 반응은 별도 염기 없이 아이소프로판올에서 진행되며, 반응 중 생성되는 HCl이 생성물과 염을 형성할 수 있어 ASKCOS 2순위의 염화수소(HCl) 제시도 이러한 반응 관행과 부합한다.
- 2단계: 친핵체는 페놀성 중간체의 산소(염기 K2CO3에 의해 탈양성자화된 페녹사이드(phenoxide)), 친전자체는 ClCCCN1CCOCC1의 말단 1차 탄소로 볼 수 있으며, Williamson 에터화 유형에 가깝다. 극성 비양성자성 용매(DMF)와 염기(K2CO3) 조합은 일반적인 에터화 조건과 부합한다.
- EPI Suite에서 도출된 녹는점 추정치와 ASKCOS 운전 온도를 대비하여, 운전 온도에서 반응물·중간체·생성물이 고체 상태로 존재할 가능성을 일관되게 검토한다. 구체적인 수치는 6장에서 다룬다.

## 4장. 수율 모델 검증 및 도메인 판정 (Yield-BERT & DRFP + XGBoost)

두 수율 모델은 모두 Dreher–Doyle Buchwald-Hartwig HTE 데이터셋(FullCV_01)으로 학습된 로컬 체크포인트이며, 본 게피티닙 합성 경로가 해당 도메인 밖인지 여부를 화학 메커니즘 기준으로 판정한다. 검증에 사용한 대조군 6행은 모두 FullCV_01의 홀드아웃 테스트 구간(df.iloc[2768:])에서 균등 샘플링한 행이다.

### 4.1 Yield-BERT (rxn_yields)

- 체크포인트: skill/rxn_yields/trained_models/buchwald_hartwig/FullCV_01_split_2768/checkpoint-1730-epoch-10
- 학습 분할: FullCV_01, train_split_n = 2767 (학습: 행 0~2766, 총 2767행)
- 홀드아웃 테스트 분할: 행 2767~3953 (총 1187행)
- 대조군 6행 선정 방식: 테스트 분할(df.iloc[2768:])을 수율 기준 정렬 후 linspace 균등 6개 선택 → 6행 모두 홀드아웃 테스트 구간 소속
- 학습 평균/표준편차: mean = 32.71, std = 27.16
- 스케일 검출: zscore
- z-score 역변환: pred = clip(raw * std + mean, 0, 100)
- 대조군 MAE (z-score 기준): 4.86%p
- 전체 홀드아웃 MAE (z-score 역변환): 4.21%p (holdout_mae_zscore, yieldbert_full_holdout_validation.json)

대조군 결과(대표 6행, 홀드아웃 테스트 분할)는 다음과 같다.

| Excel 행 | 실제 수율(%) | z-score 역변환(%) | 오차(%p) |
|----------|----------------|-------------------|-----------|
| 3486     | 0.0            | 1.27              | 1.27      |
| 3351     | 4.89           | 7.38              | 2.49      |
| 3251     | 20.0           | 30.90             | 10.90     |
| 3779     | 39.03          | 41.02             | 1.99      |
| 3431     | 61.73          | 55.88             | 5.85      |
| 3902     | 99.62          | 92.95             | 6.67      |

FullCV_01 홀드아웃 테스트 분할 전체 1,187행(df.iloc[2768:]) 검증 결과, Yield-BERT의 전체 홀드아웃 MAE는 4.21%p(z-score 역변환)이며, 대표 6행 표의 MAE 4.86%p와 대체로 부합한다.

게피티닙 반응에 대한 참조 추론 결과는 다음과 같다.

- 1단계 (Gefitinib SNAr C–N): raw = -0.7166 → 변환 참조값 13.24% (적용 불가, 참고용·적용 범위 밖(수율 미채택))
- 2단계 (Gefitinib O-알킬화): raw = -0.5631 → 변환 참조값 17.41% (적용 불가, 참고용·적용 범위 밖(수율 미채택))

이 반응은 Pd-촉매 Buchwald-Hartwig C–N 결합이 아닌 SNAr 및 에터화이므로, 본 프로젝트의 수율 채택 기준을 충족하지 않는다.

### 4.2 DRFP + XGBoost

- 모델 파일: skill/drfp/models/buchwald-hartwig-xgb-model.json
- DRFP 파라미터: n_folded_length = 2048, radius = 3, rings = true
- 출력 스케일 인자: 1.0
- 대조군 MAE: 1.65%p
- 전체 홀드아웃 MAE: 2.01%p (drfp_full_holdout_validation.json, holdout_split df.iloc[2768:], holdout_n 1187)
- 대조군 검증 구간: FullCV_01 홀드아웃 테스트 분할(df.iloc[2768:]) 6행 (위와 동일)

대조군 결과(대표 6행, 홀드아웃 테스트 분할)는 다음과 같다.

| Excel 행 | 실제(%) | 예측(%) | 절대오차(%p) |
|----------|---------|---------|--------------|
| 3486     | 0.0     | 2.63    | 2.63         |
| 3351     | 4.89    | 7.78    | 2.89         |
| 3251     | 20.0    | 22.04   | 2.04         |
| 3779     | 39.03   | 41.19   | 2.16         |
| 3431     | 61.73   | 61.69   | 0.04         |
| 3902     | 99.62   | 99.47   | 0.15         |

FullCV_01 홀드아웃 테스트 분할 전체 1,187행(df.iloc[2768:]) 검증 결과, DRFP + XGBoost의 전체 홀드아웃 MAE는 2.01%p이며, 대표 6행 표의 MAE 1.65%p와 대체로 부합한다.

게피티닙 반응에 대한 참조 추론 결과는 다음과 같다.

- 1단계 (Gefitinib SNAr C–N): raw = 60.75 → 참조 예측값 60.75% (적용 불가, 참고용·적용 범위 밖(수율 미채택))
- 2단계 (Gefitinib O-알킬화): raw = 54.31 → 참조 예측값 54.31% (적용 불가, 참고용·적용 범위 밖(수율 미채택))

DRFP+XGBoost도 동일하게 Buchwald-Hartwig Pd-촉매 도메인 밖에서 추론된 값이므로, 본 보고서의 예상 실험실 수율로 채택하지 않는다.

**해석 한계:** DRFP+XGBoost 사전학습 모델(buchwald-hartwig-xgb-model.json)은 원본 학습 분할 정보가 별도로 문서화되어 있지 않다. 따라서 본 검증의 대조군 6행이 해당 모델의 원본 학습 데이터에 포함되었는지 여부를 완전히 배제할 수 없으므로, MAE 1.65%p 및 전체 홀드아웃 MAE 2.01%p를 과신하지 않고 참고용으로만 해석한다. Yield-BERT는 checkpoints 경로에 FullCV_01_split_2768이 명시되어 학습/테스트 분할이 확인되지만, DRFP+XGBoost 쪽은 동일 수준의 분할 문서화가 결여되어 있다.

## 5장. 통합 합성 전략 및 최종 1순위 권장안

1~4장 결과를 기반으로 단계별 통합 판단을 정리한다.

| 단계 | 반응 유형(정반응) | 1순위 권장 조건 | 권장 온도 | 수율 모델 판정 | 최종 권장안 및 실무 주의사항 |
|------|-------------------|----------------|----------|----------------|-------------------------------|
| 1 | SNAr C–N (Ar–Cl + 아닐린 유도체) | 아이소프로판올(i-PrOH) (ASKCOS 2순위: HCl 보조) | 약 50°C 부근 (ASKCOS top-1 기준 50.6°C) | 적용 불가(참고만) | 조건 모델 간 용매 일치(i-PrOH), HCl 보조 가능성은 반응 관행에 부합, 산·염기 선택에 따라 부반응 검토 필요 |
| 2 | Williamson O-알킬화(에터 형성) | DMF, K2CO3 (TBAI 옵션, ASKCOS top-1) | 약 87°C 부근 (ASKCOS top-1 기준 87.1°C) | 적용 불가(참고만) | DMF/K2CO3 1순위 일치, 수분 혼재 조건(top-2) 및 산·염기 혼재 조건(Parrot top-2)은 호환성 검토 후 결정 |

실무적으로는 1단계와 2단계 모두 본 프로젝트에서 수율 수치를 채택할 수 없으므로, 실제 실험 설계 시에는 문헌·선행연구·보조 지표(MOPAC pKa 등)와 실험적 최적화가 필요하다.

## 6장. 가산점 심화 분석

### 6.1 EPI Suite 물성 및 반응 상태 분석

EPI Suite 결과는 https://episuite.dev/api 에 CAS 또는 SMILES를 제출하여 얻었다. 데이터 유형(EXPERIMENTAL, EVIDENCE, ESTIMATED)을 명시적으로 구분했고, 가능한 경우 EVIDENCE를 우선했다. 아래 표에 각 화합물의 MP/BP 데이터와 운전 온도 대비 예상 상태를 정리한다. episuite_summary.json에서 추출했다.

| 화합물 | CAS/조회방식 | 융점(EVIDENCE) | 융점(ESTIMATED) | 끓는점(EVIDENCE) | 끓는점(ESTIMATED) | 운전 온도 | 예상 상태 |
| -------- | ------------ | --------------- | ---------------- | ----------------- | ------------------ | ---------- | ---------- |
| 게피티닙 | CAS 184475-35-2, SMILES 제출 | 없음 | 238.70°C | 없음 | 555.87°C | (생성물) | MP추정 238.70°C, 실온 고체 |
| 중간체 페놀 | CAS 184475-71-6, SMILES 제출 | 없음 | 194.20°C | 없음 | 460.60°C | 2단계 약 87°C | MP추정 194.20°C > 87°C → 고체 |
| 3-클로로-4-플루오로아닐린 | CAS 367-21-5, CAS 제출 | 45.5°C | 35.37°C | 227.5°C | 231.13°C | 1단계 약 50°C | MP EVIDENCE 45.5°C < 50°C → 용융, 액체 상태 |
| 4-클로로-7-메톡시퀴나졸린-6-올 (반응물 2) | SMILES 제출 (COc1cc2ncnc(Cl)c2cc1O), 반환 SMILES 일치 | 없음 | 137.86°C | 없음 | 357.43°C | 1단계 약 50°C | MP추정 137.86°C > 50°C → 고체 |
| 4-(3-클로로프로필)모폴린 (반응물 3) | CAS 7357-67-7, SMILES 제출 | 없음 | 31.44°C | 없음 | 241.13°C | 2단계 약 87°C | MP추정 31.44°C < 87°C → 액체 |

반응물 2(4-클로로-7-메톡시퀴나졸린-6-올)는 EPI Suite에 SMILES `COc1cc2ncnc(Cl)c2cc1O`로 제출했고, 반환된 SMILES와 분자식이 제출된 구조와 일치한다. CAS 574745-97-4는 참고 번호이며, 조회는 CAS가 아닌 SMILES 모드로 수행되었다(episuite_summary.json mode=submit_smiles).

운전 온도 대비 상태 판정을 정리하면 다음과 같다.

- 1단계(약 50°C): 3-클로로-4-플루오로아닐린은 MP EVIDENCE 45.5°C로 운전 온도보다 낮아 액체 상태(용융)로 존재한다. 반응물 2(추정 MP 137.86°C)는 운전 온도보다 높아 고체 상태로 존재하므로 용매 내 용해도·현탁(슬러리) 확인이 필요하다.
- 2단계(약 87°C): 중간체 페놀은 추정 MP 194.20°C가 운전 온도보다 높아 고체 상태로 존재하므로 용매 내 용해도·현탁(슬러리) 확인이 필요하다. 4-(3-클로로프로필)모폴린은 추정 MP 31.44°C가 운전 온도보다 낮아 액체 상태로 존재한다.

3-클로로-4-플루오로아닐린은 EVIDENCE와 ESTIMATED 값을 함께 병기했으며, 게피티닙·중간체 페놀·반응물 2·반응물 3은 ESTIMATED 값만 존재하므로 위 상 판정은 실험 전 참고용 판정으로 해석한다.

### 6.2 MOPAC 양자화학 분석

게피티닙 페놀 중간체에 대해 RDKit ETKDGv3/MMFF94 3D 좌표, MOPAC v23.2.5 PM6 계산을 수행했다. 계산 환경은 mopac-23.2.5-mac이며, CHARGES 및 PM6 pKa(CHARGE=0)를 요청했다. 결과는 모두 원본 출력 파일에서 인용한다. intermediate_pka.out의 PM6 섹션에서 확인했다.

- 종료 상태: JOB ENDED NORMALLY
- PM6 pKa (분자 내 유일한 hydroxyl 수소 1개(Atom 33, 6번 페놀성 O–H)에 대해 계산된 값): 8.225
- 최종 생성열: -51.88054 kcal/mol (-217.06819 kJ/mol)
- HOMO/LUMO 에너지(eV): -8.789 / -1.128
- 분자량(계산): 319.7222
- 점군: C1

intermediate_pka.out의 PM6 pKa 섹션 원문은 다음과 같다.

```
       GEOMETRY OPTIMISED USING EIGENVECTOR FOLLOWING (EF).
       SCF FIELD WAS ACHIEVED

                     PM6 CALCULATION

            FINAL HEAT OF FORMATION =        -51.88054 KCAL/MOL

                            pKa for hydroxyl hydrogens

                        Sorted by pKa       Sorted by atom
                        Atom      pKa       Atom      pKa
                          33      8.225       33      8.225
```

.out 원문의 PM6 pKa 항목 제목이 "pKa for hydroxyl hydrogens"이고 계산 대상 행이 Atom 33, pKa=8.225 하나뿐이므로, 이 계산은 분자 내 유일한 hydroxyl 수소 1개(Atom 33, 6번 페놀성 O–H)를 대상으로 계산된 값이다. Atom 33의 O–H는 6번 위치의 페놀성 산소인 Atom 22(O)에 결합한 수소이며, pKa=8.225는 그 6번 페놀성 O–H에 해당한다.

PM6 pKa=8.225는 계산된 값이며 실험 측정값이 아님을 명확히 구분한다. 페놀성 O–H의 산성도가 중간 정도(pKa 약 8.2)임을 시사하므로, 2단계 염기 선택(K2CO3 등, HCO3-의 pKa 약 10.3)과 화학적으로 연계된다. 즉 약염기 K2CO3로도 페놀성 O–H의 상당 부분을 탈양성자화할 수 있는 범위이며, Williamson O-알킬화에서 페녹사이드(phenoxide) 친핵체 생성이 타당함을 뒷받침한다. 다만 이 값은 PM6 근사이므로 절대적 실험 예측으로 사용하지 않는다.

### 6.3 3D 입체 접근성 분석

중간체 페놀의 3D SDF가 준비되어 있으며, CPK 캡처 이미지(intermediate_phenol_cpk.png)와 스틱 이미지(intermediate_phenol_stick.png)를 아래에 제시한다. 또한 반응물 3(4-(3-클로로프로필)모폴린)의 CPK 캡처 이미지(reactant3_morpholine_cpk.png), 반응물 2(4-클로로-7-메톡시퀴나졸린-6-올)의 CPK 캡처 이미지(reactant2_quinazoline_cpk.png)도 함께 제시한다. 이미지에서 페놀성 O-H 부위는 분자 외곽에 노출되어 있어, 2단계 Williamson 에터화에서 염기에 의한 탈양성자화 및 알킬화 친핵체 접근이 구조적으로 가능한 배치임을 시각적으로 확인할 수 있다. 산출되지 않은 원자 간 거리·좌표·주변 원자 수는 임의로 기재하지 않는다.

![중간체 페놀 CPK](figures/intermediate_phenol_cpk.png)
![중간체 페놀 스틱](figures/intermediate_phenol_stick.png)
![반응물 3 (4-(3-클로로프로필)모폴린) CPK](figures/reactant3_morpholine_cpk.png)
![반응물 2 (4-클로로-7-메톡시퀴나졸린-6-올) CPK](figures/reactant2_quinazoline_cpk.png)

반응물 2(4-클로로-7-메톡시퀴나졸린-6-올) CPK 이미지에서는 1단계 SNAr 반응의 친전자 자리인 4번 아릴 클로라이드(4-Cl) 부위가 평면 퀴나졸린 고리 면 위아래로 뚜렷한 입체 장애 없이 열려 있어 아닐린 친핵체 접근이 가능한 구조임을 시각적으로 확인할 수 있다.

### 6.4 하네스별 결과 비교 분석

동일 SKILL.md(`ai-synthesis-evidence-report`)와 `runs/gefitinib/` 원본 데이터를 사용해 OpenCode(Solar Pro 4)와 Codex CLI 두 하네스에서 최종 보고서를 생성해 비교했다. 아래 표의 OpenCode 8쪽 / Codex 5쪽은 **SKILL.md 보강 및 추가 분석 반영 전, 동일 SKILL.md를 각 하네스에서 실행해 얻은 기준본**의 분량 비교이며, 본 최종 제출본은 SKILL.md 보강 및 1단계 팩트체크 결과를 반영해 Solar Pro 4로 처음부터 전체 재생성한 결과다. harness_comparison.md에서 추출했다.

| 항목 | OpenCode (Solar Pro 4) 기준본 | Codex CLI 기준본 |
|------|------------------------|------------------|
| PDF 페이지 수 | 8쪽 | 5쪽 |
| 추출 총 글자 수 | 12,973자 | 7,302자 |
| 추출 총 줄 수 | 543줄 | 272줄 |
| 본문 Markdown 분량(보고용 기준) | 309줄 | 129줄 |
| 첫 H1 제목 | 게피티닙 AI 유기합성 최종 보고서 | 게피티닙 AI 합성 경로·조건 평가 보고서 |

핵심 수치 및 실패 기록의 충실도는 다음과 같다.

| 항목 | OpenCode 기준본 | Codex CLI 기준본 |
|------|----------|-----------|
| AiZynthFinder top state score | 0.9940 | 0.9940 |
| SynthEx 실행 상태 | failed | 실패 |
| SynthEx 실패 범주 | ValueError (change_bond_order, 원자 8·4 사이 결합 없음) | ValueError (원자 8과 4 사이 결합이 없는데 결합차수 변경 시도) |
| SynthEx exit_code | 2 | 2 |
| 1단계 1순위 용매 | 아이소프로판올(i-PrOH) | 아이소프로판올 |
| 2단계 1순위 용매 | DMF | DMF |
| 2단계 1순위 염기 | K2CO3 | K2CO3 |
| Yield-BERT 대조군 MAE | 4.86%p | 4.86%p |
| DRFP + XGBoost 대조군 MAE | 1.65%p | 1.65%p |
| MOPAC PM6 pKa | 8.225 | 8.225 |
| EPI Suite EVIDENCE/ESTIMATED 병기 | 별도 열로 병기 | 셀 안에서 병기 |

두 하네스 간 주요 차이는 다음과 같다.

- 실행 조건 및 모델 차이: OpenCode 기준본은 Solar Pro 4로 실행했고, Codex CLI 기준본은 Codex 계정 기본 모델로 실행했다. 따라서 분량·표 크기·서술 밀도 차이에는 하네스 동작 차이와 사용된 LLM 모델 차이가 함께 반영된다.
- 화면·서식과 화학 명칭 차이: OpenCode 기준본 1장은 게피티닙 측쇄를 잘못 "3-클로로-N-모폴릴프로필 에터 사슬"로 서술했으나, Codex 기준본은 "3-모폴리노프로폭시기"로 서술해 구조적으로 정확했다. 본 최종본은 SKILL.md 보강 및 재생성으로 1장 측쇄 명칭을 정정해 "3-모폴리노프로폭시기"로 통일했다.
- 표 크기: OpenCode 기준본은 3장 조건 비교표에 ASKCOS·Parrot 각 후보의 보조 시약(TBAI, 물, HCl 등)을 행별로 모두 표기했고, 4장 수율 대조군 6행 표, 8장 재현성 5열 표를 유지했다. Codex 기준본은 1순위 두 모델만 열로 비교하고 대조군 6행 표는 넣지 않았으며, 8장은 3열 표로 축약했다. SKILL.md 규칙 의도 측면에서는 OpenCode 기준본이 보조 시약 전체 표기·대조군 행 표 유지 취지에 더 부합한다.

## 7장. AI 모델 성능 평가 및 한계점 종합

### 7.1 AI 모델별 성능 평가 및 한계

- AiZynthFinder: 2단계 경로를 성공적으로 해결했으며, top state score 0.9940, 출발물질 3종 모두 ZINC stock에 존재. 단, ZINC stock 존재는 실험적 실현성·수율을 보장하지 않는다. 또한 알려진 문헌 경로는 6-OH를 아세틸기 등으로 보호한 뒤 4-클로로퀴나졸린과 아닐린을 커플링하고 탈보호 후 알킬화하는 방식인 반면, 모델 경로는 유리 페놀 상태의 4-Cl 퀴나졸린을 직접 반응시켜 자기반응·O-아릴화 등 부반응 위험이 존재한다. 실제로 AiZynthFinder의 대안 경로 중 Route #2(3단계, score 0.9866)가 6-아세톡시(-OAc) 보호 퀴나졸리논의 커플링·탈보호 후 O-알킬화를 거치는 보호기 경로를 제시했으나, 최단 단계·최고 점수 기준에서는 무보호 2단계 경로인 Route #1(score 0.9940)이 1순위로 선정되었다. 반대로 1단계 i-PrOH(약 50°C) 및 2단계 K2CO3/DMF(약 87°C) 조건은 문헌에서 흔히 쓰이는 SNAr 및 Williamson O-알킬화 용매·염기·온도 관행과 유사하므로, 조건 모델의 타당성은 이러한 관행과의 정합성으로 뒷받침된다.
- SynthEx: 전략 생성까지는 성공했으나, LLM이 실제 표적과 다른 피리도피리미딘계 스캐폴드를 제안하는 화학 환각이 발생했고 Route Builder에서 그래프 편집 오류(exit_code=2)로 실패했다. 완성된 경로를 임의로 생성하지 않았다.
- ASKCOS v2 FP: 두 단계 모두 조건을 제시했고, 온도는 Kelvin → °C 변환을 명시했다. Parrot과 달리 온도를 예측한다. 모델 점수는 수율이 아니다. 다만 2단계 2순위 후보에 극성 비양성자성 용매(DMF)와 물(H2O)이 함께 제시되어 O-알킬화 시 가수분해·부반응 위험을 배제할 수 없는 한계가 확인됐다.
- Parrot: 용매/시약 예측은 수행했으나, USPTO 추론 설정(use_temperature: false)으로 온도를 예측하지 않는다. 또한 2단계 2순위 후보에 염화수소(HCl)와 탄산칼륨(K2CO3)을 함께 제시하는 등 산·염기 혼재로 인한 중화·염 형성 가능성을 거르지 못하는 화학적 비호환 한계가 확인됐다.
- 수율 모델: 두 모델 모두 Buchwald-Hartwig Pd-촉매 HTE 도메인 기준으로 학습되었으며, 본 표적 반응(SNAr, 에터화)은 도메인 밖이므로 참고용·적용 범위 밖으로 표기했다. 실제로 1단계 참조 추론값이 Yield-BERT 13.24%와 DRFP+XGBoost 60.75%로 약 47.5%p나 크게 갈리며, 이는 학습 도메인 밖 반응에서 수율 예측값을 신뢰할 수 없음을 보여 주는 직접적 증거다. DRFP+XGBoost는 원본 학습 분할 문서화가 불충분해 MAE 1.65%p(전체 홀드아웃 MAE 2.01%p)를 과신하지 않는다.

### 7.2 시행착오 및 개선 이력

파이프라인 구축·검증 과정에서 실제 로그·기록에 근거한 핵심 시행착오와 개선 이력을 아래에 요약한다.

| 항목 | 문제/우려 사항 | 개선·해결 |
|------|---------------|-----------|
| 1단계 SNAr 도메인 재판정 | 초기 검토에서 1단계를 Buchwald-Hartwig C–N 커플링으로 분류해 수율 적용 후보로 볼 여지가 있었으나, 반응 메커니즘을 재확인한 결과 촉매 없는/산 매개 SNAr에 해당함을 확인함 | 1단계를 수율 도메인 밖(미채택)으로 판정하고 참고용·적용 범위 밖(수율 미채택)으로 표기 |
| SynthEx 환각·실패 보존 | SynthEx가 퀴나졸린과 다른 피리도[2,3-d]피리미딘계 스캐폴드를 제안하고 Route Builder에서 ValueError(exit_code=2) 발생 | 전략을 화학 검토한 결과 실제 표적 스캐폴드와 불일치를 확인해 화학 환각으로 기록, Route Builder 오류 메시지와 exit_code를 원본 그대로 보존하고 완성 경로를 임의 생성하지 않음 |
| 보고서 생성 오류 및 SKILL 개선 | 초기 렌더링에서 SMILES 오역(측쇄 명칭에 Cl 잔류), 바닥글 제목 하드코딩, 이탈기 명칭 오기, Codex 읽기 전용·파일 격리 문제로 인한 생성 오류가 발생함 | SKILL.md에 최종 생성물 SMILES 일치 규칙, 인라인 기호 제거 규칙, 바닥글 자동 추출 규칙, 생략 표현 금지 규칙, 본문 파일 경로 최소화, 지시문 어투 금지, 수동 3D 가산점 명시 규칙을 보강하고 렌더러에서 첫 H1 제목을 바닥글로 자동 사용하도록 개선해 해결. 본 최종본은 해당 보강 후 처음부터 전체 재생성한 결과이며, 수동 편집이 아니라 SKILL.md 보강·재생성으로 오류를 해결함 |
| macOS ARM64 환경 설정 | XGBoost libomp, SimpleTransformers 추론, EPI Suite API 등 ARM64/macOS 환경에서 빌드·추론 관련 문제가 발생함 | Apple Silicon용 OpenMP 라이브러리 연결, conda 환경 구성, EPI Suite API 엔드포인트 호출 방식 등을 조정해 각 도구의 실행·추론·API 쿼리를 완료 |

## 8장. 재현성 정보 (사용한 모델과 저장소)

아래는 5열 요약 표이며, 실행 상태만 기재하고 파일 경로 목록은 부록에 모은다.

| 역할 | 모델 | 저장소 | 버전·설정 | 실행 |
|------|------|------|-----------|------|
| 합성 경로(템플릿 기반) | AiZynthFinder | https://github.com/MolecularAI/aizynthfinder | USPTO 정책, 2단계 해결, top score 0.9940 | 성공 |
| 합성 경로(LLM 에이전트) | SynthEx (submission) | https://github.com/schwallergroup/synthex/tree/submission | strategies 생성 후 Route Builder ValueError | 실패(exit_code=2) |
| 합성 조건(온도 포함) | ASKCOS v2 context_recommender | https://gitlab.com/mlpds_mit/askcosv2/context_recommender | v2 FP, Kelvin→°C 변환, 온도 예측 | 성공 |
| 합성 조건(시퀀스 기반) | Parrot | https://github.com/wangxr0526/Parrot | USPTO enhance checkpoint, use_temperature=false | 성공 |
| 수율(트랜스포머 회귀) | Yield-BERT (rxn_yields) | https://github.com/rxn4chemistry/rxn_yields | FullCV_01 체크포인트, z-score 역변환, 전체 홀드아웃 MAE 4.21%p, 대조군 MAE 4.86%p | 참고용(적용 범위 밖) |
| 수율(반응 지문+회귀) | DRFP + XGBoost | https://github.com/reymond-group/drfp | 2048비트, r=3, rings on, 전체 홀드아웃 MAE 2.01%p, 대조군 MAE 1.65%p | 참고용(적용 범위 밖) |

## 부록 (Appendix)

### A. 원본 데이터 파일 목록

runs/gefitinib/ 아래 주요 파일의 상대 경로 목록은 부록 A에 일원화했으며, 본문에는 파일 경로를 직접 기재하지 않는다.

- target.smi
- aizynthfinder/config-course.yml
- aizynthfinder/routes.json
- aizynthfinder/stats.json
- aizynthfinder/run.log
- synthex/run1/manifest.json
- synthex/run1/strategies.json
- synthex/run1/execution.log
- synthex/run1/exit_code.txt
- results/route_reactions.json
- results/askcos_raw.json
- results/parrot_raw.csv
- results/parrot_execution.log
- results/yieldbert_route_results.json
- results/drfp_route_results.json
- results/environment_status.json
- results/harness_comparison.md
- results/yieldbert_full_holdout_validation.json
- results/drfp_full_holdout_validation.json
- scripts/regenerate_gefitinib_components.py
- bonus/episuite_summary.json
- bonus/mopac/intermediate_pka.mop
- bonus/mopac/intermediate_pka.out
- bonus/mopac/intermediate_charges.mop
- bonus/mopac/intermediate_charges.out
- bonus/gefitinib_target_2d.png
- bonus/gefitinib_components_2d.png
- bonus/forward_reaction_scheme.png
- bonus/gefitinib_target_3d.sdf
- bonus/intermediate_phenol_3d.sdf
- bonus/reactant1_aniline_3d.sdf
- bonus/reactant2_quinazoline_3d.sdf
- bonus/reactant3_morpholine_3d.sdf
- bonus/intermediate_phenol_cpk.png
- bonus/intermediate_phenol_stick.png
- bonus/reactant3_morpholine_cpk.png
- bonus/reactant2_quinazoline_cpk.png

### B. 환경·패키지 요약

runs/gefitinib/results/environment_status.json에 기록된 환경 정보는 다음과 같다.

- aizynth-course: Python 3.10.22, RDKit 2023.09.6, AiZynthFinder 4.4.1, XGBoost 3.2.0
- parrot-cpu: Python 3.9.23, RDKit 2025.03.5, PyTorch 1.13.1, Transformers 4.18.0
- synthex: Python 3.11.18, RDKit 2023.09.6

### C. 모델 실행 상태 요약

- AiZynthFinder: 성공 (7 solved routes; Route #1, 2 steps, state score 0.9940)
- SynthEx: 부분적/실패 (strategies 생성; Route Builder step 1 ValueError, exit_code=2)
- ASKCOS v2 FP: 성공 (Docker askcos-context-recommender:1.0-cpu-arm64)
- Parrot: 성공 (parrot-cpu, USPTO enhance checkpoint)
- Yield-BERT: 도메인 밖 참조 (BH FullCV_01 홀드아웃 대조군 MAE 4.86%p; 전체 홀드아웃 MAE 4.21%p; 게피티닙 참조만, 미채택)
- DRFP + XGBoost: 도메인 밖 참조 (BH FullCV_01 홀드아웃 대조군 MAE 1.65%p; 전체 홀드아웃 MAE 2.01%p; 게피티닙 참조만, 미채택. 원본 학습 분할 문서화 불충분해 MAE 과신 금지)

### D. 보너스 실행 상태 요약

- EPI Suite: 성공 (5개 화합물 JSON 저장, https://episuite.dev/api. 반응물 2는 SMILES 제출·반환 구조 일치 확인, 반응물 3은 "4-(3-클로로프로필)모폴린"으로 명칭 통일)
- MOPAC: 성공 (mopac-23.2.5-mac, CHARGES & PM6 pKa=8.225, pKa 수소는 Atom 33·6번 위치 페놀성 O–H; JOB ENDED NORMALLY)
- RDKit 2D/3D: 성공 (3종 PNG + 5종 3D SDF 저장. gefitinib_components_2d.png 및 forward_reaction_scheme.png는 가독성 개선을 위해 해상도 확대 재생성 후 report/figures/에도 반영)
- Discovery Studio 3D CPK: 수행 완료 (반응물 2(4-클로로-7-메톡시퀴나졸린-6-올) CPK, 중간체 페놀 CPK·스틱, 반응물 3(4-(3-클로로프로필)모폴린) CPK 총 4종 이미지 존재 및 report에 삽입됨). Discovery Studio Visualizer 3D 캡처는 자동 스킬 파이프라인 범위 밖의 수동 가산점 분석 단계다.
