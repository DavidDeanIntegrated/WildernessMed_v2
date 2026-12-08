---
id: altitude-ams
title: Acute Mountain Sickness, HACE, and Altitude Illness
domain: altitude
created: '2026-09-04'
last_updated: '2026-09-05'
evidence_through: '2026-08-28'
status: published
sources:
- wms-altitude-2024-fulltext
- doi-10-1016-j-wem-2023-05-013
- doi-10-1016-j-wem-2019-04-006
- doi-10-1016-j-wem-2014-06-017
- doi-10-1016-j-wem-2010-03-002
- doi-10-1111-j-1708-8305-2012-00629-x
- doi-10-1016-j-ijcard-2014-03-019
- doi-10-1093-jtm-taaf044
- doi-10-1089-ham-2022-0037
- doi-10-1177-10806032241281230
- doi-10-1371-journal-pone-0305651
- doi-10-1016-j-wem-2019-10-003
- doi-10-1007-978-1-4615-4711-2-2
- doi-10-1007-978-1-4757-3401-0-8
- doi-10-1152-ajplung-00292-2022
- doi-10-1016-j-resp-2005-10-007
- doi-10-1016-s0140-6736-03-13591-x
- doi-10-1089-1527029041352054
- doi-10-1007-s11916-013-0383-2
- doi-10-1249-jsr-0b013e3182563e7a
- doi-10-1580-1080-6032-2006-17-215-amsiof-2-0-co-2
- doi-10-1186-s13063-019-3681-0
- doi-10-1152-japplphysiol-01393-2010
- doi-10-1016-j-ahj-2024-08-001
- doi-10-1007-s00210-022-02228-0
- doi-10-1016-j-prp-2025-156080
- doi-10-1152-japplphysiol-00443-2015
- doi-10-1152-japplphysiol-01572-2005
- doi-10-1152-japplphysiol-00391-2011
- doi-10-3390-antiox15010036
- pmid-31651350
- web-8e8da8f21746
- web-8f55fb536714
- web-957b83023b8c
- doi-10-1016-j-chest-2016-09-001
- doi-10-1038-s41569-023-00924-9
- web-45e9b54d503d
- web-c370ae288aea
- doi-10-1152-japplphysiol-00824-2019
- web-23034b4f1c6a
- web-84edede531e0
- web-9500ec65ccd5
- web-c052a10e9611
- web-f2fb51c1dbcb
- doi-10-1089-ham-2022-0043
- doi-10-1007-978-1-4757-3401-0-22
- doi-10-1016-s0034-5687-00-00130-4
- doi-10-3389-fphys-2020-00756
- pmid-14849
- pmid-4815077
- web-99eb2c186605
- web-fe2b6e5c4045
- doi-10-1186-s12916-023-03209-7
- pmid-22943270
- web-17068ea51da5
- web-dbcc02a26191
- web-f4a3d3fdca6c
- doi-10-1007-978-3-642-38664-0-10
- web-33851e3f8fef
- web-aef44a40a323
- web-ef91a26315e1
- spl-4813b9dd-5f58-44bb-ad64-cdb331828080
- doi-10-1016-j-vph-2005-10-005
- doi-10-1016-j-yjmcc-2009-07-008
- doi-10-1152-ajplung-1998-275-2-l269
- doi-10-33549-physiolres-932189
- web-3e5316e0afaa
related:
- altitude-hape
verification:
  automated: true
  verdict: pass
  sha256: 8e6433ab140685f65f19bedbcc2c8650ebe99d7334fd971c4d25810eab63c834
  raw_verdict: pass
  raw_sha256: 8e6433ab140685f65f19bedbcc2c8650ebe99d7334fd971c4d25810eab63c834
  verified_on: '2026-09-05'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: AMS
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: After ascent, headache is the cardinal symptom; associated symptoms include
        anorexia or nausea, fatigue, and light-headedness or dizziness; examination
        and laboratory findings are not characteristic.
      claim_ids:
      - C13
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    immediate_actions:
    - text: Mild–moderate AMS may remain at the current elevation under close observation,
        but should not ascend; descend if symptoms worsen or fail to improve with
        appropriate care.
      claim_ids:
      - C24
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: For mild to moderate AMS under close observation.
    - text: For severe AMS, use a portable hyperbaric chamber when descent is infeasible
        or delayed and supplemental oxygen is unavailable; it must not delay descent.
      claim_ids:
      - C20
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    medications:
    - drug: acetazolamide
      role_claim_ids: []
      regimens:
      - numeric_claim_id: N31
        indication: AMS treatment
        population: Adults with AMS
        dose: 250 mg
        route: oral
        frequency: every 12 h
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
      - numeric_claim_id: N32
        indication: AMS treatment
        population: Children with AMS
        dose: 2.5 mg/kg per dose; maximum 250 mg per dose
        route: oral
        frequency: every 12 h
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
    - drug: dexamethasone
      role_claim_ids: []
      regimens:
      - numeric_claim_id: N33
        indication: AMS treatment
        population: Adults with AMS
        dose: 4 mg
        route: oral, intravenous, or intramuscular
        frequency: every 6 h
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
      - numeric_claim_id: N35
        indication: AMS/HACE treatment
        population: Children with AMS or HACE
        dose: 0.15 mg/kg per dose; maximum 4 mg per dose
        route: oral, intravenous, or intramuscular
        frequency: every 6 h
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
    evacuation_criteria:
    - text: Severe AMS warrants descent.
      claim_ids:
      - C18
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: For severe AMS; a person with HACE should not descend alone.
    treatment_targets:
    - text: If oxygen is used, titrate to SpO₂ >90% or symptom relief.
      claim_ids:
      - N29
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    contraindications:
    - text: Acetazolamide is contraindicated in hypersensitivity to it or its components,
        low sodium or potassium, marked kidney or liver dysfunction, adrenal insufficiency,
        hyperchloremic acidosis, or cirrhosis.
      claim_ids:
      - gap-what-authoritative-current-prescribing-guidance-5
      source_ids:
      - spl-4813b9dd-5f58-44bb-ad64-cdb331828080
      display_source_ids: []
    warnings:
    - text: Acetazolamide and dexamethasone are generally unnecessary for mild AMS
        and may be useful in moderate-to-severe AMS.
      claim_ids:
      - C47
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: For treatment of AMS.
    - text: Avoid acetazolamide after prior anaphylaxis or Stevens–Johnson syndrome
        from a sulfonamide.
      claim_ids:
      - gap-what-authoritative-current-prescribing-guidance-3
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
  - id: E02
    label: HACE
    kind: syndrome
    urgency: emergency
    urgency_claim_ids:
    - C25
    diagnostic_clues:
    - text: Ataxia or altered mentation after altitude exposure; ataxia is often earliest,
        while focal deficits suggest another diagnosis.
      claim_ids:
      - C15
      source_ids:
      - wms-altitude-2024-fulltext
      - doi-10-1089-1527029041352054
      display_source_ids: []
    immediate_actions:
    - text: Suspected HACE in a remote setting warrants immediate descent; if descent
        is infeasible, use oxygen or portable hyperbaric therapy and start dexamethasone.
      claim_ids:
      - C25
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    - text: When available, ongoing supplemental oxygen can be used while awaiting
        descent or when descent is impractical.
      claim_ids:
      - C19
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    - text: Dexamethasone should be considered for AMS and administered for HACE.
      claim_ids:
      - C22
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: Further ascent should be delayed until asymptomatic without dexamethasone
        because it does not facilitate acclimatization.
    - text: Use a portable hyperbaric chamber for severe AMS or HACE when descent
        is infeasible or delayed and oxygen is unavailable; it must not delay descent.
      claim_ids:
      - C20
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    medications:
    - drug: dexamethasone
      role_claim_ids: []
      regimens:
      - numeric_claim_id: N34
        indication: HACE treatment
        population: Adults with HACE
        dose: 8 mg once, followed by 4 mg
        route: oral, intravenous, or intramuscular
        frequency: once, then every 6 h
        qualifier: Continue until symptoms resolve.
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
      - numeric_claim_id: N35
        indication: AMS/HACE treatment
        population: Children with AMS or HACE
        dose: 0.15 mg/kg per dose; maximum 4 mg per dose
        route: oral, intravenous, or intramuscular
        frequency: every 6 h
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
    evacuation_criteria:
    - text: Suspected HACE in a remote setting warrants immediate descent.
      claim_ids:
      - C25
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    treatment_targets:
    - text: Titrate oxygen to SpO₂ >90% or symptom relief.
      claim_ids:
      - N29
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    contraindications: []
    warnings:
    - text: A person with HACE should not descend alone.
      claim_ids:
      - C18
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: During descent for HACE.
    - text: Avoid reascent for the remainder of the same trip or expedition after
        HACE.
      claim_ids:
      - C48
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: Even after HACE symptoms resolve.
  - id: E03
    label: HAPE
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: After ascent, disproportionate exertional dyspnea with cough, fatigue,
        or weakness; later resting dyspnea, cyanosis, or pink frothy sputum.
      claim_ids:
      - C31
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    - text: Pulse oximetry showing hypoxemia out of proportion to elevation can support
        HAPE diagnosis.
      claim_ids:
      - C32
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: Interpret readings with high-altitude measurement limitations in
        mind.
    immediate_actions:
    - text: Initiate descent and minimize exertion during evacuation.
      claim_ids:
      - C33
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    - text: Give oxygen while awaiting descent, when descent is infeasible, and during
        descent in severely ill patients.
      claim_ids:
      - C34
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    - text: Portable hyperbaric therapy may be used if descent is infeasible or delayed
        or oxygen is unavailable; it must not delay feasible descent.
      claim_ids:
      - C35
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    medications:
    - drug: nifedipine extended release
      role: alternative
      role_claim_ids:
      - C36
      regimens:
      - numeric_claim_id: N50
        indication: HAPE treatment
        population: Adults with HAPE when descent and oxygen or hyperbaric therapy
          are unavailable
        dose: 30 mg
        route: oral
        frequency: every 12 h
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
      - numeric_claim_id: N51
        indication: HAPE treatment
        population: Adults with HAPE when descent and oxygen or hyperbaric therapy
          are unavailable
        dose: 20 mg
        route: oral
        frequency: every 8 h
        qualifier: Alternative regimen.
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
    evacuation_criteria:
    - text: Descend at least 1000 m or until symptoms resolve.
      claim_ids:
      - N48
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    - text: Worsening symptoms or saturation while receiving oxygen warrants hospital
        care or descent.
      claim_ids:
      - N53
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: For selected clinically improving patients receiving ongoing oxygen
        with adequate support and lodging.
    treatment_targets:
    - text: Titrate oxygen to SpO₂ >90% or symptom relief.
      claim_ids:
      - N49
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    contraindications: []
    warnings:
    - text: Use tadalafil or sildenafil only if descent is impossible or delayed,
        oxygen or hyperbaric therapy is inaccessible, and nifedipine unavailable;
        avoid combining them with nifedipine.
      claim_ids:
      - C37
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: Because combining a phosphodiesterase inhibitor with nifedipine carries
        a hypotension risk.
    - text: Do not use diuretics or acetazolamide for HAPE; evidence is insufficient
        for beta-agonists or dexamethasone as isolated treatment.
      claim_ids:
      - C39
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    - text: Consider ascent or reascent only after symptoms completely resolve and
        oxygenation is stable at rest and with mild exercise.
      claim_ids:
      - C49
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: Only while off supplemental oxygen and/or vasodilator therapy.
published: '2026-09-05'
---

## 30-Second Field Summary

- **AMS:** illness after recent ascent; headache is cardinal, with anorexia/nausea, fatigue, and light-headedness or dizziness. Stop ascent. Mild–moderate illness may remain at the same elevation under close observation; descend if symptoms worsen or fail to improve despite appropriate care. Acetazolamide and dexamethasone are generally unnecessary for mild AMS and are mainly useful in moderate-to-severe disease. [@wms-altitude-2024-fulltext]
- **HACE:** ataxia or altered mentation is an emergency. Start immediate descent and administer dexamethasone; use oxygen when available while descent is being arranged or when descent is not practical; the patient must not descend alone. Avoid reascent during the same trip even after symptoms resolve because no supporting data or case reports exist. [@wms-altitude-2024-fulltext]
- **HAPE:** after ascent, suspect HAPE in the characteristic clinical context when disproportionate exertional dyspnea occurs with a compatible pattern that may include nonproductive cough, fatigue, or weakness and can progress to marked hypoxemia, resting dyspnea, cyanosis, or pink frothy sputum. Start oxygen and descent, minimizing exertion. Consider ascent or reascent only after the reascent criteria under **Management → HAPE** are met. [@wms-altitude-2024-fulltext]
- Target oxygen to **SpO₂ >90% or symptom relief**. Portable hyperbaric therapy is a temporary substitute when its guideline criteria are met; it must not delay feasible descent. [@wms-altitude-2024-fulltext]

## Why It Matters

Acute altitude illness comprises three clinically overlapping but physiologically distinct syndromes. AMS is common and usually reversible. HACE is an encephalopathy characterized by ataxia and altered mentation. HAPE is noncardiogenic pulmonary edema driven chiefly by excessive hypoxic pulmonary hypertension. HACE and HAPE can progress rapidly and become fatal when their early manifestations are mistaken for fatigue, dehydration, infection, or poor conditioning.

Unacclimatized travelers are generally at risk of acute altitude illness above **2500 m**, although susceptible people may develop AMS or, in rare circumstances, HAPE as low as **2000 m**. HACE has been reported near **2500 m** when HAPE is also present. Altitude alone therefore cannot exclude the diagnosis. [@wms-altitude-2024-fulltext]

The field problem is not merely diagnostic. Definitive treatment may lie hundreds of vertical meters away, oxygen is finite, and deterioration can remove a patient’s ability to walk. The clinician must recognize when remaining at elevation is reasonable, when temporizing therapy is appropriate, and when descent is no longer negotiable.

## Epidemiology and Risk Factors

Risk emerges from the interaction between prior susceptibility and the planned exposure: destination elevation, rate of ascent, sleeping elevation, and time available for acclimatization. A prior uneventful trip does not guarantee safety during a faster or higher ascent; conversely, prior AMS does not imply the same risk during a slower or lower itinerary. The WMS uses these clinical and itinerary features rather than a validated predictive test to classify ascent risk. [@wms-altitude-2024-fulltext]

Incidence varies substantially with population and ascent profile. In one prospective adolescent trekking cohort at Philmont Scout Ranch, AMS incidence was **13.7%**; prior AMS, daily headaches, and gastrointestinal problems were associated with greater risk. These observational findings may not generalize to adults or to different ascent profiles. [@doi-10-1177-10806032241281230]

Smoking should not be regarded as protective. A meta-analysis found no significant overall reduction in AMS risk, with substantial heterogeneity, publication bias, and little quantitative information about smoking exposure. [@doi-10-1089-ham-2022-0037]

HAPE recurrence identifies a clinically important susceptible population. The 2024 guideline therefore reserves pharmacologic HAPE prophylaxis primarily for people with a prior history of HAPE, especially repeated episodes. [@wms-altitude-2024-fulltext]

## Pathophysiology

The cerebral pathophysiology of AMS and HACE remains incompletely established. The supplied evidence does not establish a complete causal sequence from hypobaric hypoxia through cerebral hemodynamics, blood–brain barrier dysfunction, edema, symptoms, and encephalopathy. The mechanisms linking AMS to HACE remain incompletely resolved, and direct human imaging and hemodynamic evidence remain limited. The account below therefore joins observed findings to explicitly provisional interpretations from older narrative reviews and small physiologic studies; it should not be read as a proven linear pathway. [@doi-10-1007-978-1-4615-4711-2-2] [@doi-10-1152-japplphysiol-01393-2010]

### From hypobaric hypoxia to acclimatization

Altitude lowers barometric pressure and, with it, inspired oxygen pressure. Ambient air does not become poorer in oxygen with altitude; what falls is barometric pressure, and with it the partial pressure of inspired oxygen. The immediate consequence is arterial hypoxemia. Peripheral chemoreceptor stimulation increases ventilation, improving oxygenation but lowering arterial carbon dioxide and producing respiratory alkalosis. That alkalosis then places a partial brake on further hyperventilation. Early acclimatization is therefore a physiologic compromise: the response that improves oxygenation also restrains itself in part.

With continued altitude exposure, ventilation rises progressively over hours and days while arterial carbon dioxide continues to fall. In humans residing at altitude, renal bicarbonate loss begins early and partly corrects arterial alkalemia. [@web-fe2b6e5c4045] [@doi-10-3389-fphys-2020-00756] Renal bicarbonate loss helps permit further ventilation, but it does not explain the entire response. Human altitude studies show that neither arterial bicarbonate loss nor accelerated cerebrospinal-fluid bicarbonate removal is sufficient by itself to account for progressive ventilatory acclimatization. Increasing peripheral hypoxic sensitivity, altered central gain, and interaction between peripheral and central chemoreflexes remain complementary explanations; the strongest evidence for increased central gain is experimental animal work rather than direct measurement in acclimatizing humans. Which mechanism dominates in acclimatizing humans is unsettled. [@pmid-14849] [@doi-10-1007-978-1-4757-3401-0-22] [@doi-10-1016-s0034-5687-00-00130-4]

### AMS and HACE: a provisional cerebral model

Hypoxemia-associated intracranial vasodilation has been proposed as an early contributor to altitude headache. Within a fixed cranial compartment, an increase in cerebral blood volume could raise pressure when cerebrospinal-fluid reserve and intracranial compliance are limited. This is a useful model, but it has not been established as the cause of AMS. Global cerebral hemodynamics do not explain the syndrome reliably: in a small simulated-altitude crossover study, acetazolamide and dexamethasone reduced symptoms without sharing a common measurable cerebral hemodynamic effect. [@doi-10-1007-s11916-013-0383-2] [@doi-10-1152-japplphysiol-01393-2010]

Older HACE evidence favors predominantly vasogenic edema. In this model, blood–brain barrier disruption allows protein and water to enter extracellular tissue. Mechanical capillary stress, impaired autoregulation, ischemia, neurogenic influences, and permeability mediators have all been proposed as contributors, but the supplied evidence does not establish that sequence as an integrated whole. Later cytotoxic edema is plausible but unproved. [@doi-10-1007-978-1-4615-4711-2-2] [@doi-10-1089-1527029041352054]

Brain-volume expansion can also occur during ascent in people who remain well, so swelling alone does not define AMS. Older observations suggest that people with less cerebrospinal-fluid reserve—a tighter fit between brain and cranium—may become symptomatic after a smaller increase in brain volume. This remains a susceptibility hypothesis rather than a validated clinical measurement. [@doi-10-1007-978-1-4615-4711-2-2]

Clinically, HACE is managed as an extremely severe form of AMS. Whether it is always end-stage AMS or sometimes a partly distinct response remains unresolved. What is established is the phenotype of cerebral failure: ataxia, impaired self-care, altered mentation, and eventually coma. [@wms-altitude-2024-fulltext] [@doi-10-1089-1527029041352054]

### Why acetazolamide facilitates acclimatization

Acetazolamide inhibits carbonic anhydrase. In the proximal renal tubule, that inhibition impairs bicarbonate reabsorption, producing bicarbonate-rich alkaline urine and systemic metabolic acidosis. [@doi-10-1007-s00210-022-02228-0] [@doi-10-1152-japplphysiol-01572-2005] In the traditional physiologic model, this acidosis offsets part of the respiratory alkalosis generated by hyperventilation and is thought to augment the ventilatory response to hypoxia, supporting greater ventilation and arterial oxygenation, although the causal pathway has not been isolated directly in altitude-exposed humans. [@doi-10-1152-japplphysiol-00443-2015] [@doi-10-1152-japplphysiol-01572-2005]

The renal component is well established, but it is not the whole mechanism. Human and animal findings indicate that bicarbonate loss alone cannot explain the drug’s entire effect on AMS. Tissue acid–base effects, carotid-body carbonic-anhydrase inhibition and other ventilatory-control effects, improved sleep, and diuresis may contribute. Additional experimental vascular and cellular mechanisms have also been proposed. No altitude-human study has isolated which of these links actually mediates symptom prevention. [@doi-10-1152-japplphysiol-00443-2015] [@doi-10-1152-japplphysiol-01572-2005]

The clinical distinction is crucial: acetazolamide changes the physiology of acclimatization and is therefore primarily a preventive drug. Treatment evidence for established AMS is limited to one principal study. Its therapeutic role is consequently secondary to descent, oxygen when indicated, and dexamethasone in more serious cerebral illness. [@wms-altitude-2024-fulltext]

### Why dexamethasone suppresses illness without acclimatizing the patient

Dexamethasone engages the glucocorticoid receptor and can repress NF-κB-associated inflammatory signaling while modifying vascular-endothelial responses. This is inferred from general glucocorticoid physiology rather than demonstrated directly in altitude-exposed humans. [@doi-10-3390-antiox15010036] In hypoxia-exposed humans susceptible to AMS, dexamethasone produced circulating biomarker changes compatible with anti-inflammatory or anti-permeability activity, but they do not demonstrate restoration of blood–brain barrier integrity. [@doi-10-1152-japplphysiol-00391-2011]

Protection of endothelial tight junctions and suppression of reactive-oxygen, HIF-, VEGF-, inflammatory, or cerebrospinal-fluid pathways remain proposed altitude mechanisms. No completed altitude-human study has directly shown that dexamethasone restores blood–brain barrier permeability or reduces MRI-defined cerebral edema; a human pilot protocol was created to test those unresolved endpoints. [@pmid-31651350] [@web-8e8da8f21746]

The clinical effect is better established than the mechanism. Dexamethasone effectively prevents and relieves AMS manifestations and is used for HACE. [@wms-altitude-2024-fulltext] It neither removes the hypoxic exposure nor completes ventilatory acclimatization. Symptomatic improvement can therefore mask continued vulnerability, and symptoms may recur after cessation. [@web-8e8da8f21746] [@web-8f55fb536714] After AMS, further ascent is therefore delayed until the patient is asymptomatic without dexamethasone. Following HACE, the guideline states that there are no systematic data or case reports supporting reascent during the same trip and advises that the prudent course is to avoid reascent. [@wms-altitude-2024-fulltext]

### HAPE: pressure, heterogeneity, and capillary leak

Hypoxic pulmonary vasoconstriction is normally regional and useful. Pulmonary arterioles constrict in poorly ventilated lung units, redirecting blood toward better-oxygenated regions. At altitude, however, alveolar hypoxia is diffuse. Diffuse alveolar hypoxia raises overall pulmonary arterial pressure, while the pulmonary vasoconstrictor response remains spatially heterogeneous. Experimentally, the oxygen sensor is intrinsic to pulmonary-artery smooth muscle: hypoxia acts through mitochondrial redox signaling and potassium-channel inhibition to depolarize the cell and admit calcium through voltage-gated channels, producing vasoconstriction. This complete molecular sequence has not been directly demonstrated in altitude-exposed humans. [@doi-10-1016-j-chest-2016-09-001]

In HAPE-susceptible people, the pulmonary vascular response is exaggerated. [@doi-10-1016-j-resp-2005-10-007] Human studies demonstrate spatially heterogeneous pulmonary perfusion, with uneven hypoxic pulmonary vasoconstriction considered a leading explanation for that heterogeneity. [@web-84edede531e0] The leading model is that regions that constrict less receive disproportionate flow and mechanical stress while total pulmonary arterial pressure is already high. [@doi-10-1016-j-resp-2005-10-007] Human catheterization studies at altitude separately show that excessive pulmonary arterial pressure precedes HAPE and that people who develop edema have higher pulmonary microvascular pressure than susceptible people with similarly high pulmonary arterial pressures who remain edema-free. Elevated pulmonary arterial pressure sets the stage, but transmitted regional pulmonary microvascular pressure appears more directly linked to edema formation. That transmitted microvascular pressure is the more proximate demonstrated hemodynamic step. [@web-84edede531e0]

In the prevailing physiologic model, as regional capillary hydrostatic pressure rises, filtration into the interstitium increases until local lymphatic clearance is exceeded and interstitial fluid accumulates. Pressure and stretch may increase permeability through reversible relaxation of endothelial and epithelial contacts or through enhanced transcellular transport. Overt structural rupture and capillary stress failure are also plausible, particularly later in disease, but neither structural rupture nor the proposed reversible permeability pathways have been directly demonstrated in human HAPE. Bronchoalveolar lavage in early HAPE shows protein-rich, hemorrhagic leakage without preceding neutrophilia or major inflammatory-mediator elevation. In classic adult HAPE, inflammation appears more likely to follow barrier injury than to initiate it. [@doi-10-1007-978-1-4757-3401-0-8] [@doi-10-1152-japplphysiol-00824-2019] [@web-84edede531e0]

Exercise increases cardiac output and pulmonary vascular pressures, amplifying stress in regions already being overperfused. For this reason the WMS guideline recommends minimizing exertion during HAPE evacuation. [@wms-altitude-2024-fulltext] Hypoxic pulmonary venoconstriction could also raise pressure downstream from filtering capillaries, but its quantitative role in human HAPE is unproved. Likewise, experimental hypoxia suppresses epithelial sodium transport and fluid clearance, yet impaired alveolar clearance has not been established as the initiating human lesion. [@doi-10-1152-japplphysiol-00824-2019] [@doi-10-1007-978-1-4757-3401-0-8]

### Why oxygen, descent, and pulmonary vasodilators work

Descent increases inspired oxygen pressure by increasing barometric pressure. Supplemental oxygen raises inspired oxygen fraction. A portable hyperbaric chamber raises ambient pressure and thereby simulates descent. All three relieve alveolar hypoxia. In humans at altitude, relief of acute alveolar hypoxia reverses hypoxic pulmonary vasoconstriction and lowers pulmonary vascular resistance and pulmonary arterial pressure. Actual descent maintains the improvement in inspired oxygen pressure; decompression from a portable chamber restores the original hypobaric exposure, making recurrence physiologically plausible. [@doi-10-1038-s41569-023-00924-9] [@web-c370ae288aea] [@doi-10-1016-j-chest-2016-09-001] [@wms-altitude-2024-fulltext]

Reducing pulmonary vascular pressure is also the rationale for HAPE prophylaxis and fallback vasodilator treatment. Nifedipine blocks L-type (Ca_v1.2) calcium channels, reducing calcium entry into vascular smooth muscle and therefore the calcium-dependent contraction that sustains vascular tone; in isolated pulmonary arteries, nifedipine-sensitive calcium influx contributes to vasoconstriction. [@doi-10-1016-j-yjmcc-2009-07-008] [@doi-10-1152-ajplung-1998-275-2-l269] [@web-3e5316e0afaa] That pharmacology is experimental, and extending it to hypoxic pulmonary-pressure reduction in human HAPE is inferential rather than directly demonstrated. Clinically, nifedipine lowers pulmonary arterial pressure and has preventive efficacy in HAPE-susceptible people, although its altitude-treatment evidence is limited and it adds no demonstrated benefit when descent, oxygen, and rest are already effective. [@wms-altitude-2024-fulltext]

Phosphodiesterase-5 inhibitors preserve pulmonary vascular cGMP signaling. Nitric oxide activates soluble guanylate cyclase, generating cGMP; cGMP activates protein kinase G and promotes smooth-muscle relaxation, while PDE-5 normally degrades cGMP. Inhibiting PDE-5 therefore favors pulmonary vasodilation. Human hypoxia studies show that sildenafil lowers pulmonary artery pressure at rest and during exercise without significant average changes in mean arterial pressure, heart rate, oxygen saturation, or exercise cardiac output. Those studies establish the hemodynamic effect, not altitude-human biochemical augmentation of cGMP. [@doi-10-1007-978-3-642-38664-0-10] [@doi-10-1089-ham-2022-0043]

These drugs address pressure, not hypoxia itself. That is why descent and oxygen remain primary and vasodilators occupy restricted fallback roles in treatment.

## Clinical Presentation

### Acute mountain sickness

AMS usually begins within several hours to **3 days** after ascent. Symptoms include headache, anorexia or nausea, fatigue, and light-headedness or dizziness. There are no characteristic examination or laboratory findings. The Lake Louise score and Environmental Symptoms Questionnaire are primarily research case-identification instruments; bedside diagnosis should emphasize the timing of ascent, overall well-being, and functional impairment. [@wms-altitude-2024-fulltext]

The guideline classifies a self-reported Lake Louise score of **3–5** as mild AMS and **6–12** as moderate–severe AMS, but these scores do not replace clinical judgment. [@wms-altitude-2024-fulltext]

### High-altitude cerebral edema

HACE is encephalopathy after altitude exposure. Ataxia is often the earliest finding. Altered mentation, apathy, irritability, profound lassitude, inability to provide self-care, and progression toward coma mark severe disease. Focal neurologic deficits are unusual and should increase concern for another diagnosis. [@wms-altitude-2024-fulltext]

### High-altitude pulmonary edema

Early HAPE features include exertional dyspnea disproportionate to prior altitude experience or to companions at the same elevation, nonproductive cough, fatigue, weakness, and sometimes a gurgling chest sensation. Progression brings dyspnea with mild exertion or at rest, cyanosis, and pink frothy sputum. [@wms-altitude-2024-fulltext]

## Field Assessment

Establish the ascent timeline, sleeping elevations, prior altitude illness, medication use, and trajectory of symptoms. Assess functional impairment rather than relying solely on a symptom score. [@wms-altitude-2024-fulltext]

For suspected HACE, evaluate gait and mentation; heel-to-toe walking can help identify ataxia. Optic-nerve-sheath diameter measured by ultrasound is not reliable for diagnosing AMS or HACE. [@wms-altitude-2024-fulltext]

For suspected HAPE, pulse oximetry may show hypoxemia out of proportion to elevation, but high-altitude measurement pitfalls must be considered. Lung-ultrasound B-lines are sensitive but nonspecific, and no accepted B-line threshold confirms HAPE. [@wms-altitude-2024-fulltext]

In a well-resourced setting, imaging, electrocardiography, and laboratory testing can help exclude alternative neurologic, pulmonary, cardiac, metabolic, infectious, or traumatic disease. These tests are not prerequisites for field treatment when the clinical context is compelling. [@wms-altitude-2024-fulltext]

## Differential Diagnosis

AMS and HACE overlap with dehydration, exhaustion, hypoglycemia, hyponatremia, hypothermia, carbon monoxide poisoning, viral illness, infection, and traumatic brain injury. Focal deficits raise concern for cerebrovascular disease or another focal neurologic process. [@wms-altitude-2024-fulltext]

HAPE mimics include asthma or bronchospasm, mucus plugging, pneumonia, viral respiratory infection, pneumothorax, pulmonary embolism, heart failure, and myocardial infarction. [@wms-altitude-2024-fulltext]

In travelers with diabetes, AMS symptoms may resemble hypoglycemia, hyperglycemia, ketosis, or ketoacidosis. The diabetes guideline recommends more frequent glucose and ketone checks when altitude-illness symptoms occur; it grades this recommendation **1C**. It advises that acetazolamide be used cautiously because bicarbonate diuresis and metabolic acidosis could worsen acidosis or dehydration and contribute to ketoacidosis; this caution is graded **2C**. Concurrent metformin and acetazolamide use has not been directly assessed, but the diabetes guideline identifies concern that combining metformin with a diuretic such as acetazolamide could contribute to lactic acidosis. [@doi-10-1016-j-wem-2019-10-003] Corticosteroids also require caution because they can cause hyperglycemia and increase insulin requirements; this caution is graded **1C**. In acutely life-threatening HACE, the diabetes guideline states that corticosteroid benefit outweighs the hyperglycemia risk. [@doi-10-1016-j-wem-2019-10-003]

## Management

### AMS and HACE

**Severity-specific approach:** People with mild–moderate AMS may remain at their current altitude under close observation and should not ascend. For mild AMS, symptomatic treatment is generally sufficient, and acetazolamide and dexamethasone are generally unnecessary. These drugs may be useful in moderate-to-severe AMS. In moderate-to-severe cases, dexamethasone should be strongly considered along with descent; acetazolamide may also be considered with dexamethasone or when dexamethasone is unavailable. Severe AMS warrants descent. [@wms-altitude-2024-fulltext]

**Descent:** Descent is effective for any degree of AMS or HACE and is indicated for severe AMS or HACE—a strong recommendation based on high-quality evidence. Symptoms commonly resolve after descent of **300–1000 m**, although the required vertical loss varies. A patient with HACE must not descend alone. [@wms-altitude-2024-fulltext]

**Oxygen:** Ongoing oxygen may be used while awaiting descent or when descent is impractical; this is a strong recommendation based on high-quality evidence. Titrate to **SpO₂ >90% or symptom relief**, rather than a fixed inspired oxygen fraction. For AMS, continuous low-flow oxygen at **1–2 L/min for at least 2 hours** is more beneficial than brief bursts. [@wms-altitude-2024-fulltext]

**Portable hyperbaric chamber:** Use for severe AMS or HACE when descent is infeasible or delayed **and** supplemental oxygen is unavailable. It requires continuous tending and must not delay descent. This is a strong recommendation based on moderate-quality evidence. [@wms-altitude-2024-fulltext]

**Dexamethasone:**

- Adult AMS: **4 mg orally, IV, or IM every 6 hours**. [@wms-altitude-2024-fulltext]
- Adult HACE: **8 mg once**, then **4 mg orally, IV, or IM every 6 hours** until symptoms resolve. [@wms-altitude-2024-fulltext]
- Pediatric AMS or HACE: **0.15 mg/kg per dose every 6 hours**, maximum **4 mg per dose**. [@wms-altitude-2024-fulltext]

Dexamethasone should be considered for AMS and administered for HACE. Both recommendations are strong but supported by low-quality evidence; systematic HACE efficacy studies are absent despite extensive clinical experience. The regimen does not imply that dexamethasone is routinely needed for mild AMS: the guideline’s suggested approach states that it is generally unnecessary in mild disease and mainly useful in moderate-to-severe AMS. Because dexamethasone does not facilitate acclimatization, further ascent after AMS is delayed until the patient is asymptomatic without it. After HACE, there are no systematic data or case reports supporting same-trip reascent, and the guideline advises avoiding reascent for the remainder of that trip or expedition. [@wms-altitude-2024-fulltext]

**Acetazolamide:** It may be considered for AMS treatment, but the evidence is limited and its principal role remains prevention and facilitation of acclimatization. The treatment recommendation is strong but based on low-quality evidence. The guideline’s suggested approach states that acetazolamide is generally unnecessary for mild AMS and may be useful in moderate-to-severe cases, including with dexamethasone or when dexamethasone is unavailable. [@wms-altitude-2024-fulltext]

The WMS reports the following altitude-specific regimens:

- Adult AMS: **250 mg orally every 12 hours**; this is the studied treatment regimen, and lower treatment doses have not been established. [@wms-altitude-2024-fulltext]
- Pediatric AMS: **2.5 mg/kg per dose orally every 12 hours**, maximum **250 mg per dose**. The guideline lists this regimen despite the absence of systematic pediatric AMS-treatment trials. [@wms-altitude-2024-fulltext]
- The guideline table also permits the adult treatment dose as an adjunct to dexamethasone in HACE, while identifying dexamethasone as the primary HACE medication. [@wms-altitude-2024-fulltext]

**Acetazolamide prescribing-safety essentials:** Do not give it in marked kidney or liver dysfunction, depressed sodium or potassium, adrenal insufficiency, hyperchloremic acidosis, cirrhosis, or hypersensitivity to acetazolamide or formulation components; there is no graded renal dose-adjustment scheme. Check electrolytes periodically, and a baseline and follow-up complete blood count and platelet count. Prior sulfonamide anaphylaxis or Stevens–Johnson syndrome is a contraindication. Full contraindications, monitoring, interactions, and pregnancy and breastfeeding labeling are set out under **Detailed prescribing safety: acetazolamide** below. [@spl-4813b9dd-5f58-44bb-ad64-cdb331828080] [@wms-altitude-2024-fulltext]

**Headache:** Acetaminophen or ibuprofen may treat high-altitude headache, but neither treats the full AMS syndrome or HACE. The guideline lists ibuprofen **600 mg orally every 8 hours** for high-altitude headache. These are strong recommendations based on low-quality evidence. [@wms-altitude-2024-fulltext]

### HAPE

**Escalation at a glance** — the eligibility criteria below are unchanged and govern:

1. **First-line:** descent **+** oxygen **+** minimize exertion.
2. **If descent is delayed or impossible:** oxygen, or portable hyperbaric therapy, as the criteria below allow.
3. **When reliable oxygen or hyperbaric therapy is unavailable:** nifedipine, per the WMS criteria below.
4. **If nifedipine is unavailable and the fallback criteria are met:** a PDE-5 inhibitor.
5. **Adjunct or selected settings:** CPAP or EPAP.

**Descent:** Initiate descent and minimize exertion during evacuation; this is a strong recommendation based on high-quality evidence. The patient should descend at least **1000 m or until symptoms resolve**. [@wms-altitude-2024-fulltext]

**Oxygen:** Administer oxygen while awaiting descent, when descent is infeasible, and during descent in severely ill patients. Titrate to **SpO₂ >90% or symptom relief**. This is a strong recommendation based on high-quality evidence. [@wms-altitude-2024-fulltext]

**Portable hyperbaric therapy:** It may be used when descent is infeasible or delayed **or** supplemental oxygen is unavailable; it must not delay feasible descent. This is a strong recommendation based on low-quality evidence. [@wms-altitude-2024-fulltext]

**Nifedipine:** Use only when descent is impossible or delayed **and** reliable oxygen or portable hyperbaric therapy is unavailable. The recommendation is strong but based on low-quality evidence. [@wms-altitude-2024-fulltext]

- Extended release **30 mg orally every 12 hours**, or
- Extended release **20 mg orally every 8 hours**. [@wms-altitude-2024-fulltext]

The historical short-acting loading dose is no longer used because of hypotension concerns. Hypotension is less common with extended-release nifedipine but may still occur, particularly when it is given to a patient with intravascular volume depletion—an important concern because many patients with HAPE are volume depleted. [@wms-altitude-2024-fulltext]

**PDE-5 inhibitors:** Tadalafil or sildenafil may be used only if descent is impossible or delayed, oxygen or portable hyperbaric therapy is inaccessible, **and** nifedipine is unavailable. This is a weak recommendation based on low-quality evidence. Combining a PDE-5 inhibitor with nifedipine should be avoided because of hypotension risk, although altitude-specific human evidence has not established the frequency or magnitude of clinically important hypotension from the combination. [@wms-altitude-2024-fulltext] [@doi-10-1089-ham-2022-0043]

**CPAP or EPAP:** These may be considered when oxygen or pulmonary vasodilators are unavailable, or as adjunctive therapy when oxygen alone is insufficient. Outcome evidence is limited; this is a weak recommendation based on low-quality evidence. Positive airway pressure improves alveolar recruitment and gas exchange rather than meaningfully simulating descent. [@wms-altitude-2024-fulltext]

**Do not use diuretics or acetazolamide to treat HAPE.** Both are strong recommendations based on low-quality evidence. Evidence is insufficient to recommend beta-agonists or dexamethasone as isolated HAPE treatment. [@wms-altitude-2024-fulltext]

#### Concurrent HAPE and HACE

When HAPE and HACE coexist, add dexamethasone to HAPE therapy. Neurologic dysfunction that does not resolve rapidly after oxygen and improved saturation should also prompt dexamethasone treatment. Pulmonary vasodilators in concurrent HAPE and HACE must be used carefully to avoid lowering blood pressure, because this can reduce cerebral perfusion pressure and provoke cerebral ischemia. The guideline notes that sildenafil or tadalafil may cause less hypotension than nifedipine in this setting, but no studies have directly compared their relative blood-pressure effects. [@wms-altitude-2024-fulltext]

Further ascent or reascent after HAPE should be considered only when HAPE symptoms have completely resolved and oxygenation remains stable at rest and with mild exercise while the patient is off supplemental oxygen and vasodilator therapy. [@wms-altitude-2024-fulltext]

### Detailed prescribing safety: acetazolamide

**Acetazolamide prescribing safety:** The WMS regimens must be integrated with current product labeling. US labeling contraindicates acetazolamide in patients with hypersensitivity to acetazolamide or formulation components, depressed serum sodium or potassium, marked kidney or liver dysfunction, adrenal insufficiency, hyperchloremic acidosis, and cirrhosis because of hepatic-encephalopathy risk. The label does not provide a graded renal dose-adjustment scheme; it contraindicates marked kidney dysfunction and urges particular caution with impaired renal function, including in older adults because severe metabolic acidosis can occur. [@spl-4813b9dd-5f58-44bb-ad64-cdb331828080]

Acetazolamide can cause hyponatremia, hypokalemia, and metabolic acidosis. Labeling recommends periodic serum-electrolyte monitoring, with added caution in renal impairment, diabetes, impaired glucose tolerance, and impaired alveolar ventilation. It also recommends a baseline complete blood count and platelet count followed by monitoring during therapy because serious sulfonamide-associated hematologic reactions can occur. Acetazolamide has been associated with both increased and decreased blood glucose, which is relevant in patients with diabetes or impaired glucose tolerance and in those taking antidiabetic medication. [@spl-4813b9dd-5f58-44bb-ad64-cdb331828080]

Labeled interactions include potentially fatal toxicity with high-dose aspirin; increased phenytoin, quinidine, amphetamine, and cyclosporine effects or levels; reduced primidone concentrations and anticonvulsant effect; reduced lithium concentrations; loss of methenamine’s urinary antiseptic effect; increased renal-calculus risk with sodium bicarbonate; and additive effects with other carbonic-anhydrase inhibitors. [@spl-4813b9dd-5f58-44bb-ad64-cdb331828080]

For pregnancy, labeling reports teratogenicity in several animal species, no adequate controlled studies in pregnant women, and use only when potential maternal benefit justifies fetal risk. For breastfeeding, labeling calls for weighing the importance of acetazolamide to the mother against the potential for serious adverse reactions in the nursing infant when deciding whether to stop breastfeeding or stop the drug. [@spl-4813b9dd-5f58-44bb-ad64-cdb331828080]

The WMS separately identifies prior anaphylaxis to a sulfonamide medication or Stevens–Johnson syndrome as a contraindication. It describes cross-reaction risk with other sulfonamide allergy as extremely low and permits consideration of a supervised pre-trip trial. [@wms-altitude-2024-fulltext] Human altitude trials have not established a more detailed renal adjustment scheme or altitude-specific management of these safety issues. [@doi-10-1186-s12916-023-03209-7] [@pmid-22943270] [@web-f4a3d3fdca6c]

## Evacuation Decision

### AMS

A patient with mild–moderate AMS may remain at the current elevation under close observation but should not ascend. Begin descent if symptoms worsen or fail to improve after **1–3 days** of appropriate interventions. Severe AMS warrants descent. [@wms-altitude-2024-fulltext]

### HACE

Suspected HACE in a remote setting warrants immediate descent. Start dexamethasone and oxygen. If descent is infeasible, use supplemental oxygen or portable hyperbaric therapy; the patient must not descend alone. There are no systematic data or case reports supporting reascent during the same trip after HACE resolves, and the prudent course is to avoid reascent. [@wms-altitude-2024-fulltext]

### HAPE

Initiate descent for HAPE, minimizing exertion. In a monitored medical setting with abundant oxygen, some patients may be treated at their current elevation. Descent is indicated if oxygenation fails to improve despite oxygen or CPAP, the patient deteriorates despite **SpO₂ >90%**, or improvement does not occur with appropriate HAPE treatment. [@wms-altitude-2024-fulltext]

Selected improving patients may leave direct medical care with oxygen only if they maintain **SpO₂ >90%** and have adequate support and lodging. Worsening symptoms or saturation while receiving oxygen warrants hospital care or descent. [@wms-altitude-2024-fulltext]

Ascent or reascent should be considered only after HAPE symptoms have completely resolved and oxygenation is stable at rest and with mild exercise while the patient is off supplemental oxygen and vasodilator therapy. [@wms-altitude-2024-fulltext]

## Prevention

### Ascent strategy

Gradual ascent—defined by a slow increase in sleeping elevation—is recommended for AMS and HAPE prevention. For travel above **3000 m**, sleeping elevation should increase by no more than **500 m/day**, with a rest day at the same sleeping elevation every **3–4 days**. The AMS recommendation is strong with moderate-quality evidence; the HAPE recommendation is also strong with moderate-quality evidence despite the absence of prospective trials testing a specific HAPE ascent-rate limit. [@wms-altitude-2024-fulltext]

Staged ascent and preacclimatization may be considered, but no optimal protocol is established. Studies found benefit from **6–7 days around 2200–3000 m** before subsequent ascent, and one study found benefit from **2 days at 3000 m** before ascent to **4300 m**. These approaches carry strong recommendations based on low-quality evidence. [@wms-altitude-2024-fulltext]

Hypoxic tents should not be relied upon as equivalent to appropriate staged ascent: the guideline states they should not be relied on to facilitate acclimatization, prevent AMS, or increase summit success. This is a strong recommendation based on moderate-quality evidence. [@wms-altitude-2024-fulltext]

### AMS/HACE pharmacologic prophylaxis

Acetazolamide is the preferred medication and should be strongly considered for travelers at **moderate or high risk** of AMS—a strong recommendation based on high-quality evidence. [@wms-altitude-2024-fulltext] [@doi-10-1111-j-1708-8305-2012-00629-x]

The WMS reports the following altitude-specific regimens:

- Adults with low- to moderate-risk ascent profiles: **125 mg orally every 12 hours**. [@wms-altitude-2024-fulltext]
- Adults with high-risk ascent profiles up to **5000 m**: **250 mg orally every 12 hours may be considered**. Direct comparison with **125 mg every 12 hours** in high-risk settings is lacking, and the appropriate dose above **5000 m** is unknown. [@wms-altitude-2024-fulltext]
- Children: **1.25 mg/kg per dose orally every 12 hours**, maximum **125 mg per dose**. Pediatric prevention is a strong recommendation based on low-quality evidence. [@wms-altitude-2024-fulltext]

Acetazolamide should preferably begin the **night before ascent**, although starting on the day of ascent still provides benefit. After arrival at a fixed target elevation, prophylaxis should generally continue for **2 days** when the recommended ascent rate was followed and for **2–4 days** after faster ascent; the latter duration is not supported by direct data. An asymptomatic traveler may stop prophylaxis when descent begins. [@wms-altitude-2024-fulltext]

The contraindications, renal limitations, laboratory monitoring, glucose cautions, pregnancy and breastfeeding precautions, and interactions described under **Management** apply equally to prophylaxis. In particular, US labeling contraindicates acetazolamide with depressed serum sodium or potassium, marked kidney or liver dysfunction, adrenal insufficiency, hyperchloremic acidosis, cirrhosis, or hypersensitivity to acetazolamide or formulation components; it provides no graded renal dose-adjustment scheme. Periodic serum-electrolyte monitoring and baseline and subsequent complete blood count and platelet monitoring are specified in labeling. [@spl-4813b9dd-5f58-44bb-ad64-cdb331828080]

A recent altitude-prevention trial excluded participants with diabetes, renal or hepatic impairment, hypokalemia, hyponatremia, sulfonamide allergy, pregnancy or breastfeeding, and regular daily medication use, so its short-term safety findings do not establish safety in those groups. [@doi-10-1186-s12916-023-03209-7]

Paresthesia, polyuria, and taste disturbance are common and usually mild, but adverse events have not been collected systematically enough to define dose–tolerability relationships confidently. Prior anaphylaxis to a sulfonamide medication or Stevens–Johnson syndrome is a contraindication under the WMS guideline; the guideline describes the risk of reaction with other sulfonamide allergy as extremely low and permits consideration of a supervised pre-trip trial. [@wms-altitude-2024-fulltext] [@doi-10-1111-j-1708-8305-2012-00629-x]

In travelers with diabetes, the diabetes guideline advises cautious use because acetazolamide-related metabolic acidosis and bicarbonate diuresis could worsen acidosis or dehydration and contribute to ketoacidosis; this caution is graded **2C**. Concurrent metformin and acetazolamide use has not been directly assessed, but there is concern that combining metformin with a diuretic such as acetazolamide could contribute to lactic acidosis. [@doi-10-1016-j-wem-2019-10-003]

Dexamethasone is an alternative for **adult travelers at moderate or high risk** who cannot use acetazolamide. It is not recommended for pediatric prophylaxis and does not facilitate acclimatization. This is a strong recommendation based on high-quality evidence. [@wms-altitude-2024-fulltext] [@doi-10-1016-j-ijcard-2014-03-019]

- **2 mg orally every 6 hours**, or
- **4 mg orally every 12 hours**. [@wms-altitude-2024-fulltext]

A regimen of **4 mg every 6 hours** may be considered only in very high-risk circumstances such as personnel airlifted above **3500 m** for immediate physical activity. Dexamethasone generally requires no taper when limited to **5–7 days**; longer use may require tapering. [@wms-altitude-2024-fulltext]

In travelers with diabetes, corticosteroids require caution because of hyperglycemia and increased insulin requirements; the diabetes guideline grades this caution **1C**. [@doi-10-1016-j-wem-2019-10-003]

Ibuprofen **600 mg orally three times daily** is a second-line preventive option for people who decline, cannot tolerate, or are allergic to acetazolamide or dexamethasone. This is a weak recommendation based on moderate-quality evidence. Trials generally lasted only **24–48 hours**; efficacy and safety over longer use at high altitude remain uncertain, including the risks of gastrointestinal bleeding and renal dysfunction. [@wms-altitude-2024-fulltext]

Inhaled budesonide, Ginkgo biloba, and acetaminophen should not be used for AMS prophylaxis. Forced hydration or overhydration has not been shown to prevent altitude illness and may increase hyponatremia risk; adequate normal hydration matters because dehydration can mimic AMS. [@wms-altitude-2024-fulltext] [@doi-10-1580-1080-6032-2006-17-215-amsiof-2-0-co-2]

**Emerging evidence — not yet incorporated into guideline recommendations.** A single 2025 trial suggested possible benefit from prochlorperazine, but its incidence comparison was borderline and larger studies are required. It has not been incorporated into authoritative prophylaxis guidance and is not a recommendation. [@doi-10-1093-jtm-taaf044]

### HAPE prophylaxis

Pharmacologic prophylaxis is primarily for people with prior HAPE, especially repeated episodes. Nifedipine is preferred and is strongly recommended with moderate-quality evidence. [@wms-altitude-2024-fulltext]

- Nifedipine extended release **30 mg orally every 12 hours**, or **20 mg every 8 hours**. [@wms-altitude-2024-fulltext]

Tadalafil **10 mg orally every 12 hours** may be used in known susceptible adults who are not candidates for nifedipine; this is a strong recommendation based on low-quality evidence. Dexamethasone **8 mg orally every 12 hours**, the regimen studied in one prevention trial, may be used when the patient is not a candidate for nifedipine or tadalafil, but clinical experience and mechanistic certainty are limited. [@wms-altitude-2024-fulltext]

Continue HAPE prophylaxis for **4 days** after arrival when the recommended ascent rate is followed and **4–7 days** after faster ascent; these durations have not been systematically compared. [@wms-altitude-2024-fulltext]

Acetazolamide should not be used to prevent recurrent travel-associated HAPE in people with prior HAPE, although it may be considered for re-entry HAPE. [@wms-altitude-2024-fulltext]

## Evidence Summary

The 2024 WMS guideline is the current principal clinical standard and updates the 2010, 2014, and 2019 versions. It grades recommendations by evidence quality and benefit–risk balance. [@wms-altitude-2024-fulltext] [@doi-10-1016-j-wem-2023-05-013]

The most secure treatment findings concern descent and oxygen for severe altitude illness; both carry strong recommendations with high-quality evidence. Portable hyperbaric therapy is strongly recommended under specific rescue conditions, with moderate-quality evidence for severe AMS/HACE and low-quality evidence for HAPE. [@wms-altitude-2024-fulltext]

Acetazolamide prophylaxis has strong, high-quality support, including meta-analytic evidence of reduced AMS incidence. The WMS guideline provides adult and pediatric doses, initiation timing, and itinerary-dependent duration. US labeling adds contraindications, electrolyte and hematologic monitoring, glucose cautions, pregnancy and breastfeeding precautions, and clinically important interactions. It does not provide a graded renal dose-adjustment scheme beyond contraindicating marked kidney dysfunction and urging caution in renal impairment, and human altitude trials do not resolve that remaining renal-prescribing uncertainty. [@doi-10-1111-j-1708-8305-2012-00629-x] [@wms-altitude-2024-fulltext] [@spl-4813b9dd-5f58-44bb-ad64-cdb331828080] [@doi-10-1186-s12916-023-03209-7] Dexamethasone prophylaxis also has strong, high-quality support, but it suppresses illness without facilitating acclimatization. [@doi-10-1016-j-ijcard-2014-03-019] [@wms-altitude-2024-fulltext]

Treatment evidence is thinner. Acetazolamide for established AMS and dexamethasone for AMS or HACE carry strong recommendations based on low-quality evidence; systematic dexamethasone trials in HACE are absent. The guideline’s suggested treatment approach states that both drugs are generally unnecessary for mild AMS and are mainly useful in moderate-to-severe disease. Nifedipine treatment for HAPE is likewise supported by low-quality evidence and restricted to fallback circumstances. Hypotension can occur even with extended-release nifedipine, particularly in patients with intravascular volume depletion. PDE-5 inhibitors and positive airway pressure have weak, low-quality treatment recommendations. [@wms-altitude-2024-fulltext]

The evidence supporting the cerebral mechanism is substantially less secure than the treatment evidence. Direct human imaging and hemodynamic evidence remains limited, the supplied evidence does not establish an integrated causal sequence from hypoxemia to AMS symptoms or HACE, and the available account still depends heavily on older reviews and limited human physiologic studies. The predominant vasogenic-edema and intracranial-compliance models remain provisional, pending stronger human imaging and hemodynamic evidence. [@doi-10-1007-978-1-4615-4711-2-2] [@doi-10-1089-1527029041352054] [@doi-10-1152-japplphysiol-01393-2010]

## Controversies

Whether headache must be present for AMS remains debated. The guideline follows the updated Lake Louise approach by emphasizing headache and de-emphasizing sleep disturbance, while acknowledging that AMS has no diagnostic gold standard. [@wms-altitude-2024-fulltext]

Whether HACE is always the end stage of AMS or sometimes a partly distinct response remains unresolved, as described under Pathophysiology. [@wms-altitude-2024-fulltext] [@doi-10-1007-978-1-4615-4711-2-2]

The relative contributions of vasogenic and cytotoxic edema are also unsettled. Vasogenic edema has the stronger clinical and imaging rationale, but later cellular energy failure could add cytotoxic injury. [@doi-10-1007-978-1-4615-4711-2-2]

The conventional HAPE model—heterogeneous hypoxic vasoconstriction, regional overperfusion, high microvascular pressure, and barrier leak—is compelling but incomplete. Venous tone, epithelial fluid clearance, exercise, intercellular signaling, and the precise form of permeability change may modify the process. Whether human HAPE involves overt structural rupture, reversible junctional separation, enhanced transcellular transport, or a combination remains unproved. [@doi-10-1007-978-1-4757-3401-0-8] [@doi-10-1152-ajplung-00292-2022] [@doi-10-1152-japplphysiol-00824-2019]

## Knowledge Gaps

**Diagnosis.** AMS lacks a diagnostic gold standard, objective biomarker, or validated field test that reliably distinguishes it from dehydration, dysglycemia, hyponatremia, infection, carbon monoxide poisoning, or exhaustion. The consequences of requiring headache in the diagnostic definition remain uncertain. [@wms-altitude-2024-fulltext]

**Cerebral pathophysiology.** The causal links connecting hypoxemia, cerebral hemodynamic changes, endothelial permeability, edema, and clinical AMS or HACE remain incompletely resolved. Brain swelling can occur without AMS, and the mechanisms determining individual intracranial tolerance are not established. Direct human imaging and hemodynamic evidence remain limited, so the central AMS-to-HACE account cannot yet function as a resolved physician-facing causal model. [@doi-10-1007-978-1-4615-4711-2-2] [@doi-10-1152-japplphysiol-01393-2010]

**Pharmacology and dosing.** Acetazolamide’s renal bicarbonate-loss mechanism is clear, but the causal links between its renal, ventilatory, sleep, cerebral, and symptom effects remain unresolved. The optimal prophylactic dose above **5000 m**, direct dose comparisons in high-risk ascent, and lower-dose treatment efficacy are unknown. [@wms-altitude-2024-fulltext] [@doi-10-1152-japplphysiol-01572-2005]

Current US labeling supplies acetazolamide contraindications, monitoring requirements, pregnancy and breastfeeding precautions, and important interactions, but no graded renal dose-adjustment scheme. It contraindicates marked kidney dysfunction and advises caution in renal impairment. Human altitude trials do not establish more detailed renal adjustment or altitude-specific management of electrolyte disorders, diabetes, pregnancy, breastfeeding, or polypharmacy. [@spl-4813b9dd-5f58-44bb-ad64-cdb331828080] [@doi-10-1186-s12916-023-03209-7] [@pmid-22943270] [@web-f4a3d3fdca6c]

Dexamethasone’s clinical benefit is better established than its altitude-specific cerebral mechanism. No completed altitude-human study directly demonstrates restoration of blood–brain barrier integrity or reduction of MRI-defined cerebral edema, and systematic efficacy trials in HACE are absent. [@doi-10-1152-japplphysiol-00391-2011] [@pmid-31651350] [@web-8e8da8f21746] [@wms-altitude-2024-fulltext]

**Special populations.** No systematic data or case reports define a safe same-trip reascent strategy after HACE resolution. The 2024 guideline therefore identifies avoiding reascent as the prudent course. [@wms-altitude-2024-fulltext]

Pediatric dosing is based on limited evidence; systematic pediatric acetazolamide treatment trials are absent, and optimal pediatric regimens for AMS, HACE, and HAPE remain uncertain. Evidence specific to pregnancy, older adults, and major cardiopulmonary comorbidity is also limited. [@wms-altitude-2024-fulltext]

**Field diagnostics and therapies.** No accepted lung-ultrasound B-line threshold confirms HAPE. Tadalafil and sildenafil have not been systematically studied as HAPE monotherapy or adjunctive treatment, and patient-centered comparisons of CPAP or EPAP with oxygen are lacking. [@wms-altitude-2024-fulltext]

**Molecular susceptibility.** The molecular basis of individual susceptibility—including genetic determinants, pulmonary vascular signaling, intracranial compliance, and the role of patent foramen ovale—remains incompletely explained. [@doi-10-1016-j-ahj-2024-08-001]

## Field Mistakes to Avoid

- Continuing ascent with ongoing AMS symptoms. Mild–moderate AMS may remain at the same elevation, but not ascend. [@wms-altitude-2024-fulltext]
- Routinely giving acetazolamide or dexamethasone for mild AMS. The guideline states that these drugs are generally unnecessary for mild disease and are mainly useful in moderate-to-severe AMS. [@wms-altitude-2024-fulltext]
- Interpreting dexamethasone response as acclimatization or permission to ascend. [@wms-altitude-2024-fulltext]
- Allowing a patient with HACE to descend alone. [@wms-altitude-2024-fulltext]
- Delaying descent to use a portable hyperbaric chamber. [@wms-altitude-2024-fulltext]
- Resuming ascent after HAPE before the reascent criteria are met. [@wms-altitude-2024-fulltext]
- Making a HAPE patient exert unnecessarily during evacuation. Exertion can raise pulmonary artery and capillary pressures and worsen edema. [@wms-altitude-2024-fulltext] [@doi-10-1152-japplphysiol-00824-2019]
- Assuming extended-release nifedipine cannot cause hypotension. Hypotension may occur, particularly in a patient with intravascular volume depletion. [@wms-altitude-2024-fulltext]
- Using pulmonary vasodilators incautiously in concurrent HAPE and HACE. Lowering blood pressure can reduce cerebral perfusion pressure and provoke cerebral ischemia. [@wms-altitude-2024-fulltext]
- Using nifedipine or a PDE-5 inhibitor as a routine substitute for available descent and oxygen. Their treatment roles are restricted fallback options. [@wms-altitude-2024-fulltext]
- Combining nifedipine with sildenafil or tadalafil despite the guideline’s hypotension warning. [@wms-altitude-2024-fulltext]
- Giving diuretics or acetazolamide for HAPE. [@wms-altitude-2024-fulltext]
- Prescribing acetazolamide without applying labeled contraindications, monitoring, pregnancy and breastfeeding precautions, and interaction warnings. The label does not provide a graded renal dose-adjustment scheme beyond contraindicating marked kidney dysfunction and urging caution in renal impairment. [@spl-4813b9dd-5f58-44bb-ad64-cdb331828080]
- In travelers with diabetes, overlooking possible acidosis, dehydration, and ketoacidosis concerns with acetazolamide; the untested concern that concurrent metformin and acetazolamide could contribute to lactic acidosis; or hyperglycemia and increased insulin requirements with corticosteroids. [@doi-10-1016-j-wem-2019-10-003]
- Relying on a normal or ambiguous ultrasound study to exclude HAPE, AMS, or HACE. [@wms-altitude-2024-fulltext]
- Assuming illness below **2500 m** cannot be altitude related. [@wms-altitude-2024-fulltext]

## Board / Teaching Pearls

- **AMS is a clinical diagnosis; HACE is a neurologic diagnosis; HAPE is a clinical pulmonary diagnosis.** None requires laboratory confirmation in the field. [@wms-altitude-2024-fulltext]
- Ataxia is often the earliest recognizable sign of HACE. Focal deficits are atypical and suggest another diagnosis. [@wms-altitude-2024-fulltext]
- Acetazolamide facilitates acclimatization; dexamethasone suppresses manifestations without acclimatizing the patient. [@wms-altitude-2024-fulltext]
- WMS supplies altitude-specific acetazolamide regimens; current US labeling supplies contraindications, monitoring requirements, pregnancy and breastfeeding precautions, and interactions, but no graded renal dose-adjustment scheme. [@wms-altitude-2024-fulltext] [@spl-4813b9dd-5f58-44bb-ad64-cdb331828080]
- Treat the cerebral model as an evidence-informed framework rather than a fully established causal sequence; vasogenic-edema and intracranial-compliance accounts remain provisional models based largely on older reviews and limited physiologic studies. [@doi-10-1007-978-1-4615-4711-2-2] [@doi-10-1152-japplphysiol-01393-2010]
- After HAPE, consider ascent or reascent only after symptoms have completely resolved and oxygenation remains stable at rest and with mild exercise while off supplemental oxygen and vasodilator therapy. [@wms-altitude-2024-fulltext]
- In concurrent HAPE and HACE, pulmonary vasodilators can reduce cerebral perfusion pressure if they lower systemic blood pressure. [@wms-altitude-2024-fulltext]
- In HAPE, pulmonary microvascular pressure is more mechanistically proximate to edema than pulmonary arterial pressure alone. [@web-84edede531e0]
- Early HAPE leak is protein-rich and hemorrhagic but not primarily inflammatory; the exact permeability pathway and presence of overt structural rupture in human HAPE remain uncertain. [@doi-10-1007-978-1-4757-3401-0-8] [@web-84edede531e0]
- Oxygen treats HAPE at its upstream trigger by relieving alveolar hypoxia and reversing hypoxic pulmonary vasoconstriction. [@doi-10-1038-s41569-023-00924-9] [@web-c370ae288aea]
- A portable hyperbaric chamber creates temporary simulated descent; actual descent preserves the higher inspired oxygen pressure. [@doi-10-1038-s41569-023-00924-9] [@web-c370ae288aea]
- **Descent criteria are clinical:** severe AMS, any suspected HACE in a remote setting, HAPE, or worsening/nonimproving illness despite appropriate treatment. [@wms-altitude-2024-fulltext]

## References

- `wms-altitude-2024-fulltext` — *Wilderness Medical Society Clinical Practice Guidelines for the Prevention, Diagnosis, and Treatment of Acute Altitude Illness: 2024 Update.*
- `doi-10-1016-j-wem-2023-05-013` — *Wilderness Medical Society Clinical Practice Guidelines for the Prevention, Diagnosis, and Treatment of Acute Altitude Illness: 2024 Update.*
- `doi-10-1177-10806032241281230` — *Incidence of Acute Mountain Sickness in Adolescents Backpacking at Philmont Scout Ranch.*
- `doi-10-1089-ham-2022-0037` — *Is Smoking Associated with the Risk of Acute Mountain Sickness? A Systematic Review and Meta-Analysis.*
- `pmid-14849` — *Oxygen and Carbon Dioxide in the Regulation of Respiration.*
- `doi-10-1007-978-1-4757-3401-0-22` — *Is Ventilatory Acclimatization to Hypoxia a Phenomenon That Arises Through Mechanisms That Have an Intrinsic Role in the Regulation of Ventilation at Sea Level?*
- `doi-10-1016-s0034-5687-00-00130-4` — *Central Nervous System Mechanisms of Ventilatory Acclimatization to Hypoxia.*
- `doi-10-3389-fphys-2020-00756` — Gap-closure source addressing renal acid-base adaptation during natural altitude acclimatization.
- `web-fe2b6e5c4045` — Gap-closure source addressing early renal bicarbonate loss and correction of arterial alkalemia during altitude residence.
- `doi-10-1007-s11916-013-0383-2` — *Altitude Headache.*
- `doi-10-1152-japplphysiol-01393-2010` — *Effects of Acetazolamide and Dexamethasone on Cerebral Hemodynamics in Hypoxia.*
- `doi-10-1007-978-1-4615-4711-2-2` — *High Altitude Cerebral Edema and Acute Mountain Sickness: A Pathophysiology Update.*
- `doi-10-1089-1527029041352054` — *High Altitude Cerebral Edema.*
- `doi-10-1007-s00210-022-02228-0` — *Diuretics: A Contemporary Pharmacological Classification?*
- `doi-10-1152-japplphysiol-01572-2005` — *Mechanisms of Action of Acetazolamide in the Prophylaxis and Treatment of Acute Mountain Sickness.*
- `doi-10-1152-japplphysiol-00443-2015` — *Pharmacology of Acute Mountain Sickness: Old Drugs and Newer Thinking.*
- `doi-10-3390-antiox15010036` — Gap-closure source addressing glucocorticoid-receptor signaling and proposed dexamethasone cerebral mechanisms.
- `doi-10-1152-japplphysiol-00391-2011` — *Acute Mountain Sickness, Inflammation, and Permeability: New Insights from a Blood Biomarker Study.*
- `pmid-31651350` — Gap-closure source addressing unresolved altitude-human dexamethasone cerebral-edema endpoints.
- `web-8e8da8f21746` — Gap-closure source addressing proposed dexamethasone cerebral mechanisms, persistent vulnerability, and recurrence after cessation.
- `web-8f55fb536714` — Gap-closure source addressing dexamethasone symptom suppression, persistent hypoxic vulnerability, and recurrence after cessation.
- `doi-10-1016-j-chest-2016-09-001` — *Hypoxic Pulmonary Vasoconstriction: From Molecular Mechanisms to Medicine.*
- `doi-10-1016-j-yjmcc-2009-07-008` — *Molecular and biophysical mechanisms of Ca2+ sparklets in smooth muscle.*
- `doi-10-1152-ajplung-1998-275-2-l269` — *Cellular mechanisms and role of endothelin-1-induced calcium oscillations in pulmonary arterial myocytes.*
- `web-3e5316e0afaa` — *A Ca2+-dependent chloride current and Ca2+ influx via Cav1.2 ion channels play major roles in P2Y receptor-mediated pulmonary vasoconstriction.*
- `doi-10-1038-s41569-023-00924-9` — Gap-closure source addressing descent, oxygen, hyperbaric therapy, and hypoxic pulmonary vasoconstriction physiology.
- `web-c370ae288aea` — Gap-closure source addressing descent, oxygen, portable hyperbaric therapy, and HAPE physiology.
- `doi-10-1016-j-resp-2005-10-007` — *Heterogeneous Pulmonary Blood Flow in Response to Hypoxia: A Risk Factor for High Altitude Pulmonary Edema?*
- `web-84edede531e0` — Gap-closure source addressing human HAPE microvascular pressure, early leak, and capillary-barrier evidence.
- `doi-10-1007-978-1-4757-3401-0-8` — *Update: High Altitude Pulmonary Edema.*
- `doi-10-1152-japplphysiol-00824-2019` — *Early Hours in the Development of High-Altitude Pulmonary Edema: Time Course and Mechanisms.*
- `doi-10-1152-ajplung-00292-2022` — *High-Altitude Pulmonary Edema: The Intercellular Network Hypothesis.*
- `doi-10-1007-978-3-642-38664-0-10` — *Phosphodiesterase-5 Inhibitors.*
- `doi-10-1089-ham-2022-0043` — *Physiological Effects of Sildenafil Versus Placebo at High Altitude: A Systematic Review.*
- `doi-10-1016-j-wem-2019-10-003` — *Wilderness Medical Society Clinical Practice Guidelines for Diabetes Management.*
- `doi-10-1111-j-1708-8305-2012-00629-x` — *Acetazolamide for the Prevention of Acute Mountain Sickness—A Systematic Review and Meta-Analysis.*
- `pmid-22943270` — PubMed record for *Acetazolamide for the Prevention of Acute Mountain Sickness—A Systematic Review and Meta-Analysis.*
- `doi-10-1186-s12916-023-03209-7` — Gap-closure source addressing acetazolamide trial safety and excluded higher-risk populations.
- `web-f4a3d3fdca6c` — Gap-closure source addressing limitations of acetazolamide adverse-effect and prescribing-safety evidence.
- `spl-4813b9dd-5f58-44bb-ad64-cdb331828080` — Current US acetazolamide regulatory labeling addressing contraindications, monitoring, glucose effects, interactions, pregnancy, breastfeeding, and renal limitations.
- `doi-10-1016-j-ijcard-2014-03-019` — *Dexamethasone for the Prevention of Acute Mountain Sickness: Systematic Review and Meta-Analysis.*
- `doi-10-1580-1080-6032-2006-17-215-amsiof-2-0-co-2` — *Acute Mountain Sickness: Influence of Fluid Intake.*
- `doi-10-1093-jtm-taaf044` — *Prochlorperazine Maleate Versus Placebo for the Prophylaxis of Acute Mountain Sickness: A Double-Blind Randomized Controlled Trial.*
- `doi-10-1016-j-ahj-2024-08-001` — *The Pathophysiology of Patent Foramen Ovale and Its Related Complications.*