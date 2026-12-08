---
id: drowning-submersion
title: Drowning
domain: drowning
created: '2026-09-08'
last_updated: '2026-09-08'
evidence_through: '2026-09-08'
status: published
sources:
- wms-drowning-2024
- erc-2025-drowning-section
- doi-10-1161-cir-0000000000001380
- doi-10-1161-cir-0000000000001274
- doi-10-1016-j-wem-2019-06-007
- doi-10-1016-j-resplu-2023-100406
- doi-10-1016-j-resuscitation-2016-04-006
- doi-10-1186-s13054-021-03687-2
- doi-10-1186-s13613-024-01287-1
- doi-10-1089-ther-2017-0011
- doi-10-1097-mej-0000000000000362
- doi-10-1111-ped-14858
- doi-10-1016-j-ajem-2018-01-050
- doi-10-1016-j-ajem-2020-12-059
- doi-10-1097-00005373-200110000-00006
- doi-10-1186-s13049-025-01469-1
- doi-10-1016-j-resuscitation-2013-01-020
related:
- cold-water-immersion
- cold-hypothermia
verification:
  automated: true
  verdict: pass_with_revisions
  sha256: cc98ab1c5b699b62673e59fe5d1e616502bc57d34b646d2c4154452a1becb745
  raw_verdict: pass_with_revisions
  raw_sha256: cc98ab1c5b699b62673e59fe5d1e616502bc57d34b646d2c4154452a1becb745
  verified_on: '2026-09-08'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Rescuer safety and rescue
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Use reach, throw, or row methods from a safe location rather than entering
        hazardous water.
      claim_ids:
      - c8
      source_ids:
      - wms-drowning-2024
      - erc-2025-drowning-section
      display_source_ids: []
      qualifier: for untrained rescuers
    - text: Perform in-water rescue only with appropriate training, ability, equipment,
        and acceptable risk.
      claim_ids:
      - c9
      source_ids:
      - wms-drowning-2024
      - erc-2025-drowning-section
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Do not attempt chest compressions in the water.
      claim_ids:
      - c12
      source_ids:
      - wms-drowning-2024
      display_source_ids: []
  - id: E02
    label: Drowning resuscitation
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Respiratory impairment caused by submersion or immersion in liquid.
      claim_ids:
      - c4
      source_ids:
      - wms-drowning-2024
      - erc-2025-drowning-section
      display_source_ids: []
    - text: 'Drowning arrest is hypoxic: the principal insult is hypoxia, which progresses
        from respiratory arrest to cardiac arrest, which is why ventilation is prioritized.'
      claim_ids:
      - c86
      source_ids:
      - wms-drowning-2024
      - erc-2025-drowning-section
      - doi-10-1161-cir-0000000000001274
      display_source_ids: []
    immediate_actions:
    - text: Prioritize airway and ventilation when trained to provide drowning resuscitation.
      claim_ids:
      - c14
      source_ids:
      - wms-drowning-2024
      - erc-2025-drowning-section
      - doi-10-1161-cir-0000000000001274
      display_source_ids: []
      qualifier: for trained rescuers and emergency personnel
    - text: Provide positive-pressure ventilation in addition to chest compressions.
      claim_ids:
      - c15
      source_ids:
      - wms-drowning-2024
      - erc-2025-drowning-section
      display_source_ids: []
      qualifier: for drowning-associated cardiac arrest
    - text: Deliver oxygen initially at the highest concentration available.
      claim_ids:
      - c17
      source_ids:
      - wms-drowning-2024
      - erc-2025-drowning-section
      display_source_ids: []
    - text: Apply the AED without delaying oxygenation, ventilation, or CPR.
      claim_ids:
      - c18
      source_ids:
      - wms-drowning-2024
      - erc-2025-drowning-section
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E03
    label: Immediate evacuation
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications: []
    evacuation_criteria:
    - text: Evacuate for abnormal lung sounds, severe cough, frothy sputum, airway
        foam, depressed mentation, or hypotension.
      claim_ids:
      - c36
      source_ids:
      - wms-drowning-2024
      display_source_ids: []
      qualifier: when evacuation risk does not outweigh potential benefit
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E04
    label: Selected scene release
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Scene release may be considered with monitoring and instructions to seek
        help if symptoms develop.
      claim_ids:
      - c37
      source_ids:
      - wms-drowning-2024
      display_source_ids: []
      qualifier: asymptomatic except for a mild cough, with normal lung auscultation
    medications: []
    evacuation_criteria:
    - text: Promptly evacuate if clinical decompensation occurs during wilderness
        observation.
      claim_ids:
      - c38
      source_ids:
      - wms-drowning-2024
      display_source_ids: []
      qualifier: when evacuation risk does not outweigh potential benefit
    treatment_targets: []
    contraindications: []
    warnings: []
published: '2026-09-08'
acceptance:
  status: accepted
  physician_reviewed: true
  publication_basis: adjudicated_final_acceptance
  candidate_sha256: 23997f9e83b3262aee1584a83328da09f09d6c030a7d908feaa5f1099d78c872
---

## 30-Second Field Summary

- **Rescuer safety and rescue:** Untrained rescuers use reach, throw, or row methods from a safe location. In-water rescue requires appropriate training, ability, equipment, and acceptable risk. [@wms-drowning-2024] [@erc-2025-drowning-section]
- **Drowning resuscitation:** Drowning arrest is hypoxic. Trained rescuers prioritize airway and ventilation, add chest compressions for cardiac arrest, begin with the highest available oxygen concentration, and do not let AED application delay CPR. [@wms-drowning-2024] [@erc-2025-drowning-section] [@doi-10-1161-cir-0000000000001274]
- **Immediate evacuation:** Evacuate a survivor with abnormal lung sounds, severe cough, frothy sputum, airway foam, depressed mentation, or hypotension when evacuation risk does not outweigh benefit. [@wms-drowning-2024]
- **Selected scene release:** A survivor who is asymptomatic except for a mild cough and has normal lung auscultation may be considered for scene release, with monitoring and instructions to seek help if symptoms develop. Any decompensation warrants prompt evacuation when its risks do not outweigh potential benefit. [@wms-drowning-2024]

## Why It Matters

Drowning is the process of experiencing respiratory impairment from submersion or immersion in liquid. Under the standard definition there are three outcomes: nonfatal drowning without morbidity, nonfatal drowning with morbidity, and fatal drowning. Modifiers such as “near,” “wet,” “dry,” “active,” “passive,” “saltwater,” “freshwater,” and “secondary” should not be used. [@wms-drowning-2024] [@erc-2025-drowning-section]

The distinction between immersion and submersion is clinically useful. During immersion the airway remains above the liquid surface; during submersion it is underwater. Cold-water immersion can cause cold shock, incapacitation, and hypothermia without itself constituting drowning unless respiratory impairment occurs. [@wms-drowning-2024] [@erc-2025-drowning-section]

Drowning resuscitation cannot simply inherit compression-first teaching from sudden primary cardiac arrest. Here the oxygen reservoir is progressively depleted before the heart stops. Ventilation is therefore part of causal treatment, not an optional supplement to circulatory support. [@wms-drowning-2024] [@doi-10-1016-j-resplu-2023-100406]

## Epidemiology and Risk Factors

Approximately 236,000 deaths are attributed to drowning globally each year, probably an underestimate. The ERC reports a decline in estimated annual global deaths from 370,000 in 2000 to 300,000 in 2021, but differences in reporting and exclusions complicate comparison. [@wms-drowning-2024] [@erc-2025-drowning-section]

Children aged 1 to 4 years have the highest worldwide risk in the WMS review, commonly through unintentional falls into water; adolescents and young adults are another high-risk group in natural bodies of water. The ERC identifies male sex, inland waterways, alcohol use, migrant status, and older age in Europe as important fatal-drowning risk factors. [@wms-drowning-2024] [@erc-2025-drowning-section]

Medical conditions associated with increased risk include seizure disorders, coronary disease, prolonged-QT or other ion-channel disorders, autism, syncope, and physical or cognitive impairments that may compromise judgment or swimming ability. [@wms-drowning-2024]

## Pathophysiology

The initiating event is respiratory impairment. As liquid obstructs the airway or is aspirated, alveolar ventilation falls and hypoxemia deepens. Aspiration can disrupt surfactant and the alveolar-capillary membrane, promoting atelectasis and alveolar edema; the resulting lung injury resembles acute respiratory distress syndrome, although drowning-specific trials have not established the best respiratory-support strategy. [@wms-drowning-2024] [@doi-10-1186-s13054-021-03687-2]

The cardiovascular sequence follows the oxygen deficit. Drowning patients typically progress from sinus tachycardia to bradycardia, pulseless electrical activity, and asystole. Persistent myocardial hypoxia also makes defibrillation less likely to succeed unless oxygenation and ventilation occur concurrently. [@wms-drowning-2024]

This physiology explains why shockable rhythms are uncommon and why ventilation remains central. It also explains the clinical spectrum: a rescued person may have only cough, may develop pulmonary edema and hypotension, or may progress through respiratory arrest to cardiac arrest. [@wms-drowning-2024]

Historical salinity physiology has no proven predictive value and does not distinguish initial care. Canine experiments instilled up to 44 mL/kg into the trachea, with hemodilution and electrolyte effects appearing only at 11 mL/kg or more, whereas human drowning patients typically aspirate 1 to 3 mL/kg. Clinically significant electrolyte or hematologic disturbances have not been shown to distinguish initial therapy, and salinity has no proven predictive value. [@wms-drowning-2024] [@erc-2025-drowning-section]

Cold exposure complicates rather than simplifies this model. Cold-water immersion can produce gasping and hyperventilation for 30–90 s, followed by progressive neuromuscular incapacitation after 10 or more minutes; hypothermia in an unprotected adult may take 30 or more minutes to develop. Thus, many patients become hypoxic before meaningful cerebral cooling occurs. [@wms-drowning-2024]

## Clinical Presentation

Presentation spans normal mentation and auscultation with no symptom or only mild cough, through rales, airway foam, severe cough, frothy sputum, pulmonary edema, hypoxemia, hypotension, depressed mentation, respiratory arrest, and cardiopulmonary arrest. [@wms-drowning-2024]

Post-drowning inflammatory pneumonitis can resemble infection. Small-volume aspiration may produce radiographic abnormalities, while stress leukocytosis and inflammatory fever may mimic pneumonia. Persistent pulmonary or systemic evidence of infection after initial resuscitation is more relevant than an isolated early abnormality. [@wms-drowning-2024]

Submersion duration is the most robust scene prognostic factor. Increasing duration is associated with worsening outcome; however, total duration is often unknown, and exceptional cold-water survivals make individual prognostication imperfect. [@erc-2025-drowning-section] [@doi-10-1016-j-resuscitation-2016-04-006] [@wms-drowning-2024]

## Field Assessment

Field assessment serves two immediate questions: does the patient require resuscitation, and does a survivor require evacuation? The findings that drive wilderness disposition are respiratory examination, cough severity, frothy sputum or airway foam, mental status, and blood pressure. [@wms-drowning-2024]

A witnessed traumatic mechanism changes the spinal assessment. Focal neurologic deficit, high-risk activity, or altered mental status raises concern for spinal injury, except when altered mentation follows a witnessed nontraumatic drowning event. Submersion alone does not establish spinal injury. [@wms-drowning-2024]

Evaluate drowning patients for hypothermia. ERC accidental-hypothermia guidance applied to hypothermic drowning includes a one-minute vital-sign check, accurate core-temperature measurement, modified approaches to defibrillation and medication use below 30 °C, and access to extracorporeal rewarming. [@erc-2025-drowning-section]

When mental status does not improve with resuscitation or the precipitating event is unknown, testing for an alternative cause such as hypoglycemia or intoxication should be considered. [@wms-drowning-2024]

## Differential Diagnosis

The differential includes a primary medical event that preceded submersion, traumatic spinal injury, isolated cold-water immersion illness, drowning-associated inflammatory lung injury, and subsequent pneumonia. Hypoglycemia and intoxication are specifically relevant when the initiating event is unexplained or mental status fails to improve. [@wms-drowning-2024]

Pulmonary edema, atelectasis, and noninfectious aspiration injury can mimic pneumonia early after drowning. Conversely, persistent fever, increased sputum, abnormal auscultation, or systemic evidence of infection after initial resuscitation may indicate drowning-associated pneumonia. [@wms-drowning-2024]

## Management

### Rescue and Rescuer Safety

Rescuer safety precedes patient contact. An untrained rescuer should attempt rescue from a safe location by reaching with a long object, throwing a rope or flotation device, or rowing to the patient rather than entering hazardous water. In-water rescue is reserved for people with appropriate training, physical ability, equipment, and acceptable risk. [@wms-drowning-2024] [@erc-2025-drowning-section]

If danger to the rescue team becomes unacceptable, search-and-rescue efforts should cease. [@wms-drowning-2024]

A person in a submerging vehicle should escape during the initial floating phase. The best opportunity is the initial 30 s to 2 min after water entry, while most vehicles remain partially above the surface. [@wms-drowning-2024]

### In-Water Resuscitation

In-water ventilation may be considered only when a trained rescuer can perform it safely, suitable flotation and equipment are available, and the distance to extrication warrants the attempt. If conditions are too hazardous, rapid extrication takes priority. [@wms-drowning-2024] [@erc-2025-drowning-section] [@doi-10-1161-cir-0000000000001274]

Chest compressions should not be attempted in the water. A pulseless patient should be extricated rapidly and safely so effective ventilation and compressions can begin. [@wms-drowning-2024]

The clinical evidence for in-water ventilation consists of one small retrospective study of trained professional ocean lifeguards and is of very low certainty. Mannequin studies found longer rescue times, greater difficulty, repeated submersion, and more aspiration during attempted in-water resuscitation. [@doi-10-1016-j-resplu-2023-100406] [@wms-drowning-2024]

CPR can be performed in a moving boat when sufficiently safe for rescuers, but comparative patient-outcome evidence for boat resuscitation is absent. If possible, a person who did not perform the water rescue should take over CPR because rescue-related fatigue limits performance. [@wms-drowning-2024] [@erc-2025-drowning-section] [@doi-10-1016-j-resplu-2023-100406]

### Rescue Breaths, CPR and Sequence

Trained rescuers and emergency personnel should prioritize airway and ventilation. Cardiac arrest after drowning requires positive-pressure ventilation in addition to chest compressions. [@wms-drowning-2024] [@erc-2025-drowning-section] [@doi-10-1161-cir-0000000000001274]

The named guidelines differ in operational sequence:

- **ERC 2025:** Onshore first responders and EMS use ABC, begin CPR with 5 ventilations, then continue standard CPR if the patient remains unconscious without normal breathing. Compression-first CPR is advised when the rescuer is unwilling to ventilate. [@erc-2025-drowning-section]
- **WMS 2024:** Professional rescuers emphasize airway and positive-pressure ventilation before compressions. Bystander CPR for infants and children includes both compressions and ventilations regardless of which begins first. [@wms-drowning-2024]
- **AHA/AAP 2024 focused update:** Resuscitation must restore breathing as much as circulation; trained rescuers may begin safe in-water rescue breathing and add chest compressions once patient and rescuer reach a safe environment such as land or a boat. The full text does not state a specific number of initial ventilations. [@doi-10-1161-cir-0000000000001274]
- **AHA 2025:** The special-circumstances guideline contains a full drowning section that reproduces the focused update's recommendations and extends them: trained rescuers may initiate CPR with breaths first and then chest compressions, CPR with breaths should be started before AED or defibrillator application, and rescuers unwilling, untrained, or unable to provide breaths may provide compressions only — a recommendation the guideline grades as stronger for adults than for children, because no pediatric data exist. Like the focused update, it names no number of initial ventilations. [@doi-10-1161-cir-0000000000001380]

An untrained or unwilling bystander should perform compression-only CPR rather than provide no resuscitation. For trained rescuers, compression-only CPR is not equivalent to full drowning resuscitation because it does not reverse the initiating oxygen deficit. [@wms-drowning-2024] [@erc-2025-drowning-section]

With a properly placed advanced airway, WMS specifies ventilation every 6 to 8 s during continuous compressions. [@wms-drowning-2024]

### Oxygen and Airway

Deliver oxygen initially at the highest concentration available. When supplemental oxygen is unavailable, mouth-to-mouth or bag-valve-mask ventilation with ambient air is better than no ventilation. [@wms-drowning-2024] [@erc-2025-drowning-section]

Bag-valve-mask use by personnel with a duty to act should be part of competency-based training with regular retraining and equipment maintenance; otherwise, WMS says mouth-to-mouth or mouth-to-mask ventilation should be considered. [@wms-drowning-2024]

Airway technique should follow responder competence. Observational data cited by ERC associated tracheal intubation rather than a supraglottic airway with more return of spontaneous circulation, but not with better survival or neurologic outcome. If a supraglottic airway does not produce adequate chest rise, use bag-valve-mask ventilation or another effective oxygenation and ventilation method. [@erc-2025-drowning-section] [@wms-drowning-2024]

### AED

AED application should not delay oxygenation, ventilation, or CPR. Once resuscitation is established, apply the AED if available. Use is not contraindicated in a wet environment: the experimental animal models behind that statement show no increased risk to patient or rescuer as long as the pads are placed firmly on the patient's chest and no rescuer is in direct contact with the patient, and AEDs have correctly detected simulated arrhythmias and delivered shocks on moving boats. [@wms-drowning-2024] [@erc-2025-drowning-section]

This ordering reflects the predominantly hypoxic rhythm sequence, not evidence that defibrillation is unimportant. Direct drowning-specific comparisons of AED-first and CPR-first strategies have not been performed. [@doi-10-1016-j-resplu-2023-100406]

### Abdominal Thrusts and Water Removal

Do not use abdominal thrusts routinely to remove water. They delay ventilation, do not effectively clear aspirated liquid, and may worsen vomiting. Clear water or vomit obstructing the upper airway with standard suction techniques. If a solid foreign body is obstructing the airway, standard foreign-body airway-obstruction guidance applies. [@wms-drowning-2024]

### Cervical Spine

Routine cervical-spine immobilization is not warranted solely because submersion occurred. A traumatic mechanism or clinical evidence of injury is required, and spinal motion restriction must not delay vital-sign assessment or resuscitation. [@wms-drowning-2024] [@doi-10-1097-00005373-200110000-00006] [@erc-2025-drowning-section]

When resuscitation is unnecessary and clear signs of cervical injury are present, ERC advises spinal motion restriction during water extrication by at least three people, preferably including someone trained in the procedure. If that personnel complement is unavailable, extrication should not be postponed. WMS refers clinicians to its spinal-cord-protection guidance for field technique. [@erc-2025-drowning-section] [@wms-drowning-2024]

### Hypothermia and Cold-Water Drowning

Evaluate and treat hypothermia. WMS states that moderate-to-severe hypothermia should be corrected and refers detailed treatment to the dedicated accidental-hypothermia guideline; ERC likewise applies accidental-hypothermia resuscitation guidance to hypothermic drowning patients. [@wms-drowning-2024] [@erc-2025-drowning-section]

Cold water is not automatically protective. Registry evidence associates lower body temperature with unfavorable outcome, probably because it often marks prolonged submersion. Neuroprotective cooling appears possible when cooling precedes severe hypoxia, but such survival is exceedingly rare and reported especially in small children in water below 6 °C. [@doi-10-1186-s13049-025-01469-1] [@erc-2025-drowning-section]

Extracorporeal support enters this chapter only through the hypothermia pathway: ERC lists access to extracorporeal life support rewarming among the accidental-hypothermia measures it applies to hypothermic drowned victims, and the exceptional prolonged-submersion survivors WMS describes were predominantly young children treated with advanced modalities such as extracorporeal membrane oxygenation. Neither guideline offers drowning-specific selection criteria, and extracorporeal support is not a wilderness therapy. [@erc-2025-drowning-section] [@wms-drowning-2024]

### Post-Resuscitation Respiratory Care

Noninvasive positive-pressure ventilation may be considered only in alert patients with mild-to-moderate respiratory symptoms. It should be used cautiously with altered mental status or active emesis because of aspiration risk. This is a weak WMS recommendation based on low-quality evidence, and retrospective comparisons are strongly affected by selection of less ill, more alert patients for noninvasive support. [@wms-drowning-2024] [@doi-10-1097-mej-0000000000000362]

When mechanical ventilation is required, use lung-protective ventilation. WMS suggests starting tidal volume at 6 to 8 mL/kg, adjusting tidal volume and respiratory rate to maintain plateau pressure below 30 mm Hg, and adjusting positive end-expiratory pressure and inspired oxygen to maintain PaO2 at 55 to 80 mm Hg or SpO2 at 89–95%. These targets are extrapolated from ARDS rather than prospectively validated in drowning. [@wms-drowning-2024] [@doi-10-1186-s13054-021-03687-2]

### Diagnostics

Routine initial chest radiography is not recommended because presentation films do not correlate reliably with arterial blood gases or outcome. Radiography may later help track changing lung injury. Routine initial head CT is also not recommended because a normal scan lacks prognostic value. [@wms-drowning-2024]

Routine complete blood count and electrolyte panels are not recommended. Arterial blood gas testing may guide respiratory intervention when hypoxemia or respiratory distress is present. When mental status fails to improve or the cause of submersion remains unknown, testing for an inciting condition should be considered. [@wms-drowning-2024]

### Antibiotics, Corticosteroids and Other Treatments

Routine empiric prophylactic antibiotics are not recommended during initial treatment. If pneumonia is present after resuscitation, antimicrobial treatment should ideally be guided by respiratory cultures, blood cultures, or urinary-antigen testing. Where those tests are unavailable in the wilderness, treatment decisions should rest on persistent clinical evidence of pulmonary or systemic infection after initial resuscitation. [@wms-drowning-2024] [@doi-10-1186-s13054-021-03687-2]

Choosing therapy is difficult because drowning-associated pneumonia is commonly Gram-negative, and Aeromonas was found exclusively after freshwater drowning in the reviewed retrospective cohorts. The review also found frequent resistance to commonly used empiric therapy, but comparative trials do not establish an optimal regimen; no specific antimicrobial dose or regimen can therefore be supported here. [@doi-10-1186-s13613-024-01287-1]

Routine corticosteroids specifically for drowning are not recommended. Evidence for other adjunctive pulmonary therapies is likewise too weak to establish benefit. [@wms-drowning-2024] [@doi-10-1186-s13054-021-03687-2]

### Targeted Temperature Management

Drowning-specific targeted temperature management after return of spontaneous circulation remains unresolved. WMS recounts an older general post-arrest framework of 32 to 34 °C for at least 24 h, but this is background chronology rather than a current drowning-specific recommendation. WMS found insufficient evidence either to encourage or discourage inducing or maintaining targeted temperature management specifically after drowning. [@wms-drowning-2024]

No prospective study has compared targeted temperature management with normothermia after drowning. A systematic review limited to case reports and case series could not determine the optimal onset or duration or make a conclusive recommendation. [@doi-10-1089-ther-2017-0011]

## Evacuation Decision

Immediate evacuation to advanced care is recommended for a survivor with any of the following, provided evacuation risk does not outweigh potential benefit: [@wms-drowning-2024]

- abnormal lung sounds;
- severe cough;
- frothy sputum or foamy material in the airway;
- depressed mentation;
- hypotension.

An asymptomatic survivor other than for a mild cough, with normal lung auscultation, may be considered for scene release. Ideally another person monitors the survivor for the next 4 to 6 h, with instructions to seek medical help if symptoms develop. [@wms-drowning-2024]

When evacuation is difficult or may compromise an expedition, a mildly symptomatic survivor with normal mentation may be observed for 4 to 6 h. Any decompensation warrants prompt evacuation when evacuation risk does not outweigh potential benefit. If evacuation has begun and the mildly symptomatic survivor remains asymptomatic for 4 to 6 h, WMS suggests cancelling further evacuation and resuming the prior activity. These are strong WMS recommendations resting on low-quality evidence. [@wms-drowning-2024]

In the emergency department, discharge after 4 to 6 h of observation is considered reasonable when mental status and respiratory function are normal and no deterioration has occurred. This is a weak recommendation based on low-quality evidence, much of it from retrospective pediatric cohorts, and it has not been prospectively validated for adults or wilderness patients. [@wms-drowning-2024] [@doi-10-1016-j-ajem-2018-01-050] [@doi-10-1016-j-ajem-2020-12-059]

Search termination and CPR termination are separate decisions. WMS suggests transition from wilderness rescue to body recovery when known submersion exceeds 30 min in water warmer than 6 °C or exceeds 90 min in water below 6 °C, subject to resources and rescue-team safety. It separately recommends cessation after 30 min of continuous CPR. [@wms-drowning-2024]

ERC 2025 does not endorse a precise universal transition point from rescue to recovery. It calls for local protocols or scene consensus when definitive guidance is absent, and it reports the Adult BLS CoSTR 2020 position that submersion time is the sole indicator guiding prognosis and search-and-rescue decisions and that water temperature is not used when making prognostic decisions. [@erc-2025-drowning-section]

Exceptional neurologically intact survivors—predominantly young children in water below 6 °C who received advanced care—are exceptions, not a prognostic rule. [@wms-drowning-2024] [@erc-2025-drowning-section]

## Prevention

People with conditions that increase drowning risk should receive counseling about mitigation, including buddy swimming and rescue devices. People with epilepsy should never swim without direct supervision. [@wms-drowning-2024]

Properly fitted, locally compliant life jackets should be worn when boating or undertaking water sports for which they are recommended. Alcohol and other intoxicants should be avoided before and during water activities. [@wms-drowning-2024]

People participating in activities in or around water should be able to keep the head above water, tread water, and make forward progress for 25 m (82 ft); WMS grades this as a weak recommendation based on low-quality evidence. Trip planning near water should include contingencies for prevention, rescue, and treatment. [@wms-drowning-2024]

## Evidence Summary

The current wilderness-specific authority is the WMS 2024 update, which replaced its 2019 edition. Its central rescue, resuscitation, and disposition recommendations are commonly strong but frequently supported by low-quality evidence. [@wms-drowning-2024] [@doi-10-1016-j-wem-2019-06-007]

ERC 2025 explicitly states that its drowning guidance is supported by no randomized trials and consists largely of good-practice statements or expert opinion based on indirect evidence. [@erc-2025-drowning-section]

The ILCOR-commissioned resuscitation review found only three eligible observational studies and no randomized trials. It found no direct comparative evidence for compression-first versus ventilation-first CPR, ventilation equipment, prehospital oxygen, AED-first management, or public-access defibrillation specifically after drowning. [@doi-10-1016-j-resplu-2023-100406]

The systematic review of drowning-associated lung injury rated all included evidence very low quality and found no clinical trials establishing the best strategy when supplemental oxygen is insufficient. [@doi-10-1186-s13054-021-03687-2]

## Controversies

**Initial CPR sequence.** ERC 2025 specifies 5 initial ventilations for trained onshore responders and EMS, while its simplified message for untrained bystanders begins with compressions. WMS emphasizes ABC for professional rescuers, and AHA/AAP 2024 emphasizes restoring breathing as much as circulation without specifying an initial breath count. No human drowning study directly compares ABC with CAB. [@erc-2025-drowning-section] [@wms-drowning-2024] [@doi-10-1161-cir-0000000000001274] [@doi-10-1016-j-resplu-2023-100406]

**Compression-only CPR.** Guidelines retain compression-only CPR for rescuers unable or unwilling to ventilate because some action is preferable to none. Observational evidence is of very low certainty; one study reported higher survival to discharge with standard CPR, but the total evidence does not establish a precise causal effect. [@wms-drowning-2024] [@erc-2025-drowning-section] [@doi-10-1016-j-resplu-2023-100406]

**Rescue and resuscitation termination.** WMS provides operational wilderness thresholds, whereas ERC says no precise universal transition point exists. The difference reflects both evidentiary uncertainty and different operational scopes. [@wms-drowning-2024] [@erc-2025-drowning-section]

**Water temperature.** Rare favorable outcomes after very cold-water drowning coexist with systematic and registry evidence showing that lower temperature commonly marks longer submersion and worse outcome. Which patients cooled before critical hypoxia remains difficult to identify. [@erc-2025-drowning-section] [@doi-10-1186-s13049-025-01469-1]

**Respiratory support.** Noninvasive ventilation appears feasible in selected alert patients, but retrospective selection bias prevents a reliable comparison with invasive ventilation. The best escalation strategy beyond supplemental oxygen remains unknown. [@doi-10-1097-mej-0000000000000362] [@doi-10-1186-s13054-021-03687-2]

**Targeted temperature management and extracorporeal support.** Drowning-specific temperature targets and the indications and timing for extracorporeal life support remain unsupported by comparative trials. [@wms-drowning-2024] [@doi-10-1089-ther-2017-0011] [@doi-10-1186-s13054-021-03687-2]

## Knowledge Gaps

No randomized trial directly establishes the major drowning-resuscitation interventions. The optimal initial number of ventilations, ABC-versus-CAB sequence, ventilation device, prehospital oxygen strategy, and timing of AED use remain untested in direct comparative drowning studies. [@doi-10-1016-j-resplu-2023-100406]

The best form and timing of noninvasive, invasive, or high-flow respiratory support when oxygen alone is insufficient is unknown. Lung-protective targets are extrapolated from ARDS rather than prospectively validated in drowning. [@doi-10-1186-s13054-021-03687-2] [@wms-drowning-2024]

Medicine cannot yet reliably identify the rare hypothermic patient in whom cooling preceded severe cerebral hypoxia. Water temperature and measured body temperature alone cannot resolve that timing. [@erc-2025-drowning-section] [@doi-10-1186-s13049-025-01469-1]

Observation and discharge criteria lack prospective validation, particularly for adults and remote wilderness populations. Existing evidence is weighted toward lifeguard-rescue series and retrospective pediatric emergency-department cohorts. [@wms-drowning-2024] [@doi-10-1016-j-ajem-2018-01-050] [@doi-10-1016-j-ajem-2020-12-059]

The effect of drowning-associated pneumonia on mortality and the optimal empiric antimicrobial regimen remain uncertain. Available microbiology comes from geographically limited retrospective cohorts. [@doi-10-1186-s13613-024-01287-1]

## Field Mistakes to Avoid

- Entering hazardous water without appropriate rescue training, ability, and equipment. [@wms-drowning-2024] [@erc-2025-drowning-section]
- Attempting chest compressions in the water. [@wms-drowning-2024]
- Treating drowning arrest as compression-only sudden cardiac arrest when trained ventilation is available. [@wms-drowning-2024] [@erc-2025-drowning-section]
- Delaying oxygenation, ventilation, or CPR to apply an AED. [@wms-drowning-2024] [@erc-2025-drowning-section]
- Using abdominal thrusts routinely to remove water. [@wms-drowning-2024]
- Delaying resuscitation for spinal motion restriction or immobilizing solely because submersion occurred. [@wms-drowning-2024] [@erc-2025-drowning-section]
- Ordering routine initial chest radiography, head CT, complete blood count, or electrolyte testing without another supported indication. [@wms-drowning-2024]
- Giving routine prophylactic antibiotics or drowning-specific corticosteroids. [@wms-drowning-2024]
- Using salinity or cold-water folklore as a universal prognostic rule. [@wms-drowning-2024] [@erc-2025-drowning-section]

## Board / Teaching Pearls

- Drowning is a process defined by respiratory impairment, not by death or by aspiration volume. [@wms-drowning-2024] [@erc-2025-drowning-section]
- Immersion keeps the airway above water; submersion places it underwater. Hypothermia from immersion is not itself drowning. [@wms-drowning-2024]
- Drowning cardiac arrest is usually the terminal phase of progressive hypoxemia. Ventilation treats the initiating lesion. [@wms-drowning-2024]
- Submersion duration is the most robust scene prognostic factor, but uncertainty in the timeline and rare cold-water exceptions limit individual prediction. [@erc-2025-drowning-section] [@doi-10-1016-j-resuscitation-2016-04-006]
- The initial chest radiograph is neither a reliable measure of gas exchange nor a dependable prognostic test. [@wms-drowning-2024]
- Normal auscultation with no symptom beyond mild cough identifies the WMS scene-release group; abnormal lung sounds, severe cough, foam, depressed mentation, or hypotension identify the immediate-evacuation group when benefit exceeds evacuation risk. [@wms-drowning-2024]
- “Near drowning” and “secondary drowning” are rejected modifiers; the standard outcome terms are nonfatal drowning, with or without morbidity, and fatal drowning. [@wms-drowning-2024]

## References

- **wms-drowning-2024.** *Wilderness Medical Society Clinical Practice Guidelines for the Treatment and Prevention of Drowning: 2024 Update.*
- **erc-2025-drowning-section.** *European Resuscitation Council Guidelines 2025: Special Circumstances in Resuscitation — Drowning section.*
- **doi-10-1161-cir-0000000000001380.** *Part 10: Adult and Pediatric Special Circumstances of Resuscitation: 2025 American Heart Association Guidelines for Cardiopulmonary Resuscitation and Emergency Cardiovascular Care.*
- **doi-10-1161-cir-0000000000001274.** *2024 American Heart Association and American Academy of Pediatrics Focused Update on Special Circumstances: Resuscitation Following Drowning.*
- **doi-10-1016-j-wem-2019-06-007.** *Wilderness Medical Society Clinical Practice Guidelines for the Treatment and Prevention of Drowning: 2019 Update.*
- **doi-10-1016-j-resplu-2023-100406.** *A systematic review of interventions for resuscitation following drowning.*
- **doi-10-1016-j-resuscitation-2016-04-006.** *Predicting outcome of drowning at the scene: A systematic review and meta-analyses.*
- **doi-10-1186-s13054-021-03687-2.** *Treatment of the lung injury of drowning: a systematic review.*
- **doi-10-1186-s13613-024-01287-1.** *Microbiological features of drowning-associated pneumonia: a systematic review and meta-analysis.*
- **doi-10-1089-ther-2017-0011.** *Therapeutic Hypothermia for Asphyxial Out-of-Hospital Cardiac Arrest Due to Drowning: A Systematic Review of Case Series and Case Reports.*
- **doi-10-1097-mej-0000000000000362.** *Acute respiratory failure after drowning: a retrospective multicenter survey.*
- **doi-10-1016-j-ajem-2018-01-050.** *Predictors of safe discharge for pediatric drowning patients in the emergency department.*
- **doi-10-1016-j-ajem-2020-12-059.** *A reappraisal of childhood drowning in a pediatric emergency department.*
- **doi-10-1097-00005373-200110000-00006.** *Cervical spine injuries among submersion victims.*
- **doi-10-1186-s13049-025-01469-1.** *Characteristics and outcomes of out-of-hospital cardiac arrest due to drowning—a nationwide registry-based study.*