---
id: altitude-hape
title: High-Altitude Pulmonary Edema
domain: altitude
family: clinical_management
created: '2026-09-18'
last_updated: '2026-09-28'
evidence_through: '2026-09-17'
status: published
sources:
- doi-10-1002-ppul-26294
- doi-10-1038-srep30780
- doi-10-1152-japplphysiol-00806-2021
- doi-10-1177-1470320319900039
- doi-10-21980-j8c35x
- doi-10-1016-s0196-0644-87-80745-x
- web-84edede531e0
- web-e8b1606402b0
- web-fe0e783292de
- pmid-12208214
- web-33851e3f8fef
- web-563fe767cd9b
- web-f48748e26b71
- web-10af0382e28c
- pmid-9383819
- wms-altitude-2024-fulltext
- pmid-17015867
- web-e32415dccf46
- spl-8ebcb33c-f43b-4b36-9f94-9774b2a59e06
- spl-ff61b237-be8e-461b-8114-78c52a8ad0ae
- spl-3bb9363e-b28d-4019-8aae-539233dca214
- spl-4813b9dd-5f58-44bb-ad64-cdb331828080
- spl-8c5375a7-7a0d-4af0-8b86-bc87698ac3d1
- spl-7367289c-b0b0-466a-83e2-558e2985c29f
- pmid-29470103
related:
- altitude-ams
verification:
  automated: true
  verdict: pass_with_corrections
  sha256: 85b4e805c0147fba40d8423117c14462cfdc66b9d779cbdf0036b6dbebe2ad9a
  raw_verdict: pass_with_corrections
  raw_sha256: 85b4e805c0147fba40d8423117c14462cfdc66b9d779cbdf0036b6dbebe2ad9a
  verified_on: '2026-09-28'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Suspected HAPE
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Compatible altitude exposure with dyspnea, cough, declining exercise performance,
        chest tightness, crackles, cyanosis, tachypnea, or tachycardia.
      claim_ids:
      - C2
      - C4
      source_ids:
      - doi-10-21980-j8c35x
      display_source_ids: []
    - text: Pulse oximetry can confirm hypoxemia out of proportion to that expected
        for the elevation, distinguishing HAPE from anxiety or poor conditioning.
      claim_ids:
      - W16
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: Avoid pulse-oximetry measurement pitfalls at high altitude.
    immediate_actions:
    - text: Descend at least 1000 m or until symptoms resolve, exerting as little
        as possible.
      claim_ids:
      - C6
      - N64
      source_ids:
      - wms-altitude-2024-fulltext
      - doi-10-21980-j8c35x
      display_source_ids: []
    - text: Give supplemental oxygen when available.
      claim_ids:
      - C7
      - N65
      source_ids:
      - wms-altitude-2024-fulltext
      - doi-10-21980-j8c35x
      display_source_ids: []
      qualifier: While waiting to descend, when descent is not feasible, or during
        descent in severely ill patients.
    medications:
    - drug: dexamethasone
      role: adjunct
      role_claim_ids:
      - X03
      regimens:
      - numeric_claim_id: H02
        supporting_claim_ids: []
        indication: HACE treatment
        population: Adults with HACE (including concurrent HAPE and HACE)
        dose: 8 mg
        route: oral, IV or IM
        frequency: once (initial dose)
        qualifier: For concurrent HACE or unresolving neurologic dysfunction (WMS
          2024 HACE regimen); then 4 mg every 6 hours.
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
      - numeric_claim_id: H03
        supporting_claim_ids: []
        indication: HACE treatment
        population: Adults with HACE (including concurrent HAPE and HACE)
        dose: 4 mg
        route: oral, IV or IM
        frequency: every 6 hours
        qualifier: WMS 2024 HACE regimen, after the 8 mg initial dose.
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
      - numeric_claim_id: H04
        supporting_claim_ids: []
        indication: AMS/HACE treatment
        population: Children with AMS or HACE
        dose: 0.15 mg/kg per dose
        frequency: every 6 hours
        qualifier: For concurrent HACE (WMS 2024 pediatric regimen); maximum 4 mg
          per dose.
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
    evacuation_criteria:
    - text: Initiate descent if oxygenation fails to improve with oxygen or CPAP,
        the patient deteriorates despite SpO2 >90%, or there is no improvement.
      claim_ids:
      - W03
      - N65
      source_ids:
      - wms-altitude-2024-fulltext
      - doi-10-21980-j8c35x
      display_source_ids: []
      qualifier: Applies when the patient is first treated in place with oxygen and
        monitoring.
    treatment_targets:
    - text: Give supplemental oxygen sufficient to achieve an SpO2 >90% or to relieve
        symptoms.
      claim_ids:
      - C7
      - N65
      source_ids:
      - wms-altitude-2024-fulltext
      - doi-10-21980-j8c35x
      display_source_ids: []
      qualifier: While waiting to descend, when descent is not feasible, or during
        descent in severely ill patients.
    contraindications: []
    warnings:
    - text: Neurologic dysfunction may indicate concurrent HACE; add dexamethasone
        for concurrent HACE or for neurologic dysfunction that does not resolve rapidly
        with oxygen.
      claim_ids:
      - X03
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: Without oxygen, start it for altered mental status or suspected concurrent
        HACE. Regimen listed under medications above (WMS 2024 HACE doses).
  - id: E02
    label: Escalation
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Consider a portable hyperbaric chamber.
      claim_ids:
      - C11
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: When descent is not feasible or is delayed, or supplemental oxygen
        is unavailable; it should not delay feasible descent.
    - text: Consider CPAP or EPAP.
      claim_ids:
      - C8
      - Y03
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: If oxygen or pulmonary vasodilators are unavailable, or as an adjunct
        if oxygen alone is not working; in a medical facility, only with normal mental
        status and mask tolerance.
    medications:
    - drug: nifedipine
      role: adjunct
      role_claim_ids:
      - C10
      - W01
      regimens:
      - numeric_claim_id: N67
        supporting_claim_ids: []
        indication: HAPE treatment
        population: Adults
        dose: 20 mg
        route: oral
        frequency: every 8 hours
        qualifier: Extended-release. Graded rule; only if descent is impossible or
          delayed and reliable oxygen or hyperbaric therapy is unavailable. Field
          approach; also as an adjunct.
        source_ids:
        - web-fe0e783292de
        - wms-altitude-2024-fulltext
        display_source_ids: []
      - numeric_claim_id: N68
        supporting_claim_ids: []
        indication: HAPE treatment
        population: Adults
        dose: 30 mg
        route: oral
        frequency: every 12 hours
        qualifier: Extended-release alternative; same conditions as the regimen above.
        source_ids:
        - web-fe0e783292de
        - wms-altitude-2024-fulltext
        display_source_ids: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications:
    - text: Do not use diuretics for HAPE treatment.
      claim_ids:
      - W06
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    - text: Do not use acetazolamide for HAPE treatment.
      claim_ids:
      - W07
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    warnings:
    - text: Do not combine nifedipine with sildenafil or tadalafil.
      claim_ids:
      - W05
      source_ids:
      - web-fe0e783292de
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: Risk of hypotension.
    - text: Adult nifedipine regimens are not for children; amlodipine is preferred
        in children under 50 kg.
      claim_ids:
      - W10
      - V02
      source_ids:
      - web-fe0e783292de
      display_source_ids: []
  - id: E03
    label: Prevention
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Use a gradual ascent profile.
      claim_ids:
      - C14
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    - text: Consider staged ascent and preacclimatization when feasible.
      claim_ids:
      - W14
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    medications:
    - drug: nifedipine
      role: prophylaxis
      role_claim_ids:
      - C15
      - C16
      regimens:
      - numeric_claim_id: N71
        supporting_claim_ids: []
        indication: HAPE prophylaxis
        population: Adults with a history of HAPE
        dose: 20 mg
        route: oral
        frequency: every 8 hours
        qualifier: Extended-release; start the day before ascent.
        source_ids:
        - web-fe0e783292de
        - wms-altitude-2024-fulltext
        display_source_ids: []
      - numeric_claim_id: N72
        supporting_claim_ids: []
        indication: HAPE prophylaxis
        population: Adults with a history of HAPE
        dose: 30 mg
        route: oral
        frequency: every 12 hours
        qualifier: Extended-release alternative; start the day before ascent.
        source_ids:
        - web-fe0e783292de
        - wms-altitude-2024-fulltext
        display_source_ids: []
    - drug: tadalafil
      role: alternative
      role_claim_ids:
      - W11
      regimens:
      - numeric_claim_id: W19
        supporting_claim_ids: []
        indication: HAPE prophylaxis
        population: Known HAPE-susceptible individuals who are not candidates for
          nifedipine
        dose: 10 mg
        route: oral
        frequency: every 12 hours
        source_ids:
        - wms-altitude-2024-fulltext
        display_source_ids: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications:
    - text: Do not use salmeterol for HAPE prevention.
      claim_ids:
      - C17
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
    - text: Do not use acetazolamide for HAPE prevention in people with prior HAPE.
      claim_ids:
      - C18
      source_ids:
      - wms-altitude-2024-fulltext
      display_source_ids: []
      qualifier: Does not apply to re-entry HAPE in high-altitude residents, for which
        acetazolamide may be considered.
    warnings: []
published: '2026-09-28'
---

## 30-Second Field Summary

- **Suspected HAPE:** Recognize HAPE clinically from compatible altitude exposure, dyspnea or declining exercise performance, cough or chest tightness, hypoxemia, and findings such as crackles, wheezing, cyanosis, tachypnea, or tachycardia.[@doi-10-21980-j8c35x]
- **First actions:** Descent is the single best treatment: descend at least 1000 m or until symptoms resolve, with as little patient exertion as possible. Give supplemental oxygen sufficient to achieve an SpO2 >90% or to relieve symptoms while waiting to descend, when descent is not feasible, and during descent in severely ill patients.[@wms-altitude-2024-fulltext]
- **Red flag:** Neurologic dysfunction may reflect profound hypoxemia or concurrent HACE. Dexamethasone is added for concurrent HACE and for neurologic dysfunction that does not resolve rapidly with oxygen; without oxygen, it is started for altered mental status or suspected concurrent HACE (WMS 2024 HACE regimen: dexamethasone 8 mg once, then 4 mg every 6 hours, orally, intravenously or intramuscularly; for children 0.15 mg/kg per dose every 6 hours, to a maximum of 4 mg per dose).[@wms-altitude-2024-fulltext]
- **Escalation:** When descent is not feasible or is delayed, or oxygen is unavailable, a portable hyperbaric chamber may be used; it should not delay feasible descent. For adults, oral extended-release nifedipine is used as follows (pediatric regimens differ; see Management): the guideline's graded recommendation limits it to when descent is impossible or delayed and reliable oxygen or hyperbaric therapy is unavailable, while its field approach allows it as an adjunct to descent, oxygen or hyperbaric therapy; it is not combined with sildenafil or tadalafil.[@wms-altitude-2024-fulltext]
- **Prevention:** A gradual ascent profile is the primary prevention. Pharmacologic prophylaxis is only for people with a history of HAPE, with nifedipine preferred. Salmeterol is not used; acetazolamide is not used after HAPE on prior trips, but may be considered to prevent re-entry HAPE in people with a history of it.[@wms-altitude-2024-fulltext]

## Why It Matters

HAPE is a potentially fatal, noncardiogenic pulmonary edema in which hypoxia drives pulmonary vascular constriction, raises pulmonary microvascular pressure, and ultimately floods gas-exchanging units.[@doi-10-1002-ppul-26294] [@doi-10-1177-1470320319900039] [@doi-10-21980-j8c35x] The importance of descent and oxygen follows directly from that physiology: both reduce the hypoxic stimulus rather than merely treating a symptom.

## Epidemiology and Risk Factors

Risk is strongly shaped by altitude exposure, ascent profile, and individual susceptibility. A prior HAPE episode identifies a particularly susceptible population, which is why the prevention recommendations distinguish these travelers from those without such a history.[@doi-10-21980-j8c35x]

Pediatric disease has distinct patterns. In a systematic review, re-entry HAPE was more common than classic HAPE, and structural cardiac or pulmonary abnormalities were more common among children with classic HAPE than among those with re-entry HAPE.[@doi-10-1002-ppul-26294] Pediatric management evidence remains sparse and consists largely of case reports, retrospective observations, and expert opinion.[@web-f48748e26b71]

Susceptibility cannot presently be reduced to a simple genotype. An updated meta-analysis found no significant association between the ACE insertion/deletion polymorphism and HAPE risk, although larger studies remain necessary.[@doi-10-1177-1470320319900039]

## Pathophysiology

The central causal chain is hemodynamic. In otherwise healthy people who develop HAPE after arrival at altitude, hypoxia produces an excessive rise in pulmonary vascular resistance through hypoxic pulmonary vasoconstriction. Pulmonary microvascular hydrostatic pressure rises despite normal left atrial pressure.[@web-84edede531e0] HAPE is a noncardiogenic pulmonary edema associated with hypoxia-driven pulmonary vasoconstriction, increased capillary pressure and stress failure of the pulmonary blood-gas barrier.[@doi-10-1002-ppul-26294] [@doi-10-1177-1470320319900039] [@doi-10-21980-j8c35x] Why the edema is patchy is less certain: human MRI studies strongly suggest that nonuniform regional hypoxic vasoconstriction overperfuses the less-constricted regions and causes the leak, but this compelling mechanism is not yet fully proven.[@web-84edede531e0]

Human field bronchoscopy in climbers with HAPE demonstrated protein-rich alveolar leakage with an influx of alveolar macrophages.[@doi-10-1016-s0196-0644-87-80745-x] These observations establish a permeability abnormality; on their own they cannot show that inflammation initiates the disease. One proposed model places pressure-driven stress failure first and the permeability change after it, but the bronchoscopic findings leave the place of the permeability abnormality in the causal sequence unestablished, and the complete causal sequence remains incompletely understood.[@doi-10-1016-s0196-0644-87-80745-x]

A second process may impede recovery of alveolar fluid. Meta-analysis found reduced total and ENaC-associated nasal potential difference in HAPE, consistent with impaired epithelial sodium transport and slower edema-fluid resolution.[@doi-10-1038-srep30780] This is biologically informative but not a bedside diagnostic pathway: nasal potential difference remains investigational rather than a validated HAPE test.[@doi-10-1038-srep30780]

The model is useful but incomplete. Young, healthy climbers with HAPE have shown blunted respiratory drive to hypoxia and accentuated hypoxic pulmonary vasoconstriction, yet these associations leave some cases unexplained and establish no complete causal sequence.[@doi-10-1016-s0196-0644-87-80745-x] Excessive pulmonary pressure is crucial, but pressure alone does not fully determine who develops edema.[@pmid-9383819]

## Clinical Presentation

The diagnosis requires a specific context, typically an unacclimatized lowlander ascending to 2500 m or higher, with dyspnea on exertion out of proportion to previous experience at altitude or to companions at the same elevation.[@wms-altitude-2024-fulltext] Being below 2500 m is not, by itself, grounds to exclude HAPE: it is strongly considered when the clinical features are compatible, while other problems are carefully sought.[@wms-altitude-2024-fulltext] HAPE begins with declining exercise performance, cough, exertional dyspnea, or chest tightness and can progress to dyspnea at rest. Examination findings used in the Lake Louise research framework include crackles or wheezing, central cyanosis, tachypnea, and tachycardia.[@doi-10-21980-j8c35x]

The Lake Louise research criteria require at least 2 listed symptoms and at least 2 listed signs.[@doi-10-21980-j8c35x] This is a research framework, not a prerequisite for field treatment. HAPE remains primarily a clinical diagnosis based on compatible altitude exposure, symptoms, and examination findings.[@doi-10-21980-j8c35x]

Neurologic dysfunction may reflect profound hypoxemia or concurrent HACE, and the two can be hard to separate in the field. Dexamethasone is added for concurrent HAPE and HACE, and for neurologic dysfunction that does not resolve rapidly with supplemental oxygen and improved saturation; without oxygen, it is started for altered mental status or suspected concurrent HACE.[@wms-altitude-2024-fulltext] The guideline's HACE regimen is dexamethasone 8 mg once, then 4 mg every 6 hours, orally, intravenously or intramuscularly; for children it lists 0.15 mg/kg per dose every 6 hours, to a maximum of 4 mg per dose.[@wms-altitude-2024-fulltext]

## Field Assessment

Assess the relationship between respiratory illness and recent altitude exposure, including whether the patient is a lowlander after ascent or a high-altitude resident returning after a lowland stay. The clinical pattern carries the diagnosis in the field.[@doi-10-21980-j8c35x]

Pulse oximetry and chest radiography can support the diagnosis when available.[@doi-10-21980-j8c35x] If available, pulse oximetry can confirm hypoxemia out of proportion to that expected for the elevation, a key feature distinguishing HAPE from dyspnea due to anxiety or poor conditioning, although measurement pitfalls at altitude must be avoided.[@wms-altitude-2024-fulltext] B-lines on portable ultrasound are a sensitive but nonspecific finding, and no threshold number of B-lines confirms the diagnosis.[@wms-altitude-2024-fulltext] Radiography may show pulmonary infiltrates, but neither infiltrates nor leukocytosis reliably separates HAPE from pneumonia.[@doi-10-21980-j8c35x]

Nasal potential difference has mechanistic and investigational-biomarker value but is not a validated clinical diagnostic test for HAPE.[@doi-10-1038-srep30780]

In children, a single-centre pediatric expert review recommends considering evaluation for structural heart disease and pulmonary hypertension after HAPE, including an echocardiogram for every child with HAPE, which can be done during hospitalization; a child with recurrent HAPE or an unusual presentation should be evaluated for structural heart disease.[@pmid-29470103] This is an expert recommendation, not trial-established guidance.

## Differential Diagnosis

Pneumonia is the central mimic because both illnesses may produce cough, dyspnea, low-grade fever, leukocytosis, and pulmonary infiltrates.[@doi-10-21980-j8c35x] The overlap means that fever or an infiltrate does not, by itself, exclude HAPE.

Other important causes of dyspnea at altitude include cardiogenic pulmonary edema, bronchospasm, myocardial infarction, and pulmonary embolism.[@web-fe0e783292de] The WMS guideline's list of alternatives also includes asthma, mucous plugging, pneumothorax, viral upper respiratory tract infection, and heart failure.[@wms-altitude-2024-fulltext] HAPE's normal left atrial pressure and pressure-driven pulmonary vascular mechanism distinguish its physiology from left-sided cardiogenic edema.[@web-84edede531e0]

## Management

### Descent and oxygen

Current treatment recommendations here follow the Wilderness Medical Society 2024 guideline, whose recommendations carry explicit grades.[@wms-altitude-2024-fulltext] Descent is the single best treatment for HAPE: the patient should try to descend at least 1000 m or until symptoms resolve, exerting themselves as little as possible, because exertion further raises pulmonary artery pressure.[@wms-altitude-2024-fulltext] When available, supplemental oxygen sufficient to achieve an SpO2 >90% or relieve symptoms is used while waiting to initiate descent, when descent is not feasible, and during descent in severely ill patients.[@wms-altitude-2024-fulltext] A patient with access to supplemental oxygen who can be adequately monitored in a medical setting may not need to descend and can be treated with oxygen alone at the current elevation.[@wms-altitude-2024-fulltext]

These treatments address the initiating mechanism. Increasing inspired oxygen reduces the hypoxic signal for pulmonary vasoconstriction; descent does the same by changing the environment itself.

### Positive airway pressure and portable hyperbaric therapy

When descent is not feasible or is delayed, or supplemental oxygen is unavailable, a portable hyperbaric chamber may be used; its use should not delay descent when descent is feasible.[@wms-altitude-2024-fulltext] Hyperbaric treatment is temporizing, and symptoms may recur after emergence from the chamber.[@doi-10-21980-j8c35x]

CPAP or EPAP may be considered when supplemental oxygen or pulmonary vasodilators are not available, or as an adjunct for a patient not responding to supplemental oxygen alone (weak recommendation, low-quality evidence).[@wms-altitude-2024-fulltext] There is no systematic evidence that CPAP or EPAP improves outcomes compared with oxygen alone or with medications; as an adjunct to oxygen in a medical facility, CPAP is appropriate only when the patient has normal mental status and can tolerate the mask.[@wms-altitude-2024-fulltext]

### Nifedipine

The guideline's graded recommendation is that nifedipine be used for HAPE treatment only when descent is impossible or delayed and reliable access to supplemental oxygen or portable hyperbaric therapy is unavailable (strong recommendation, low-quality evidence).[@wms-altitude-2024-fulltext] That recommendation rests on a nonrandomized, unblinded study in which nifedipine was used when oxygen or descent was not available, and on a study of evacuated patients in which adding nifedipine to descent, oxygen and rest gave no additional benefit.[@wms-altitude-2024-fulltext] The guideline's separate suggested approach to treatment describes its practical use: in the resource-limited field setting nifedipine can be used as an adjunct to descent, supplemental oxygen or portable hyperbaric therapy, and as primary therapy only if none of these is available; in a hospital it can be added if the patient fails to respond to oxygen therapy alone.[@wms-altitude-2024-fulltext] Read together, the two passages place nifedipine behind descent and oxygen, and its addition may not yield additional benefit in well-monitored settings.[@wms-altitude-2024-fulltext]

For adults, the listed oral extended-release nifedipine treatment regimens are:

- Extended-release nifedipine 20 mg orally every 8 hours.[@wms-altitude-2024-fulltext] [@web-fe0e783292de]
- Extended-release nifedipine 30 mg orally every 12 hours.[@wms-altitude-2024-fulltext] [@web-fe0e783292de]

Hypotension is less common with the extended-release preparation but may develop when nifedipine is given to a volume-depleted patient.[@wms-altitude-2024-fulltext] The rationale is reduction of the excessive pulmonary vascular response; the sources do not isolate the complete causal sequence in affected patients.

For children, two expert sources give nifedipine regimens that differ in formulation and dosing interval and are not interchangeable. No pediatric trials of HAPE drug treatment were found; pediatric management evidence consists largely of case reports, retrospective observations and expert opinion.[@web-f48748e26b71] The 2008 UIAA Medical Commission consensus reserves nifedipine for a child whose response to oxygen and/or descent is unsatisfactory, prescribed by a physician, at 0.5 mg/kg every 8 hours orally as a slow-release preparation only, with a maximum of 40 mg per day for tablets; it noted that no data on the drug therapy of HAPE in children were available to it.[@web-e32415dccf46] A 2018 single-centre expert approach from Children's Hospital Colorado starts pharmacologic treatment in addition to oxygen when descent is not possible and/or the child is in distress, and lists extended-release nifedipine 1.5 mg/kg once daily (maximum 40 mg).[@pmid-29470103] A footnote to the 2018 table mentions an immediate-release alternative, but its maximum-dose wording is ambiguous and its formulation differs from the slow-release-only approach in the 2008 consensus.[@pmid-29470103][@web-e32415dccf46] It is therefore discussed here as an unresolved difference between sources, not presented as a dosing regimen. Separately, the adult WMS guidance no longer uses a short-acting loading dose because of concern about systemic hypotension.[@wms-altitude-2024-fulltext] The same 2018 approach suggests amlodipine 2.5–5 mg daily as easier to dose in children, with no age or weight bands given.[@pmid-29470103] Newer guidance gives no pediatric regimen. The 2024 guideline's dosing table gives pediatric doses for acetazolamide and dexamethasone but none for nifedipine,[@wms-altitude-2024-fulltext] and the CDC chapter notes that nifedipine is difficult to dose in children and prefers amlodipine in children under 50 kg without giving a pediatric HAPE dose.[@web-fe0e783292de] Labeled pediatric amlodipine dosing is for hypertension, not HAPE.[@spl-7367289c-b0b0-466a-83e2-558e2985c29f] These pediatric regimens are therefore expert suggestions for a physician to weigh, with the formulation and maximum-dose conflicts unresolved, not guideline recommendations.

### Phosphodiesterase inhibitors

Tadalafil or sildenafil may be used for HAPE treatment if descent is impossible or delayed, supplemental oxygen or portable hyperbaric therapy is impossible, and nifedipine is unavailable (weak recommendation, low-quality evidence).[@wms-altitude-2024-fulltext] Nifedipine is not combined with sildenafil or tadalafil because of the risk of hypotension.[@wms-altitude-2024-fulltext] [@web-fe0e783292de]

The guideline gives no PDE5-inhibitor treatment dose, and the human tadalafil trial evidence concerns prevention during rapid ascent rather than treatment of established HAPE.[@wms-altitude-2024-fulltext] [@web-33851e3f8fef] A hypothesis proposing sildenafil with theophylline as prevention was theoretical and did not demonstrate clinical efficacy.[@pmid-12208214]

### Dexamethasone and acetazolamide

No recommendation can be made regarding dexamethasone or beta-agonists for HAPE treatment because of insufficient data; concurrent HACE is a separate indication for dexamethasone, at the HACE regimen given under Clinical Presentation.[@wms-altitude-2024-fulltext] [@doi-10-21980-j8c35x] Acetazolamide is not used for HAPE treatment: its diuretic effect might provoke hypotension and the added ventilatory stimulus might worsen dyspnea (strong recommendation, low-quality evidence).[@wms-altitude-2024-fulltext] Its role in prevention is described under Prevention.

### Diuretics and regulatory status

Diuretics are not used for HAPE treatment, because many patients have intravascular volume depletion (strong recommendation, low-quality evidence).[@wms-altitude-2024-fulltext]

None of these drugs is labeled in the United States for HAPE, so every HAPE use described here is off-label. Extended-release nifedipine is labeled for angina and hypertension,[@spl-8ebcb33c-f43b-4b36-9f94-9774b2a59e06] tadalafil (Adcirca) and sildenafil (Revatio) for pulmonary arterial hypertension,[@spl-ff61b237-be8e-461b-8114-78c52a8ad0ae] [@spl-3bb9363e-b28d-4019-8aae-539233dca214] dexamethasone tablets for indications that include cerebral edema from brain tumor, craniotomy or head injury,[@spl-8c5375a7-7a0d-4af0-8b86-bc87698ac3d1] and acetazolamide for prevention or amelioration of acute mountain sickness.[@spl-4813b9dd-5f58-44bb-ad64-cdb331828080] The labeling of extended-release nifedipine and of tadalafil (Adcirca) states that safety and effectiveness in pediatric patients have not been established.[@spl-8ebcb33c-f43b-4b36-9f94-9774b2a59e06] [@spl-ff61b237-be8e-461b-8114-78c52a8ad0ae]

The guideline gives regimens for HAPE rather than HAPE-specific maximum doses.[@wms-altitude-2024-fulltext]

## Evacuation Decision

Descent is initiated for a patient with HAPE and should be as low-exertion as possible.[@wms-altitude-2024-fulltext] A patient with access to supplemental oxygen who can be adequately monitored in a medical setting may instead be treated with oxygen at the current elevation.[@wms-altitude-2024-fulltext]

Where oxygen and monitoring allow treatment in place, descent should still be initiated if oxygenation fails to improve with supplemental oxygen and/or CPAP, if the patient deteriorates despite an SpO2 >90%, or if the patient fails to improve with appropriate interventions; in remote settings early descent should be considered, because evacuation becomes much harder once the patient cannot descend under their own power.[@wms-altitude-2024-fulltext]

Oxygen continues during transport, toward SpO2 >90%.[@wms-altitude-2024-fulltext] If descent is temporarily impossible, a portable hyperbaric chamber, oxygen and, where indicated, nifedipine are temporizing measures rather than substitutes for descent.[@wms-altitude-2024-fulltext]

After treatment in a medical setting, a selected patient who achieves an oxygen saturation of >90% and has adequate support and appropriate lodging can reasonably be discharged with supplemental oxygen, and is admitted if symptoms or saturation worsen.[@wms-altitude-2024-fulltext] Further ascent or reascent is considered only when symptoms have completely resolved and oxygenation is stable at rest and with mild exercise off oxygen and vasodilators; a pulmonary vasodilator may be considered when ascent resumes.[@wms-altitude-2024-fulltext] For children, the 2008 UIAA pediatric consensus says any emergency plan should strictly include the possibility of an immediate descent; in pediatric HAPE it uses a hyperbaric chamber only to facilitate descent, which should be undertaken as soon as possible, with the child monitored permanently.[@web-e32415dccf46] This is expert consensus rather than trial evidence. A 2018 single-centre expert approach adds that there is no literature on when a child should descend rather than stay at altitude with oxygen, that any decision to remain must be made with caution, and that children may be treated successfully with oxygen and rest at altitude when the equipment is reliable and the family is capable.[@pmid-29470103] For children the same authors suggest considering an oxygen saturation target of at least 93%, drawing on pediatric pulmonary hypertension guidance; this is higher than the adult target above and is an expert suggestion rather than a guideline recommendation.[@pmid-29470103] A single pediatric return-to-native-altitude outcome cannot establish a general recommendation.[@web-563fe767cd9b] [@web-f48748e26b71]

## Prevention

A gradual ascent profile is the primary method for preventing HAPE, and the measures used to prevent AMS and HACE also apply.[@wms-altitude-2024-fulltext] When feasible, staged ascent and preacclimatization should be considered, although no particular protocol can be endorsed (strong recommendation, low-quality evidence).[@wms-altitude-2024-fulltext]

Pharmacologic prophylaxis should only be considered for individuals with a history of HAPE, especially multiple episodes, and nifedipine is the preferred drug.[@wms-altitude-2024-fulltext] Nifedipine is recommended for prevention in HAPE-susceptible people (strong recommendation, moderate-quality evidence).[@wms-altitude-2024-fulltext] For adults with a history of HAPE, the listed oral extended-release regimens are:

- Extended-release nifedipine 20 mg orally every 8 hours.[@wms-altitude-2024-fulltext] [@web-fe0e783292de]
- Extended-release nifedipine 30 mg orally every 12 hours.[@wms-altitude-2024-fulltext] [@web-fe0e783292de]

Prophylaxis starts the day before ascent and continues until descent begins or the individual has spent 4 d at the highest elevation, perhaps up to 7 d after faster-than-recommended ascent; the 4- and 7-day durations have not been compared in systematic studies.[@wms-altitude-2024-fulltext]

For known susceptible individuals who are not candidates for nifedipine, tadalafil is recommended (strong recommendation, low-quality evidence); the listed dose is 10 mg orally every 12 hours.[@wms-altitude-2024-fulltext] Dexamethasone can be used for those who are candidates for neither nifedipine nor tadalafil (strong recommendation, low-quality evidence), although there is very little clinical experience with it for this purpose.[@wms-altitude-2024-fulltext] The supporting evidence is a small randomized, placebo-controlled trial in adults with previous HAPE, in which HAPE occurred less often with dexamethasone, taken twice daily during rapid ascent and the stay at altitude, than with placebo; the regimen studied was 8 mg every 12 hours.[@pmid-17015867] [@wms-altitude-2024-fulltext] In the trial, dexamethasone was given as capsules taken twice daily from the morning of the day before ascent, that is, orally; this regimen differs from the dexamethasone doses used for AMS and HACE.[@pmid-17015867]

Salmeterol should not be used for HAPE prevention (weak recommendation, moderate-quality evidence): the single supporting trial used very high doses often associated with tremor and tachycardia, and clinical experience at altitude is limited.[@wms-altitude-2024-fulltext] Acetazolamide should not be used for HAPE prevention in people with a history of HAPE on prior trips (strong recommendation, moderate-quality evidence); the relevant randomized trial was very small and did not show a significant preventive effect.[@wms-altitude-2024-fulltext] [@doi-10-1152-japplphysiol-00806-2021] Re-entry HAPE is different: acetazolamide may be considered for its prevention in people with a history of the disorder (weak recommendation, moderate-quality evidence).[@wms-altitude-2024-fulltext]

For altitude-naive children, the pediatric expert review finds no indication for HAPE prophylaxis.[@pmid-29470103] The 2008 UIAA pediatric consensus advises that drug prophylaxis to aid acclimatization be strictly avoided, citing a lack of data or experience at the time, with acetazolamide possibly warranted after medical advice when a rapid ascent is unavoidable.[@web-e32415dccf46] For previously affected children without underlying pulmonary hypertension, a 2018 single-centre expert approach suggests, for both classic and re-entry HAPE, one of three options: gradual ascent with a night or two at a medium elevation, supplemental oxygen started on arrival, or drug prophylaxis started 1–2 days before ascent and continued for 3–4 days at the final altitude, listing extended-release nifedipine, acetazolamide or amlodipine.[@pmid-29470103] Its acetazolamide option conflicts with the current guideline for classic HAPE: acetazolamide is not recommended after HAPE on prior trips and may be considered only for re-entry HAPE.[@wms-altitude-2024-fulltext] The 2018 authors themselves note that acetazolamide has not been described in the literature for HAPE prevention and that its use rests on physicians at altitude in Colorado prescribing it for re-entry HAPE.[@pmid-29470103] In one pediatric HAPE cohort, prophylactic medications prescribed to prevent further episodes varied and were provider dependent.[@web-f48748e26b71]

## Evidence Summary

The strongest mechanistic evidence supports excessive hypoxic pulmonary vasoconstriction, increased pulmonary microvascular pressure, and pressure-related failure of the blood-gas barrier.[@web-84edede531e0] Human bronchoscopy directly confirms protein-rich alveolar leakage, while systematic review supports an association between HAPE and impaired epithelial ion transport.[@doi-10-1016-s0196-0644-87-80745-x] [@doi-10-1038-srep30780]

Treatment and prevention recommendations follow the 2024 Wilderness Medical Society guideline, which grades each recommendation; several are strong recommendations resting on low-quality evidence, and nifedipine prophylaxis rests on moderate-quality evidence.[@wms-altitude-2024-fulltext] The 2020 educational review used for some clinical descriptions cites the older 2019 guideline, so its recommendation wording is not used where the 2024 guideline differs.[@doi-10-21980-j8c35x] [@wms-altitude-2024-fulltext]

The pediatric systematic review describes disease patterns but does not establish pediatric medication doses, oxygen targets, or evacuation modifications.[@doi-10-1002-ppul-26294] Pediatric HAPE regimens come only from expert sources, a 2008 consensus and a 2018 single-centre approach, which differ in nifedipine formulation; no pediatric trials were found, and the pediatric evidence is limited to case reports, retrospective observations and expert opinion.[@web-e32415dccf46] [@pmid-29470103]

## Controversies

Nifedipine's place in treatment has narrowed. The 2020 educational review presented it as first-line pharmacologic treatment, whereas the 2024 guideline recommends it only when descent is impossible or delayed and reliable oxygen or hyperbaric therapy is unavailable, noting that it may add nothing in well-monitored settings.[@doi-10-21980-j8c35x] [@wms-altitude-2024-fulltext] An older review had already restricted it to a bridge until descent when oxygen was unavailable.[@pmid-9383819]

Salmeterol reduced HAPE in one trial of susceptible people, but at doses often associated with side effects, and the 2024 guideline suggests it not be used for prevention.[@wms-altitude-2024-fulltext] Tadalafil prevented HAPE in a small trial in which some recipients developed severe AMS, which limits confidence in it relative to nifedipine.[@wms-altitude-2024-fulltext] [@web-33851e3f8fef]

An educational case discussion allowed sildenafil or tadalafil to be considered in addition to oxygen and nifedipine, whereas the 2024 guideline advises against combining nifedipine with a PDE5 inhibitor because of hypotension.[@web-e8b1606402b0] [@wms-altitude-2024-fulltext]

The contribution of impaired alveolar fluid clearance remains uncertain. Reduced ENaC-associated nasal potential difference is compatible with slower edema clearance, but nasal measurements are an imperfect surrogate for alveolar transport and have not been clinically validated for diagnosis or prognosis.[@doi-10-1038-srep30780]

## Knowledge Gaps

The complete causal sequence from hypoxic exposure to regional barrier failure remains incompletely understood. Pulmonary vascular pressure is central, but it does not alone explain why some people with high pulmonary artery pressure do not develop edema.[@pmid-9383819] The nonuniform-vasoconstriction explanation for patchy edema is strongly suggested by imaging but not yet fully proven.[@web-84edede531e0]

No systematic study has examined tadalafil or sildenafil for treatment of established HAPE, and no treatment dose is established.[@wms-altitude-2024-fulltext] The optimal duration of prophylaxis (4 versus 7 d) has not been studied systematically.[@wms-altitude-2024-fulltext] The dexamethasone prevention regimen rests on one small trial.[@pmid-17015867]

Pediatric drug therapy, oxygen targets, treatment in place and prophylaxis rest on expert opinion, case reports and retrospective observations rather than trials, and the expert sources differ on which calcium channel blocker to favour, on nifedipine formulation and on how the maximum dose is expressed.[@web-e32415dccf46] [@pmid-29470103] [@web-fe0e783292de] [@doi-10-1002-ppul-26294] [@web-f48748e26b71] The discharge and reascent criteria above come from guideline recommendations rather than trials of specific protocols.

Nasal potential difference requires prospective clinical validation before it can function as a diagnostic or prognostic test.[@doi-10-1038-srep30780] Genetic susceptibility beyond the unassociated ACE insertion/deletion polymorphism also remains uncertain.[@doi-10-1177-1470320319900039]

## Field Mistakes to Avoid

- **Delaying environmental treatment:** Descent and oxygen are the central therapies; medication is not an equivalent substitute.[@wms-altitude-2024-fulltext]
- **Making the patient self-exert during descent:** Exertion can further raise pulmonary artery pressure, so the patient's exertion is kept to a minimum.[@wms-altitude-2024-fulltext]
- **Anchoring on pneumonia:** Pneumonia remains an important mimic because cough, dyspnea, low-grade fever, leukocytosis, and infiltrates overlap with HAPE.[@doi-10-21980-j8c35x]
- **Treating a research criterion as a bedside gatekeeper:** HAPE is primarily a clinical diagnosis; the Lake Louise threshold is a research framework.[@doi-10-21980-j8c35x]
- **Combining pulmonary vasodilators:** Nifedipine is not combined with sildenafil or tadalafil because of the risk of hypotension.[@wms-altitude-2024-fulltext]
- **Giving diuretics or acetazolamide as HAPE treatment:** Both are recommended against; many patients are volume-depleted.[@wms-altitude-2024-fulltext]
- **Relying on salmeterol or acetazolamide for prophylaxis after HAPE on prior trips:** Neither is recommended; nifedipine is preferred. Re-entry HAPE is the exception for acetazolamide, which may be considered there.[@wms-altitude-2024-fulltext]
- **Dosing children with adult nifedipine regimens:** The listed regimens are adult regimens; amlodipine is preferred in children under 50 kg.[@web-fe0e783292de] Pediatric regimens come only from expert sources that differ in formulation, and a physician prescribes them.[@web-e32415dccf46] [@pmid-29470103]
- **Assuming hyperbaric improvement is durable:** Symptoms may recur after emergence from portable hyperbaric therapy.[@doi-10-21980-j8c35x]

## Board / Teaching Pearls

- HAPE is noncardiogenic but not simply a low-protein transudate: excessive pulmonary microvascular pressure can produce stress failure and protein-rich alveolar leakage.[@web-84edede531e0] [@doi-10-1016-s0196-0644-87-80745-x]
- The key hemodynamic distinction is elevated pulmonary microvascular pressure despite normal left atrial pressure.[@web-84edede531e0]
- Oxygen and descent interrupt the upstream hypoxic stimulus; nifedipine is an adjunct, and primary therapy only when descent, oxygen and hyperbaric therapy are all unavailable.[@wms-altitude-2024-fulltext]
- Impaired epithelial sodium transport may delay fluid resolution, but nasal potential difference is not a validated clinical test.[@doi-10-1038-srep30780]
- Re-entry HAPE is particularly prominent in pediatric literature, while pediatric-specific management remains poorly defined.[@doi-10-1002-ppul-26294] [@web-f48748e26b71]

## References

- **doi-10-21980-j8c35x** — *High Altitude Pulmonary Edema*
- **web-fe0e783292de** — *High-Altitude Travel and Altitude Illness | CDC Yellow Book™*
- **doi-10-1002-ppul-26294** — *High altitude pulmonary edema in children: A systematic review*
- **doi-10-1177-1470320319900039** — *Angiotensin-converting enzyme gene insertion/deletion polymorphism and high-altitude pulmonary edema: An updated meta-analysis*
- **web-f48748e26b71** — *High Altitude Pulmonary Edema in Children - PMC - NIH*
- **web-84edede531e0** — *High-Altitude Pulmonary Edema - PMC - NIH*
- **doi-10-1016-s0196-0644-87-80745-x** — *High-altitude pulmonary edema: pathophysiology and clinical review*
- **doi-10-1038-srep30780** — *Systematic review and meta-analysis of nasal potential difference in hypoxia-induced lung injury*
- **pmid-9383819** — *High altitude pulmonary edema - PubMed*
- **web-e8b1606402b0** — *High Altitude Pulmonary Edema - PMC - NIH*
- **web-33851e3f8fef** — *The role of phosphodiesterase inhibitors in the management ... - PMC*
- **pmid-12208214** — *Are sildenafil and theophylline effective in the prevention of high-altitude pulmonary edema? - PubMed*
- **doi-10-1152-japplphysiol-00806-2021** — *Effects of acetazolamide on pulmonary artery pressure and prevention of high-altitude pulmonary edema after rapid active ascent to 4,559 m*
- **web-563fe767cd9b** — *High Altitude Pulmonary Edema in a Healthy Pediatric Patient ...*
- **wms-altitude-2024-fulltext** — *Wilderness Medical Society Clinical Practice Guidelines for the Prevention, Diagnosis, and Treatment of Acute Altitude Illness: 2024 Update*
- **pmid-17015867** — *Both tadalafil and dexamethasone may reduce the incidence of high-altitude pulmonary edema: a randomized trial*
- **web-e32415dccf46** — *Consensus Statement of the UIAA Medical Commission Vol. 9: Children at Altitude (2008)*
- **spl-8ebcb33c-f43b-4b36-9f94-9774b2a59e06** — *PROCARDIA XL (nifedipine extended-release) — US prescribing information (DailyMed)*
- **spl-ff61b237-be8e-461b-8114-78c52a8ad0ae** — *ADCIRCA (tadalafil) — US prescribing information (DailyMed)*
- **spl-3bb9363e-b28d-4019-8aae-539233dca214** — *REVATIO (sildenafil) — US prescribing information (DailyMed)*
- **spl-4813b9dd-5f58-44bb-ad64-cdb331828080** — *Acetazolamide tablets — US prescribing information (DailyMed)*
- **spl-8c5375a7-7a0d-4af0-8b86-bc87698ac3d1** — *Dexamethasone tablets — US prescribing information (DailyMed)*
- **spl-7367289c-b0b0-466a-83e2-558e2985c29f** — *NORVASC (amlodipine) — US prescribing information (DailyMed)*
- **pmid-29470103** — *An Approach to Children with Pulmonary Edema at High Altitude (Liptzin et al., 2018)*
