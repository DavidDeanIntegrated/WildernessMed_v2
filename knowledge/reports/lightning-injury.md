---
id: lightning-injury
title: Lightning Injury — Recognition, Resuscitation, and Wilderness Disposition
domain: lightning
created: '2026-09-09'
last_updated: '2026-09-30'
evidence_through: '2026-09-09'
status: published
sources:
- wms-lightning-2014
- doi-10-1016-j-resuscitation-2004-12-014
- doi-10-1016-j-injury-2022-08-024
- doi-10-1016-j-emc-2024-02-021
- doi-10-1002-ccr3-71605
- doi-10-1007-s00417-025-06844-3
- doi-10-1007-s12024-023-00612-7
- doi-10-1111-1556-4029-70036
- doi-10-1016-0305-4179-85-90183-4
- doi-10-4103-0974-8237-110116
- doi-10-4103-ijccm-ijccm-325-18
- doi-10-7759-cureus-70773
- pmid-32515340
- doi-10-1016-j-wem-2016-02-006
- doi-10-1016-j-tjog-2019-11-001
- doi-10-7759-cureus-49096
- doi-10-4085-1062-6050-48-2-25
- doi-10-1212-con-0000000000000470
related:
- burns
- trauma-spine
- eye-emergencies
- mass-casualty-remote
- evac-decision
verification:
  automated: true
  verdict: pass
  sha256: 02aa96a7b44d619ecdcd89545c4e4f35f9707a3ea93c07f3684740b037080139
  raw_verdict: pass
  raw_sha256: 02aa96a7b44d619ecdcd89545c4e4f35f9707a3ea93c07f3684740b037080139
  verified_on: '2026-09-30'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Cardiorespiratory arrest
    kind: syndrome
    diagnostic_clues: []
    immediate_actions:
    - text: A lightning victim retains no residual electrical charge; touch and resuscitate
        immediately once the scene is otherwise safe.
      claim_ids:
      - c-resuscitation-3
      source_ids:
      - wms-lightning-2014
      - doi-10-1016-j-resuscitation-2004-12-014
    - text: Initially prioritize victims without vital signs or spontaneous respirations.
      claim_ids:
      - c-resuscitation-2
      qualifier: In a multiple-casualty lightning incident
      source_ids:
      - wms-lightning-2014
      - doi-10-1016-j-resuscitation-2004-12-014
      - doi-10-1016-j-injury-2022-08-024
    - text: Support ventilation as soon as possible.
      claim_ids:
      - c-resuscitation-5
      qualifier: Because cardiac activity may recover before respiratory arrest resolves
      source_ids:
      - wms-lightning-2014
    - text: Use current basic and advanced life-support algorithms, including trauma
        care when appropriate.
      claim_ids:
      - c-resuscitation-4
      source_ids:
      - wms-lightning-2014
      - doi-10-1016-j-resuscitation-2004-12-014
      - doi-10-1016-j-injury-2022-08-024
    - text: Use an AED as soon as possible after the strike if needed.
      claim_ids:
      - c-resuscitation-aed
      qualifier: ICAR/UIAA MedCom (2005) advice for lay responders, within standard
        life support
      source_ids:
      - doi-10-1016-j-resuscitation-2004-12-014
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E02
    label: Keraunoparalysis
    kind: syndrome
    diagnostic_clues:
    - text: Transient paralysis with pale, cool, cyanotic, or apparently pulseless
        limbs can mimic spinal cord injury or arterial occlusion.
      claim_ids:
      - c-neuro-1
      source_ids:
      - wms-lightning-2014
      - doi-10-1016-0305-4179-85-90183-4
      - doi-10-1002-ccr3-71605
      - pmid-32515340
    immediate_actions:
    - text: Check a central pulse before starting CPR when an extremity appears pulseless.
      claim_ids:
      - c-neuro-2
      qualifier: When keraunoparalysis is suspected
      source_ids:
      - wms-lightning-2014
      - doi-10-7759-cureus-70773
    - text: Arrange hospital observation.
      claim_ids:
      - c-neuro-3
      qualifier: For patients with keraunoparalysis
      source_ids:
      - wms-lightning-2014
    - text: Maintain spinal precautions and obtain diagnostic imaging.
      claim_ids:
      - c-neuro-7
      qualifier: When neurologic deficits persist despite resolution of limb pallor
        or pulselessness
      source_ids:
      - wms-lightning-2014
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E03
    label: High-risk injury
    kind: situation
    diagnostic_clues:
    - text: High-risk indicators are suspected direct strike, loss of consciousness,
        focal neurologic complaint, chest pain or dyspnea, major trauma, cranial or
        leg burns or extensive burns, and pregnancy.
      claim_ids:
      - c-evacuation-2
      source_ids:
      - wms-lightning-2014
    - text: A Revised Trauma Score less than 4 is the high-risk major-trauma threshold.
      claim_ids:
      - n-high-risk-1
      source_ids:
      - wms-lightning-2014
    - text: Burns greater than 10% TBSA are a high-risk indicator.
      claim_ids:
      - n-high-risk-2
      source_ids:
      - wms-lightning-2014
    immediate_actions: []
    evacuation_criteria:
    - text: Immediately evacuate victims with high-risk indicators.
      claim_ids:
      - c-evacuation-1
      qualifier: Once the scene is safe for rescuers
      source_ids:
      - wms-lightning-2014
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E04
    label: Cardiac risk
    kind: situation
    diagnostic_clues:
    - text: High-risk patients, including direct-strike victims and those with chest
        pain or dyspnea, require cardiac screening after evacuation.
      claim_ids:
      - c-cardiac-1
      source_ids:
      - wms-lightning-2014
    immediate_actions:
    - text: Obtain a screening ECG and echocardiography after evacuation.
      claim_ids:
      - c-cardiac-5
      qualifier: For high-risk patients, including direct-strike victims and those
        with chest pain or dyspnea
      source_ids:
      - wms-lightning-2014
    - text: Provide telemetry for a minimum of 24 hours.
      claim_ids:
      - c-cardiac-3
      - n-cardiac-1
      qualifier: After a direct strike or an abnormal screening ECG or echocardiogram
      source_ids:
      - wms-lightning-2014
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Routine cardiac-marker screening has limited clinical utility.
      claim_ids:
      - c-cardiac-2
      qualifier: Marker elevation is not typically prognostic and does not correlate
        with anatomic lesions
      source_ids:
      - wms-lightning-2014
  - id: E05
    label: Active lightning threat
    kind: situation
    diagnostic_clues: []
    immediate_actions:
    - text: If thunder can be heard, seek shelter immediately; in wilderness settings,
        immediately avoid or leave exposed high-risk terrain.
      claim_ids:
      - c-prevention-1
      qualifier: Exposed high-risk terrain includes ridgelines and summits
      source_ids:
      - wms-lightning-2014
    - text: Wait a minimum of 30 minutes after the last thunderclap before resuming
        outdoor activity.
      claim_ids:
      - c-prevention-3
      - n-prevention-1
      source_ids:
      - wms-lightning-2014
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Do not rely on flash-to-thunder timing calculations to determine safety.
      claim_ids:
      - c-prevention-2
      qualifier: Incorrect calculation or pairing may create false reassurance
      source_ids:
      - wms-lightning-2014
  - id: E06
    label: Pregnancy
    kind: situation
    diagnostic_clues: []
    immediate_actions: []
    evacuation_criteria:
    - text: Evacuate to a hospital for maternal injury screening and fetal monitoring.
      claim_ids:
      - c-pregnancy-1
      - n-pregnancy-3
      qualifier: For pregnant lightning victims greater than 20 weeks’ gestation
      source_ids:
      - wms-lightning-2014
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E07
    label: Follow-up
    kind: situation
    diagnostic_clues: []
    immediate_actions:
    - text: Counsel the victim and family to watch for neuropsychiatric symptoms and
        to seek mental-health care if they appear.
      claim_ids:
      - c-neuro-psych-2
      - c-neuro-psych-1
      qualifier: Memory, concentration, mood or behavior problems typically develop
        days to weeks after the strike
      source_ids:
      - wms-lightning-2014
    - text: Arrange neurologist follow-up as soon as medically feasible for delayed
        neurologic symptoms.
      claim_ids:
      - c-neuro-6
      source_ids:
      - wms-lightning-2014
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
published: '2026-09-30'
---

## 30-Second Field Summary

- **Cardiorespiratory arrest:** A lightning victim retains no residual electrical charge. Once the scene is otherwise safe, touch and resuscitate immediately. In a multiple-casualty strike, initially prioritize victims without vital signs or spontaneous respirations; support ventilation as soon as possible and follow current basic and advanced life-support algorithms, including trauma care when appropriate. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014] Within that care, use an AED as soon as possible if needed; the 2005 ICAR/UIAA guideline gives this advice for lay responders. [@doi-10-1016-j-resuscitation-2004-12-014] Case reports describe survival with intact neurologic function after immediate resuscitation. [@wms-lightning-2014]
- **Keraunoparalysis:** Transient weakness with a pale, cool, cyanotic, or apparently pulseless limb may mimic spinal cord injury or arterial occlusion. Check a central pulse before starting CPR, arrange hospital observation, and maintain spinal precautions with diagnostic imaging if neurologic deficits persist after limb pallor or pulselessness resolves. [@wms-lightning-2014] [@doi-10-7759-cureus-70773]
- **High-risk injury:** Once rescuer safety permits, immediately evacuate victims with high-risk indicators. These include suspected direct strike, loss of consciousness, focal neurologic complaint, chest pain or dyspnea, major trauma defined by a Revised Trauma Score less than 4, cranial burns, leg burns or burns greater than 10% TBSA, and pregnancy. [@wms-lightning-2014]
- **Cardiac risk:** After evacuation, high-risk patients, including direct-strike victims and those with chest pain or dyspnea, should receive ECG and echocardiographic screening. A direct strike or abnormal screening ECG or echocardiogram requires telemetry for a minimum of 24 hours. [@wms-lightning-2014]
- **Follow-up:** Counsel the victim and family to watch for memory, concentration, mood or behavior problems, which typically appear days to weeks later, and to seek mental-health care if they do. Refer delayed neurologic symptoms to a neurologist as soon as medically feasible. [@wms-lightning-2014]
- **Active lightning threat:** If thunder can be heard, seek shelter immediately; in wilderness settings, immediately avoid or leave exposed high-risk terrain such as ridgelines or summits. Do not rely on flash-to-thunder calculations. [@wms-lightning-2014]
- **Pregnancy:** A pregnant lightning victim greater than 20 weeks’ gestation should be evacuated to a hospital for maternal injury screening and fetal monitoring. [@wms-lightning-2014]

## Why It Matters

Lightning injury is not simply a high-voltage electrical burn. Its enormous current is delivered over an extremely brief interval, so much of it passes over the body as flashover instead of producing the prolonged deep-tissue current exposure typical of industrial electrocution. Because external damage does not predict the severity of internal injury, limited external burns may coexist with catastrophic cardiac, respiratory, neurologic, or traumatic injury. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014] A case report's discussion adds that lightning differs from more common residential and industrial high-voltage injuries. [@doi-10-1016-j-wem-2016-02-006]

The most time-sensitive exception to ordinary casualty triage arises from the sequence of cardiopulmonary recovery. Cardiac automaticity may return while medullary respiratory function remains suppressed. Without ventilation, persistent apnea then causes hypoxemia and a secondary cardiac arrest. This physiology makes an apparently lifeless lightning victim potentially salvageable and supports reverse triage in a multiple-casualty strike. The model rests mainly on animal work and clinical reports rather than controlled human study, but both wilderness guidelines converge on the same operational consequence. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014]

## Epidemiology and Risk Factors

Lightning injury is a worldwide problem concentrated in settings where thunderstorms intersect with outdoor exposure and inadequate shelter. Rural populations, outdoor workers, hikers, climbers, paddlers, swimmers, and groups remaining on exposed terrain are recurrent risk populations in the wilderness literature. [@wms-lightning-2014]

Mechanism matters. Injury can follow a direct strike, contact with a struck object, side splash from a nearby object or person, ground current, or an upward streamer; blast effects and falls add secondary trauma. Direct strikes are uncommon but are particularly associated with cardiovascular collapse, whereas side splash and ground current account for much of the overall injury burden. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014]

Terrain changes exposure. Summits, ridgelines, isolated trees, open ground, exposed water, ski lifts, and similar tall or conductive structures create recognizable hazards. Wilderness risk is amplified because substantial enclosed buildings and hardtop vehicles may be unavailable, communications may fail, and rescuers may remain exposed to the same storm. [@wms-lightning-2014]

## Pathophysiology

A lightning discharge delivers a massive current over a very short period. Brief exposure limits total energy transfer and commonly produces flashover across wet skin. Sweat or rain may vaporize, producing superficial linear injury, while heated metal or melting synthetic fabric can create focal deeper burns. Unlike prolonged alternating-current exposure, lightning does not characteristically produce sustained tetany. These features separate lightning from household or industrial electrical injury and help explain why the skin can substantially underrepresent internal physiologic injury. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014]

The classic cardiac model begins with near-simultaneous myocardial depolarization, producing asystole; ventricular fibrillation is also observed. Cardiac automaticity may recover before the medullary respiratory center does. Persistent apnea then drives hypoxemia, which can precipitate secondary arrest and dysrhythmia. This sequence is clinically important because ventilation may be the intervention that carries a patient through the interval between cardiac and respiratory recovery. The evidence for this sequence comes from animal models and case reports rather than from prospective human experiments. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014]

Neurologic injury spans immediate transient dysfunction, immediate structural injury, secondary trauma, and delayed syndromes. Keraunoparalysis is the distinctive transient phenotype: weakness or paralysis accompanies pallor, coolness, cyanosis, sensory disturbance, and sometimes absent peripheral pulses. Autonomic overstimulation with intense vasospasm is the leading explanation, but it remains postulated rather than definitively demonstrated. The vascular appearance can be dramatic enough to resemble arterial occlusion, while the weakness can resemble spinal cord injury. Spontaneous improvement supports the diagnosis, but does not initially exclude structural trauma. [@wms-lightning-2014] [@doi-10-1016-0305-4179-85-90183-4] [@pmid-32515340] Many delayed neurologic syndromes have been reported after lightning strike, but their causal relationship to the strike has not been clearly established and their pathophysiology is not yet understood. [@wms-lightning-2014]

A Lichtenberg figure is a transient, fern-like erythematous marking rather than a thermal burn. Histology in two fatal case reports showed no hemorrhage, inflammation, or tissue destruction of the kind expected of a burn within the figures; one showed only subtle dermal capillary dilatation. That finding offers a plausible explanation for rapid disappearance, but the mechanism remains unsettled because the evidence consists of isolated forensic observations. [@wms-lightning-2014] [@doi-10-1007-s12024-023-00612-7] [@doi-10-1111-1556-4029-70036]

## Clinical Presentation

The immediate presentation ranges from no apparent injury to simultaneous cardiac and respiratory arrest. Survivors may have transient loss of consciousness, confusion, amnesia, seizure, headache, paresthesia, weakness, focal neurologic deficits, chest pain, dyspnea, burns, hearing loss, visual symptoms, or injuries from a fall or blast. [@wms-lightning-2014]

Keraunoparalysis deserves explicit recognition. Affected limbs may be weak or insensate and appear pale, cool, cyanotic, or pulseless. It usually resolves within several hours, but that natural history cannot safely distinguish it at first contact from spinal cord injury or arterial occlusion. Persistent neurologic deficits after limb pallor or pulselessness resolves increase concern for structural neurologic injury. [@wms-lightning-2014] [@doi-10-1016-0305-4179-85-90183-4] [@pmid-32515340]

Skin findings include superficial linear burns, punctate burns, focal full-thickness burns, and Lichtenberg figures. The lightning “tip-toe” sign consists of small (usually less than 1 cm) full-thickness burns at the distal toes or sole of the foot. A Lichtenberg figure generally appears within 1 hour and resolves in less than 24 hours. It strongly supports lightning exposure in the appropriate context, but a reported industrial electrical-contact case means it is not absolutely specific. [@wms-lightning-2014] [@doi-10-1007-s12024-023-00612-7]

Cardiovascular findings range from transient ECG abnormalities to cardiomyopathy, pericarditis, dysrhythmia, shock, or arrest. Described initial cardiovascular effects include ECG changes (ST elevation and QT prolongation), atrial fibrillation, cardiomyopathy, and elevated cardiac markers; most of these findings resolve within 3 days, although pericarditis may recur months later. ST elevation may suggest a localizing vascular lesion, but coronary angiography may be normal. Delayed cardiac symptoms and ECG changes have been reported as far out as 3 days after injury. Cardiac-marker elevation may occur, but is not typically prognostic and does not reliably correspond to an anatomic lesion. [@wms-lightning-2014]

Ocular injury may involve cataract, macular or retinal injury, and optic-nerve injury. Cataracts have appeared from 2 days to 4 years after lightning injury. Estimates from the broader ocular literature are difficult to apply to lightning because electrical and lightning trauma were pooled and the evidence was dominated by case reports and case series. [@wms-lightning-2014] [@doi-10-1007-s00417-025-06844-3]

Tympanic-membrane rupture, hearing loss, and vestibular symptoms may follow blast and electrical effects. Pregnancy is especially concerning because serious fetal injury or death can occur despite maternal survival and relatively minor maternal findings. [@wms-lightning-2014] [@doi-10-1016-j-wem-2016-02-006] [@doi-10-1016-j-tjog-2019-11-001]

## Field Assessment

Begin with rescuer safety. A lightning victim retains no residual charge and can be touched immediately once the scene is otherwise safe. An ongoing storm, however, may continue to threaten the casualty, ground rescuers, and aircraft. The 2005 ICAR/UIAA mountain-rescue guideline frames this as a balance between postponing evacuation and moving the casualty rapidly to a lower-risk location. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014]

Assess airway, breathing, and circulation promptly. In a multiple-casualty incident, initially prioritize victims without vital signs or spontaneous respirations. Support ventilation as soon as possible because cardiac activity may return while respiratory arrest persists. Use current basic and advanced life-support algorithms and incorporate trauma care when appropriate; WMS recommends following current advanced life-support guidelines for lightning victims requiring resuscitation. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014]

Then assess for the findings that alter evacuation priority:

- Suspected direct strike, loss of consciousness, focal neurologic complaint, chest pain, or dyspnea. [@wms-lightning-2014]
- Major trauma, defined by a Revised Trauma Score less than 4. [@wms-lightning-2014]
- Cranial burns, leg burns, or burns greater than 10% TBSA. [@wms-lightning-2014]
- Pregnancy. [@wms-lightning-2014]

Perform a focused neurologic and vascular assessment of weak limbs. When an extremity appears pulseless in suspected keraunoparalysis, check a central pulse before initiating CPR. The precaution comes from WMS guidance, alongside a case report in which transient hemiparesis was evaluated as keraunoparalysis. [@wms-lightning-2014] [@doi-10-7759-cureus-70773]

Examine for associated trauma, burns, Lichtenberg figures, visual symptoms, and hearing injury. All lightning victims should have an initial assessment of tympanic-membrane integrity. External injury burden is an unreliable measure of internal injury severity. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014]

## Differential Diagnosis

The differential depends on the dominant presentation:

- **Unresponsiveness or arrest:** primary lightning-associated cardiorespiratory arrest, secondary hypoxic arrest, or severe traumatic injury. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014]
- **Weakness or paralysis:** keraunoparalysis, spinal cord injury, intracranial hemorrhage or infarction, peripheral nerve injury, arterial occlusion, or an electrolyte abnormality. Keraunoparalysis can resemble both spinal injury and limb ischemia. [@wms-lightning-2014] [@pmid-32515340] [@doi-10-1002-ccr3-71605]
- **Altered mental status or seizure:** transient lightning-associated neurologic dysfunction, hypoxic brain injury, intracranial trauma, or a delayed neurologic syndrome. [@wms-lightning-2014]
- **Skin markings:** Lichtenberg figure, superficial or full-thickness lightning burn, punctate arcing injury, or unrelated traumatic or inflammatory skin disease. [@wms-lightning-2014] [@doi-10-1007-s12024-023-00612-7] [@doi-10-7759-cureus-49096]
- **Chest symptoms:** dysrhythmia, cardiomyopathy, pericarditis, myocardial injury, or thoracic trauma. [@wms-lightning-2014]

Rhabdomyolysis and electrolyte abnormalities can accompany keraunoparalysis, including in the absence of acute kidney injury or myoglobinuria. That association comes from case-level evidence and does not establish a routine testing or prophylactic fluid protocol for all lightning victims. [@doi-10-1002-ccr3-71605]

## Management

### Resuscitation

Once the scene is otherwise safe, make immediate patient contact; residual electrical charge is not a hazard. In multiple casualties, use reverse triage by initially prioritizing victims without vital signs or spontaneous respirations. Begin airway, breathing, and circulation care, support ventilation promptly, and follow current basic and advanced life-support algorithms with trauma care when indicated. WMS gives reverse triage a grade 1C recommendation and following current advanced life-support guidelines a grade 1B recommendation. [@wms-lightning-2014] The 2005 ICAR/UIAA guideline specifies that standard life support includes use of an AED by lay responders as soon as possible after the strike, if necessary. [@doi-10-1016-j-resuscitation-2004-12-014]

WMS notes numerous case reports of survival with intact neurologic function in lightning victims who received immediate resuscitation, and states that mortality from cardiac arrest is lower in lightning victims than in cardiac arrest in the general population. [@wms-lightning-2014] The 2005 ICAR/UIAA guideline states that lightning victims benefit from prolonged resuscitation efforts, since some survive prolonged CPR without major sequelae; it gives no duration. [@doi-10-1016-j-resuscitation-2004-12-014] These are observations about outcome, not a prognostic tool or a rule for when to stop resuscitation.

The guideline does not define a lightning-specific defibrillation parameter or an optimal duration of resuscitation. Its recommendation is to use current advanced life-support guidance rather than a separate lightning algorithm. [@wms-lightning-2014]

### Neurologic injury and keraunoparalysis

Check a central pulse before starting CPR when keraunoparalysis makes a limb appear pulseless. Patients with keraunoparalysis should undergo hospital observation. Maintain spinal precautions and obtain diagnostic imaging when neurologic deficits persist despite resolution of limb pallor or pulselessness. Lightning victims with loss of consciousness or a persistently abnormal neurologic examination should receive head computed tomography. These are grade 1C WMS recommendations. [@wms-lightning-2014]

Delayed neurologic symptoms warrant neurologist follow-up as soon as medically feasible, a grade 2C recommendation. [@wms-lightning-2014]

Psychiatric and cognitive dysfunction is also described after lightning strike: memory and concentration deficits, and behavioral problems including depression, sleep disturbance, emotional lability and aggressive behavior, typically developing days to weeks after the strike, usually after the person has returned from the wilderness. Primary providers should counsel the victim and family to watch for these symptoms and to seek specialized care from a mental health professional if they appear, a grade 1C WMS recommendation. [@wms-lightning-2014]

Reported keraunoparalysis cases were managed conservatively with analgesia, or in one case with a parenteral corticosteroid, and a review argues that recognising keraunoparalysis prevents unnecessary methylprednisolone administration and its complications. No comparative evidence establishes steroid benefit, and neither the WMS guideline nor the ICAR/UIAA guideline includes a steroid regimen. Keraunoparalysis is therefore recognized and observed rather than treated with a proven disease-modifying drug. [@doi-10-4103-ijccm-ijccm-325-18] [@doi-10-7759-cureus-70773] [@doi-10-4103-0974-8237-110116]

### Cardiovascular evaluation

After evacuation, high-risk patients—including direct-strike victims and those with chest pain or dyspnea—should receive a screening ECG and echocardiography. Patients with a direct strike or an abnormal screening ECG or echocardiogram should receive telemetry for a minimum of 24 hours. Both are grade 1C recommendations. [@wms-lightning-2014]

Routine cardiac-marker screening has limited clinical utility because elevation is not usually prognostic and does not correlate reliably with anatomic lesions; WMS grades this 2C. Patients who are discharged should be told to return for new chest pain or dyspnea because delayed or recurrent pericarditis and cardiomyopathy can occur, a grade 1C recommendation. [@wms-lightning-2014]

### Burns and skin findings

Lichtenberg figures require no direct treatment, but their presence should prompt evaluation for other effects of lightning injury. In limited case series, superficial lightning burns involving less than 20% of total body surface area tend to heal quickly and may receive routine burn care. These are grade 1C recommendations; WMS gives no further burn-treatment recommendations. [@wms-lightning-2014]

Lightning differs from other high-voltage injuries: a case report's discussion notes that, because the exposure is extremely brief, lightning rarely causes the tissue breakdown that leads to myoglobinuric renal failure, and victims therefore do not typically require aggressive fluid boluses. [@doi-10-1016-j-wem-2016-02-006] That is a statement about the usual case, not a reason to ignore muscle injury: another case report describes rhabdomyolysis and electrolyte disturbance coexisting with keraunoparalysis without acute kidney injury or myoglobinuria. [@doi-10-1002-ccr3-71605] One case report advises blood tests including myoglobin, electrolytes, renal function, creatine kinase, coagulation and troponin in every lightning patient; that is a single report's recommendation, not a validated standard. [@doi-10-7759-cureus-70773]

### Eye, ear, and pregnancy

All survivors of a high-risk lightning strike and any victim who develops vision loss should receive ophthalmologic evaluation as soon as medically feasible. Evidence for the optimal screening schedule is poor, and the available systematic review combines lightning with other electrical trauma. [@wms-lightning-2014] [@doi-10-1007-s00417-025-06844-3]

Assess tympanic-membrane integrity in every lightning victim; arrange otolaryngology follow-up for hearing loss. [@wms-lightning-2014]

Pregnant lightning victims greater than 20 weeks’ gestation should be evacuated to a hospital for maternal injury screening and fetal monitoring. The recommendation is grade 1C, but the optimal type and duration of fetal monitoring are not defined. [@wms-lightning-2014]

## Evacuation Decision

Once the scene is safe for rescuers, immediately evacuate patients with WMS high-risk indicators: suspected direct strike, loss of consciousness, focal neurologic complaint, chest pain or dyspnea, major trauma defined by a Revised Trauma Score less than 4, cranial burns, leg burns, burns greater than 10% TBSA, or pregnancy. Lower-risk victims should be triaged according to their injuries and overall medical condition. This disposition recommendation is grade 1C. [@wms-lightning-2014]

Specific destination-dependent needs include:

- Hospital observation for keraunoparalysis. [@wms-lightning-2014]
- ECG and echocardiographic screening after evacuation for high-risk patients, including direct-strike victims and those with chest pain or dyspnea. [@wms-lightning-2014]
- Telemetry for a minimum of 24 hours after a direct strike or an abnormal screening ECG or echocardiogram. [@wms-lightning-2014]
- Head computed tomography after loss of consciousness or with a persistently abnormal neurologic examination. [@wms-lightning-2014]
- Hospital maternal injury screening and fetal monitoring when gestation is greater than 20 weeks. [@wms-lightning-2014]
- Ophthalmologic evaluation as soon as medically feasible after a high-risk strike or with vision loss. [@wms-lightning-2014]

The 2005 ICAR/UIAA consensus recommended hospital transport and observation for all lightning victims. WMS takes a narrower approach: immediate evacuation is recommended for high-risk patients, while lower-risk patients are triaged by injury and overall condition. No validated low-risk discharge rule or universal observation period for an asymptomatic patient with normal testing has been established. [@doi-10-1016-j-resuscitation-2004-12-014] [@wms-lightning-2014]

During an ongoing thunderstorm, evacuation itself may expose rescuers and the casualty. The 2005 ICAR/UIAA guideline advises balancing postponement against rapid movement to a lower-risk location, with rescuer safety remaining central. [@doi-10-1016-j-resuscitation-2004-12-014]

## Prevention

If thunder can be heard, seek shelter immediately. In wilderness settings, immediately avoid or leave exposed high-risk terrain such as ridgelines and summits. Do not rely on flash-to-thunder timing calculations, which can create false reassurance through incorrect calculation or incorrect pairing of a flash and thunderclap. Wait a minimum of 30 minutes after the last thunderclap before resuming outdoor activity. These WMS recommendations are grade 1C. [@wms-lightning-2014]

The safest available shelter is a large enclosed building away from doors and windows, followed by a metal-topped hardtop vehicle with doors and windows closed. If neither is available in the wilderness, a deep cave, a location far inside dense forest, or a deep ravine is safer than an open exposed area. Avoid shallow caves, solitary trees, and open shelters because of side-splash and ground-current risk; tents do not provide adequate lightning protection. [@wms-lightning-2014]

Separate exposed group members by greater than 20 feet and establish a lightning safety plan that addresses local weather, terrain, shelter, and evacuation routes. A lightning-detection device may augment, but must not supersede, that plan. Evidence supporting personal detectors is uncertain and was described by WMS as non-peer-reviewed and largely manufacturer based. [@wms-lightning-2014]

Avoid mountain peaks and ridgelines during the afternoon, when thunderstorms are most frequent. During a lightning storm, swimmers should leave the water and seek shelter; rafters and kayakers should move ashore and away from the water’s edge as soon as possible. [@wms-lightning-2014]

WMS recommends the lightning crouch only as a last resort when a strike appears imminent and other prevention strategies have failed. The position minimizes ground contact by keeping the feet together while crouching or sitting. It carries a grade 2C recommendation, and the guideline places it as a last resort rather than as primary prevention. [@wms-lightning-2014]

## Evidence Summary

The Wilderness Medical Society guideline remains the principal wilderness-specific authority cited here. Most of its operational recommendations are graded 1C: strong recommendations resting on low-quality evidence, generally case reports, case series, indirect evidence, and expert judgment. Following current advanced life-support guidelines carries a grade 1B recommendation. The lightning crouch, detector use, routine cardiac-marker guidance, and delayed neurologic follow-up carry grade 2C recommendations. [@wms-lightning-2014]

An evidence review that systematically searched reviews and guidelines graded the available reviews and guidelines as low to moderate evidence. Prospective trials are largely absent, and the WMS guideline itself emphasizes that most data are small retrospective reports or series. Consequently, the consistency of these guideline recommendations is not a sign of high-certainty comparative evidence. [@doi-10-1016-j-injury-2022-08-024] [@wms-lightning-2014]

The evidence is strongest as consensus about immediate priorities: rescuer safety, reverse triage, early ventilation, standard resuscitation, trauma assessment, and expedited evacuation of high-risk patients. It is much weaker for screening breadth, observation duration outside defined cardiac risk, delayed sequelae, and disease-specific treatments.

## Controversies

**Flash-to-thunder calculations.** The 2005 ICAR/UIAA guideline used a flash-to-thunder criterion as part of its safety rule. WMS subsequently advised against relying on such calculations because incorrect timing or pairing can create false reassurance. Both retain a 30-minute post-storm waiting period; the 2014 WMS guideline states it as waiting a minimum of 30 minutes after hearing the last thunderclap. [@doi-10-1016-j-resuscitation-2004-12-014] [@wms-lightning-2014]

**Disposition breadth.** ICAR/UIAA advocated hospital transport and observation for all victims. WMS recommends immediate evacuation for high-risk patients and bases lower-risk evacuation on injuries and overall condition. No validated low-risk rule resolves this difference. [@doi-10-1016-j-resuscitation-2004-12-014] [@wms-lightning-2014]

**Specificity of Lichtenberg figures.** WMS described the figure as pathognomonic, whereas a forensic case report cites a reported high-voltage industrial-contact case. In practice, the finding is strongly supportive of lightning in the correct setting but not absolutely specific. [@wms-lightning-2014] [@doi-10-1007-s12024-023-00612-7]

**Mechanism of Lichtenberg figures.** Recent forensic observations support transient dermal capillary dilatation rather than hemorrhage, inflammation, or thermal injury. The evidence remains limited to case observations and does not fully explain why the pattern forms. [@doi-10-1007-s12024-023-00612-7] [@doi-10-1111-1556-4029-70036]

**Keraunoparalysis treatment.** Corticosteroids have appeared in case reports, but WMS provides no steroid regimen and comparative evidence has not established benefit. [@doi-10-4103-ijccm-ijccm-325-18] Observation and exclusion of persistent structural injury remain the guideline-supported approach. [@wms-lightning-2014]

**Electrical traumatic optic neuropathy.** High-dose corticosteroids and surgical decompression have been discussed, but targeted evidence has not established benefit in electrical or lightning trauma. [@doi-10-1007-s00417-025-06844-3]

## Knowledge Gaps

Prospective evidence for lightning resuscitation, cardiac screening, observation, and wilderness disposition is lacking. The optimal duration of resuscitation after lightning-associated arrest is not established. The 2005 ICAR/UIAA guideline states that lightning victims benefit from prolonged resuscitation efforts, citing survival after prolonged CPR, whereas one case report's discussion states that patients who do not regain pulses within 20 to 30 minutes are unlikely to survive; neither is a validated rule for when to stop resuscitation. Neither guideline held here defines a lightning-specific defibrillation strategy; WMS directs clinicians to current advanced life-support guidance, within which ICAR/UIAA advises early lay-responder AED use. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014] [@doi-10-1016-j-wem-2016-02-006]

No validated low-risk discharge rule or universal observation period exists for an asymptomatic lightning victim with normal testing. [@wms-lightning-2014] [@doi-10-1016-j-resuscitation-2004-12-014] The appropriate role of routine creatine kinase, urine myoglobin, renal testing, and prophylactic fluids also remains uncertain. Case reports establish that muscle injury and electrolyte abnormalities can occur, but not whom to test or treat routinely. [@doi-10-1002-ccr3-71605]

The incidence, mechanism, and best confirmatory strategy for keraunoparalysis remain uncertain. Autonomic overstimulation and vasospasm provide a coherent explanation for transient paralysis with limb ischemic appearance, but they have not been definitively established in affected patients. [@wms-lightning-2014] [@doi-10-1016-0305-4179-85-90183-4]

The true frequency and natural history of delayed neurologic, neuropsychiatric, auditory, and ocular sequelae are poorly defined. [@wms-lightning-2014] Ocular evidence combines electrical with lightning injuries, and the available systematic review may overrepresent severe or unusual cases that are more likely to be published. The effectiveness and optimal schedule of ophthalmologic follow-up are unknown. [@doi-10-1007-s00417-025-06844-3]

Pregnancy guidance rests on very small numbers of lightning cases. Serious fetal injury may occur despite mild maternal findings, but the best type and duration of fetal monitoring have not been established. [@wms-lightning-2014] [@doi-10-1016-j-wem-2016-02-006]

## Field Mistakes to Avoid

- **Waiting because the victim might still be charged.** A lightning victim retains no residual electrical charge; once the scene is otherwise safe, immediate contact and resuscitation are appropriate. [@wms-lightning-2014]
- **Applying ordinary mass-casualty triage to apneic lightning victims.** In multiple casualties, initially prioritize those without vital signs or spontaneous respirations and support ventilation promptly. [@wms-lightning-2014]
- **Calling an apparently pulseless limb cardiac arrest without checking centrally.** Keraunoparalysis can abolish a peripheral pulse; check a central pulse before starting CPR. [@wms-lightning-2014]
- **Assuming transient paralysis excludes trauma.** Maintain spinal precautions and obtain imaging if neurologic deficits persist after pallor or pulselessness resolves. [@wms-lightning-2014]
- **Judging internal injury by the burn surface.** External damage may be limited despite major cardiac, respiratory, neurologic, or traumatic injury. [@doi-10-1016-j-resuscitation-2004-12-014]
- **Treating a Lichtenberg figure as a thermal burn.** It is a transient erythematous marking requiring evaluation for associated injury, not direct burn treatment. [@wms-lightning-2014]
- **Importing routine high-voltage protocols.** Lightning differs from prolonged electrical contact; routine cardiac markers, universal muscle-injury testing, and prophylactic fluid strategies are not established for every lightning victim. [@doi-10-1016-j-wem-2016-02-006] [@wms-lightning-2014] [@doi-10-1002-ccr3-71605]
- **Using flash-to-thunder timing to declare safety.** WMS advises against relying on that calculation because it may create false reassurance. [@wms-lightning-2014]
- **Mistaking a tent, shallow cave, solitary tree, or open shelter for protection.** These locations do not provide the protection of a substantial enclosed building or hardtop vehicle. [@wms-lightning-2014]

## Board / Teaching Pearls

- Lightning arrest is unusual because cardiac automaticity may recover before respiratory drive; untreated apnea can therefore produce secondary hypoxic arrest. [@wms-lightning-2014]
- Reverse triage means initially prioritizing lightning casualties without vital signs or spontaneous respirations in a multiple-casualty event. [@wms-lightning-2014]
- A lightning victim does not retain electrical charge. The continuing danger is the storm, not the patient. [@wms-lightning-2014]
- Keraunoparalysis combines transient weakness with striking peripheral vascular findings and can mimic both spinal cord injury and arterial occlusion. [@wms-lightning-2014] [@pmid-32515340]
- A Lichtenberg figure is fern-like erythema, not a burn. It strongly supports lightning exposure but may not be absolutely specific. [@wms-lightning-2014] [@doi-10-1007-s12024-023-00612-7]
- External burns are a poor proxy for internal injury severity. Lightning is not simply industrial electrocution outdoors. [@doi-10-1016-j-resuscitation-2004-12-014]
- High-risk disposition hinges on strike mechanism, neurologic and cardiopulmonary symptoms, trauma, burn distribution and extent, and pregnancy—not on apparent wellness alone. [@wms-lightning-2014]
- Maternal appearance can be falsely reassuring after lightning exposure; fetal injury may be severe despite maternal survival and minor findings. [@doi-10-1016-j-wem-2016-02-006]

## References

- **wms-lightning-2014.** *Wilderness Medical Society Practice Guidelines for the Prevention and Treatment of Lightning Injuries: 2014 Update.*
- **doi-10-1016-j-resuscitation-2004-12-014.** *Lightning injuries: prevention and on-site treatment in mountains and remote areas. Official guidelines of the ICAR and UIAA MEDCOM.*
- **doi-10-1016-j-injury-2022-08-024.** *A shocking injury: A clinical review of lightning injuries highlighting pitfalls and a treatment protocol.*
- **doi-10-1002-ccr3-71605.** *Lightning-Induced Keraunoparalysis and Rhabdomyolysis: A Case Report.*
- **doi-10-1007-s00417-025-06844-3.** *Ophthalmological manifestations, visual outcomes, and treatment of electrical and lightning trauma: A Systematic Review.*
- **doi-10-1007-s12024-023-00612-7.** *Lichtenberg figures—morphological findings.*
- **doi-10-1111-1556-4029-70036.** *Negative histopathology of Lichtenberg figures in lightning deaths supports physiologic phenomena as the cause.*
- **doi-10-1016-0305-4179-85-90183-4.** *Keraunoparalysis, a ‘specific’ lightning injury.*
- **doi-10-7759-cureus-70773.** *Keraunoparalysis: Fleeting Paralysis Following a Lightning Flash.*
- **pmid-32515340.** *Keraunoparalysis after lightning injury with transient ischaemia and paralysis of an extremity.*
- **doi-10-1016-j-wem-2016-02-006.** *Lightning Strike in Pregnancy With Fetal Injury.*
- **doi-10-7759-cureus-49096.** *Atypical Dermal Findings in a Patient Following a Lightning Strike Injury.*
- **doi-10-1016-j-tjog-2019-11-001.** *Secondary maternal-fetal consequences to electrical injury: A literature review.*
- **doi-10-4103-ijccm-ijccm-325-18.** *A Case of Keraunoparalysis: A Bolt from the Blue.*
- **doi-10-4103-0974-8237-110116.** *Keraunoparalysis: What a neurosurgeon should know about it?*