---
id: tox-arthropods
title: Spider, Scorpion, and Hymenoptera Envenomation
domain: envenomation
created: '2026-12-10'
last_updated: '2026-12-15'
evidence_through: '2026-12-12'
status: draft
sources:
- aha-redcross-2024-first-aid-full
- wms-anaphylaxis-2022-full
- dailymed-anascorp-2025
- azpoison-bark-scorpions
- poisoncontrol-black-widow
- latrodectus-antivenin-us-label
- poisoncontrol-recluse
- doi-10-1177-10806032241248422
- ibuprofen-otc-200-us
- tylenol-extra-strength-us-2026
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Suspected sting anaphylaxis
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: After known or highly probable allergen exposure, sudden hypotension or
        respiratory compromise (stridor, labored breathing) suggests anaphylaxis even
        without rash.
      claim_ids:
      - A15
      - A01
      source_ids:
      - wms-anaphylaxis-2022-full
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Also suspect it for sudden skin or mucosal signs (hives, lip swelling)
        evolving over minutes to hours with respiratory compromise, hypotension or
        persistent gut symptoms like repeated vomiting.
      claim_ids:
      - A47
      - A01
      source_ids:
      - wms-anaphylaxis-2022-full
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Pallor, dizziness, a weak pulse or declining alertness can signal shock
        even without a pressure reading.
      claim_ids:
      - A135
      - A01
      source_ids:
      - aha-redcross-2024-first-aid-full
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    immediate_actions:
    - text: Give intramuscular (IM) epinephrine now. Call emergency medical services
        (EMS). Assist self-injection with the patient’s autoinjector as needed.
      claim_ids:
      - A01
      source_ids:
      - aha-redcross-2024-first-aid-full
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    - text: Patient unable to inject? A trained, authorized responder can. Follow
        device instructions. Hold a child’s leg firmly still.
      claim_ids:
      - A53
      - A01
      - A41
      source_ids:
      - wms-anaphylaxis-2022-full
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Support airway, breathing and circulation. If nobody can inject, summon
        equipped help now. Expedite evacuation for ongoing shock or respiratory distress.
      claim_ids:
      - A71
      - A21
      - A73
      - A01
      source_ids:
      - wms-anaphylaxis-2022-full
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Generally evacuate after treatment, weighing risks and resources. Ideally
        observe where epinephrine, airway care and shock treatment are available.
      claim_ids:
      - A17
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E02
    label: Spider or scorpion emergencies in the US and Canada
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Do not give anything orally if swallowing is unsafe. For airway or breathing
        failure, summon advanced help and assist ventilation as trained.
      claim_ids:
      - A110
      - A73
      - A95
      source_ids:
      - aha-redcross-2024-first-aid-full
      - doi-10-1177-10806032241248422
      - dailymed-anascorp-2025
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Call EMS now for systemic symptoms such as breathing difficulty, rigidity,
        dizziness or confusion. This includes fever or chills after a suspected recluse
        bite.
      claim_ids:
      - A02
      source_ids:
      - aha-redcross-2024-first-aid-full
      - poisoncontrol-recluse
      display_source_ids: []
    - text: After scorpion stings, jerking, abnormal eye movements, drooling, slurred
        speech or vomiting warrant immediate EMS and evacuation. Never wait for antivenom.
      claim_ids:
      - A35
      - A02
      - A06
      source_ids:
      - aha-redcross-2024-first-aid-full
      - azpoison-bark-scorpions
      - dailymed-anascorp-2025
      - poisoncontrol-recluse
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E03
    label: Bees, wasps and hornets
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Seek prompt professional help for severe pain or suspected allergy (hives,
        facial swelling, vomiting).
      claim_ids:
      - A103
      - A73
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Recheck voice, breathing, pulse and alertness. Call EMS now for potentially
        serious illness or injury. Give IM epinephrine now for suspected anaphylaxis.
      claim_ids:
      - A104
      - A73
      - A01
      source_ids:
      - aha-redcross-2024-first-aid-full
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    - text: Pluck or scrape skin stingers promptly, avoiding sac pressure if feasible.
        Washing with soap and water is reasonable.
      claim_ids:
      - A03
      source_ids:
      - aha-redcross-2024-first-aid-full
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Many stings suggesting massive exposure? We favor activating EMS now even
        if well. Seek poison advice in parallel.
      claim_ids:
      - A51
      - A73
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Possible sting to the eye itself? Leave any stinger for immediate medical
        evaluation.
      claim_ids:
      - A42
      - A18
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E04
    label: Local spider or scorpion care
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Get professional help now for suspected venomous spider bites, scorpion
        stings or severe pain even if localized.
      claim_ids:
      - A123
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: For suspected widow or recluse bites or bark scorpion stings, call Poison
        Control now (US 1-800-222-1222). Wash with soap and water. For scorpion stings,
        add a cool compress and position comfortably.
      claim_ids:
      - A141
      source_ids:
      - poisoncontrol-black-widow
      - poisoncontrol-recluse
      - azpoison-bark-scorpions
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Seek medical care for any open wound or severe pain that spreads beyond
        the site and resists over-the-counter medication.
      claim_ids:
      - A04
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Uncontrolled widow pain despite oral medication warrants emergency department
        care even without spread.
      claim_ids:
      - A32
      source_ids:
      - poisoncontrol-black-widow
      display_source_ids: []
    - text: Watch small children’s breathing, swallowing and movement. Without advice,
        we favor moving toward care for severe pain, suspected venomous bites or limited
        observation or rescue capacity.
      claim_ids:
      - A142
      - A123
      - A25
      source_ids:
      - aha-redcross-2024-first-aid-full
      - azpoison-bark-scorpions
      - dailymed-anascorp-2025
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Do not cut, suction or apply a tourniquet to a widow bite.
      claim_ids:
      - A67
      - A30
      source_ids:
      - latrodectus-antivenin-us-label
      - poisoncontrol-black-widow
      - poisoncontrol-recluse
      display_source_ids: []
  - id: E05
    label: US anaphylaxis dosing for trained, authorized responders
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: For manual IM epinephrine (1 mg/mL), give adults 0.3–0.5 mg and children
        0.01 mg/kg up to the adult dose per injection. Prefer the anterolateral thigh.
        If inaccessible, the deltoid is acceptable.
      claim_ids:
      - A12
      - N08
      - N09
      - N19
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Reassess breathing, pulse and alertness. Never give this dose intravenously
        or substitute antihistamines.
      claim_ids:
      - A99
      - A12
      source_ids:
      - wms-anaphylaxis-2022-full
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
  - id: E06
    label: Repeat IM epinephrine for anaphylaxis
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: The Wilderness Medical Society (2022) permits repeat IM epinephrine every
        5–15 minutes for inadequate response or hours later for recurrent anaphylaxis.
      claim_ids:
      - A16
      - N10
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    - text: The American Heart Association and Red Cross (2024) say first aid providers
        may consider a repeat for no response if EMS arrival will exceed 5–10 minutes.
      claim_ids:
      - A20
      - N12
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: EMS delay sets no single cutoff or dosing interval. Follow protocol. Seek
        direction if unsure while continuing support. Never delay indicated doses.
      claim_ids:
      - A76
      - A20
      - A16
      source_ids:
      - aha-redcross-2024-first-aid-full
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E07
    label: Resuscitation and remote rescue
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Unresponsive with absent or abnormal breathing? Place supine and follow
        the cardiopulmonary resuscitation algorithm.
      claim_ids:
      - A111
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: No signal? Send for help if safe. Evacuate serious cases. Alone, you may
        need to treat immediate airway, breathing or circulation threats before leaving.
      claim_ids:
      - A43
      - A73
      source_ids:
      - aha-redcross-2024-first-aid-full
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
---

## 30-Second Field Summary

**Suspected sting anaphylaxis.** After known or highly probable allergen exposure, sudden hypotension or respiratory compromise (stridor, labored breathing) suggests anaphylaxis even without rash. [@wms-anaphylaxis-2022-full] Also suspect it for sudden skin or mucosal signs (hives, lip swelling) evolving over minutes to hours with respiratory compromise, hypotension or persistent gut symptoms like repeated vomiting. [@wms-anaphylaxis-2022-full] Pallor, dizziness, a weak pulse or declining alertness can signal shock even without a pressure reading. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full] Give intramuscular (IM) epinephrine now. Call emergency medical services (EMS). Assist self-injection with the patient’s autoinjector as needed. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full] Patient unable to inject? A trained, authorized responder can. Follow device instructions. Hold a child’s leg firmly still. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full] Support airway, breathing and circulation. If nobody can inject, summon equipped help now. Expedite evacuation for ongoing shock or respiratory distress. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full] Generally evacuate after treatment, weighing risks and resources. Ideally observe where epinephrine, airway care and shock treatment are available. [@wms-anaphylaxis-2022-full]

**Spider or scorpion emergencies in the US and Canada.** Call EMS now for systemic symptoms such as breathing difficulty, rigidity, dizziness or confusion. This includes fever or chills after a suspected recluse bite. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-recluse] After scorpion stings, jerking, abnormal eye movements, drooling, slurred speech or vomiting warrant immediate EMS and evacuation. Never wait for antivenom. [@aha-redcross-2024-first-aid-full] [@azpoison-bark-scorpions] [@dailymed-anascorp-2025] Do not give anything orally if swallowing is unsafe. For airway or breathing failure, summon advanced help and assist ventilation as trained. [@aha-redcross-2024-first-aid-full] [@doi-10-1177-10806032241248422] [@dailymed-anascorp-2025]

**Bees, wasps and hornets.** Seek prompt professional help for severe pain or suspected allergy (hives, facial swelling, vomiting). [@aha-redcross-2024-first-aid-full] Recheck voice, breathing, pulse and alertness. Call EMS now for potentially serious illness or injury. Give IM epinephrine now for suspected anaphylaxis. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full] Many stings suggesting massive exposure? We favor activating EMS now even if well. Seek poison advice in parallel. [@aha-redcross-2024-first-aid-full] Possible sting to the eye itself? Leave any stinger for immediate medical evaluation. [@aha-redcross-2024-first-aid-full] Pluck or scrape skin stingers promptly, avoiding sac pressure if feasible. Washing with soap and water is reasonable. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

**Local spider or scorpion care.** Get professional help now for suspected venomous spider bites, scorpion stings or severe pain even if localized. [@aha-redcross-2024-first-aid-full] For suspected widow or recluse bites or bark scorpion stings, call Poison Control now (US 1-800-222-1222). Wash with soap and water. For scorpion stings, add a cool compress and position comfortably. [@poisoncontrol-black-widow] [@poisoncontrol-recluse] [@azpoison-bark-scorpions] Do not cut, suction or apply a tourniquet to a widow bite. [@latrodectus-antivenin-us-label] Seek medical care for any open wound or severe pain that spreads beyond the site and resists over-the-counter medication. [@aha-redcross-2024-first-aid-full] Uncontrolled widow pain despite oral medication warrants emergency department care even without spread. [@poisoncontrol-black-widow] Watch small children’s breathing, swallowing and movement. Without advice, we favor moving toward care for severe pain, suspected venomous bites or limited observation or rescue capacity. [@aha-redcross-2024-first-aid-full] [@azpoison-bark-scorpions] [@dailymed-anascorp-2025]

**US anaphylaxis dosing for trained, authorized responders.** For manual IM epinephrine (1 mg/mL), give adults 0.3–0.5 mg and children 0.01 mg/kg up to the adult dose per injection. Prefer the anterolateral thigh. If inaccessible, the deltoid is acceptable. [@wms-anaphylaxis-2022-full] Reassess breathing, pulse and alertness. Never give this dose intravenously or substitute antihistamines. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full]

**Repeat IM epinephrine for anaphylaxis.** The Wilderness Medical Society (2022) permits repeat IM epinephrine every 5–15 minutes for inadequate response or hours later for recurrent anaphylaxis. [@wms-anaphylaxis-2022-full] The American Heart Association and Red Cross (2024) say first aid providers may consider a repeat for no response if EMS arrival will exceed 5–10 minutes. [@aha-redcross-2024-first-aid-full] EMS delay sets no single cutoff or dosing interval. Follow protocol. Seek direction if unsure while continuing support. Never delay indicated doses. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

**Resuscitation and remote rescue.** Unresponsive with absent or abnormal breathing? Place supine and follow the cardiopulmonary resuscitation algorithm. [@aha-redcross-2024-first-aid-full] No signal? Send for help if safe. Evacuate serious cases. Alone, you may need to treat immediate airway, breathing or circulation threats before leaving. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

## First assessment

A child with a painful fingertip and one who can no longer swallow saliva may have equally inconspicuous sting sites. Get clear of the hazard. Check responsiveness, breathing and circulation. For potentially serious illness or injury, activate emergency response immediately and stay with the patient if safe until trained rescuers arrive. [@aha-redcross-2024-first-aid-full]

Use emergency medical services (EMS) or the party’s satellite rescue plan. Start lifesaving care within your training. A poison consultation, species identification or stock check can proceed in parallel. No signal? Send for help if safe. Evacuate serious cases. Alone, you may need to treat immediate airway, breathing or circulation threats before leaving. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

### Breathing and transport

Unresponsive with absent or abnormal breathing? Place supine and follow the cardiopulmonary resuscitation algorithm. [@aha-redcross-2024-first-aid-full] If ventilation is failing, assist it within your training and request a team able to manage the airway immediately. When antivenom is needed, stabilize en route or at a nearer capable facility while the receiving service checks stock. [@aha-redcross-2024-first-aid-full] [@dailymed-anascorp-2025] [@poisoncontrol-black-widow] [@latrodectus-antivenin-us-label]

In shock with normal alertness, lying on the back is reasonable. Let an alert person struggling to breathe choose the most comfortable position, often sitting up. [@aha-redcross-2024-first-aid-full]

With normal breathing and reduced alertness from a nontraumatic cause, side positioning is reasonable. In shock with normal breathing, consider it for airway risk such as active vomiting or when continuous observation is impossible. [@aha-redcross-2024-first-aid-full] Keep checking breathing. A patient who becomes unresponsive and starts gasping needs immediate resuscitation.

**Reassessment.** Follow voice, air movement, effort, pulse, perfusion and alertness. Record blood pressure and oxygen saturation when available. Base assessment on history and examination. Cold and device problems can distort pulse oximetry. Readings can miss hypoxemia, especially with darker skin pigmentation. [@aha-redcross-2024-first-aid-full] Act on deteriorating breathing even if the display looks reassuring.

**Handoff.** Give location, exposure time, estimated sting burden, what witnesses saw, the first systemic sign and the current trend. Include allergies, prior antivenom, medications and the time, dose and effect of each intervention. [@aha-redcross-2024-first-aid-full] [@dailymed-anascorp-2025] [@latrodectus-antivenin-us-label]

### Spider and scorpion triage

The American Heart Association and American Red Cross first aid guidance here covers spider bites and scorpion stings in the United States and Canada. Elsewhere, seek regional advice on species, destination and available antivenom. The product regimens below are for the named US formulations. [@aha-redcross-2024-first-aid-full]

At the first sign of systemic illness after a spider bite or scorpion sting, activate EMS for emergency assessment. Do not wait for pain to spread or for oral medication to fail. [@aha-redcross-2024-first-aid-full] For example, a child with jerking limbs after a scorpion sting needs emergency transport even if the sting no longer hurts.

Get professional help now for suspected venomous spider bites, scorpion stings or severe pain even if localized. [@aha-redcross-2024-first-aid-full] In the United States call Poison Control at 1-800-222-1222. This includes an unidentified spider when a venomous bite is plausible. [@azpoison-bark-scorpions] [@poisoncontrol-black-widow] [@poisoncontrol-recluse]

**Severe pain confined to a finger.** Call while starting local care. If advice is unreachable for severe local pain or a suspected venomous bite, we favor moving toward care while monitoring for systemic signs. [@aha-redcross-2024-first-aid-full] [@azpoison-bark-scorpions]

Seek medical care for any open wound or severe pain that spreads beyond the site and resists over-the-counter medication. [@aha-redcross-2024-first-aid-full] For suspected widow bites, the poison center advises a lower threshold. Uncontrolled widow pain despite oral medication warrants emergency department care even without spread. [@poisoncontrol-black-widow]

## Bees, wasps and hornets

### When a sting becomes an emergency

Itching confined to the stung wrist usually needs local care. Spreading hives, facial swelling or vomiting suggest allergy. Seek professional help promptly and follow voice, breathing, pulse and alertness closely. Activate EMS immediately for potentially serious illness, including any change in breathing or responsiveness. [@aha-redcross-2024-first-aid-full]

**Recognize anaphylaxis.** After a known or highly probable allergen exposure, suspect anaphylaxis when sudden skin or mucosal changes progress over minutes to hours with respiratory compromise, hypotension or persistent gastrointestinal symptoms. Acute hypotension or respiratory compromise alone also qualifies, even without skin findings. [@wms-anaphylaxis-2022-full]

For example, a patient with spreading hives who starts vomiting repeatedly needs epinephrine even with normal blood pressure and clear lungs. A second patient may have no rash but develop hoarseness and stridor as the airway narrows. Treat both immediately.

Airway swelling and bronchospasm can block ventilation. Vasodilation and rapid leakage of fluid from the circulation can cause shock. [@wms-anaphylaxis-2022-full] A young child may be unable to report throat tightness. Watch for a change in voice or breathing effort as swelling narrows a small airway. Pallor, dizziness, a weak pulse or declining alertness can signal shock even without a pressure reading. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

**Treat at once.** Give intramuscular (IM) epinephrine and activate EMS for suspected anaphylaxis. The patient should use their own autoinjector if available. A companion should help as needed. [@aha-redcross-2024-first-aid-full]

If the patient cannot inject, a trained responder can administer epinephrine within local law and authorization for that device and supply. Follow the autoinjector’s instructions and keep a child’s leg firmly still during injection. [@wms-anaphylaxis-2022-full]

If nobody can give epinephrine, request an equipped responder now. Support breathing and circulation and proceed with urgent rescue. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

**Many stings.** Massive envenomation can kill without allergy. The American Heart Association and American Red Cross describe deaths generally after at least 20 stings from large hornets or hundreds of honeybee stings. [@aha-redcross-2024-first-aid-full] These figures cannot establish a safe count. Applying the first aid rule for potentially serious injury, we would activate EMS and begin evacuation for suspected massive exposure even if the patient feels well. Get poison advice in parallel and watch for anaphylaxis. [@aha-redcross-2024-first-aid-full]

### Epinephrine and reassessment

**Fixed-dose devices.** The 2022 Wilderness Medical Society (WMS) anaphylaxis guideline accepts a 0.15 mg pediatric epinephrine autoinjector dose at 7.5–25 kg. [@wms-anaphylaxis-2022-full] Follow the instructions for the prescribed device or the service’s stock epinephrine protocol. Before travel, have the prescriber or medical director select a suitable device for the child’s weight.

**Manual dosing in the United States.** Trained, authorized responders should verify the concentration and check a child’s weight. For manual IM epinephrine (1 mg/mL), give adults 0.3–0.5 mg and children 0.01 mg/kg up to the adult dose per injection. Prefer the anterolateral thigh. If inaccessible, the deltoid is acceptable. [@wms-anaphylaxis-2022-full]

**After each injection**, reassess airway, breathing, circulation and alertness. The Wilderness Medical Society (2022) permits repeat IM epinephrine every 5–15 minutes for inadequate response or hours later for recurrent anaphylaxis. [@wms-anaphylaxis-2022-full]

There is no cumulative IM epinephrine maximum for adults or children in WMS guidance. The per-injection limit still applies. [@wms-anaphylaxis-2022-full]

For example, under WMS guidance an authorized responder may repeat IM epinephrine for persistent shock 5 minutes after the first dose even if hives have faded. With full recovery, observe for recurrence. [@wms-anaphylaxis-2022-full]

**First aid while awaiting EMS.** The American Heart Association and Red Cross (2024) say first aid providers may consider a repeat for no response if EMS arrival will exceed 5–10 minutes. [@aha-redcross-2024-first-aid-full] This guidance assumes ready EMS access. Local and institutional protocols and advanced training take precedence over general first aid recommendations. [@aha-redcross-2024-first-aid-full]

The EMS estimate describes rescue delay and sets no dosing interval. An arrival estimate of exactly 10 minutes exceeds the lower end but only equals the upper end. The first aid guideline leaves this case open. [@aha-redcross-2024-first-aid-full]

Our approach in the field is to follow the service protocol for repeats and seek medical direction if timing is uncertain. Continue support and evacuation. Even if contact fails or EMS is close, give indicated protocol doses without delay. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

**Last dose used.** Request resupply and expedite rescue. If no other source remains in austere or disaster conditions, WMS suggests considering off-label recovery of another dose from a used autoinjector. The needle remains under tension and can cause serious injury. This requires practice under controlled conditions. [@wms-anaphylaxis-2022-full] An untrained companion should keep supporting the patient and summon equipped help.

There is no absolute contraindication to epinephrine in anaphylaxis. Antihistamines may relieve itching and hives but cannot reverse shock or airway obstruction. Never delay epinephrine for an adjunct. [@wms-anaphylaxis-2022-full]

### Continuing shock or respiratory distress

WMS describes refractory anaphylaxis as requiring at least 3 doses of epinephrine during initial treatment. [@wms-anaphylaxis-2022-full] Escalate as soon as breathing or perfusion deteriorates. Never wait for a dose count or vascular access to give indicated IM treatment.

Give oxygen if available for hypoxia in refractory anaphylaxis. For hypotension after IM epinephrine, clinicians may give intravenous (IV) crystalloid with additional IM doses. Persistent shock or hypoxia requires critical care. [@wms-anaphylaxis-2022-full]

If ventilation is inadequate, assist it now and request advanced airway care. Without advanced monitoring or expertise, we would continue indicated IM doses and available respiratory and circulatory support during urgent evacuation to critical care. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full]

**Critical care.** For shock refractory to repeated IM doses, a critical care clinician with advanced hemodynamic monitoring may give diluted IV epinephrine by infusion or slow boluses, titrated to effect. Another vasopressor may be considered. [@wms-anaphylaxis-2022-full] Rapid or inadequately diluted IV epinephrine can cause dysrhythmias and myocardial injury. Follow the critical care service’s dosing protocol, with weight-adjusted IV concentrations for infants and small children to limit fluid load. For patients on long-term beta blockers with refractory hypotension, glucagon is an option. [@wms-anaphylaxis-2022-full]

**Adjuncts to epinephrine.** For wheezing, consider an inhaled beta agonist, especially with asthma. WMS considers empiric corticosteroids reasonable despite inconsistent evidence and recommends them for anaphylaxis with respiratory involvement in patients with asthma. [@wms-anaphylaxis-2022-full]

WMS suggests a nonsedating antihistamine as an adjunct for hives in the field to help preserve alertness. [@wms-anaphylaxis-2022-full] For continuing critical care and biphasic reactions, turn next to the chapter on anaphylaxis.

### Transport, observation and discharge

Prepare litter transport for ongoing respiratory or cardiovascular symptoms. Transport in a position of comfort. An alert hypotensive patient may benefit from lying down, while a breathless patient may need to sit up. [@wms-anaphylaxis-2022-full]

WMS generally advises evacuation after field treatment. The responsible clinician weighs response, comorbidities, terrain, weather, travel time, team skills, access to medical control and spare epinephrine. For example, full recovery in shelter with a team able to treat recurrence may justify reconsidering a hazardous carry. WMS describes mandatory evacuation after epinephrine for anaphylaxis in the National Outdoor Leadership School and Outward Bound protocols specifically. [@wms-anaphylaxis-2022-full]

Symptoms may recur without another sting. Delayed epinephrine, severe initial illness, cardiovascular disease and repeated doses increase concern. Ideally observe in a hospital or another setting able to give epinephrine and manage respiratory or circulatory deterioration. Use initial severity and recurrence risk to guide observation after successful treatment.

- **Low risk.** After successful treatment, 1 hour of observation may suffice for a nonsevere reaction with prompt response and low risk of recurrence. [@wms-anaphylaxis-2022-full]
- **Higher risk.** Severe presentation, significant comorbidity or multiple epinephrine doses may warrant at least 6 hours of observation. Cardiovascular compromise with hypotension may warrant 12–24 hours. [@wms-anaphylaxis-2022-full]

No observation interval excludes later recurrence. Tell the patient and companions to treat recurrent anaphylaxis immediately and call EMS. Before discharge, prescribe epinephrine and advise allergy evaluation for testing and possible immunotherapy. Venom immunotherapy should be considered after Hymenoptera anaphylaxis. [@wms-anaphylaxis-2022-full]

### Local care

A retained honeybee stinger can keep delivering venom. In a volunteer study, wheal size increased with time in the skin and did not differ significantly between plucking and scraping. Use whichever is quicker, avoiding pressure on the sac if feasible. Washing with soap and water is reasonable. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

**Protect the eye.** A trained medical professional should evaluate an eye sting. A sting to the globe itself can threaten sight and may need immediate attention. [@aha-redcross-2024-first-aid-full] If you cannot distinguish a lid sting from penetration of the globe, our approach is to leave the stinger for immediate professional examination.

**Comfort measures.** Seek professional help for severe pain even if localized. Check swallowing and the drug precautions below before offering oral medication. The itch evidence comes largely from mosquito bites. An over-the-counter oral antihistamine or topical corticosteroid may relieve local itching. For local pain, consider ice, a cold pack, acetaminophen or a nonsteroidal anti-inflammatory drug. [@aha-redcross-2024-first-aid-full]

## Bark scorpion

Arizona’s species of greatest concern is *Centruroides sculpturatus*. Bark scorpion stings can cause immediate pain with little swelling. Numbness and tingling may spread. Small children are at greatest risk of severe reactions, including jerking limbs or roving eyes. [@azpoison-bark-scorpions] [@dailymed-anascorp-2025] The site may be exquisitely sensitive to touch, pressure or temperature.

**Local symptoms only.** For a bark scorpion sting, call Poison Control, wash with soap and water, apply a cool compress and position the limb comfortably. [@azpoison-bark-scorpions] The Arizona Poison and Drug Information Center helps decide who needs a hospital. Most healthy young adults with minor symptoms can be managed at home with follow-up.

For local scorpion pain, ice, over-the-counter acetaminophen or a nonsteroidal anti-inflammatory drug can help. Topical lidocaine is an option on intact skin. [@aha-redcross-2024-first-aid-full] The supporting trials in Turkey enrolled adults and used intravenous systemic analgesics. They establish neither an oral treatment comparison nor a pediatric lidocaine regimen. Check the exact product’s directions or ask Poison Control before use. Recontact the center for persistent pain.

**A small child far from care.** Even with pain alone, ask Poison Control and the receiving clinician whether travel time and rescue capacity favor assessment at a facility. Watch the child’s breathing, swallowing and movement. If advice is unreachable and close observation or prompt rescue is impractical, we favor moving toward care. [@azpoison-bark-scorpions] [@aha-redcross-2024-first-aid-full] [@dailymed-anascorp-2025]

**Systemic toxicity.** Activate EMS and evacuate immediately for any new drooling, jerking, abnormal eye movements, slurred speech or vomiting. Give nothing by mouth if swallowing is unsafe. Follow secretions, eye movements, speech, limb control and respiratory effort. Assist failing ventilation now and arrange airway stabilization before a prolonged transfer for antivenom. [@aha-redcross-2024-first-aid-full] [@dailymed-anascorp-2025] [@doi-10-1177-10806032241248422]

### Anascorp in monitored emergency care

**Who needs it?** Anascorp is an equine-derived *Centruroides* antivenom. The US prescribing information has August 2022 Highlights and a July 2025 listing revision. The US label indicates Anascorp for clinical signs of scorpion envenomation. Start as soon as possible when clinically important signs develop. Examples include loss of muscle control, roving or abnormal eye movements, slurred speech, respiratory distress, excessive salivation, frothing or vomiting. Use IV only. [@dailymed-anascorp-2025]

Pain alone generally calls for local care and poison triage. If signs are equivocal, the emergency clinician and poison specialist judge their importance while supportive care continues. For clinically important toxicity without local antivenom or the ability to monitor and treat serious allergy, we favor immediate transport with support to a service able to stabilize the patient and coordinate definitive care. [@dailymed-anascorp-2025] [@aha-redcross-2024-first-aid-full] [@azpoison-bark-scorpions]

**Before infusion.** Anascorp has no labeled contraindications. Give in pregnancy only if clearly needed and use caution during lactation. Check for horse-protein allergy and prior exposure to scorpion or equine antivenoms or equine antitoxins because of hypersensitivity risk. [@dailymed-anascorp-2025]

Check stock and storage with pharmacy. Store Anascorp at room temperature up to 25 °C and do not freeze. Brief excursions up to 40 °C are permitted. [@dailymed-anascorp-2025] Have resuscitation personnel and supplies ready. Monitor for hypersensitivity during every infusion. The label recommends readiness for IV therapy with epinephrine, corticosteroids and diphenhydramine. [@dailymed-anascorp-2025]

**Dose.** For children and adults, infuse 3 vials together IV over 10 minutes. If further treatment is needed, give 1 vial IV at a time over 10 minutes at intervals of 30–60 minutes. The label specifies no fixed cumulative maximum. [@dailymed-anascorp-2025]

**Preparation.** Reconstitute each vial with 5 mL of sterile normal saline, swirling gently and continuously. Combine the initial vials promptly. Dilute the combined dose, or each additional vial, with sterile normal saline to 50 mL total. [@dailymed-anascorp-2025]

**Inspection and disposal.** Inspect each dose for particles or discoloration before administration. Do not use turbid solution. Discard partially used vials. [@dailymed-anascorp-2025]

**Response.** Monitor closely during and up to 60 minutes after completion of each infusion for resolution of clinically important signs. [@dailymed-anascorp-2025] Follow speech, eye movements, muscle control, secretions and breathing. Reassess the need for another vial and intensive support if important signs persist. The monitoring window sets neither a discharge time nor a minimum wait before indicated redosing.

Vomiting can reflect scorpion toxicity and was also reported during Anascorp studies. [@dailymed-anascorp-2025] If vomiting persists, we would check respiratory and motor findings with toxicology before attributing it to uncontrolled envenomation. [@dailymed-anascorp-2025] [@aha-redcross-2024-first-aid-full]

In the Anascorp studies, resolution of clinically important signs within 4 hours of starting infusion was an efficacy endpoint. [@dailymed-anascorp-2025] Treat deterioration immediately regardless of that study endpoint.

**Possible allergy.** New hives despite improving motor control suggest hypersensitivity. For a suspected allergic reaction short of anaphylaxis, we would pause exposure, assess immediately and keep rescue treatment ready. The emergency physician and toxicologist decide whether treatment can continue. [@dailymed-anascorp-2025] [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full]

**Anaphylaxis.** The Anascorp label directs immediate termination of the infusion and emergency care for anaphylaxis. [@dailymed-anascorp-2025] Applying WMS guidance, summon the resuscitation team, give IM epinephrine immediately for suspected anaphylaxis and support airway, breathing and circulation. Reassess and repeat IM treatment as indicated. [@wms-anaphylaxis-2022-full] [@dailymed-anascorp-2025]

Readiness for IV therapy does not imply an initial IV push of epinephrine. Follow the monitored critical care pathway above for refractory shock. [@dailymed-anascorp-2025] [@wms-anaphylaxis-2022-full]

**Discharge.** Arrange follow-up for delayed allergy or serum sickness. Advise immediate contact with a physician or emergency department for rash, itching, fever, muscle or joint pain, swollen nodes or malaise up to 14 days after hospital discharge. Treat delayed reactions as indicated. [@dailymed-anascorp-2025] Give the patient or caregiver the product name and a way to reach care. Breathing difficulty or collapse requires emergency activation now. [@aha-redcross-2024-first-aid-full]

## Widow spider

Widow bites usually hurt immediately. Cramping can spread from the bite to the back, chest or abdomen in waves, with sweating, hypertension, nausea or vomiting. [@poisoncontrol-black-widow] A rigid abdomen after a hand bite can mimic an acute surgical illness. Keep other causes in view, particularly after an unwitnessed exposure. Merck describes cramps beginning as late as several hours after a bite and symptoms intensifying for hours or even a day. The neurotoxin can cause respiratory paralysis. [@latrodectus-antivenin-us-label]

**Typical course.** The poison center describes cramping beginning 15–60 minutes after a widow bite and usual recovery within 24–48 hours, though symptoms can persist for days. [@poisoncontrol-black-widow] Early absence of cramps is no guarantee of a mild course.

**At the scene.** For suspected widow or recluse bites, wash with soap and water and call Poison Control now (US 1-800-222-1222). [@poisoncontrol-black-widow] [@poisoncontrol-recluse] Do not cut, suction or apply a tourniquet to a widow bite. [@latrodectus-antivenin-us-label] For isolated local pain, try oral analgesia if safe. Seek emergency department evaluation if it fails, even without spread. For systemic illness, including generalized spasm, sweating with spreading cramps or respiratory difficulty, activate EMS immediately without waiting for an analgesic trial. [@poisoncontrol-black-widow] [@aha-redcross-2024-first-aid-full]

Check tetanus protection after a widow bite. If there has been no booster in the previous 5 years, the National Capital Poison Center advises contacting a physician or urgent care. [@poisoncontrol-black-widow] With incomplete records or a booster exactly at that boundary, continue wound care and contact the treating clinician to determine prophylaxis.

### Symptom control or antivenin

**In transit.** Follow the service’s analgesia protocol. Weigh the benefit of pain relief against respiratory risk and the team’s ability to manage it. Observe alertness and breathing closely. Opioids can depress breathing and protective reflexes. Anyone administering an opioid should be prepared to recognize and manage respiratory depression, including supporting ventilation. WMS advises considering naloxone availability with nonoral opioids. [@doi-10-1177-10806032241248422] If ventilation deteriorates, assist it immediately and request advanced airway care.

**Poison-center advice.** In the emergency department, opioids can relieve widow pain and benzodiazepines can relieve muscle spasm and anxiety. The National Capital Poison Center reserves widow antivenom for symptoms other treatments cannot control. [@poisoncontrol-black-widow]

**Labeled use.** Merck’s April 2023 US insert indicates Antivenin (Latrodectus mactans) for symptoms from a bite by *L. mactans*. It emphasizes early use for prompt relief and advises hospitalization if possible. [@latrodectus-antivenin-us-label] The National Capital Poison Center describes both the eastern *Latrodectus mactans* and the western *L. hesperus* as black widows. [@poisoncontrol-black-widow]

For a western widow or an uncertain species, ask medical toxicology whether this product is appropriate. Continue emergency care and symptom control without waiting for identification. [@poisoncontrol-black-widow] [@latrodectus-antivenin-us-label] [@aha-redcross-2024-first-aid-full]

**Age and severity.** The insert permits deferral and consideration of muscle relaxants in otherwise healthy patients between ages 16 and 60 years. For patients older than 60 years, it cites literature favoring antivenin as initial therapy because complications are more likely. [@latrodectus-antivenin-us-label] At exactly 16 or 60 the word “between” leaves eligibility for that deferral uncertain.

We suggest that the emergency physician and medical toxicologist weigh severity, symptom control, age and horse-serum risk when choosing supportive care alone or early widow antivenin. [@poisoncontrol-black-widow] [@latrodectus-antivenin-us-label]

For example, at exactly age 60, good pain and spasm control may favor observation under poison-center advice. In an older patient with the same response, discuss Merck’s preference for early antivenin. [@latrodectus-antivenin-us-label] [@poisoncontrol-black-widow] In a child, weigh progression and respiratory risk individually.

**While deciding.** Maintain supportive care as pharmacy verifies the exact product, stock, storage and lot expiry. Merck specifies storage and shipping at 2–8 °C without freezing. The restored solution may be opalescent and range from straw to dark iced tea in color. [@latrodectus-antivenin-us-label]

If widow antivenin is unavailable, continue pain and spasm control and ventilatory support as needed. Coordinate transfer with EMS and the receiving service according to clinical need. [@poisoncontrol-black-widow] [@aha-redcross-2024-first-aid-full] [@latrodectus-antivenin-us-label] [@doi-10-1177-10806032241248422] In a case reported by the poison center, a child developed progressive respiratory distress in a hospital without widow antivenin. The team intubated the child and arranged transfer to pediatric intensive care. [@poisoncontrol-black-widow]

### Merck Antivenin (Latrodectus mactans)

**Setting.** We favor a monitored emergency department. Medical control and toxicology may choose earlier testing and treatment by an authorized resuscitation team elsewhere. If monitoring, expertise, epinephrine or airway support is missing, stabilize with available resources and arrange immediate transfer for a patient needing antivenin. [@latrodectus-antivenin-us-label] [@wms-anaphylaxis-2022-full] [@poisoncontrol-black-widow]

**Before testing.** Have epinephrine and a team able to treat anaphylaxis immediately available. Monitor breathing, circulation and alertness from testing through treatment. [@wms-anaphylaxis-2022-full] [@latrodectus-antivenin-us-label]

**Risk assessment.** Merck lists no absolute contraindication. Review previous horse serum exposure, allergies and asthma. Fatal anaphylaxis has occurred in patients with asthma. Use in pregnancy only if clearly needed and exercise caution during lactation. Controlled studies of safety and effectiveness in children are lacking. [@latrodectus-antivenin-us-label]

**Sensitivity testing.** Perform a skin or conjunctival test before administration. Keep the kit’s prediluted normal horse serum separate from the therapeutic vial.

- **Skin.** The supplied test serum is ready for this test. Inject up to 0.02 mL intradermally using normal horse serum at a final dilution of 1:10 in physiologic saline. Read at 10 minutes. An urticarial wheal with surrounding redness is positive. A saline control helps interpretation. [@latrodectus-antivenin-us-label]
- **Conjunctiva.** The supplied dilution is appropriate for an adult. Arrange the more dilute preparation for a child. Instill 1 drop of diluted normal horse serum into the conjunctival sac. Use 1:10 for adults and 1:100 for children. Itching and conjunctival redness indicate a positive result, usually within 10 minutes. Neither negative test excludes anaphylaxis. [@latrodectus-antivenin-us-label]

**Positive history or test.** Merck restricts desensitization to lifesaving need. A positive history or a mildly or questionably positive test calls for graded administration if proceeding. Keep epinephrine available. Advance only after a reaction-free injection. [@latrodectus-antivenin-us-label] A negative test does not cancel a positive history.

With a strongly positive result, Merck gives no separate regimen. Continue supportive treatment while the physician and toxicologist decide whether the need is lifesaving and how to proceed safely.

#### Reactions during testing or routine treatment

Distinguish a local positive test from new symptoms elsewhere. For new generalized hives alone during testing or routine therapy, we would halt further exposure, assess immediately for anaphylaxis and watch for progression. The physician and toxicologist decide whether it is safe to proceed. [@latrodectus-antivenin-us-label] [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

For suspected anaphylaxis during sensitivity testing or routine antivenin administration, stop exposure, call the resuscitation team and give IM epinephrine immediately. Support airway, breathing and circulation. [@wms-anaphylaxis-2022-full] [@latrodectus-antivenin-us-label] Reassess and repeat IM treatment as indicated. Use the monitored critical care pathway for refractory shock.

Merck describes the thigh as allowing tourniquet placement for a systemic reaction after IM antivenin. Its step 4 response below applies specifically to graded injections. [@latrodectus-antivenin-us-label]

#### Graded administration for lifesaving need

**Reaction plan.** For any reaction after a graded injection, Merck’s step 4 directs a tourniquet proximal to the injection sites and subcutaneous or IV epinephrine proximal to the tourniquet or in another limb. [@latrodectus-antivenin-us-label]

Step 4 gives no separate pediatric epinephrine regimen and specifies neither an IV dilution procedure nor an administration rate. [@latrodectus-antivenin-us-label] We would have the supervising physician settle patient-specific preparation and dosing with toxicology and pharmacy before graded exposure. The printed quantities alone are insufficient for an IV order. [@latrodectus-antivenin-us-label] [@wms-anaphylaxis-2022-full]

WMS recommends IM epinephrine first for anaphylaxis in hospital and in the field. It favors IM over subcutaneous injection and describes diluted IV treatment for shock refractory to repeated IM doses. [@wms-anaphylaxis-2022-full] WMS excludes nonanaphylactic allergy and offers no alternative for isolated hives during graded dosing. Neither authority settles which route takes precedence for anaphylaxis during this procedure.

We advise the supervising resuscitation physician and medical toxicologist to agree before exposure on one immediate rescue sequence for each presentation. Specify tourniquet use, epinephrine route, concentration, dose and timing for this patient, including progression after an initial dose. [@wms-anaphylaxis-2022-full] [@latrodectus-antivenin-us-label]

A WMS approach to anaphylaxis starts with IM epinephrine. A plan implementing step 4 must select its subcutaneous or IV route. Document the tourniquet decision and justify any departure from the insert. Never combine initial regimens by default. [@latrodectus-antivenin-us-label] [@wms-anaphylaxis-2022-full]

If a plan is lacking, resolve it immediately on site while continuing symptom control and respiratory support. Arrange urgent transfer with support if safe treatment cannot be provided in time. [@latrodectus-antivenin-us-label] [@wms-anaphylaxis-2022-full] [@poisoncontrol-black-widow] [@aha-redcross-2024-first-aid-full]

**Specialist procedure.** Use the full April 2023 Merck insert, *Warnings, Desensitization*, steps 1–5 (pp. 2–3), for the dilution sequence, graded amounts, step 4 epinephrine preparation and route-specific doses, and completion. Merck specifies graded subcutaneous injections at 15- or 30-minute intervals, preferably 30 minutes. After 0.5 mL of undiluted antivenin without reaction, step 5 says it is probably safe to continue at 15-minute intervals until the full dose has been given. [@latrodectus-antivenin-us-label]

**If a graded injection causes a reaction**

- **Reaction without anaphylaxis.** For any reaction short of anaphylaxis, even isolated hives, halt graded injections and immediately implement step 4. Apply the proximal tourniquet and give the specified epinephrine. Monitor airway, breathing and circulation closely. [@latrodectus-antivenin-us-label] [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full]
- **Anaphylaxis.** Stop graded dosing, summon the resuscitation team and support airway, breathing and circulation. For anaphylaxis at presentation, give epinephrine immediately by the preselected route. For progression to anaphylaxis after step 4 treatment, start the agreed escalation sequence at once, accounting for the dose and time already given. [@wms-anaphylaxis-2022-full] [@latrodectus-antivenin-us-label] Reassess immediately without pausing rescue for a new consultation.

**Restart after a reaction.** Reassess recovery and lifesaving need with toxicology. If resuming, Merck specifies waiting at least 30 minutes after a reaction and repeating the last graded dose that caused no reaction. [@latrodectus-antivenin-us-label] At that minimum, the next larger dose is still inappropriate. If the first injection caused the reaction, there is no tolerated dose to repeat. Maintain support and obtain a specialist plan before further exposure.

#### Routine dosing and follow-up

**Preparation.** With a sterile syringe add 2.5 mL of Sterile Water for Injection to the widow antivenin vial. With the needle still in the stopper, shake until dissolved and inspect for particles. The initial adult or child dose is 1 whole restored vial (2.5 mL). Discard unused portions. [@latrodectus-antivenin-us-label]

**Route.** The dose may be given IM, preferably in the anterolateral thigh. For IV use, give the restored dose in 10–50 mL of saline over 15 minutes. IV is preferred in severe cases, in shock or in children under 12 years. [@latrodectus-antivenin-us-label] For example, at exactly age 12 either route remains an option in a stable, nonsevere case. Shock still favors IV. If testing via the conjunctiva, use the child’s dilution. [@latrodectus-antivenin-us-label]

**Response.** Follow ventilation, circulation, alertness, pain and spasm throughout. One vial usually suffices. In the IM instructions, Merck describes usual relief within 1–3 hours and allows a second dose in some cases. It gives neither a repeat interval nor a cumulative maximum. [@latrodectus-antivenin-us-label]

Do not use time to relief as a redosing schedule. The insert provides no separate IV repeat instructions or regimen beyond a second dose. For persistent symptoms, reassess the diagnosis and response to supportive care. The emergency physician and toxicologist decide whether to repeat the full vial dose, when and by which route. Continue symptom control and respiratory support meanwhile. [@latrodectus-antivenin-us-label] [@poisoncontrol-black-widow]

**Follow-up.** After widow antivenin, observe for serum sickness for an average of 8–12 days from administration. [@latrodectus-antivenin-us-label] Arrange follow-up and document the product and administration time. Extrapolating from the Anascorp warnings for another equine product, we advise prompt evaluation for fever, rash or joint pains. For breathing difficulty or collapse, activate EMS immediately. [@dailymed-anascorp-2025] [@aha-redcross-2024-first-aid-full]

## Suspected recluse bite

The brown recluse (*Loxosceles reclusa*) occurs mainly in the southern and midwestern United States. A recluse bite may go unnoticed. Over days the site may blister, darken and ulcerate. Infection, other bites and vascular disease can resemble it. [@poisoncontrol-recluse] A purulent lesion after an unwitnessed bite, particularly outside that range, warrants evaluation for bacterial infection.

Wash a suspected bite with soap and water and contact Poison Control promptly. There is no specific US antidote for recluse venom. Apply a fresh nonstick dressing and check tetanus protection. A booster is usually given if vaccination status is unknown. [@poisoncontrol-recluse]

Record the size or photograph the wound to help the next clinician assess change. Arrange medical assessment for an open or worsening wound even if pain is mild. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-recluse]

Avoid touching or scratching the bite. Antihistamines may ease itching. The National Capital Poison Center describes antibiotics to prevent or treat infection and possible surgery for deep or infected wounds. [@poisoncontrol-recluse] The examining clinician assesses infection risk and decides whether antibiotics or surgical evaluation are warranted. The poison center’s case of a deep, infected wound does not establish a routine regimen for a fresh bite.

Fever, chills or other systemic illness warrants immediate EMS activation, even with a small lesion. Severe envenomation can cause hemolysis and rhabdomyolysis. Alert the receiving team to the exposure, wound progression and systemic findings. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-recluse]

## Oral analgesia for local pain

First aid guidance supports considering oral analgesia for local pain. The US Tylenol Extra Strength and HEB ibuprofen packages give age-based directions. Neither names envenomation as an indication. Check swallowing, weight, allergies, formulation, prior doses and other medicines. [@aha-redcross-2024-first-aid-full] [@ibuprofen-otc-200-us] [@tylenol-extra-strength-us-2026]

**Unsafe swallowing.** If the patient cannot take oral medication safely, protect the airway and withhold oral drugs. Use local measures while the treating clinician determines whether another route is needed. [@doi-10-1177-10806032241248422] [@aha-redcross-2024-first-aid-full] If oral medication is not tolerated, WMS recommends rectal acetaminophen as second-line therapy, preferably a suppository. It lists an oral tablet given rectally as a fallback. [@doi-10-1177-10806032241248422] Have the treating clinician select the formulation and dose under the service protocol. Oral package directions do not establish rectal doses.

**Red or swollen already?** Tylenol directs stopping and asking a doctor if redness or swelling is present, without specifying a location. [@tylenol-extra-strength-us-2026] HEB specifies redness or swelling in the painful area as a reason to stop ibuprofen and ask a doctor. [@ibuprofen-otc-200-us] If the relevant finding is present at baseline, we would use local measures while seeking medical advice before starting or resuming the drug. Stable swelling elsewhere alone does not meet HEB’s local criterion. New symptoms and leg swelling still warrant stopping ibuprofen and asking a doctor.

**Choice of drug.** The 2024 WMS acute pain update favors oral acetaminophen when swallowing is safe. Nonsteroidal anti-inflammatory drugs (NSAIDs) are first-line options when suitable. Use the lowest effective NSAID dose for the shortest possible time. WMS recommends avoiding NSAIDs throughout pregnancy and with known renal dysfunction, prior gastrointestinal bleeding or previous bariatric surgery. [@doi-10-1177-10806032241248422]

Acute volume depletion adds renal risk even without known kidney disease. For example, in a dehydrated hiker with renal impairment, use local measures and assess whether acetaminophen is suitable. [@doi-10-1177-10806032241248422]

**Combination therapy.** For moderate to severe acute pain in austere settings, WMS recommends considering combined acetaminophen and NSAID therapy when both drugs are suitable. [@doi-10-1177-10806032241248422] This is general pain guidance. For a sting, check each product’s restrictions separately and continue arranging assessment for severe pain.

### Acetaminophen

**Package directions.** US Tylenol Extra Strength contains 500 mg of acetaminophen per caplet. From age 12 years, the label directs 2 caplets orally every 6 hours while needed, up to 6 caplets in 24 hours unless a doctor directs otherwise. Under 12 years, ask a doctor. [@tylenol-extra-strength-us-2026]

**Wilderness limits.** WMS limits total acetaminophen from all routes to 60 mg/kg per day or 4 g per day in four divided doses. [@doi-10-1177-10806032241248422] For self-care we would stay within both the weight-based and absolute limits and the package directions. For example, four full two-caplet doses within 24 hours would exceed the Tylenol package limit for self-care. [@tylenol-extra-strength-us-2026] [@doi-10-1177-10806032241248422]

**Example for a smaller patient.** For a 40 kg adolescent, the WMS weight limit gives 2,400 mg of acetaminophen per day. Divided equally, that is 600 mg per dose, less than the 1,000 mg in two Extra Strength caplets. [@doi-10-1177-10806032241248422] [@tylenol-extra-strength-us-2026] Use local measures while the clinician selects an appropriate dose and formulation.

**Tylenol precautions.** Do not use with other acetaminophen products or if allergic to any ingredient. Ask a doctor or pharmacist about uncertain ingredients or warfarin use. Ask a doctor first for liver disease and a health professional for pregnancy or lactation. The label warns of severe liver damage with more than 4,000 mg in 24 hours, concurrent acetaminophen products or 3 or more alcoholic drinks daily during use. [@tylenol-extra-strength-us-2026] The self-care limit is lower than the liver warning threshold. Chronic heavy alcohol use or hepatic dysfunction can make the safe daily amount uncertain. [@doi-10-1177-10806032241248422]

### Ibuprofen

**Package directions.** For US HEB ibuprofen 200 mg tablets, use the smallest effective dose. From age 12 years, take 1 tablet orally every 4–6 hours as needed. If 1 tablet fails, 2 tablets may be used. Limit to 6 tablets in 24 hours unless a doctor directs otherwise. Under 12 years, ask a doctor. [@ibuprofen-otc-200-us]

**Wilderness dosing.** For oral ibuprofen, the WMS pain guideline describes 200–400 mg every 6 hours as needed in adults and 5–10 mg/kg in children. It gives no separate pediatric interval or daily limit here. [@doi-10-1177-10806032241248422] WMS grades the class recommendations and gives the ibuprofen doses in the accompanying text.

- **Adult repeat.** An adult whose pain returns after 4 hours is within the HEB interval but early under the WMS schedule. Neither source reconciles the regimens. [@ibuprofen-otc-200-us] [@doi-10-1177-10806032241248422]
- **Child at the label age boundary.** Consider two children aged 12 years with persistent pain after one HEB tablet. A two-tablet dose of 400 mg reaches the top of the WMS pediatric range at 40 kg and exceeds it at 30 kg. [@doi-10-1177-10806032241248422] [@ibuprofen-otc-200-us] Do not automatically increase the smaller child’s dose or assume the label permits an immediate extra dose.

If weight, formulation or timing makes a dose uncertain, we would defer that dose and use local measures until the treating physician can select the preparation, dose, interval and daily limit. [@doi-10-1177-10806032241248422] [@ibuprofen-otc-200-us] [@tylenol-extra-strength-us-2026] This includes an early adult repeat when the intended schedule is unclear. Below either product’s label age, ask a doctor first regardless of weight.

**HEB precautions.** Do not use ibuprofen after an allergic reaction to any pain reliever or fever reducer, or immediately before or after heart surgery. In pregnancy or lactation ask a health professional first. At 20 weeks of pregnancy or later use only if specifically directed by a doctor. [@ibuprofen-otc-200-us] WMS advises avoiding NSAIDs throughout pregnancy in austere care, including before that label boundary. [@doi-10-1177-10806032241248422]

- Ask a doctor first if the stomach bleeding warning applies. Risks include age 60 years or older, prior ulcers or bleeding problems, anticoagulants, steroids, other NSAIDs, 3 or more alcoholic drinks daily during use, or taking more or longer than directed. [@ibuprofen-otc-200-us]
- Ask a doctor before ibuprofen for problems or serious side effects with pain relievers or fever reducers, a history of stomach problems such as heartburn, hypertension, heart or kidney disease, cirrhosis, asthma, prior stroke or diuretic use. [@ibuprofen-otc-200-us]
- Ask a doctor or pharmacist first if under a doctor’s care for any serious condition, even without medication, or if taking any other drug. Ibuprofen may reduce the protective benefit of aspirin taken for heart attack or stroke prevention. [@ibuprofen-otc-200-us]

HEB warns of heart attack, heart failure and stroke with nonaspirin NSAIDs, especially with excessive doses or duration. For stomach upset it advises taking ibuprofen with food or milk. [@ibuprofen-otc-200-us]

### When to stop and when to call for help

**Possible allergy or overdose.** Stop and get medical help immediately for a skin reaction on Tylenol or an allergic reaction on ibuprofen. For suspected overdose of either, get medical help or call Poison Control immediately, even if the patient feels well. [@tylenol-extra-strength-us-2026] [@ibuprofen-otc-200-us]

Watch for rash, reddening or blisters and, with ibuprofen, hives, facial swelling or wheezing. Reassess airway and circulation closely. Give IM epinephrine and activate EMS immediately for suspected anaphylaxis. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

**Bleeding, cardiac or neurological symptoms.** Activate EMS immediately for suspected stroke at any age, acute chest pain in an adult or other potentially serious illness. Arrange emergency department transport for suspected pediatric stroke and EMS transport to the closest emergency department for adults with acute chest pain. [@aha-redcross-2024-first-aid-full] Breathing difficulty, collapse and suspected major bleeding also warrant immediate activation. Seek emergency help before routine medication advice.

Stop ibuprofen and ask a doctor for faintness, bloody vomit, black or bloody stools, persistent stomach pain, chest pain, trouble breathing, weakness in any one part or side of the body, slurred speech or leg swelling. [@ibuprofen-otc-200-us]

**Pain and fever.** Both labels say to stop and ask a doctor for new symptoms, pain that worsens or lasts more than 10 days, or fever that worsens or lasts more than 3 days. Tylenol also limits use to 10 days unless a doctor directs otherwise. [@tylenol-extra-strength-us-2026] [@ibuprofen-otc-200-us] Never wait out a package time limit when symptoms worsen, a wound opens, widow pain remains uncontrolled or systemic illness develops. Follow the exposure-specific evacuation advice above. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-black-widow]

## Before the next trip

Shake out stored boots, gloves and bedding, wear gloves to move wood and keep hands out of places you cannot see. [@poisoncontrol-black-widow] [@poisoncontrol-recluse] For a traveler with previous sting anaphylaxis, review access to epinephrine, backup doses and injector technique with the party before leaving. [@wms-anaphylaxis-2022-full]

## References

- **aha-redcross-2024-first-aid-full** — 2024 American Heart Association and American Red Cross Guidelines for First Aid (accessed 2026-12-10)
- **wms-anaphylaxis-2022-full** — Wilderness Medical Society Clinical Practice Guidelines on Anaphylaxis
- **dailymed-anascorp-2025** — Current US prescribing information, Anascorp (equine scorpion immune F(ab′)2) (accessed 2026-12-10)
- **azpoison-bark-scorpions** — Arizona Poison and Drug Information Center: scorpions (accessed 2026-12-10)
- **poisoncontrol-black-widow** — National Capital Poison Center: black widow bites (accessed 2026-12-10)
- **latrodectus-antivenin-us-label** — latrodectus antivenin us label, DailyMed US prescribing information (accessed 2026-12-12)
- **poisoncontrol-recluse** — National Capital Poison Center: brown recluse bites (accessed 2026-12-10)
- **doi-10-1177-10806032241248422** — Wilderness Medical Society Clinical Practice Guidelines for the Treatment of Acute Pain in Austere Environments: 2024 Update
- **ibuprofen-otc-200-us** — US OTC ibuprofen 200 mg tablet, DailyMed product label (accessed 2026-12-10)
- **tylenol-extra-strength-us-2026** — US OTC Tylenol Extra Strength 500 mg caplet label, July 2026 (accessed 2026-12-10)
