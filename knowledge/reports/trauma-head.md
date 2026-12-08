---
id: trauma-head
title: Head Injury and Concussion in the Backcountry
domain: trauma
family: clinical_management
created: '2026-09-18'
last_updated: '2026-10-04'
evidence_through: '2026-09-17'
status: published
sources:
- pmid-37079803
- web-056884a7d137
- web-6ae9821214ca
- doi-10-3389-fneur-2020-599268
- pmid-32074372
- doi-10-1177-10806032241248422
- doi-10-55460-j-spec-oper-med-2026-xsr7-cquw
- doi-10-1177-10806032261467374
- web-e835d66778e6
- web-ba29e5245612
- web-a82909a026c2
- pmid-24656906
- web-5b11227e359c
- web-6894cba0b615
- doi-10-1016-j-annemergmed-2023-01-014
- doi-10-1016-s0140-6736-09-61558-0
- doi-10-1001-jamapediatrics-2018-2853
- web-eeb44ee314be
- doi-10-1136-bjsports-2023-106898
- spl-9d97790f-048b-494d-aa22-5689643a724b
related: []
verification:
  automated: true
  verdict: pass
  sha256: b81b5f8907a5d24fc4e82cdc27359a959f5ae06d06a84dedb7ceabba7144b0e5
  raw_verdict: pass
  raw_sha256: b81b5f8907a5d24fc4e82cdc27359a959f5ae06d06a84dedb7ceabba7144b0e5
  verified_on: '2026-10-04'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Suspected TBI
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: SpO2 at or below 94% identifies hypoxia in TBI.
      claim_ids:
      - N05
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
    - text: Use capnography to maintain normocapnia.
      claim_ids:
      - C06
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
    - text: Pulse oximetry monitoring detects hypoxia.
      claim_ids:
      - C05
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
    immediate_actions:
    - text: In multiple trauma, control massive external hemorrhage first.
      claim_ids:
      - th-hem-first
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
    - text: Establish normoxia and normocapnia.
      claim_ids:
      - C04
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
    - text: Spinal motion restriction is necessary for any patient with an altered
        level of consciousness.
      claim_ids:
      - th-smr
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
      qualifier: Mountain multiple-trauma guideline.
    - text: A patient who would otherwise require spinal motion restriction but has
        an ABCD instability may be better served by minimal spinal motion restriction
        and immediate transfer.
      claim_ids:
      - th-smr-abcd
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
    - text: Consider norepinephrine in TBI without critical bleeding to maintain cerebral
        perfusion pressure if MAP decreases during prolonged transport.
      claim_ids:
      - th-norepi
      - th-vaso-volume
      - th-norepi-map
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
      qualifier: Mountain guideline (1C); after adequate volume replacement; no dose
        given. Value of prehospital vasopressors is uncertain.
    - text: Avoid hypothermia.
      claim_ids:
      - C08
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Expedite rescue and transport.
      claim_ids:
      - th-expedite
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
    - text: Do not delay rescue and evacuation to maintain head elevation.
      claim_ids:
      - C09
      - th-headelev
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
      qualifier: Head elevation is otherwise the preferred position.
    - text: Transport a patient with multiple trauma as rapidly as possible to a high-level
        trauma centre.
      claim_ids:
      - th-trauma-ctr
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
      qualifier: Avoid moving a patient in a vertical position, which may cause hypotension.
    - text: Suspected moderate-severe TBI - transport directly to a facility with
        immediately available CT, prompt neurosurgical care, and the ability to monitor
        ICP and treat intracranial hypertension.
      claim_ids:
      - btf-dest-modsev
      source_ids:
      - pmid-37079803
      display_source_ids: []
      qualifier: BTF 2023 (Strong), for EMS destination decisions. Population as the
        guideline words it; not wilderness-validated.
    - text: Transport by air when air transport reduces time to definitive treatment.
      claim_ids:
      - C10
      - C11
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
      qualifier: Balance the benefit against weather, visibility, altitude and technical
        flight risks.
    treatment_targets:
    - text: Maintain SpO2 95–98%.
      claim_ids:
      - N04
      - N03
      - th-hyperoxia
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
      qualifier: Mountain multiple-trauma patients with TBI; avoid hyperoxia. The
        guideline gives 88% for chronic pulmonary disease and no rule when both coexist.
    - text: Maintain ETCO2 35–45 mmHg at sea level.
      claim_ids:
      - N10
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
      qualifier: Mountain multiple-trauma patients with TBI
    - text: Maintain systolic blood pressure at least 110 mmHg.
      claim_ids:
      - N16
      - th-permhypo
      source_ids:
      - web-6ae9821214ca
      display_source_ids: []
      qualifier: Mountain multiple-trauma patients with TBI. Conflicts with permissive
        hypotension (1B) when bleeding is uncontrolled.
    contraindications: []
    warnings:
    - text: Avoid hyperventilation unless there are signs of active cerebral herniation.
      claim_ids:
      - btf-hypervent
      - btf-n-gcs-herniation
      source_ids:
      - pmid-37079803
      display_source_ids: []
      qualifier: BTF 2023 (Strong), children and adults. Signs are Cushing's triad,
        GCS <9, posturing or lateralizing findings, progressive neurologic deterioration,
        or fixed, dilated pupil(s).
    - text: Prehospital tranexamic acid is not generally and widely indicated for
        prophylactic treatment of suspected intracranial hemorrhage or elevated ICP.
      claim_ids:
      - btf-txa
      source_ids:
      - pmid-37079803
      display_source_ids: []
      qualifier: BTF 2023 (Strong); decisions by health care systems may vary and
        further evidence may support more general use.
    - text: Tranexamic acid is contraindicated in subarachnoid hemorrhage, in active
        intravascular clotting, or in hypersensitivity to tranexamic acid.
      claim_ids:
      - txa-label-contra
      source_ids:
      - spl-9d97790f-048b-494d-aa22-5689643a724b
      display_source_ids: []
      qualifier: US label. Cerebral edema and cerebral infarction have been reported
        anecdotally with subarachnoid hemorrhage.
    - text: Nitrous oxide may worsen pneumocephalus by expanding into gas-filled spaces.
      claim_ids:
      - C21
      source_ids:
      - doi-10-1177-10806032241248422
      display_source_ids: []
      qualifier: Use cautiously in head trauma
    - text: Use nitrous oxide cautiously in head and chest trauma so as not to worsen
        pneumothorax or pneumocephalus; it is contraindicated in recently-ascended
        divers.
      claim_ids:
      - th-n2o-more
      source_ids:
      - doi-10-1177-10806032241248422
      - web-6ae9821214ca
      display_source_ids: []
      qualifier: The mountain guideline adds that it is less effective at altitude
        and potentiates barotrauma.
  - id: E02
    label: Concussion or mild TBI
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: First assess airway, breathing and circulation and evaluate for cervical-spine
        injury or skull fracture; then the neurocognitive evaluation.
      claim_ids:
      - th-eval-order
      source_ids:
      - web-ba29e5245612
      display_source_ids: []
    - text: A wrong or slow answer to setting-relevant orientation questions may indicate
        concussion.
      claim_ids:
      - th-orientation
      source_ids:
      - web-ba29e5245612
      display_source_ids: []
    - text: Headache is most common; dizziness, imbalance, disorientation, amnesia,
        nausea or fogginess may occur. Symptom number or severity may not correlate
        with injury severity.
      claim_ids:
      - th-symptoms
      source_ids:
      - web-ba29e5245612
      display_source_ids: []
    - text: Focal neurologic signs or unequal pupils suggest a discrete intracranial
        lesion; test balance and recall.
      claim_ids:
      - th-exam
      source_ids:
      - web-ba29e5245612
      display_source_ids: []
      qualifier: Note any unequal pupil size at baseline.
    - text: At altitude it is reasonable to treat as AMS, but AMS treatment would
        not be expected to rapidly improve concussion.
      claim_ids:
      - th-ams-mimic
      source_ids:
      - web-ba29e5245612
      display_source_ids: []
    - text: Hyponatremia treatment would not be expected to improve concussion; swollen
        extremities or pulmonary edema suggest hyponatremia.
      claim_ids:
      - th-eah-mimic
      source_ids:
      - web-ba29e5245612
      display_source_ids: []
    - text: 'Age ≤18 years, risk factors: age under 2 years, vomiting, loss of consciousness,
        severe mechanism, severe or worsening headache, amnesia, nonfrontal scalp
        hematoma, GCS <15, suspected skull fracture.'
      claim_ids:
      - th-cdc-1b
      - th-cdc-isolation
      - th-n-cdc-age2
      - th-n-cdc-gcs
      - th-n-cdc-age18
      source_ids:
      - doi-10-1001-jamapediatrics-2018-2853
      display_source_ids: []
      qualifier: CDC 2018 (level B), for head-CT decisions in clinics, not evacuation
        criteria. Not predictive in isolation except GCS and suspected skull fracture;
        meant for combined rules.
    immediate_actions:
    - text: 'Children 18 years and younger: observe more restrictive physical and
        cognitive activity during the first several days after injury.'
      claim_ids:
      - th-cdc-13a
      - th-n-cdc-age18
      source_ids:
      - doi-10-1001-jamapediatrics-2018-2853
      display_source_ids: []
      qualifier: CDC 2018 pediatric guideline (level B); not wilderness-specific.
    - text: 'Children 18 years and younger, after those first several days: resume
        a gradual schedule of activity that does not exacerbate symptoms, with close
        monitoring of symptoms.'
      claim_ids:
      - th-cdc-13b
      - th-n-cdc-age18
      source_ids:
      - doi-10-1001-jamapediatrics-2018-2853
      display_source_ids: []
      qualifier: CDC 2018 pediatric guideline (level B); not wilderness-specific.
    - text: 'Adults: rest for 24–48 hours with easy daily activities and walking,
        avoiding intense exercise, challenging work or sport, then a graduated return.'
      claim_ids:
      - uk-rest
      - uk-n-rest
      source_ids:
      - web-eeb44ee314be
      display_source_ids: []
      qualifier: Physician-designated operative adult advice (over 18; 18 and younger,
        CDC above). 2024 UK sport guidance; Amsterdam 2023 agrees (see Caution). Not
        wilderness-validated.
    - text: 'Without the 2014 review''s evacuation findings: within an easy day of
        base and able to walk safely, walk out; two or more days out, rest until symptoms
        improve or consider extrication.'
      claim_ids:
      - th-evac-distance
      - th-rough
      source_ids:
      - web-ba29e5245612
      display_source_ids: []
      qualifier: 2014 review; if assisted, slowly with frequent stops; caution on
        rough terrain. Any UK red flag still needs urgent assessment (see Caution).
    medications: []
    evacuation_criteria:
    - text: Suspected cervical-spine injury or skull fracture, stabilize and transport.
      claim_ids:
      - th-cspine-review
      - th-cspine-mt
      source_ids:
      - web-ba29e5245612
      - web-6ae9821214ca
      display_source_ids: []
      qualifier: 2014 review. Mountain guideline - do not clear the c-spine in children
        prehospital (1C); use a decision rule such as NEXUS or the Canadian C-spine
        Rule.
    - text: 'Adults: consider evacuation for loss of consciousness, severe headache,
        repeated vomiting, age over 60 years, intoxication, seizure, GCS below 15,
        focal deficit, coagulopathy, fall over 1 m.'
      claim_ids:
      - th-evac-adult
      - th-n-adult-age
      - th-n-age60
      - th-n-gcs
      - th-n-fall
      source_ids:
      - web-ba29e5245612
      display_source_ids: []
      qualifier: Adults = older than 16 years; also basilar skull fracture signs.
        Call for aid to evacuate expeditiously. The 2014 review's extrapolation from
        imaging guidance; not validated.
    - text: 'Children aged 2–20 years: consider evacuation for loss of consciousness
        (especially longer than 60 seconds), skull fracture evidence, or focal neurologic
        findings.'
      claim_ids:
      - th-evac-child
      - th-n-child-age
      - th-n-child-loc
      source_ids:
      - web-ba29e5245612
      display_source_ids: []
      qualifier: Call for aid to evacuate expeditiously. Same extrapolated basis.
        The review notes an age overlap between 16 and 20; CDC imaging factors (≤18)
        are separate. Use judgment where ranges overlap.
    treatment_targets: []
    contraindications: []
    warnings:
    - text: The 2014 wilderness review advises absolute rest from physical and mental
        stimulation until symptoms resolve, then a gradual return to activity.
      claim_ids:
      - th-rest
      source_ids:
      - web-ba29e5245612
      display_source_ids: []
      qualifier: Older, ungraded wilderness advice that conflicts with the chapter's
        operative relative-rest advice; not validated in the backcountry.
    - text: The 2023 Amsterdam sport-concussion consensus states that strict rest
        until symptoms fully resolve is not beneficial; it indicates relative rest,
        including daily activities, for the first 24–48 hours.
      claim_ids:
      - ams-rest
      - ams-n-rest
      source_ids:
      - doi-10-1136-bjsports-2023-106898
      display_source_ids: []
      qualifier: International sport consensus consistent with the chapter's operative
        relative-rest advice; not wilderness-validated.
    - text: 'Red flags needing urgent assessment: any loss of consciousness, deteriorating
        consciousness, amnesia, increasing confusion or irritability, unusual behaviour
        change, new neurological deficit.'
      claim_ids:
      - uk-redflags
      source_ids:
      - web-eeb44ee314be
      display_source_ids: []
      qualifier: UK 2024; urgent assessment onsite or in a hospital emergency department.
    - text: 'More UK red flags: seizure, severe or increasing headache, repeated vomiting,
        severe neck pain, suspected skull fracture, prior brain surgery, bleeding
        disorder, blood thinners, intoxication.'
      claim_ids:
      - uk-redflags
      source_ids:
      - web-eeb44ee314be
      display_source_ids: []
      qualifier: UK 2024; urgent assessment onsite or in a hospital emergency department.
    - text: Children under observation for headache with acutely worsening symptoms
        should undergo emergent neuroimaging.
      claim_ids:
      - th-cdc-16
      source_ids:
      - doi-10-1001-jamapediatrics-2018-2853
      display_source_ids: []
      qualifier: CDC 2018 (high; level B); clinical-setting guidance. The sources
        give no backcountry disposition.
  - id: E03
    label: Penetrating TBI
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: With hemorrhagic shock or massive external hemorrhage, focus first on
        hemorrhage control and resuscitation with whole blood or equivalent blood
        products.
      claim_ids:
      - th-btf-hem
      source_ids:
      - web-056884a7d137
      display_source_ids: []
      qualifier: BTF (Level C). Massive oropharyngeal bleeding often needs a definitive
        airway before packing.
    - text: Transfer a neurologically stable patient to a facility with neurosurgical
        expertise as soon as feasible.
      claim_ids:
      - C23
      source_ids:
      - web-056884a7d137
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Neurologically stable penetrating brain injury requires transfer to neurosurgical
        expertise.
      claim_ids:
      - C23
      source_ids:
      - web-056884a7d137
      display_source_ids: []
      qualifier: As soon as feasible
    treatment_targets:
    - text: Maintain intracranial pressure below 22 mm Hg.
      claim_ids:
      - N43
      source_ids:
      - web-056884a7d137
      display_source_ids: []
      qualifier: In-hospital target with ICP monitoring; pediatric and adult severe
        penetrating TBI.
    contraindications: []
    warnings: []
published: '2026-10-04'
---

## 30-Second Field Summary

- **Suspected TBI:** In multiple trauma, control massive external hemorrhage first. Establish normoxia and normocapnia, monitor with pulse oximetry and capnography, target SpO2 95–98% (the guideline gives 88% for chronic pulmonary disease), maintain ETCO2 35–45 mmHg at sea level, and maintain systolic blood pressure at least 110 mmHg. Avoid hypothermia. [@web-6ae9821214ca] For EMS care of suspected TBI, the 2023 Brain Trauma Foundation guideline recommends avoiding hyperventilation unless there are signs of active cerebral herniation, and states that prehospital tranexamic acid is not generally and widely indicated for prophylactic treatment of suspected intracranial hemorrhage or elevated ICP. [@pmid-37079803] Tranexamic acid for bleeding is covered in the Shock Recognition and Field Management chapter.
- **Concussion or mild TBI:** After excluding life threats, cervical-spine injury and skull fracture, recognize concussion from symptoms (headache is most common), wrong or slow answers to setting-relevant orientation questions, and the neurological and balance examination; focal signs or unequal pupils suggest a discrete intracranial lesion. AMS and hyponatremia treatments would not be expected to improve concussion, and swollen extremities or pulmonary edema point toward hyponatremia. A 2014 wilderness review, extrapolating from head-injury imaging guidance, lists findings that should prompt evacuation (see Evacuation Decision). [@web-ba29e5245612] Rest advice differs: the review advises absolute rest until symptoms resolve, whereas 2024 UK grassroots-sport guidance advises 24–48 hours of relative rest, the 2023 Amsterdam sport-concussion consensus states that strict rest until symptoms fully resolve is not beneficial, and 2018 CDC guidance for children limits more restrictive activity to the first several days. [@web-ba29e5245612] [@web-eeb44ee314be] [@doi-10-1136-bjsports-2023-106898] [@doi-10-1001-jamapediatrics-2018-2853] On the physician's decision, this chapter presents the UK relative-rest advice, with which the Amsterdam consensus agrees, as the operative adult advice and the CDC sequence for children; the 2014 review's absolute rest is retained as older, conflicting wilderness advice.
- **Evacuation:** Do not delay rescue or evacuation to maintain head elevation. Use air transport when it reduces time to definitive treatment, balancing that benefit against weather, visibility, altitude, and technical risk. [@web-6ae9821214ca] For suspected moderate-severe TBI, the 2023 Brain Trauma Foundation guideline recommends direct transport to a facility with immediately available CT, prompt neurosurgical care, and the ability to monitor ICP and treat intracranial hypertension; it was written for EMS systems. [@pmid-37079803] Red flags needing urgent assessment, and the 2014 review's evacuation findings, are listed under Evacuation Decision.
- **Penetrating TBI:** Transfer even a neurologically stable patient to neurosurgical expertise as soon as feasible. [@web-056884a7d137]

## Why It Matters

Backcountry head injury is difficult not because the immediate priorities are obscure, but because diagnostic certainty is. Computed tomography, invasive intracranial-pressure monitoring, neurosurgery, and intensive care are generally distant from the point of injury. Rescue may also involve delayed access, prolonged transport, adverse weather, altitude, cold, and limited personnel or equipment. The practical field objective is therefore preservation of oxygenation and cerebral perfusion while definitive intracranial diagnosis remains unavailable. [@web-6ae9821214ca] [@pmid-32074372]

Severe TBI carries substantial mortality, and delayed diagnosis and treatment of extra-axial hemorrhage are associated with particularly poor outcomes. [@doi-10-3389-fneur-2020-599268] Portable devices cannot reliably exclude intracranial hemorrhage: continuous-wave near-infrared spectroscopy may miss bilateral symmetric hematomas, and no ultrasound-based device was considered likely to be effective for prehospital detection at the time of the 2020 perspective, so the central field problem remains identifying a dangerous structural injury without imaging. [@doi-10-3389-fneur-2020-599268]

## Epidemiology and Risk Factors

The incidence of concussion in the wilderness is not clear. Many injury studies grouped concussion with other head injuries, recognition can be difficult, and many people do not seek medical attention until they return home. [@web-ba29e5245612]

Mountain rescue adds operational hazards that can amplify secondary injury: delayed discovery, difficult access and extrication, prolonged evacuation, altitude, adverse weather, and hypothermia risk. Most multiple-trauma studies address urban settings, high-quality mountain evidence is scarce, and some mountain recommendations rely mainly on expert opinion extrapolated to mountain prehospital care; the guideline itself focuses on helicopter-supported mountain rescue. [@web-6ae9821214ca]

## Pathophysiology

The useful conceptual division is between the initial traumatic injury and the secondary processes that evolve afterward. Neural cell death rapidly initiates focal inflammation in injured brain regions. That response has competing effects: it can intensify edema and neuronal death, but it also participates in sealing damaged tissue boundaries and clearing cellular debris. [@web-e835d66778e6]

Evidence from patients with TBI and experimental models indicates that inflammation can spread beyond the focal lesion and persist. Proposed links between disseminated inflammation, remote complications, and progressive neurodegeneration remain incompletely demonstrated, and the mechanisms governing propagation are unresolved. [@web-e835d66778e6]

This inflammatory model explains only part of field management. The mountain guideline focuses on preventable physiologic insults: hypoxia, abnormal ventilation, hypotension, and hypothermia. The guideline states that decreased cardiac output and blood pressure reduce tissue oxygen delivery and that the injured brain loses autoregulation, resulting in secondary ischemic damage; hypoxia, hyperventilation and hypoventilation are associated with worse outcomes. [@web-6ae9821214ca] The sources reviewed give targets for these variables but not a complete causal account of every step; for carbon dioxide, the BTF guideline states the mechanism: hyperventilation causes cerebral vasoconstriction with a subsequent reduction in cerebral blood flow, potentially leading to cerebral ischemia. [@pmid-37079803]

For concussion, the 2014 wilderness review describes a neurometabolic cascade: disruption of neuronal membranes with potassium efflux and widespread neurotransmitter release, activation of energy-consuming ionic pumps with hyperglycolysis, then energy depletion and glucose hypometabolism, with calcium accumulation in mitochondria impairing oxidative metabolism; it states that this combination contributes to concussion symptoms. [@web-ba29e5245612] Current emergency-department guidance similarly describes mild TBI as neuronal dysfunction involving a cascade of ionic, metabolic and physiologic events that, with microscopic axonal dysfunction, may produce signs and symptoms that evolve during recovery. [@doi-10-1016-j-annemergmed-2023-01-014] These accounts help explain clinical dysfunction without a demonstrable focal lesion; they come from general concussion research, not from studies in wilderness patients.

## Clinical Presentation

Concussion is recognized clinically. In a 2014 wilderness review, headache is the most common presenting symptom; dizziness, balance disturbance, disorientation, photophobia, phonophobia, amnesia, and nausea may also occur, as may temperament change or emotional lability, a feeling of fogginess, and difficulty concentrating. The number or severity of symptoms may not correlate with injury severity or time to recovery. [@web-ba29e5245612]

Loss of consciousness is not required for the diagnosis, occurs infrequently, and unless prolonged does not indicate injury severity. [@web-ba29e5245612] The review draws these features from sport-concussion practice; it is an ungraded expert review and does not offer a validated field staging system. Because symptoms that accompany a concussion may also indicate a more serious lesion, the review uses indications for head-injury imaging as its evacuation triggers. [@web-ba29e5245612]

## Field Assessment

In multiple trauma, control of massive external hemorrhage takes priority over the rest of the ABCDE sequence. [@web-6ae9821214ca] The mountain guideline also states that spinal motion restriction is necessary for any patient with an altered level of consciousness, and recommends immobilizing the spine of all multiple-trauma patients with altered consciousness (1C); with ABCD instability, minimal spinal motion restriction and immediate transfer may be preferred. [@web-6ae9821214ca] It recommends not clearing the cervical spine in children in the prehospital environment (1C) and using a clinical decision rule such as NEXUS or the Canadian C-spine Rule. [@web-6ae9821214ca] For isolated penetrating brain injury without cervical-spine findings, the penetrating-TBI guideline states that collars are not required (see below). [@web-056884a7d137] For the head-injured patient, the concussion review then directs assessment of airway, breathing and circulation and evaluation for cervical-spine injury and skull fracture. Neck pain, limited range of motion, significant spinal tenderness, or numbness or tingling in the extremities should raise concern for cervical-spine injury, and a suspected spine injury or skull fracture is stabilized and transported according to Wilderness Medical Society spine guidance before the neurocognitive evaluation. [@web-ba29e5245612]

The neurocognitive evaluation relies on symptoms, orientation and examination. Standard person-place-time questions are unreliable after sport concussion, so the review proposes setting-relevant (modified Maddocks) questions, and a wrong or slow answer may indicate concussion. The examination focuses on neurological function and balance: focal neurologic signs or unequal pupils suggest a discrete intracranial lesion, with attention to anyone whose pupils are unequal at baseline; balance can be tested with the Romberg test or tandem gait; and concentration and recall can be tested with serial sevens, three-object recall, spelling world backward, or reciting the months in reverse. [@web-ba29e5245612]

Patients with TBI in mountain rescue should be monitored with pulse oximetry to minimize hypoxia. [@web-6ae9821214ca] Hypoxia is identified as SpO2 at or below 94%. [@web-6ae9821214ca]

Capnography should be used to maintain normocapnia. [@web-6ae9821214ca] At sea level, rescuers should attempt to maintain ETCO2 at 35–45 mmHg; ETCO2 below 35 mmHg identifies hyperventilation, whereas ETCO2 above 45 mmHg identifies hypoventilation. [@web-6ae9821214ca]

The 2023 Brain Trauma Foundation (BTF) prehospital guideline addresses EMS care of suspected TBI in adults and children and is not wilderness-validated; it categorizes its recommendations as strong or weak. [@pmid-37079803] It recommends careful prehospital monitoring of patients with suspected TBI for hypoxemia (<90% arterial hemoglobin saturation), hypotension (systolic blood pressure <100 mmHg), hypertension (systolic blood pressure 150 mmHg or higher), hyperventilation (end-tidal CO2 less than 35), and hypo- or hyperthermia (strong). [@pmid-37079803] Its hypoxemia threshold differs from the mountain guideline's SpO2 at or below 94%; each is stated for its own guideline. Blood pressure should be measured every 5–10 minutes or monitored continuously if possible (strong); in resource-limited settings where pediatric cuffs are unavailable, mental status, peripheral pulse quality and capillary refill are monitored continuously as surrogates (strong). [@pmid-37079803] Patients with altered consciousness should have continuous capnography to maintain end-tidal CO2 between 35 and 45 mmHg (strong), and temperature should be measured, with euthermia of 36–37 °C maintained (weak). [@pmid-37079803]

For neurological assessment, the BTF guideline recommends the standard GCS in children over 2 years and the pediatric GCS in preverbal children (strong); measuring the GCS after airway, breathing and circulation have been assessed and resuscitated (strong), and before sedative or paralytic agents when possible without delaying airway stabilization (strong); and reporting it every 30 minutes and whenever mental status changes, with confounders documented (weak). [@pmid-37079803] It recommends assessing pupils after resuscitation and stabilization, and defines clinically significant asymmetry as a difference of more than 1 mm in diameter and a fixed pupil as less than 1 mm response to bright light (strong). [@pmid-37079803] These are EMS recommendations and are not wilderness-validated.

Point-of-care ultrasound may be considered for detecting increased intracranial pressure in mountain trauma, but it should not delay hospital arrival. [@web-6ae9821214ca] This is an adjunctive option, not a validated exclusion test. There are no widely accepted or validated prehospital ultrasound criteria for traumatic vasospasm, cerebral autoregulation, or intracranial pressure, and no ultrasound-based device was considered likely to be effective for detecting intracranial hemorrhage in the prehospital setting. [@doi-10-3389-fneur-2020-599268]

Continuous-wave near-infrared spectroscopy also has important failure modes. It requires a bilateral reference scan and may miss bilateral symmetric hematomas; scalp or subgaleal hematoma can produce a false-positive result and potentially trigger hazardous unnecessary evacuation. [@doi-10-3389-fneur-2020-599268]

## Differential Diagnosis

Altitude illness and hyponatremia are the wilderness mimics of concussion that the review singles out. [@pmid-24656906] At altitude it is reasonable to treat concussion-like symptoms as acute mountain sickness, but AMS treatment would not be expected to rapidly improve a concussion; the review also notes that AMS may progress to high altitude cerebral edema, with confusion, drowsiness, stupor and ataxia that overlap with head injury. [@web-ba29e5245612] Exercise-associated hyponatremia shares headache, dizziness, confusion, and nausea with concussion but may also cause swollen extremities or signs of pulmonary edema, which would not be expected in concussion, and its treatment would not be expected to improve a concussion. [@web-ba29e5245612] These are distinguishing clues from an expert review rather than a validated discriminating rule, and the sources reviewed give no validated backcountry rule that separates concussion from intracranial hemorrhage.

The diagnostic problem is therefore asymmetric: a portable device or symptom label may suggest injury, but neither ultrasound nor near-infrared spectroscopy reliably excludes dangerous intracranial pathology in this setting. [@doi-10-3389-fneur-2020-599268]

## Management

### Physiologic stabilization

Mountain rescuers should establish normoxia and normocapnia in patients with TBI. [@web-6ae9821214ca] For mountain multiple-trauma patients with TBI, the oxygenation target is SpO2 95–98%. [@web-6ae9821214ca] The same guideline gives an oxygen saturation target of 88% for patients with chronic pulmonary disease and does not say how to reconcile the two targets when both conditions coexist. [@web-6ae9821214ca] Mountain guidance especially recommends inhaled oxygen above 2500 m, and advises avoiding hyperoxia, as it may decrease survival. [@web-6ae9821214ca]

Systolic blood pressure should be maintained at or above 110 mmHg for cerebral resuscitation in mountain patients with TBI; the guideline considers patients with moderate to severe TBI hypotensive below that value. [@web-6ae9821214ca] This is a weak recommendation based on low- or very-low-quality evidence. The coexistence of TBI and uncontrolled hemorrhage creates an unresolved conflict between preserving cerebral perfusion and permissive hypotension; this conflict has not been studied in adults. [@web-6ae9821214ca] The same guideline recommends allowing permissive hypotension with uncontrolled hemorrhage (1B). [@web-6ae9821214ca] For children with TBI, the mountain guideline states that timely hemodynamic resuscitation improves outcomes but gives no pediatric blood-pressure target; the BTF guideline's pediatric targets are below. [@web-6ae9821214ca]

For TBI without critical bleeding, the mountain guideline recommends considering norepinephrine to maintain cerebral perfusion pressure if MAP decreases during prolonged transport (1C); norepinephrine is its preferred vasopressor and should be given via a large peripheral vein, and it gives no dose. [@web-6ae9821214ca] Its resuscitation table adds that vasopressors are used after adequate volume replacement (1C), and it notes that the value of prehospital vasopressors remains uncertain. [@web-6ae9821214ca] The same table notes that excess Ringer's lactate worsens TBI (1C) and that hypertonic saline may interfere with coagulation in severe TBI. [@web-6ae9821214ca]

Hypothermia should be avoided in mountain patients with TBI. [@web-6ae9821214ca] The recommendation is strong, but the underlying evidence is low or very low quality.

Prehospital tracheal intubation in mountain trauma should be performed only by experienced rescuers. [@web-6ae9821214ca] The guideline recommends considering advanced airway management if gas exchange is seriously impaired (2B), caution with advanced airway management before hoist extrication (1C), and, in children, intubation only by an experienced rescuer, otherwise bag-valve-mask ventilation (2B). [@web-6ae9821214ca] After an advanced airway is established, capnography should be used to confirm placement and maintain normal ventilation. [@web-6ae9821214ca] Observational evidence concerning prehospital intubation is inconsistent across systems, while improved outcomes have been reported when experienced providers perform rapid-sequence intubation; this provider-dependent effect underlies the restriction. [@web-6ae9821214ca]

### EMS recommendations from the 2023 BTF guideline

These recommendations were written for EMS care of suspected TBI and are not wilderness-validated. [@pmid-37079803]

**Oxygenation.** The BTF guideline recommends continuous pulse oximetry with supplemental oxygen to maintain oxygen saturation above 90% (strong), adding that optimal saturation should be targeted to 90% or greater and that optimal targets may be higher (weak). [@pmid-37079803] It recommends continuous supplemental oxygen by nasal cannula or face mask for all patients with suspected severe TBI (strength of evidence: strong). [@pmid-37079803] Its 90% floor is lower than the mountain guideline's 95–98% target; each is stated for its own guideline population. [@pmid-37079803] [@web-6ae9821214ca]

**Blood pressure and fluids.** For adults, the BTF guideline states that no specific data exist for hard cutoff values and recommends targeting systolic blood pressure to 110 mmHg or greater, as lower values are associated with worse outcomes, adding that optimal targets may be higher (weak); this is the same value as the mountain guideline's target. [@pmid-37079803] [@web-6ae9821214ca] For children, it recommends targeting systolic blood pressure to the 75th percentile for age or greater (weak), listing >70 mmHg for 28 days and younger, >84 mmHg for 1–12 months, >90 mmHg for 1–5 years, and >100 mmHg for 6 years and older. [@pmid-37079803] It recommends intravenous fluids to treat hypotension or limit its duration, with isotonic fluids and/or blood products if indicated and available (strong). [@pmid-37079803]

**Airway and ventilation.** When signs of hypoxia persist despite increasing supplemental oxygen, the BTF guideline recommends stepwise strategies, with reassessment after each, ending with supraglottic airway or endotracheal intubation by a trained health care professional; an airway should be established by the most appropriate means available in patients with signs of severe TBI who cannot maintain an adequate airway or whose hypoxemia is not corrected by supplemental oxygen; and endotracheal tube placement should be confirmed by bilateral breath sounds and ETCO2 detection or capnography (strength of evidence: strong). [@pmid-37079803] Patients who need positive-pressure ventilation should be ventilated at normal rates (approximately 10 breaths per minute with ETCO2 35–45 mmHg), avoiding hyperventilation (ETCO2 <35 mmHg) (strength of evidence: strong), and ventilation should target eucapnia, stated as ETCO2 of 35–40, avoiding hypocapnia, monitored by capnography (strong). [@pmid-37079803] The guideline thus gives 35–45 mmHg and 35–40 in different recommendations; the mountain guideline gives 35–45 mmHg at sea level. [@pmid-37079803] [@web-6ae9821214ca]

**Hyperventilation and signs of herniation.** The BTF guideline recommends avoiding hyperventilation in children and adults with TBI in the absence of signs of active cerebral herniation: Cushing's triad (hypertension, bradycardia, irregular breathing pattern), GCS <9, posturing or lateralizing findings, progressive neurologic deterioration, and unilateral or bilateral fixed, dilated pupils (strong). [@pmid-37079803] When hyperventilation is used to address signs of active and imminent herniation, it should target an ETCO2 of 30–35 using capnography (strong). [@pmid-37079803]

**Hyperosmolar and hypertonic therapy.** The BTF guideline recommends that hyperosmolar therapy (mannitol and hypertonic saline) not be given in the prehospital setting for prophylactic treatment of suspected elevated ICP, with or without signs of cerebral herniation (weak). [@pmid-37079803] In its fluid-resuscitation section it states that hypertonic fluid resuscitation may be given to patients with GCS <8 in whom increased ICP is suspected (weak). [@pmid-37079803] The two recommendations appear in different sections, and this chapter presents both as written. The fluid-resuscitation and hyperosmolar recommendations themselves state no fluid concentration, dose or volume. The mountain guideline notes that hypertonic saline may interfere with coagulation in severe TBI. [@web-6ae9821214ca]

### Tranexamic acid

Tranexamic acid for bleeding in trauma, including its dose and timing, is covered in the Shock Recognition and Field Management chapter. This section sets out what the head-injury sources say.

**Mountain guideline (TBI in mountain multiple trauma).** Among its TBI recommendations, the mountain guideline recommends administering tranexamic acid within 3 h after trauma (1A); its hemorrhage section grades tranexamic acid within 3 h as 1B. [@web-6ae9821214ca] Its hemorrhage section gives the regimen for mountain multiple trauma as 1 g intravenously over 10 minutes followed by 1 g intravenously over 8 hours; it does not restate a separate TBI-specific regimen or give a maximum dose. [@web-6ae9821214ca] The sources reviewed give no tranexamic-acid recommendation for isolated concussion or mild TBI.

**BTF prehospital guideline (prophylaxis, EMS).** The BTF guideline states that prehospital tranexamic acid is not generally and widely indicated for the prophylactic treatment of suspected intracranial hemorrhage or elevated ICP; it adds that decisions by health care systems may vary and further evidence may support more general use (strong recommendation). [@pmid-37079803] It notes that tranexamic acid is not a direct treatment of increased ICP and therefore falls outside the scope of that section. [@pmid-37079803]

**How the two relate.** The two statements differ in scope: the mountain recommendation is one of the TBI recommendations of a mountain multiple-trauma guideline, and the BTF statement concerns prophylactic prehospital use for suspected intracranial hemorrhage or elevated ICP in EMS care. The scopes can overlap, because a patient with TBI and multiple trauma may fall within both. The sources reviewed do not state how the two apply together in such a patient.

**Trial evidence (BTF discussion, not recommendations).** In its supporting discussion, the BTF guideline reports that a large placebo-controlled multicenter trial of two prehospital tranexamic-acid dosing regimens in moderate to severe TBI found no differences in 28-day mortality, progression of intracranial hemorrhage, or 6-month GOS-E scores; that CRASH-3 suggested an outcome benefit in mild to moderate but not severe TBI; and that the observational BRAIN-PROTECT study, involving 680 patients treated with tranexamic acid, found no overall outcome benefit and reported increased mortality in the treated group. [@pmid-37079803] It concludes that tranexamic acid may or may not be beneficial in the prehospital management of severe TBI, and states that its update discusses tranexamic acid but does not recommend its use in prehospital settings. [@pmid-37079803] A systematic review held here found that trial regimens in TBI have varied and that the optimal dose and timing remain unsettled. [@web-5b11227e359c]

**US prescribing information (held version: DailyMed SPL version 3, effective 2026-08-27).** The label lists a single indication, short-term use in patients with hemophilia to reduce or prevent hemorrhage around tooth extraction, so use in trauma or TBI is outside the labeled indication. [@spl-9d97790f-048b-494d-aa22-5689643a724b] It contraindicates tranexamic acid in subarachnoid hemorrhage, citing anecdotal experience that cerebral edema and cerebral infarction may be caused by tranexamic acid in such patients, in active intravascular clotting, and in hypersensitivity to tranexamic acid or any of its ingredients. [@spl-9d97790f-048b-494d-aa22-5689643a724b] The label's statement concerns subarachnoid hemorrhage, not TBI in general. It does not distinguish traumatic from aneurysmal subarachnoid hemorrhage, and the sources reviewed do not address how it applies to traumatic subarachnoid hemorrhage. [@spl-9d97790f-048b-494d-aa22-5689643a724b] The label states that the injection is for intravenous use only, because serious adverse reactions including seizures and cardiac arrhythmias have occurred after inadvertent intrathecal administration, and warns that tranexamic acid may cause focal and generalized seizures, most commonly reported during cardiovascular surgery; it advises discontinuing tranexamic acid if seizures occur. [@spl-9d97790f-048b-494d-aa22-5689643a724b]

### Concussion

The review's hallmark of concussion management is physical and cognitive rest until symptoms resolve, followed by a gradual return to activity. [@web-ba29e5245612] After 24 hours without symptoms, it proposes increasing exertion over 2–3 days, for example light hiking without a pack, then more strenuous hiking, then strenuous hiking with a pack; if symptoms return, the person rests 24 hours and repeats the last symptom-free activity. [@web-ba29e5245612] After return from the wilderness, the patient should follow up with a physician knowledgeable in concussion treatment. [@web-ba29e5245612] This progression is adapted from sport return-to-play protocols and is expert advice, not a validated backcountry protocol.

Current guidance for children places less weight on rest until symptoms resolve. For children 18 years and younger with mild TBI, the 2018 CDC guideline recommends counseling more restrictive physical and cognitive activity during the first several days after injury, then a gradual schedule of activity that does not exacerbate symptoms, with close monitoring of symptoms (moderate confidence; level B). [@doi-10-1001-jamapediatrics-2018-2853] After that schedule is tolerated, it recommends offering progressive reintroduction of noncontact aerobic activity that does not exacerbate symptoms (high confidence; level B), and return to full activity when the child has returned to premorbid performance and has remained symptom free at rest and with increasing levels of physical exertion (moderate confidence; level B). [@doi-10-1001-jamapediatrics-2018-2853] Its rationale states that evidence supporting the timing, duration and efficacy of rest is limited, and that early rest within the first 3 days of injury may be beneficial while inactivity beyond this period may worsen self-reported symptoms for most children. [@doi-10-1001-jamapediatrics-2018-2853] It also recommends that education include warning signs of more serious injury, the expected course of recovery, how to monitor symptoms, management of activity and rest, and clear follow-up instructions (high confidence; level A). [@doi-10-1001-jamapediatrics-2018-2853]

The two sources differ on when activity resumes: the 2014 review waits for symptoms to resolve, whereas the CDC pediatric guideline resumes gradual, symptom-limited activity after the first several days. The CDC guideline was written for children in clinical settings in the United States and does not address wilderness travel; whether and how to walk out is a separate decision, covered under Evacuation Decision. Because the CDC guideline is the more recent graded guidance for children and its rationale warns that inactivity beyond the first days may worsen symptoms, this chapter presents its sequence as the operative advice for children 18 years and younger. [@doi-10-1001-jamapediatrics-2018-2853] For adults, the 2024 UK guidelines for grassroots sport advise that anyone with concussion should generally rest for 24–48 hours while undertaking easy activities of daily living and walking, avoiding intense exercise, challenging work or sport, and then progress through a graduated return to activity; they also advise that the person should not be left alone in the first 24 hours and should not drink alcohol in the first 24 hours or while symptoms persist, and that anyone with symptoms lasting longer than 28 days should be assessed by an appropriate healthcare professional. [@web-eeb44ee314be] Those guidelines are written for the public and for grassroots sport from primary-school age upwards where clinicians are typically not onsite, and describe themselves as general medical information rather than medical advice; they are not wilderness-validated. [@web-eeb44ee314be] The 2023 consensus statement of the 6th International Conference on Concussion in Sport (Amsterdam, October 2022) addresses concussion in sports and exercise-related activities. [@doi-10-1136-bjsports-2023-106898] It states that the best available evidence shows that recommending strict rest until the complete resolution of concussion-related symptoms is not beneficial, and it indicates relative rest, including activities of daily living and reduced screen time, immediately and for up to the first 2 days after injury. [@doi-10-1136-bjsports-2023-106898] It states that light-intensity physical activity, such as walking that does not more than mildly exacerbate symptoms, can resume during the initial 24–48 hours, and encourages clinicians to recommend early return to activity as tolerated while avoiding the risk of contact, collision or fall. [@doi-10-1136-bjsports-2023-106898] It was not written for wilderness travel. For adults (older than 18 years), on the physician's decision, this chapter presents the 2024 UK guidelines' relative-rest advice as the operative advice: rest for 24–48 hours with easy activities of daily living and walking, avoiding intense exercise, challenging work or sport, then a graduated return to activity. [@web-eeb44ee314be] The Amsterdam consensus gives consistent advice. [@doi-10-1136-bjsports-2023-106898] Both were written for sport settings and are not wilderness-validated. The 2014 review's absolute rest until symptoms resolve is retained as older, ungraded wilderness advice that conflicts with them. [@web-ba29e5245612] For adults, current emergency-department guidance also recommends concussion-specific discharge instructions and selected outpatient referral of patients at high risk for prolonged postconcussive symptoms (consensus recommendation, Level C). [@doi-10-1016-j-annemergmed-2023-01-014]

### Analgesia caution

Nitrous oxide should be used cautiously in head and chest trauma so as not to worsen pneumothorax or pneumocephalus, and it is contraindicated in recently ascended divers. [@doi-10-1177-10806032241248422] The mountain guideline adds that it is less effective at altitude and potentiates barotrauma. [@web-6ae9821214ca] Preblended N2O/O2 mixtures exposed to temperatures below −5.5°C can liquefy and produce an unpredictable, eventually hypoxic mixture. [@doi-10-1177-10806032241248422]

### Penetrating TBI after arrival

For initial prehospital and emergency resuscitation of penetrating TBI, practitioners should follow the general prehospital TBI guideline and the severe-TBI guideline identified by the Brain Trauma Foundation. [@web-056884a7d137] With hemorrhagic shock or massive external hemorrhage, the primary focus is hemorrhage control and resuscitation with whole blood or equivalent blood products, and massive oropharyngeal bleeding often requires a definitive airway before the oropharynx is packed (Level C). [@web-056884a7d137]

For isolated penetrating brain injury without clinical or CT evidence of cervical-spine injury, cervical collars are not required. [@web-056884a7d137] This recommendation applies specifically to isolated penetrating injury and cannot be generalized to blunt trauma or penetrating injury with suspected cervical-spine involvement.

Severe penetrating TBI should be managed with intracranial-pressure monitoring to reduce mortality, although monitoring is associated with longer intensive care. [@web-056884a7d137] Intracranial pressure should be maintained below 22 mm Hg in pediatric and adult severe penetrating TBI. [@web-056884a7d137] The recommended cerebral perfusion pressure target is 60–70 mm Hg in adults; pediatric patients use age-dependent thresholds with a minimum of 40–50 mm Hg. [@web-056884a7d137] Whether 60 or 70 mm Hg is the minimum optimal adult threshold is unclear. [@web-056884a7d137] These are hospital-level targets rather than backcountry interventions.

Conservative brain debridement is preferred over radical debridement after penetrating TBI because radical debridement is not associated with superior outcomes and risks additional brain injury. [@web-056884a7d137]

Antiseizure prophylaxis is indicated for 7 days or longer after penetrating TBI. [@web-056884a7d137] No specific agent is established as superior for penetrating TBI, and the evidence reviewed gives no agent-specific dose, route, frequency, or maximum. Randomized evidence in predominantly adult TBI populations is also insufficient for confident selection among individual agents because direct comparisons are sparse. [@web-6894cba0b615]

For penetrating TBI at higher risk of intracranial infection, broad-spectrum antibiotic prophylaxis including anaerobic coverage is considered reasonable for up to 5 days. [@web-056884a7d137] For penetrating TBI not at higher risk, antibiotic prophylaxis is considered reasonable for up to 3 days. [@web-056884a7d137] The guideline also considers prophylaxis reasonable for patients with violation of the dura, and counts blast, air sinus penetration, retained bone fragments and grossly contaminated objects as higher risk, describes high-risk patients as including those with prolonged delay to definitive care, and says that prophylactic antibiotics, when given, should be administered as soon as possible after injury. [@web-056884a7d137] The evidence reviewed names no agent, dose, route, frequency, or maximum for either regimen.

Pharmacological VTE prophylaxis may be considered within 48 hours of injury in adults with penetrating TBI whose hemorrhage volume has not increased. [@web-056884a7d137] In adults, VTE chemoprophylaxis may also be considered 24 to 48 hours after cranial surgery and/or stable hemorrhage on CT, and mechanical VTE prophylaxis should be considered for all adult patients. [@web-056884a7d137] Agent selection, dose, route, frequency, and duration are not established by the available recommendation.

## Evacuation Decision

**Mountain trauma guidance (a wilderness recommendation for traumatic brain injury).** The guideline recommends expediting rescue and transport (transport 1C). [@web-6ae9821214ca] Attempts to maintain head elevation should not delay rescue and evacuation of a mountain patient with TBI. [@web-6ae9821214ca] TBI patients should be transported by air when air transport reduces time to definitive treatment. [@web-6ae9821214ca] The benefits of air rescue must be balanced against weather, visibility, altitude, and technical constraints. [@web-6ae9821214ca] During transport, the physiologic priorities remain normoxia, normocapnia, systolic blood pressure at or above the guideline target, and avoidance of hypothermia. [@web-6ae9821214ca] A neurologically stable patient with penetrating brain injury should be transferred to a facility with neurosurgical expertise as soon as feasible. [@web-056884a7d137]

**EMS destination guidance (2023 BTF prehospital guideline; written for EMS systems, not wilderness-validated).** The guideline recommends that EMS establish specific protocols directing destination decisions for patients with suspected TBI (strong), and that patients with suspected moderate-severe TBI be transported directly to facilities with immediately available CT neuroimaging, prompt neurosurgical care, and the ability to monitor ICP and treat intracranial hypertension (strong). [@pmid-37079803] If direct transport to a trauma center is not possible, stabilization at a non-trauma center with subsequent transfer within an established trauma system may occur (weak). [@pmid-37079803] Pediatric patients with suspected TBI should be treated in pediatric trauma centers, or in adult trauma centers with added qualifications to treat children, in preference to Level I or II adult trauma centers without them (strong); in a metropolitan area, pediatric patients with severe TBI should be transported directly to pediatric trauma centers if available (strong). [@pmid-37079803] The mode of transport should be selected to minimize the interval to needed definitive interventions (strong). [@pmid-37079803] The destination recommendation itself states no GCS range for suspected moderate-severe TBI. In its introduction, which is not a recommendation or a definition, the guideline states that the likelihood of moderate-severe TBI is heightened in any prehospital patient sustaining physical trauma with a GCS score <15, loss of consciousness, multisystem trauma requiring an advanced airway, or report of post-traumatic seizure. [@pmid-37079803] This chapter does not map the UK red flags or the 2014 review's findings onto the guideline's population.

**Concussion and minor head injury (a 2014 expert review's extrapolation, not a validated rule).** For concussion, the 2014 wilderness review bases the decision on the extent and character of symptoms and the distance from medical help, and it extrapolates immediate-evacuation criteria from published head-injury imaging guidelines, treating a finding that would prompt head CT as a marker of possibly more serious injury. [@web-ba29e5245612] Its adult list cites the 2008 ACEP/CDC clinical policy on neuroimaging in adult mild TBI, and its pediatric list the 1999 American Academy of Pediatrics guideline on minor closed head injury in children. [@web-ba29e5245612] For adults older than 16 years, it says evacuation should be considered with loss of consciousness, severe headache, repetitive vomiting, age older than 60 years, alcohol or drug intoxication, posttraumatic seizure, a Glasgow Coma Scale below 15, a focal neurologic deficit, coagulopathy, signs of basilar skull fracture, or a fall from more than 1 m. For children aged 2–20 years, it lists loss of consciousness (especially longer than 60 seconds), evidence of skull fracture, or focal neurologic findings; where the adult and pediatric age ranges overlap, clinical judgment decides which set applies. These findings should prompt a call for aid to evacuate as expeditiously as possible. [@web-ba29e5245612] Separately, the review directs that a patient with suspected cervical-spine injury or skull fracture be stabilized and transported. [@web-ba29e5245612] Without these findings, a patient within an easy day's travel of a base who can walk the route safely should attempt to return, guided out slowly with frequent stops if assisted, with caution on rough terrain because balance may be disturbed; at two or more days from base, the patient should rest until symptoms improve before moving on or consider calling for extrication. [@web-ba29e5245612] The UK red flags listed below call for urgent medical assessment whether or not any of the review's findings are present; the review's walk-out advice depends only on the absence of its own findings and does not address them. [@web-eeb44ee314be] The review's pediatric list starts at age 2 years, so the absence of listed findings does not support this walk-out advice for a child younger than 2 years. [@web-ba29e5245612] Apart from its listed findings, which prompt a call for expeditious evacuation whenever they appear, and its advice to rest again when symptoms return with exertion, the review gives no general monitoring or escalation protocol for symptoms that worsen during observation or a walk-out. [@web-ba29e5245612] For children, the CDC pediatric guideline recommends that those under observation for headache with acutely worsening symptoms undergo emergent neuroimaging (high confidence; level B), and lists severe or worsening headache among the risk factors for intracranial injury. [@doi-10-1001-jamapediatrics-2018-2853] How that recommendation translates into a field disposition, where imaging is unavailable, is not addressed by the sources reviewed. More generally, in a child the absence of the review's listed findings does not establish low risk: the CDC pediatric guideline lists risk factors for intracranial injury, such as vomiting, a severe mechanism of injury and severe headache, that the review's pediatric list omits; the guideline adds that these factors are not sufficiently predictive in isolation, except GCS and suspected skull fracture, and are meant to be combined in validated rules. [@doi-10-1001-jamapediatrics-2018-2853] No validated wilderness rule for weighing those factors in the walk-out decision was found in the sources reviewed; the decision rests on clinical judgment. For all ages from primary-school age upwards, the 2024 UK grassroots-sport guidelines list red flags requiring urgent medical assessment: any loss of consciousness, deteriorating consciousness, amnesia, increasing confusion or irritability, unusual behaviour change, any new neurological deficit, seizure, severe or increasing headache, repeated vomiting, severe neck pain, suspected skull fracture, previous brain surgery or bleeding disorder, current blood-thinning therapy, and current drug or alcohol intoxication. [@web-eeb44ee314be] The guidelines call for that urgent assessment onsite or in a hospital emergency department; the sources reviewed do not define how to obtain it in the backcountry. Several of these red flags also appear among the 2014 review's findings for adults older than 16 years (loss of consciousness, severe headache, repetitive vomiting, posttraumatic seizure, focal neurologic deficit, and alcohol or drug intoxication), which should prompt a call for aid to evacuate as expeditiously as possible. [@web-ba29e5245612] For the other red flags, and for a child whose headache acutely worsens during observation, the sources reviewed give no backcountry disposition. The same guidelines advise that everyone with a suspected concussion be assessed by an onsite healthcare professional or through the NHS 111 telephone service within 24 hours, and avoid further physical sport or work activity until then even if symptoms resolve. [@web-eeb44ee314be] That differs from the 2014 review, which allows a patient two or more days from base without its listed findings to rest in place until symptoms improve. [@web-ba29e5245612] The UK guidance relies on an onsite healthcare professional where one is present or the NHS 111 telephone service; whether remote clinician contact or evacuation meets that 24-hour assessment in the backcountry is not addressed by the sources reviewed. These lists are the review's extrapolation from imaging decision guidance, not criteria validated for wilderness evacuation: imaging rules decide who needs a head CT when a scanner is at hand, and meeting one does not by itself establish that an injury is present.

**Evidence note: current hospital imaging guidance (context, not an evacuation rule).** ACEP's 2023 clinical policy is an update of that 2008 policy, and its guidance for adults is different from the review's list. [@doi-10-1016-j-annemergmed-2023-01-014] It recommends using the Canadian CT Head Rule to provide decision support for head CT in adults with a minor head injury (Level A). [@doi-10-1016-j-annemergmed-2023-01-014] The rule's high-risk features are failure to reach a GCS score of 15 within 2 hours of injury, suspected open skull fracture, signs of basal skull fracture, vomiting more than once, and age greater than 64 years. [@doi-10-1016-j-annemergmed-2023-01-014] The rule is valid only for patients who have had loss of consciousness, amnesia or disorientation and who are not on anticoagulants, and the guidance advises against using decision tools to exclude the need for head CT in adults taking anticoagulants or antiplatelet agents other than aspirin. [@doi-10-1016-j-annemergmed-2023-01-014] It is written for physicians working in emergency departments and does not address evacuation. [@doi-10-1016-j-annemergmed-2023-01-014] For children 18 years and younger, the 2018 CDC guideline recommends against routinely obtaining head CT to diagnose mild TBI (moderate confidence; level B). [@doi-10-1001-jamapediatrics-2018-2853] It recommends validated clinical decision rules, such as PECARN's, to identify children at low risk of intracranial injury in whom head CT is not indicated and children at higher risk, and it lists as risk factors age younger than 2 years, vomiting, loss of consciousness, severe mechanism of injury, severe or worsening headache, amnesia, nonfrontal scalp hematoma, a Glasgow Coma Scale score less than 15, and clinical suspicion of skull fracture (moderate confidence; level B). [@doi-10-1001-jamapediatrics-2018-2853] These are imaging risk factors for clinical settings, not evacuation criteria. They include findings absent from the 2014 review's pediatric list, which covers children aged 2–20 years and so does not address younger children. [@web-ba29e5245612] PECARN's age-specific prediction rules are stated in its abstract, which is all that was available here; because the full study could not be appraised, the chapter relies on the CDC guideline's risk-factor list instead of reproducing the rules. [@doi-10-1016-s0140-6736-09-61558-0]

## Prevention

Mountain rescuers should wear helmets to reduce the likelihood and severity of TBI. [@web-6ae9821214ca]

For children bicycling, skateboarding, skiing or snowboarding, riding a scooter, or participating in sports such as tackle football, the CDC advises using the activity-appropriate helmet and ensuring correct fit. [@web-a82909a026c2] The CDC also advises replacing damaged helmets and cautions that helmet-related products may overstate their benefits, including claims that they prevent all concussions. [@web-a82909a026c2]

The evidence does not provide comprehensive prevention guidance across all wilderness populations, activities, or non-helmet risk-reduction strategies.

## Evidence Summary

The mountain guideline's highest-graded TBI recommendations are establishment of normoxia and normocapnia and administration of tranexamic acid within 3 h after trauma, both graded 1A (tranexamic acid is graded 1B in its hemorrhage section). [@web-6ae9821214ca] Pulse oximetry, capnography, hypothermia avoidance, and preventing head-elevation efforts from delaying evacuation are strong recommendations supported by low- or very-low-quality evidence. [@web-6ae9821214ca]

The systolic blood-pressure target is a weak recommendation supported by low- or very-low-quality evidence. Air transport when it saves time carries a strong recommendation based on moderate-quality evidence, while balancing aviation benefit against operational risk relies on lower-quality evidence. [@web-6ae9821214ca]

The 2023 BTF prehospital guideline grades its recommendations strong or weak (its airway recommendations are labelled by strength of evidence). Strong recommendations used here cover the monitoring thresholds, blood-pressure measurement, capnography, GCS and pupil assessment, oxygen and airway escalation, fluids for hypotension, avoidance of hyperventilation without signs of herniation, the statement that prehospital tranexamic acid is not generally and widely indicated as prophylaxis for suspected intracranial hemorrhage or elevated ICP, and destination and transport-mode decisions. Weak recommendations used here cover the adult and pediatric blood-pressure targets, the 90% saturation target, euthermia, serial GCS reporting, hypertonic resuscitation, avoidance of prophylactic hyperosmolar therapy, and stabilization at a non-trauma center. It was written for EMS systems and is not wilderness-validated. [@pmid-37079803]

Penetrating-TBI guidance combines low-quality evidence with expert consensus. Intracranial-pressure monitoring and conservative debridement are evidence-based recommendations at a low level; transfer, collar use, prophylaxis durations, and several timing decisions rely substantially on consensus. [@web-056884a7d137]

High-quality mountain-specific trauma evidence is scarce. Many recommendations are extrapolated from urban, hospital, military, or conventional prehospital systems. [@web-6ae9821214ca]

## Controversies

Prehospital advanced-airway care remains system-dependent. Some observational studies associate prehospital intubation with worse outcomes, whereas better outcomes have been reported when experienced providers perform rapid-sequence intubation. The operationally important variable appears to include provider experience, but the evidence does not isolate every contributing factor. [@web-6ae9821214ca]

Tranexamic acid in TBI is unsettled across the sources held. The mountain guideline recommends it within 3 h in its TBI recommendations for multiple trauma (1A). [@web-6ae9821214ca] The BTF prehospital guideline states that it is not generally and widely indicated for prophylactic treatment of suspected intracranial hemorrhage or elevated ICP (strong), and its discussion reports no benefit in one trial in moderate to severe TBI, a suggested benefit in mild to moderate TBI in CRASH-3, and increased mortality in an observational study. [@pmid-37079803] The two differ in scope but can overlap in a patient with TBI and multiple trauma; the sources reviewed do not address how they apply together. [@web-6ae9821214ca] [@pmid-37079803]

The TBI blood-pressure target conflicts with permissive hypotension when uncontrolled hemorrhage coexists. The mountain guideline acknowledges that this conflict has not been studied in adults. [@web-6ae9821214ca]

Optic-nerve-sheath ultrasound has shown promising diagnostic performance in selected hospital studies, yet reliability, optimal cutoffs, and translation to field decisions remain uncertain. Continuous-wave NIRS is portable but can miss symmetric bilateral lesions and can be confounded by superficial bleeding. [@doi-10-3389-fneur-2020-599268]

The sources reviewed disagree about the duration of rest after concussion. The 2014 wilderness review advises absolute rest until symptoms resolve, whereas the 2024 UK grassroots-sport guidelines advise 24–48 hours of relative rest, the 2023 Amsterdam consensus states that recommending strict rest until the complete resolution of symptoms is not beneficial, and the 2018 CDC pediatric guideline limits more restrictive activity to the first several days and states that evidence supporting the timing, duration and efficacy of rest is limited. [@web-ba29e5245612] [@web-eeb44ee314be] [@doi-10-1136-bjsports-2023-106898] [@doi-10-1001-jamapediatrics-2018-2853] On the physician's decision, the chapter presents the newer UK relative-rest advice, consistent with the Amsterdam consensus, as the operative adult advice; the 2014 advice is shown as older, conflicting wilderness advice.

The value of advanced diagnosis or treatment at the scene depends on whether the result changes management without delaying definitive care. No prospective prehospital evidence establishes that ultrasound- or NIRS-guided triage improves patient-centered outcomes.

## Knowledge Gaps

The concussion recognition and evacuation advice presented here comes from a single 2014 expert review that extrapolates from sport-concussion and head-injury imaging guidance; none of it has been validated in wilderness settings. Current rest and return-to-activity guidance held here is sport or clinic guidance (2024 UK grassroots-sport guidelines; 2023 Amsterdam sport-concussion consensus; 2018 CDC pediatric guideline), not wilderness-validated.

The sources reviewed give no validated field rule for excluding intracranial injury after suspected concussion or mild TBI.

Apart from its listed evacuation findings and its advice to rest again when symptoms return with exertion, the 2014 review gives no general monitoring or escalation protocol for symptoms that worsen during observation or a walk-out; the red-flag list of the 2024 UK grassroots-sport guidelines and the CDC pediatric emergent-neuroimaging recommendation are the related guidance held here, and neither was written for wilderness evacuation. The sources reviewed do not define how urgent assessment for the UK red flags, or the UK 24-hour assessment, is obtained in the backcountry. The BTF prehospital guideline recommends reporting the GCS every 30 minutes in EMS care (weak), but the sources reviewed give no evidence-based backcountry observation duration, and the mild-TBI evacuation criteria above are extrapolated rather than validated. [@pmid-37079803] The BTF destination recommendations were written for EMS systems with organized trauma care; the sources reviewed do not address how they apply to prolonged backcountry evacuation.

The online supplementary evidence tables of the 2023 BTF prehospital guideline were not held; the chapter uses its printed recommendations and supporting discussion. [@pmid-37079803]

The sources reviewed give no TBI-specific tranexamic-acid regimen or maximum dose; the mountain guideline's regimen is stated for hemorrhage in multiple trauma.

The penetrating-TBI antiseizure and antibiotic recommendations reviewed here name no agent, dose, route, frequency, or maximum.

No widely accepted and validated prehospital ultrasound criteria exist for traumatic vasospasm, cerebral autoregulation, or intracranial pressure. [@doi-10-3389-fneur-2020-599268]

The effects of altitude, cold, precipitation, motion, and limited operator experience on portable neurodiagnostic performance remain inadequately studied.

Whether noninvasive neurodiagnostic-guided triage improves survival, neurological function, or evacuation safety remains unknown.

## Field Mistakes to Avoid

Delaying evacuation to maintain head elevation conflicts with the mountain TBI guideline. [@web-6ae9821214ca]

Treating a portable ultrasound or NIRS result as a reliable exclusion test for intracranial hemorrhage exceeds the evidence. [@doi-10-3389-fneur-2020-599268]

Expecting AMS or hyponatremia treatment to settle post-injury symptoms: AMS treatment would not be expected to rapidly improve a concussion and hyponatremia treatment would not be expected to improve it, so a head-injured patient still needs the neurological and balance examination. [@web-ba29e5245612]

Prehospital tracheal intubation by an inexperienced rescuer conflicts with mountain-trauma guidance. [@web-6ae9821214ca]

Hyperventilating a patient with TBI who has no signs of active cerebral herniation conflicts with the BTF prehospital guideline. [@pmid-37079803]

Using nitrous oxide without accounting for possible pneumocephalus conflicts with its head-trauma caution. [@doi-10-1177-10806032241248422]

## Board / Teaching Pearls

Secondary brain-injury prevention in mountain rescue is organized around oxygenation, ventilation, perfusion, and temperature rather than definitive anatomical diagnosis. [@web-6ae9821214ca]

In mountain TBI, the guideline target is SpO2 95–98% (88% is its target in chronic pulmonary disease, not reconciled for TBI), ETCO2 35–45 mmHg at sea level, and systolic blood pressure at least 110 mmHg. [@web-6ae9821214ca]

Head elevation is subordinate to timely rescue and evacuation. [@web-6ae9821214ca]

A normal or reassuring portable neurodiagnostic result does not have validated rule-out status for intracranial hemorrhage. [@doi-10-3389-fneur-2020-599268]

Penetrating TBI has distinct guidance: isolated injury without clinical or CT evidence of cervical-spine injury does not require a collar, but even neurologically stable penetrating injury warrants transfer to neurosurgical expertise as soon as feasible. [@web-056884a7d137]

## References

- **web-6ae9821214ca** — *Multiple trauma management in mountain environments - PMC*
- **pmid-24656906** — *Concussion management in the wilderness - PubMed*
- **web-056884a7d137** — *[PDF] Executive summary of the Brain Trauma Foundation Guidelines for ...*
- **pmid-32074372** — *The Prehospital Evaluation and Care of Moderate/Severe ...*
- **doi-10-3389-fneur-2020-599268** — *Prehospital Detection of Life-Threatening Intracranial Pathology: An Unmet Need for Severe TBI in Austere, Rural, and Remote Areas*
- **web-e835d66778e6** — *Dissemination of brain inflammation in traumatic brain injury - PMC*
- **web-5b11227e359c** — *Efficacy and Safety of Tranexamic Acid in Traumatic Brain Injury - PMC*
- **web-ba29e5245612** — *Concussion Management in the Wilderness*
- **doi-10-1177-10806032241248422** — *Wilderness Medical Society Clinical Practice Guidelines for ...*
- **web-6894cba0b615** — *Antiseizure Medications in Adult Patients With Traumatic Brain ...*
- **web-a82909a026c2** — *Preventing Concussion | HEADS UP - CDC*
- **pmid-37079803** — *Prehospital Guidelines for the Management of Traumatic Brain Injury*
- **doi-10-1016-j-annemergmed-2023-01-014** — *Clinical Policy: Critical Issues in the Management of Adult Patients Presenting to the Emergency Department With Mild Traumatic Brain Injury (ACEP, 2023)*
- **doi-10-1016-s0140-6736-09-61558-0** — *Identification of children at very low risk of clinically-important brain injuries after head trauma: a prospective cohort study (PECARN, 2009)*
- **doi-10-1001-jamapediatrics-2018-2853** — *Centers for Disease Control and Prevention Guideline on the Diagnosis and Management of Mild Traumatic Brain Injury Among Children (CDC, 2018)*
- **web-eeb44ee314be** — *UK Concussion Guidelines for Non-Elite (Grassroots) Sport, November 2024 update (Sport and Recreation Alliance / UK Government)*
- **doi-10-1136-bjsports-2023-106898** — *Consensus statement on concussion in sport: the 6th International Conference on Concussion in Sport–Amsterdam, October 2022 (Br J Sports Med, 2023)*
- **spl-9d97790f-048b-494d-aa22-5689643a724b** — *Tranexamic acid injection: US prescribing information (DailyMed)*
