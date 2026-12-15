---
id: tox-plants
title: Toxic Plant Exposures and Ingestions
domain: plants
created: '2026-12-10'
last_updated: '2026-12-15'
evidence_through: '2026-12-12'
status: draft
sources:
- niosh-poisonous-plants
- aad-urushiol-rash
- nsw-poisonous-plants
- poisoncontrol-first-aid
- poisoncontrol-foxglove
- aha-redcross-2024-first-aid-full
- wms-anaphylaxis-2022-full
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Emergency
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Check scene safety, responsiveness, airway, breathing and circulation.
        Begin lifesaving care.
      claim_ids:
      - P142
      - P39
      source_ids:
      - aha-redcross-2024-first-aid-full
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    - text: Unresponsive with absent or abnormal breathing → turn face up and start
        rescue breathing or cardiopulmonary resuscitation per algorithm.
      claim_ids:
      - P37
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: No signal? We would try radio, satellite or relay while evacuating as
        indicated. If alone, lifesaving care may precede leaving for help.
      claim_ids:
      - P47
      - P70
      - P86
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Call rescue now for potentially serious illness or injury, collapse, shock,
        severe bleeding, any seizure, abnormal breathing or altered responsiveness
        including confusion.
      claim_ids:
      - P01
      source_ids:
      - poisoncontrol-first-aid
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Seek urgent help for weakness, pallor, sweating, lethargy, weak or absent
        pulses, persistent vomiting or diarrhea, severe pain or allergic signs.
      claim_ids:
      - P90
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E02
    label: Seizure
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Stay with the patient, ease them down and clear hazards. Never restrain.
        Turn to the side when safe if breathing normally. Watch breathing.
      claim_ids:
      - P38
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Nothing in the mouth during a seizure or reduced responsiveness afterward,
        even fingers, rinses or medicines.
      claim_ids:
      - P61
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
  - id: E03
    label: Anaphylaxis
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: After a known or highly probable allergen, look for acute respiratory
        compromise or hypotension even without rash, or rapid skin or mucosal changes
        with persistent gastrointestinal symptoms.
      claim_ids:
      - P62
      - P30
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    immediate_actions:
    - text: Give intramuscular (IM) epinephrine now and call rescue. Use the patient’s
        autoinjector in the thigh as directed. Assist as needed. Hold a child’s thigh
        still. Never delay for antihistamines.
      claim_ids:
      - P29
      - P35
      - P103
      - P104
      source_ids:
      - wms-anaphylaxis-2022-full
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E04
    label: IM epinephrine by syringe if trained and authorized
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Verify epinephrine 1 mg/mL. Give IM in anterolateral thigh (deltoid if
        inaccessible). US adult 0.3 to 0.5 mg. Child 0.01 mg/kg up to the selected
        adult dose per injection.
      claim_ids:
      - P31
      - N05
      - N06
      - N07
      - N15
      - P74
      - P85
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E05
    label: Repeat IM epinephrine
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Local and institutional protocols and advanced training supersede general
        first aid. Act within your authority.
      claim_ids:
      - P112
      source_ids:
      - aha-redcross-2024-first-aid-full
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    - text: Wilderness Medical Society (WMS) 2022 allows IM repeats every 5 to 15
        minutes for inadequate response or again for recurrence hours later, even
        if help is close.
      claim_ids:
      - P32
      - N08
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    - text: 2024 American Heart Association and Red Cross first aid → a repeat may
        be considered if initial epinephrine fails and rescue arrival will exceed
        5 to 10 minutes.
      claim_ids:
      - P33
      - N09
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Arrival delay sets no dosing interval. If borderline or uncertain, seek
        medical direction while following the emergency plan and continuing support.
      claim_ids:
      - P91
      - P106
      source_ids:
      - aha-redcross-2024-first-aid-full
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E06
    label: Anaphylaxis support and evacuation
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: No absolute contraindication to epinephrine in anaphylaxis. Support airway,
        breathing and circulation. Reassess after each dose. If out of epinephrine,
        request more and continue support.
      claim_ids:
      - P63
      - P58
      - P106
      source_ids:
      - wms-anaphylaxis-2022-full
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Persistent shock or hypoxia? Request critical care and emergency transport
        now. Continue indicated IM epinephrine and support ventilation. Do not wait
        for a dose count.
      claim_ids:
      - P114
      - P87
      - P34
      - P68
      source_ids:
      - wms-anaphylaxis-2022-full
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: WMS generally favors evacuation for observation. Weigh patient and travel
        risks. Ongoing breathing or circulatory symptoms → prepare litter transport
        in a position of comfort.
      claim_ids:
      - P77
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Austere or disaster setting, another dose needed, no other source? WMS
        suggests considering off-label recovery from a used IM autoinjector. Serious
        needle risk. Prior controlled practice required.
      claim_ids:
      - P127
      - P128
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    - text: For hypoxia in refractory anaphylaxis, WMS advises oxygen if available.
        Follow your oxygen protocol without delaying epinephrine, ventilation or transport.
      claim_ids:
      - P149
      - P68
      - P87
      source_ids:
      - wms-anaphylaxis-2022-full
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: First aid providers treating someone with known chronic obstructive pulmonary
        disease should avoid raising oxygen saturation above 92% with supplemental
        oxygen.
      claim_ids:
      - P150
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
  - id: E07
    label: Swallowed plant
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: When safe, remove fragments and wash out the child’s mouth. Defer during
        seizures or reduced responsiveness afterward.
      claim_ids:
      - P02
      - P55
      - P61
      source_ids:
      - nsw-poisonous-plants
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Burning, irritating or caustic ingestion → small drink of water or milk
        now if conscious, swallowing safely and not convulsing. Withhold during reduced
        responsiveness after a seizure.
      claim_ids:
      - P11
      - P61
      - P81
      source_ids:
      - poisoncontrol-first-aid
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Get poison advice during or just after first aid, even if well. Never
        delay rescue or urgent transfer.
      claim_ids:
      - P54
      source_ids:
      - poisoncontrol-first-aid
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Foxglove swallowed → emergency department (ED) now even if well. Unsure
        → phone poison center now.
      claim_ids:
      - P13
      - P135
      source_ids:
      - poisoncontrol-foxglove
      display_source_ids: []
    - text: Serious ingestion possible and advice unreachable? We would call rescue
        by radio or relay and evacuate under observation now.
      claim_ids:
      - P51
      - P01
      - P86
      source_ids:
      - poisoncontrol-first-aid
      - aha-redcross-2024-first-aid-full
      - poisoncontrol-foxglove
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Do not induce vomiting or give ipecac.
      claim_ids:
      - P03
      source_ids:
      - poisoncontrol-first-aid
      display_source_ids: []
  - id: E08
    label: Shared meal example
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Call the poison center now while arranging transfer. Retry en route. Follow
        breathing and pulse. Monitor rhythm if equipped. Never delay departure.
      claim_ids:
      - P80
      - P13
      - P86
      - P49
      source_ids:
      - poisoncontrol-foxglove
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Two weak diners after possible foxglove? We would call rescue and send
        both to the nearest ED now, even if just one pulse is slow or irregular.
      claim_ids:
      - P14
      - P13
      - P01
      source_ids:
      - poisoncontrol-foxglove
      - aha-redcross-2024-first-aid-full
      - poisoncontrol-first-aid
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E09
    label: Eye injury or splash
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Splash with possible penetration? Call rescue and prevent rubbing. Ask
        an ophthalmologist or emergency physician immediately whether to flush or
        remove lenses. Transfer now without waiting for advice.
      claim_ids:
      - P137
      - P117
      - P131
      - P138
      - P139
      - P143
      source_ids:
      - aha-redcross-2024-first-aid-full
      - poisoncontrol-first-aid
      - nsw-poisonous-plants
      display_source_ids: []
    - text: For a splash without suspected penetration, flush now. Remove contacts
        and encourage blinking. Get poison advice during or just after rinsing even
        if well. Never delay emergency care.
      claim_ids:
      - P116
      - P60
      - P144
      source_ids:
      - poisoncontrol-first-aid
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Simple plant splash → copious room-temperature water for at least 15 to
        20 minutes.
      claim_ids:
      - P16
      - N02
      source_ids:
      - poisoncontrol-first-aid
      display_source_ids: []
    - text: Child’s plant splash in New South Wales → clear running water for 20 minutes,
        then poison advice.
      claim_ids:
      - P12
      - N01
      source_ids:
      - nsw-poisonous-plants
      display_source_ids: []
    - text: Chemical splash → copious tap water for 15 minutes unless local guidance
        differs. Normal saline, lactated Ringer’s or commercial eyewash are reasonable
        if immediately available.
      claim_ids:
      - P67
      - N14
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Keep runoff off the other eye, skin, helpers and surroundings. For industrial
        agents consider local or poison-center advice.
      claim_ids:
      - P89
      - P71
      - P92
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Do not rub. Rescue now for suspected penetration, high-speed injury, or
        eye bleeding, irregular pupil or vision loss after trauma. Persistent grittiness
        needs immediate care.
      claim_ids:
      - P117
      - P126
      - P131
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Lens-related grittiness without suspected penetration → remove lenses,
        stop wear and seek care even if it clears.
      claim_ids:
      - P125
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Severe symptoms → ED now after rinsing. Pain, irritation, vision change,
        redness, swelling or tearing persisting 1 hour from irrigation start → eye
        doctor immediately or urgent care or ED now.
      claim_ids:
      - P17
      - N03
      - P46
      source_ids:
      - poisoncontrol-first-aid
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E10
    label: Skin contact and spills
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Plant on a child’s skin → wash gently with clear running water and call
        the poison center.
      claim_ids:
      - P15
      source_ids:
      - nsw-poisonous-plants
      display_source_ids: []
    - text: Protect yourself. Remove contaminated clothes, jewelry and nearby material.
        Consider brushing powders off before rinsing without spreading them.
      claim_ids:
      - P65
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Rinse spills now with copious room-temperature running water for at least
        15 minutes unless local or agent-specific caustic guidance differs. Get poison
        advice.
      claim_ids:
      - P41
      - N04
      - P66
      - N13
      source_ids:
      - poisoncontrol-first-aid
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Large chemical exposure or respiratory or systemic symptoms → call rescue
        now during decontamination.
      claim_ids:
      - P64
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Severe symptoms → ED now after rinsing. Persistent or worsening blisters,
        large or deep burns, pain, redness or swelling → call poison center first
        to guide immediate assessment.
      claim_ids:
      - P42
      source_ids:
      - poisoncontrol-first-aid
      display_source_ids: []
    - text: Possible serious chemical injury despite rinsing, or ongoing injury with
        advice unavailable? We would start urgent transport and keep trying.
      claim_ids:
      - P79
      - P42
      - P95
      - P99
      source_ids:
      - poisoncontrol-first-aid
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E11
    label: Poison ivy, oak or sumac
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Rinse skin now. Use soap, poison-plant wash or rubbing alcohol with plenty
        of water. Rinse often and brush under nails. Wear gloves for oily gear.
      claim_ids:
      - P04
      - P24
      source_ids:
      - niosh-poisonous-plants
      - aad-urushiol-rash
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: ED now for trouble breathing or swallowing, facial swelling, fever, worsening
        itch or itch preventing sleep, or rash around eyes or mouth, on genitals or
        over most of the body.
      claim_ids:
      - P07
      source_ids:
      - aad-urushiol-rash
      display_source_ids: []
    - text: Exposed worker with a severe allergic reaction or prior severe plant reaction
        → rescue or ED now, even if well.
      claim_ids:
      - P20
      source_ids:
      - niosh-poisonous-plants
      display_source_ids: []
    - text: Seek care for a worker’s facial rash. Call a pediatrician if a child touches
        contaminated work clothes.
      claim_ids:
      - P100
      source_ids:
      - niosh-poisonous-plants
      display_source_ids: []
    - text: See a dermatologist for a first episode, uncertain cause, multiple sites,
        severe rash or possible infection. Self-care only for a small, mild, clearly
        identified rash without referral signs.
      claim_ids:
      - P119
      - P22
      source_ids:
      - aad-urushiol-rash
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E12
    label: Smoke
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Avoid fumes. Move everyone to fresh air now if safe, even if well. Get
        poison advice from safety.
      claim_ids:
      - P18
      source_ids:
      - poisoncontrol-first-aid
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Call rescue now for suspected smoke injury, including facial burns, singed
        nasal hairs, soot around the nose or mouth, or breathing difficulty.
      claim_ids:
      - P43
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
---

## 30-Second Field Summary

**Emergency.** Check scene safety, responsiveness, airway, breathing and circulation. Begin lifesaving care. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full] Call rescue now for potentially serious illness or injury, collapse, shock, severe bleeding, any seizure, abnormal breathing or altered responsiveness including confusion. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full] Unresponsive with absent or abnormal breathing → turn face up and start rescue breathing or cardiopulmonary resuscitation per algorithm. [@aha-redcross-2024-first-aid-full] Seek urgent help for weakness, pallor, sweating, lethargy, weak or absent pulses, persistent vomiting or diarrhea, severe pain or allergic signs. [@aha-redcross-2024-first-aid-full] No signal? We would try radio, satellite or relay while evacuating as indicated. If alone, lifesaving care may precede leaving for help. [@aha-redcross-2024-first-aid-full]

**Seizure.** Stay with the patient, ease them down and clear hazards. Never restrain. Turn to the side when safe if breathing normally. Watch breathing. [@aha-redcross-2024-first-aid-full] Nothing in the mouth during a seizure or reduced responsiveness afterward, even fingers, rinses or medicines. [@aha-redcross-2024-first-aid-full]

**Anaphylaxis.** After a known or highly probable allergen, look for acute respiratory compromise or hypotension even without rash, or rapid skin or mucosal changes with persistent gastrointestinal symptoms. [@wms-anaphylaxis-2022-full] Give intramuscular (IM) epinephrine now and call rescue. Use the patient’s autoinjector in the thigh as directed. Assist as needed. Hold a child’s thigh still. Never delay for antihistamines. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full]

**IM epinephrine by syringe if trained and authorized.** Verify epinephrine 1 mg/mL. Give IM in anterolateral thigh (deltoid if inaccessible). US adult 0.3 to 0.5 mg. Child 0.01 mg/kg up to the selected adult dose per injection. [@wms-anaphylaxis-2022-full]

**Repeat IM epinephrine.** Local and institutional protocols and advanced training supersede general first aid. Act within your authority. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full] Wilderness Medical Society (WMS) 2022 allows IM repeats every 5 to 15 minutes for inadequate response or again for recurrence hours later, even if help is close. [@wms-anaphylaxis-2022-full] 2024 American Heart Association and Red Cross first aid → a repeat may be considered if initial epinephrine fails and rescue arrival will exceed 5 to 10 minutes. [@aha-redcross-2024-first-aid-full] Arrival delay sets no dosing interval. If borderline or uncertain, seek medical direction while following the emergency plan and continuing support. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

**Anaphylaxis support and evacuation.** No absolute contraindication to epinephrine in anaphylaxis. Support airway, breathing and circulation. Reassess after each dose. If out of epinephrine, request more and continue support. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full] Persistent shock or hypoxia? Request critical care and emergency transport now. Continue indicated IM epinephrine and support ventilation. Do not wait for a dose count. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full] WMS generally favors evacuation for observation. Weigh patient and travel risks. Ongoing breathing or circulatory symptoms → prepare litter transport in a position of comfort. [@wms-anaphylaxis-2022-full] Austere or disaster setting, another dose needed, no other source? WMS suggests considering off-label recovery from a used IM autoinjector. Serious needle risk. Prior controlled practice required. [@wms-anaphylaxis-2022-full] For hypoxia in refractory anaphylaxis, WMS advises oxygen if available. Follow your oxygen protocol without delaying epinephrine, ventilation or transport. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full] First aid providers treating someone with known chronic obstructive pulmonary disease should avoid raising oxygen saturation above 92% with supplemental oxygen. [@aha-redcross-2024-first-aid-full]

**Swallowed plant.** Do not induce vomiting or give ipecac. [@poisoncontrol-first-aid] When safe, remove fragments and wash out the child’s mouth. Defer during seizures or reduced responsiveness afterward. [@nsw-poisonous-plants] [@aha-redcross-2024-first-aid-full] Burning, irritating or caustic ingestion → small drink of water or milk now if conscious, swallowing safely and not convulsing. Withhold during reduced responsiveness after a seizure. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full] Get poison advice during or just after first aid, even if well. Never delay rescue or urgent transfer. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full] Foxglove swallowed → emergency department (ED) now even if well. Unsure → phone poison center now. [@poisoncontrol-foxglove] Serious ingestion possible and advice unreachable? We would call rescue by radio or relay and evacuate under observation now. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full] [@poisoncontrol-foxglove]

**Shared meal example.** Two weak diners after possible foxglove? We would call rescue and send both to the nearest ED now, even if just one pulse is slow or irregular. [@poisoncontrol-foxglove] [@aha-redcross-2024-first-aid-full] Call the poison center now while arranging transfer. Retry en route. Follow breathing and pulse. Monitor rhythm if equipped. Never delay departure. [@poisoncontrol-foxglove] [@aha-redcross-2024-first-aid-full]

**Eye injury or splash.** Do not rub. Rescue now for suspected penetration, high-speed injury, or eye bleeding, irregular pupil or vision loss after trauma. Persistent grittiness needs immediate care. [@aha-redcross-2024-first-aid-full] Splash with possible penetration? Call rescue and prevent rubbing. Ask an ophthalmologist or emergency physician immediately whether to flush or remove lenses. Transfer now without waiting for advice. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid] For a splash without suspected penetration, flush now. Remove contacts and encourage blinking. Get poison advice during or just after rinsing even if well. Never delay emergency care. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full] Simple plant splash → copious room-temperature water for at least 15 to 20 minutes. [@poisoncontrol-first-aid] Child’s plant splash in New South Wales → clear running water for 20 minutes, then poison advice. [@nsw-poisonous-plants] Chemical splash → copious tap water for 15 minutes unless local guidance differs. Normal saline, lactated Ringer’s or commercial eyewash are reasonable if immediately available. [@aha-redcross-2024-first-aid-full] Keep runoff off the other eye, skin, helpers and surroundings. For industrial agents consider local or poison-center advice. [@aha-redcross-2024-first-aid-full] Lens-related grittiness without suspected penetration → remove lenses, stop wear and seek care even if it clears. [@aha-redcross-2024-first-aid-full] Severe symptoms → ED now after rinsing. Pain, irritation, vision change, redness, swelling or tearing persisting 1 hour from irrigation start → eye doctor immediately or urgent care or ED now. [@poisoncontrol-first-aid]

**Skin contact and spills.** Plant on a child’s skin → wash gently with clear running water and call the poison center. [@nsw-poisonous-plants] Large chemical exposure or respiratory or systemic symptoms → call rescue now during decontamination. [@aha-redcross-2024-first-aid-full] Protect yourself. Remove contaminated clothes, jewelry and nearby material. Consider brushing powders off before rinsing without spreading them. [@aha-redcross-2024-first-aid-full] Rinse spills now with copious room-temperature running water for at least 15 minutes unless local or agent-specific caustic guidance differs. Get poison advice. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full] Severe symptoms → ED now after rinsing. Persistent or worsening blisters, large or deep burns, pain, redness or swelling → call poison center first to guide immediate assessment. [@poisoncontrol-first-aid] Possible serious chemical injury despite rinsing, or ongoing injury with advice unavailable? We would start urgent transport and keep trying. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full]

**Poison ivy, oak or sumac.** Rinse skin now. Use soap, poison-plant wash or rubbing alcohol with plenty of water. Rinse often and brush under nails. Wear gloves for oily gear. [@niosh-poisonous-plants] [@aad-urushiol-rash] [@aha-redcross-2024-first-aid-full] ED now for trouble breathing or swallowing, facial swelling, fever, worsening itch or itch preventing sleep, or rash around eyes or mouth, on genitals or over most of the body. [@aad-urushiol-rash] Exposed worker with a severe allergic reaction or prior severe plant reaction → rescue or ED now, even if well. [@niosh-poisonous-plants] Seek care for a worker’s facial rash. Call a pediatrician if a child touches contaminated work clothes. [@niosh-poisonous-plants] See a dermatologist for a first episode, uncertain cause, multiple sites, severe rash or possible infection. Self-care only for a small, mild, clearly identified rash without referral signs. [@aad-urushiol-rash]

**Smoke.** Call rescue now for suspected smoke injury, including facial burns, singed nasal hairs, soot around the nose or mouth, or breathing difficulty. [@aha-redcross-2024-first-aid-full] Avoid fumes. Move everyone to fresh air now if safe, even if well. Get poison advice from safety. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full]

## The first minutes

A child chewing a leaf may also have rubbed sap into an eye. A cook who feels weak after tasting wild greens may have served the same meal to the whole group. Check for smoke, spills and contaminated gear before approaching. Identify everyone exposed and look for more than one route of injury. [@aha-redcross-2024-first-aid-full] [@nsw-poisonous-plants] [@poisoncontrol-foxglove]

Check responsiveness, airway, breathing and circulation. Support ventilation as needed. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full] **Activate rescue immediately** for potentially serious illness or injury, collapse, shock, severe bleeding, any seizure after possible poisoning, abnormal breathing or altered responsiveness. New confusion counts even when the patient can still answer questions. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full]

Weakness warrants urgent professional help even in a patient who can walk. Look for pallor, sweating, lethargy, weak or absent pulses, persistent vomiting or diarrhea, severe pain, sudden loss of vision or balance and allergic signs such as hives. For anaphylaxis, give intramuscular (IM) epinephrine as rescue is activated. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

### Protect the airway as the patient changes

**Seizure.** Make the emergency call even if the seizure was brief. Stay with the patient, ease them to the ground and clear hazards. Avoid restraint. Turn them onto their side when safe if breathing normally. Keep fingers, fluids, medicines and other objects out of the mouth throughout the seizure and any period of reduced responsiveness afterward. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full]

For normally breathing patients with reduced alertness from illness, side positioning can aid drainage. Watch closely for respiratory arrest. [@aha-redcross-2024-first-aid-full] If the patient is unresponsive and breathing is absent or abnormal, turn them face up and begin rescue breathing or cardiopulmonary resuscitation according to the age-appropriate algorithm.

**Shock without trauma.** An alert patient may lie flat if comfortable. Let an alert, breathless patient choose the easiest position for breathing. In shock with normal breathing, consider side positioning if vomiting or reduced alertness threatens the airway or continuous observation is impossible. [@aha-redcross-2024-first-aid-full]

**After a fall.** If the patient is responsive and breathing normally after a fall with suspected neck, back, hip or pelvic injury, leave them as found unless the area is unsafe. [@aha-redcross-2024-first-aid-full]

### Getting help from a remote site

If alone and you must leave to summon help, lifesaving airway, breathing or circulation interventions may need to come first. [@aha-redcross-2024-first-aid-full] With companions, we would send one to call by radio, satellite or relay if mobile service fails. Begin indicated evacuation while seeking advice. Stay with a seriously ill patient until trained help arrives if safe. Protect against heat and cold. [@aha-redcross-2024-first-aid-full]

If using a mobile phone, put the dispatcher on speaker so care can continue during the call. [@aha-redcross-2024-first-aid-full] In an emergency, never delay rescue or transfer for a poison consultation. Get poison advice during first aid or immediately afterward, even if the patient feels well. [@poisoncontrol-first-aid]

The US National Capital Poison Center offers webPOISONCONTROL as an alternative to calling, with advice based on age, substance, amount and symptoms. [@poisoncontrol-first-aid] For uncertain foxglove ingestion, phone the center directly at once. [@poisoncontrol-foxglove]

| Patient location | Emergency dispatch | Poison advice |
| --- | --- | --- |
| United States | **911** | **1-800-222-1222** [@poisoncontrol-first-aid] |
| New South Wales (NSW), Australia | **000** | Poisons Information Centre **13 11 26** [@nsw-poisonous-plants] |

Use the emergency number for the patient’s location. If a group has crossed a service boundary, we would give rescuers the patient’s present location and ask dispatch or the treating service to confirm the poison contact while care continues. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid] [@nsw-poisonous-plants]

For a field call, we would report age, plant and part involved, preparation, largest plausible amount, time, symptoms and first aid. Ask who else ate the food or breathed the smoke. [@poisoncontrol-first-aid] [@poisoncontrol-foxglove]

## A child with plant fragments in the mouth

The New South Wales Poisons Information Centre identifies children under 2 years as the group most likely to eat poisonous plants. [@nsw-poisonous-plants]

**Remove fragments when safe.** Never induce vomiting or give ipecac. [@poisoncontrol-first-aid] NSW Poisons advises removing remaining plant pieces and washing out the child’s mouth after ingestion. [@nsw-poisonous-plants] A toddler may tolerate assisted cleaning without being able to spit on command. If cleaning is unsafe, defer it, protect the airway and get help immediately. [@aha-redcross-2024-first-aid-full]

**Decide separately about a drink.** Finding an unknown berry in the mouth alone gives no reason to offer fluids. For a burning, irritating or caustic ingestion, the National Capital Poison Center advises a small drink of water or milk immediately if the person is conscious, not convulsing and able to swallow. [@poisoncontrol-first-aid]

Consider two conscious patients who are slow to respond after swallowing an irritant. **Activate rescue for both.** One is recovering from a seizure. Withhold everything by mouth, even a rinse, while responsiveness is reduced. The other has had no seizure and can clearly swallow safely. Give that patient the small drink now. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid]

If swallowing safety is uncertain, we would withhold fluids, watch the airway and seek immediate poison advice without delaying rescue. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full]

### Which exposures can be observed here?

NSW Poisons reports that most accidental exposures cause little injury. Appearance, smell and taste cannot reliably distinguish a poisonous plant. Effects include burns of the lips, tongue or mouth, vomiting, cramps, irregular heartbeat and convulsions. [@nsw-poisonous-plants] Distinguish a witnessed swallow from possible contact. We would avoid tasting the plant and save a photograph or description if this will not delay care. [@nsw-poisonous-plants] [@poisoncontrol-foxglove]

**The plant part matters.** The National Capital Poison Center links Virginia creeper and wisteria to mouth pain, nausea, vomiting and diarrhea after chewing or swallowing. Several pokeberries can cause similar digestive symptoms with abdominal pain. Adults who ate the roots developed bloody vomiting, bloody diarrhea and hypotension. [@poisoncontrol-foxglove] Activate rescue immediately for gastrointestinal bleeding or shock even if identification is uncertain. [@aha-redcross-2024-first-aid-full]

**Observation needs a plan.** A symptom-free interval alone cannot establish safety after an unidentified plant ingestion. [@nsw-poisonous-plants] [@poisoncontrol-first-aid] Tell the poison specialist about supervision, travel time and the ability to call back. Before choosing field observation, we would ask the poison center and treating clinician what to monitor, how long to observe and what should trigger transport. [@poisoncontrol-first-aid] [@nsw-poisonous-plants]

If serious poisoning remains possible and advice is unreachable, we would summon rescue by alternate means and begin evacuation under observation. Keep trying en route. Watch breathing and responsiveness closely and intervene immediately if either deteriorates. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid]

### Foxglove and the shared meal

Look for bell-shaped flowers, often purple but sometimes white, yellow or pink. Young leaves can be mistaken for edible greens. All parts of foxglove (Digitalis purpurea) are poisonous. Eating the plant or drinking leaf tea delivers an uncontrolled dose of digitalis. A slow or irregular heartbeat can be fatal. [@poisoncontrol-foxglove]

**A well child with a leaf.** If a child definitely swallowed any part of a foxglove, go to the emergency department (ED) immediately. If the child is holding a leaf and ingestion is uncertain, phone the poison center right away. [@poisoncontrol-foxglove]

**Two weak diners.** Suppose a cook may have used foxglove in a sauce. Both diners feel weak, but only one has a slow or irregular pulse. We would activate rescue and arrange immediate transfer of both to the nearest ED. Have a companion call the poison center at once while care begins. If the call fails, keep trying en route without delaying departure. [@poisoncontrol-foxglove] [@aha-redcross-2024-first-aid-full]

We would monitor both during extraction and in transit with the equipment at hand. Recheck alertness, breathing, pulse and perfusion. Monitor rhythm if equipped. Otherwise follow pulse rate, strength and regularity by hand. [@poisoncontrol-foxglove] [@aha-redcross-2024-first-aid-full]

**The reported case.** A cook described by the National Capital Poison Center mistook young foxglove for borage. He called the next day reporting nausea and weakness. His wife also felt weak. The center directed both to the nearest ED immediately. His wife developed pauses in her heartbeat there. [@poisoncontrol-foxglove]

Digitalis from foxglove can register on a digoxin assay. The center advised testing both patients for digoxin and checking electrolytes, including potassium. Both had elevated digoxin readings and bradycardia. Both improved after receiving the digoxin antidote on the center’s advice. [@poisoncontrol-foxglove]

The account does not confirm whether electrolytes were measured. Dizziness and bradycardia persisted for several days after discharge. [@poisoncontrol-foxglove]

**Antidote decision.** This case establishes no pulse or assay threshold for treatment, dosing regimen or discharge rule. While seeking advice, continue cardiac surveillance and support breathing and circulation. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-foxglove]

We would alert the ED to the risk of pauses and the need for cardiac monitoring. The emergency clinician and poison-center toxicologist decide on antidote indications, product, dose, precautions, repeat treatment and duration of monitoring. [@poisoncontrol-foxglove]

### Preventing another exposure

Supervise children around unknown plants and berries. Avoid homemade herbal remedies. Prepare wild or garden plants for food or tea only with the expertise to do so safely. [@poisoncontrol-foxglove] Teach children to leave berries on the bush. NSW Poisons also advises fencing off or removing known dangerous plants. [@nsw-poisonous-plants]

After swallowing a wild mushroom, call the poison center even if the patient has no symptoms. [@nsw-poisonous-plants] See the next chapter on **mushroom poisoning** for assessment and treatment.

## Sap on skin and contaminated gear

For simple plant contact with a child’s skin, wash gently with clear running water and call the poison center. [@nsw-poisonous-plants]

### Spills and chemical preparations

**Protect the rescuer.** Use protective equipment and remove contaminated clothing, jewelry and surrounding material without spreading the agent. Activate emergency services during decontamination for respiratory or systemic symptoms or a large chemical exposure. A worker drenched in concentrate needs that call even with little initial pain. [@aha-redcross-2024-first-aid-full]

**Caustics.** Some dry chemicals react with water. Consider brushing off as much powder as possible without spreading it before rinsing. Irrigate caustic skin exposures immediately with running water for at least 15 minutes unless local or chemical-specific guidance differs. [@aha-redcross-2024-first-aid-full]

Some agents require a different decontaminant or further treatment. Concentrated chemicals may cause serious injury despite prompt irrigation. Check the safety data sheet or consult the poison center for agent-specific measures. [@aha-redcross-2024-first-aid-full] Have a companion look this up while care proceeds. If serious chemical injury is possible, we would arrange urgent medical assessment even when pain has eased. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid]

**Other poison spills.** Even a splash confined to a cuff calls for removal of the contaminated garment. Immediately rinse with plenty of room-temperature running water for at least **15 minutes**. Mild hand soap can help lift material that sticks. [@poisoncontrol-first-aid]

**After rinsing.** Go straight to the ED for severe symptoms. Otherwise, get poison advice even if symptoms resolve. For persistent or worsening blistering, large or deep burns, pain, redness or swelling, call the center first to guide immediate assessment. If the call fails, we would start urgent transport for ongoing injury and keep trying. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full]

### Poison ivy, oak and sumac (Toxicodendron)

Three leaves suggest poison ivy or oak. Lookalikes are common, appearance varies with the season and some plants have more than three leaves. Poison sumac usually has paired leaves along a stem. Damaging these plants releases urushiol, the oil that causes allergic contact dermatitis. Urushiol on clothing, tools or animal fur can cause another exposure. A streaked, itchy rash with bumps or weeping blisters can appear within a few days. Blister fluid does not spread it. [@niosh-poisonous-plants] [@aad-urushiol-rash] The rash can last up to 3 weeks. [@aha-redcross-2024-first-aid-full]

**Removing the oil.** Wash with soap and water or a commercial decontamination product as soon as exposure is recognized. [@aha-redcross-2024-first-aid-full] If only water is available, start rinsing now. The National Institute for Occupational Safety and Health (NIOSH) lists dish soap, poison-plant washes or rubbing alcohol with plenty of water. Choose soap formulated for washing dishes by hand. Brush under the nails and rinse often to keep the solution from drying and spreading oil. [@niosh-poisonous-plants] [@aad-urushiol-rash]

Wash even if exposure went unnoticed at first. In a volunteer study cited by the American Heart Association (AHA) and Red Cross, those who washed after a delay still had milder symptoms than controls. [@aha-redcross-2024-first-aid-full]

**Preventing re-exposure.** Long sleeves, long pants, boots and gloves help protect against contact. Oil left on a tool handle can cause another rash long after the trip. Use gloves when removing exposed clothing, washing contaminated gear or rinsing a pet’s fur. [@aad-urushiol-rash] Clean tools with rubbing alcohol or soap and plenty of water while wearing disposable gloves. Launder exposed clothing separately in hot water with detergent. [@niosh-poisonous-plants]

### Which rash can stay in camp?

**Emergency care.** The American Academy of Dermatology (AAD) directs immediate ED care for difficulty breathing or swallowing, any facial swelling or rash around an eye, around the mouth or on the genitals. Also go to the ED immediately for fever, rash over most of the body or itching that worsens or prevents sleep. [@aad-urushiol-rash]

Activate rescue for airway or breathing problems. NIOSH advises emergency services or immediate ED care for an exposed worker with a severe allergic reaction or a history of severe reactions to poisonous plants, even before symptoms recur. [@aha-redcross-2024-first-aid-full] [@niosh-poisonous-plants]

**Medical assessment.** NIOSH advises medical help for severe cases or a worker’s facial or genital rash. Contact a pediatrician if a child touches contaminated work clothes. [@niosh-poisonous-plants] For example, arrange assessment for a worker with an isolated forehead rash. If the cheek starts to swell, go to the ED immediately. [@aad-urushiol-rash]

Seek dermatology care for a first episode, uncertain cause, multiple sites, severe rash with blisters, swelling and intense itch, or possible infection such as redness, pain, pus or drainage. [@aad-urushiol-rash] If a dermatologist is distant, we would arrange local assessment while seeking specialist advice.

**Local relief.** A familiar patch on one forearm may be manageable in camp if none of the referral criteria apply. Avoid scratching. For a mild rash confined to a small area and confidently identified as poison ivy, oak or sumac, a cool wet compress may relieve itch. Leave blisters and the skin over opened blisters intact. [@aad-urushiol-rash]

The 2024 AHA and Red Cross guideline suggests considering cool compresses or oatmeal baths. It finds the benefit of over-the-counter topical steroids and antihistamines uncertain for local symptoms. [@aha-redcross-2024-first-aid-full]

For mild dermatitis, NIOSH and the AAD list calamine lotion or hydrocortisone cream for itch. Follow product directions and keep lotions and creams off broken skin. [@niosh-poisonous-plants] [@aad-urushiol-rash] Check age restrictions before using any product in a child.

Both groups list oral antihistamines for itch. Follow the package directions if one is used. [@niosh-poisonous-plants] [@aad-urushiol-rash] The AAD advises against topical antihistamines because they can worsen rash and itch. NIOSH warns that oral antihistamines can cause drowsiness. [@aad-urushiol-rash] [@niosh-poisonous-plants] Consider how sedation would affect travel over rough ground.

## Direct eye exposure

### Could a branch have penetrated the eye?

Seek immediate medical attention for a high-speed injury even with normal vision, for suspected penetration, or for bleeding from the eye, an irregular pupil or vision loss after trauma. [@aha-redcross-2024-first-aid-full]

Do not rub the eye. Taping a rigid plastic shield or a paper or plastic cup over it can prevent accidental touching. [@aha-redcross-2024-first-aid-full]

**Sap and trauma together.** A contact lens wearer with a simple splash needs immediate irrigation. [@poisoncontrol-first-aid] Now suppose the branch also struck the eye and the pupil is irregular. In this situation we would call rescue and start emergency transfer, protecting the eye from accidental contact throughout. [@aha-redcross-2024-first-aid-full]

Ask an ophthalmologist or the emergency physician directing care immediately whether and how to irrigate and whether to remove the lens. If communication fails, keep the eye protected and continue transfer. Try a relay and alert the receiving team to both injuries. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid] [@nsw-poisonous-plants]

Chemical exposure makes decontamination urgent. Routine splash guidance does not resolve either decision for a suspected open globe. The irrigation study for suspected debris excluded patients with signs of that injury. [@poisoncontrol-first-aid] [@nsw-poisonous-plants] [@aha-redcross-2024-first-aid-full]

**Loose debris alone.** If wind blows a loose speck into the eye at low speed, tears may wash it out. Tap water or commercial eyewash is also reasonable when there is no sign of penetration. [@aha-redcross-2024-first-aid-full]

### Splash without suspected penetration

Start flushing immediately, note the time, remove contact lenses and encourage blinking. [@poisoncontrol-first-aid] Activate rescue for potentially serious eye injury without waiting for advice or completion of irrigation. [@aha-redcross-2024-first-aid-full]

**Sap.** The National Capital Poison Center advises copious room-temperature water for at least **15 to 20 minutes**. [@poisoncontrol-first-aid]

For a child’s plant exposure, NSW Poisons specifies **20 minutes** of clear running water followed by poison advice. [@nsw-poisonous-plants] For a young child, gently pour water over the bridge of the nose so it runs into the affected eye. A pitcher can supply the flow when a tap is unavailable. [@poisoncontrol-first-aid]

**Chemical preparation.** The 2024 AHA and Red Cross guideline specifies copious tap water for **15 minutes** unless local guidance differs. Normal saline, lactated Ringer’s or commercial eyewash are reasonable alternatives if immediately available. Help keep the lids open if needed. Direct runoff away from the other eye, skin, helpers and surrounding surfaces. [@aha-redcross-2024-first-aid-full]

For sap and chemical preparations alike, get poison advice during irrigation or as the eye rests afterward, even if symptoms resolve. [@poisoncontrol-first-aid] For industrial chemicals, the AHA and Red Cross consider it reasonable to follow local protocols or poison-center advice. [@aha-redcross-2024-first-aid-full]

### Which symptoms require examination?

**After a splash.** Go straight to the ED after irrigation for severe symptoms. Do not wait for advice or the one-hour check. [@poisoncontrol-first-aid]

**A gritty eye.** Ask whether it still feels as though a speck is caught under the lid. Persistent foreign-body sensation requires immediate medical attention, even if vision seems normal. Unrelieved pain after irrigation also warrants examination for retained debris or abrasion. [@aha-redcross-2024-first-aid-full]

**Contact lenses.** For lens-related grittiness without suspected penetration, remove the lens, stop wearing lenses and seek medical attention even if the sensation resolves. A corneal abrasion and an ulcer can feel alike. [@aha-redcross-2024-first-aid-full]

**Tearing alone.** Follow poison advice after an uncomplicated splash. At **one hour from the start** of irrigation, persistent tearing alone requires an urgent eye examination. So do ongoing irritation, pain, visual change, redness or swelling. Go straight to urgent care or the ED unless an eye doctor can see the patient immediately. [@poisoncontrol-first-aid]

If poison advice is unreachable, we would reassess and arrange urgent evaluation for possible serious injury while trying a relay. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid]

A rash near an eye, even without a direct splash, warrants immediate ED care after poison ivy, oak or sumac exposure. [@aad-urushiol-rash]

## Smoke and systemic allergy

Do not burn brush that may contain poison ivy, oak or sumac. Inhaled particles can cause severe respiratory problems. [@niosh-poisonous-plants] Stay clear of fumes. Move everyone to fresh air immediately if safe, including companions who feel well. Call rescue now for facial burns, singed nasal hairs, soot around the nose or mouth, breathing difficulty or other evidence of inhalation injury. Airway swelling can progress rapidly. Seek poison advice from safety. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid]

Ventilate the area if you can do so without exposure to fumes. [@poisoncontrol-first-aid] NIOSH describes fitted particulate respirators within occupational respiratory protection programs. These respirators do not protect against carbon monoxide or all the other hazards of smoke. [@niosh-poisonous-plants]

### Recognize anaphylaxis with or without hives

The 2022 Wilderness Medical Society (WMS) guideline summarizes two World Allergy Organization patterns relevant to plant exposures. After exposure to a known or highly probable allergen, acute respiratory compromise or hypotension alone can mean anaphylaxis, even without skin findings. Sudden skin or mucosal changes progressing over minutes to hours with respiratory compromise, hypotension or persistent gastrointestinal symptoms also qualify. [@wms-anaphylaxis-2022-full]

For example, after eating a known allergen, one hiker develops hives with persistent vomiting. Another becomes abruptly breathless and hypoxemic without hives, wheeze or stridor. Treat both immediately. Delayed itchy streaks alone suggest contact dermatitis. [@wms-anaphylaxis-2022-full] [@niosh-poisonous-plants]

Hoarseness or stridor may signal laryngeal involvement. Swelling can quickly obstruct a young child’s narrow airway. In infants we would watch for changes in breathing, alertness and perfusion. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full]

**Initial treatment.** Activate emergency medical services (EMS) immediately for anaphylaxis. [@aha-redcross-2024-first-aid-full] Give IM epinephrine at once. If feasible, separate the patient from the trigger without delaying treatment. Never induce vomiting to clear a food allergen. [@wms-anaphylaxis-2022-full] Support airway, breathing and circulation according to your training and resources. [@wms-anaphylaxis-2022-full]

Even in a patient with coronary disease, give indicated IM treatment promptly. Epinephrine has no absolute contraindication in anaphylaxis. Intravenous administration adds risk and generally requires advanced expertise and monitoring. [@wms-anaphylaxis-2022-full]

Antihistamines may relieve itch but cannot reverse airway obstruction or shock. Never delay epinephrine to give them. [@wms-anaphylaxis-2022-full]

### Autoinjector or syringe

**Autoinjector.** Respiratory distress, hypotension or confusion may prevent self-injection. Have patients use their autoinjector as directed, assisting if needed. Hold a child’s thigh still during injection to reduce the risk of laceration. Keep fingers away from the needle end. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full] Follow the instructions on the actual device for thigh placement, activation and contact time.

**Planning for a child.** Device strengths and needle lengths vary. A long needle can reach bone in a small child. WMS describes 0.15 mg as an accepted autoinjector dose for children weighing 7.5 to 25 kg. [@wms-anaphylaxis-2022-full] This is society guidance. Neither endpoint establishes eligibility under a specific device label. Before a trip, we would confirm device selection with the prescriber or service medical director using the child’s weight, prescription and actual product instructions. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full]

**Manual injection by a trained, authorized responder.** Prefer the anterolateral thigh. The deltoid is an acceptable alternative for manual IM injection if the thigh is inaccessible. [@wms-anaphylaxis-2022-full]

Check the concentration on the container before drawing up the dose. Distinguish the contents of the vial from the amount to inject. Use epinephrine 1 mg/mL. Give US adults an initial 0.3 to 0.5 mg IM. For children calculate 0.01 mg/kg IM up to the adult dose. [@wms-anaphylaxis-2022-full]

**Pediatric ceiling.** The adult dose (0.3 to 0.5 mg in the US) limits each pediatric injection. [@wms-anaphylaxis-2022-full] WMS leaves the choice within that range open. We would select the ceiling using the service protocol and treating clinician’s judgment. Give the calculated dose if it is lower. At or above the ceiling, give the ceiling dose. [@wms-anaphylaxis-2022-full] Seek medical direction if needed without delaying IM treatment. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

### When to repeat epinephrine

We would reassess the airway, breathing, pulse, perfusion and alertness after each injection and throughout transport. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full] Fading hives with persistent breathlessness signal an inadequate response. Continue breathing and circulatory support throughout. If symptoms resolve, monitor for recurrence.

The 2024 AHA and Red Cross first aid guidance assumes ready access to emergency services. Local and institutional protocols and advanced training take precedence over general first aid. WMS field guidance includes trained nonmedical responders. Authority to administer epinephrine depends on applicable law, training and the field protocol. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

**WMS field treatment.** A standard IM dose may be repeated every **5 to 15 minutes** for an inadequate response, or again if anaphylaxis recurs hours later. WMS specifies no cumulative maximum for IM epinephrine in adults or children. Each dose remains subject to the same individual limit. [@wms-anaphylaxis-2022-full]

For example, a guide trained and authorized under a WMS plan may repeat by autoinjector for persistent breathlessness when the repeat interval begins, even if rescue is close. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full]

**General first aid.** The AHA and Red Cross say a repeat may be considered if the initial dose fails and EMS arrival will **exceed 5 to 10 minutes**. This estimate describes the delay in help. It supplies neither a dosing interval nor a single cutoff. [@aha-redcross-2024-first-aid-full]

If the estimate falls within that range, equals either endpoint or is unreliable, we would follow the emergency plan and seek dispatcher or medical direction. Continue support and indicated treatment under the applicable protocol even if contact fails. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

### If epinephrine is scarce

Plan enough reliable doses for delayed rescue. If a standard dose is available, use the usual repeat criteria. If epinephrine is unavailable or runs out, we would request rescuers carrying it while supporting ventilation and circulation. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full] Do not rely on over-the-counter metered-dose epinephrine inhalers for anaphylaxis. [@wms-anaphylaxis-2022-full]

**Recently expired stock.** For shortages in austere or disaster settings, WMS cites past extensions as a possible rationale for using recently expired epinephrine. Those precedents confer no regulatory approval for a particular device in the field. [@wms-anaphylaxis-2022-full] We would have the treating clinician or service medical director weigh its use under the applicable protocol while rescue, support and resupply continue.

**Ongoing anaphylaxis after the last injection.** In austere or disaster conditions with no other source, WMS suggests considering off-label recovery of another dose from an autoinjector already used for IM treatment. The needle remains under tension and can cause serious injury. The technique requires prior practice under controlled conditions. [@wms-anaphylaxis-2022-full]

A responder with that training can weigh the risk against the potential to save a life, within their scope of practice. An untrained companion should continue emergency support and evacuation without attempting disassembly. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full]

### Escalation during evacuation

Persistent shock or hypoxia requires immediate critical care, including advanced airway support, ventilation and cardiovascular monitoring. [@wms-anaphylaxis-2022-full] Request advanced support and continue treatment during urgent hospital transport. Do not wait for a particular number of doses.

**Oxygen.** The benefit of oxygen for breathlessness or hypoxia in general first aid is uncertain. The American Heart Association and Red Cross flag possible harm when first aid providers use it to raise saturation above 92% in known chronic obstructive pulmonary disease. [@aha-redcross-2024-first-aid-full] This precaution is not a reason to delay ventilation or definitive care. Follow the responding service’s oxygen protocol.

In refractory anaphylaxis, WMS advises oxygen for hypoxia if available. For hypotension after epinephrine, clinicians may give intravenous (IV) crystalloid with additional IM epinephrine. [@wms-anaphylaxis-2022-full] If monitoring equipment is unavailable, continue indicated IM doses and follow breathing, alertness, pulse and perfusion closely. [@aha-redcross-2024-first-aid-full] [@wms-anaphylaxis-2022-full]

**Adjuncts after epinephrine.** Steroids can take hours to act. WMS considers empiric corticosteroids reasonable despite inconsistent evidence of benefit and recommends them for anaphylaxis with respiratory involvement in patients with asthma. Inhaled beta agonists may help wheezing, especially with asthma. [@wms-anaphylaxis-2022-full]

When an adjunct for itch is needed, WMS suggests choosing a nonsedating antihistamine to preserve alertness in the field. [@wms-anaphylaxis-2022-full] The treating clinician selects the drug, route and age-specific dose under the service protocol.

**Critical care.** WMS discusses IV epinephrine for shock refractory to repeated IM injections. Rapid administration or a dilution error can cause serious cardiac complications. In persistent hypotension, a critical-care clinician may consider IV epinephrine or another vasopressor alongside standard critical care and advanced monitoring. [@wms-anaphylaxis-2022-full]

Beta blockers can blunt the response to epinephrine. Older patients and those with cardiovascular or pulmonary disease may tolerate anaphylaxis poorly. [@wms-anaphylaxis-2022-full] Alert the critical-care team to beta-blocker use. For refractory hypotension during long-term beta-blocker therapy, WMS lists glucagon as an option. [@wms-anaphylaxis-2022-full]

The critical-care team directs drug selection, preparation, age-specific dosing and monitoring under its protocol. In infants and small children, IV epinephrine concentrations require adjustment for weight and fluid volume. WMS Table 7 and the sections **Dosage** and **Refractory Anaphylaxis** describe advanced regimens. [@wms-anaphylaxis-2022-full] See **wilderness anaphylaxis** for ongoing management.

### Transport and observation

WMS generally recommends medical evacuation after treatment of anaphylaxis. Response, patient risk, weather, terrain, team capabilities and remaining epinephrine influence the decision, timing and means of transport. [@wms-anaphylaxis-2022-full]

Prepare litter transport for ongoing respiratory or circulatory symptoms. Lying down may help in hypotension, but let an alert, breathless patient sit up if more comfortable. [@wms-anaphylaxis-2022-full] [@aha-redcross-2024-first-aid-full]

In a biphasic reaction, symptoms return after apparent recovery without further exposure. Prior anaphylaxis, cardiovascular disease, delayed epinephrine or an unknown trigger all raise concern. WMS favors observation where recurrent anaphylaxis and respiratory or circulatory failure can be treated. Duration depends on severity and risk of a biphasic reaction. [@wms-anaphylaxis-2022-full]

- After a nonsevere reaction with a prompt response and low risk of recurrence, 1 hour of medical observation after successful treatment may suffice. [@wms-anaphylaxis-2022-full]
- A more severe presentation, significant comorbidities or multiple epinephrine doses may warrant at least 6 hours of observation. WMS suggests 12 to 24 hours for cardiovascular compromise with hypotension. [@wms-anaphylaxis-2022-full]

These intervals guide medical observation after successful treatment. Time in camp alone cannot establish readiness for discharge. The receiving clinician makes that decision. Before discharge from a medical center, provide an epinephrine prescription and advise follow-up for allergy testing and consideration of immunotherapy. [@wms-anaphylaxis-2022-full]

**Preventing another reaction.** WMS emphasizes avoiding known allergens. Review food allergies and plan group provisions before the trip. Even a familiar food can contain traces of another ingredient. [@wms-anaphylaxis-2022-full]

## Handoff

We would lead with changes in breathing, responsiveness, pulse and perfusion. Report what was witnessed, who else was exposed, poison advice, monitoring available and estimated time to care.

- **Ingestion.** Give the plant, part, preparation, possible amount, time and pulse or rhythm changes. [@poisoncontrol-foxglove] [@poisoncontrol-first-aid]
- **Skin or eye exposure.** Report any irrigation start and finish times and current findings. For the eye, include the mechanism, possible penetration, lens status and any advice on combined injury. Mention grittiness even if it resolved. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid]
- **Anaphylaxis.** Give each epinephrine dose, route, time and response, plus remaining supply. [@wms-anaphylaxis-2022-full]

## References

- **niosh-poisonous-plants** — NIOSH, Poisonous Plants and Work (accessed 2026-12-10)
- **aad-urushiol-rash** — American Academy of Dermatology, managing poison ivy, oak and sumac rash (accessed 2026-12-10)
- **nsw-poisonous-plants** — NSW Poisons Information Centre, Poisonous plants (accessed 2026-12-10)
- **poisoncontrol-first-aid** — National Capital Poison Center, First aid for poisonings (accessed 2026-12-10)
- **poisoncontrol-foxglove** — National Capital Poison Center, Foxglove: Toxic to the heart (accessed 2026-12-10)
- **aha-redcross-2024-first-aid-full** — 2024 American Heart Association and American Red Cross Guidelines for First Aid (accessed 2026-12-10)
- **wms-anaphylaxis-2022-full** — Wilderness Medical Society Clinical Practice Guidelines on Anaphylaxis
