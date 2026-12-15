---
id: tox-mushrooms
title: Wild Mushroom Poisoning
domain: plants
created: '2026-12-10'
last_updated: '2026-12-15'
evidence_through: '2026-12-15'
status: draft
sources:
- chop-hepatotoxic-mushrooms
- ontario-amatoxin
- sfdph-amatoxin-advisory-2026
- poisoncontrol-mushroom-warning
- merck-mushroom-syndromes
- poisoncontrol-first-aid
- aha-redcross-2024-first-aid-full
- cdc-amanita-mmwr-2026
- acetadote-pi-us
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Emergency care
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Call emergency services now for abnormal breathing or responsiveness,
        confusion, collapse, any seizure, weak pulse, severe pain, persistent vomiting
        or diarrhea, or loss of balance or vision.
      claim_ids:
      - F03
      source_ids:
      - aha-redcross-2024-first-aid-full
      - poisoncontrol-first-aid
      display_source_ids: []
    - text: Possible serious illness or liver toxicity? Activate rescue, treat and
        evacuate now. Send for help if calls fail. Never wait for symptoms, tests,
        identification or a callback.
      claim_ids:
      - F20
      - F14
      - F24
      - F118
      source_ids:
      - aha-redcross-2024-first-aid-full
      - chop-hepatotoxic-mushrooms
      - ontario-amatoxin
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Major injury or suspected spinal injury requires immediate rescue. Possible
        neck, back, hip or pelvic injury? Leave responsive patients breathing normally
        as found unless unsafe.
      claim_ids:
      - F80
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
  - id: E02
    label: Airway and seizure
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Unresponsive with absent or abnormal breathing (even gasps)? Start age-appropriate
        resuscitation on the back. Less alert from illness but breathing normally?
        Consider side-lying. Watch breathing.
      claim_ids:
      - F18
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Seizure? Ease them down, turn them onto their side, clear hazards, stay
        and never restrain. Nothing in the mouth during seizures or reduced alertness.
        Leave charcoal to clinicians using a protocol.
      claim_ids:
      - F63
      - F25
      - F11
      source_ids:
      - aha-redcross-2024-first-aid-full
      - ontario-amatoxin
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E03
    label: Any possible ingestion
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Rescue first in emergencies. Call poison control now for every possible
        wild mushroom ingestion, even in well children or with known species (US 1-800-222-1222).
      claim_ids:
      - F01
      source_ids:
      - poisoncontrol-first-aid
      - poisoncontrol-mushroom-warning
      display_source_ids: []
    - text: Cannot reach poison control? Seek care now if risk is uncertain. Keep
        trying.
      claim_ids:
      - F76
      - F01
      - F24
      source_ids:
      - aha-redcross-2024-first-aid-full
      - ontario-amatoxin
      - poisoncontrol-mushroom-warning
      - poisoncontrol-first-aid
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Never induce vomiting.
      claim_ids:
      - F19
      source_ids:
      - poisoncontrol-first-aid
      display_source_ids: []
  - id: E04
    label: Liver risk after foraging (Philadelphia)
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Evaluate and treat if vomiting starts >5 hours after ingestion, significant
        vomiting and diarrhea persist or worsen past 5 hours, labs show hepatitis
        or identification suggests a liver toxin.
      claim_ids:
      - F04
      - N01
      - F14
      source_ids:
      - chop-hepatotoxic-mushrooms
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E05
    label: Amatoxin risk
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Ontario flags gastrointestinal symptoms starting >6 hours after ingestion,
        elevated liver enzymes or a description, photo or specimen suggesting or confirming
        amatoxin exposure.
      claim_ids:
      - F05
      - N02
      source_ids:
      - ontario-amatoxin
      display_source_ids: []
    - text: Symptoms may ease as liver enzymes rise.
      claim_ids:
      - F07
      source_ids:
      - sfdph-amatoxin-advisory-2026
      display_source_ids: []
    immediate_actions: []
    medications: []
    evacuation_criteria:
    - text: Possible death cap or other amatoxin? Refer now for observation at a health
        facility and consult the on-call toxicologist even if the patient feels well.
      claim_ids:
      - F02
      source_ids:
      - ontario-amatoxin
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E06
    label: During evacuation
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Suspected liver toxicity? Trained clinicians should promptly restore volume
        intravenously and correct electrolyte deficits and hypoglycemia under age-specific
        protocols.
      claim_ids:
      - F67
      - F06
      - F73
      source_ids:
      - chop-hepatotoxic-mushrooms
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Recheck alertness, breathing, pulse, urine output and, if equipped, glucose.
        Request advanced help for deterioration or missing support.
      claim_ids:
      - F98
      - F62
      - F57
      source_ids:
      - aha-redcross-2024-first-aid-full
      - chop-hepatotoxic-mushrooms
      - merck-mushroom-syndromes
      display_source_ids: []
    - text: Suspect low glucose (shaking or sweating)? If fully alert and swallowing
        safely, encourage oral glucose now. Without tablets or gel, consider simple
        sugars such as juice.
      claim_ids:
      - F120
      - F40
      - F107
      - F123
      source_ids:
      - aha-redcross-2024-first-aid-full
      - poisoncontrol-first-aid
      - poisoncontrol-mushroom-warning
      display_source_ids: []
    - text: Reduced alertness or unsafe swallow? Activate rescue now, support the
        airway and give no oral glucose or fluids.
      claim_ids:
      - F136
      - F41
      - F132
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Activate rescue if no improvement within 10 minutes of oral glucose. Never
        wait with danger signs.
      claim_ids:
      - F121
      - N45
      - F03
      - F41
      source_ids:
      - aha-redcross-2024-first-aid-full
      - poisoncontrol-first-aid
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E07
    label: Destination
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications: []
    evacuation_criteria:
    - text: San Francisco advises monitored admission for suspected amatoxin poisoning
        and prompt transplant center transfer for suspected acute liver failure.
      claim_ids:
      - F08
      source_ids:
      - sfdph-amatoxin-advisory-2026
      display_source_ids: []
    - text: For impaired hepatic synthesis, Philadelphia advises care by an experienced
        hepatologist at a liver transplant center, even in an alert patient with liver-related
        coagulopathy.
      claim_ids:
      - F16
      source_ids:
      - chop-hepatotoxic-mushrooms
      display_source_ids: []
    - text: Direct transfer unsafe or unavailable? Stabilize at a reachable facility
        while arranging onward transfer.
      claim_ids:
      - F115
      - F16
      - F08
      source_ids:
      - aha-redcross-2024-first-aid-full
      - chop-hepatotoxic-mushrooms
      - sfdph-amatoxin-advisory-2026
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E08
    label: After apparent recovery
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications: []
    evacuation_criteria:
    - text: Seek urgent reassessment for recurrent vomiting or diarrhea, scant urine,
        flank pain, muscle pain or weakness even days to weeks later. Emergency signs
        require rescue now.
      claim_ids:
      - F56
      - F03
      - F08
      source_ids:
      - merck-mushroom-syndromes
      - aha-redcross-2024-first-aid-full
      - sfdph-amatoxin-advisory-2026
      - poisoncontrol-first-aid
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
---

## 30-Second Field Summary

**Emergency care.** Call emergency services now for abnormal breathing or responsiveness, confusion, collapse, any seizure, weak pulse, severe pain, persistent vomiting or diarrhea, or loss of balance or vision. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid] Possible serious illness or liver toxicity? Activate rescue, treat and evacuate now. Send for help if calls fail. Never wait for symptoms, tests, identification or a callback. [@aha-redcross-2024-first-aid-full] [@chop-hepatotoxic-mushrooms] [@ontario-amatoxin] Major injury or suspected spinal injury requires immediate rescue. Possible neck, back, hip or pelvic injury? Leave responsive patients breathing normally as found unless unsafe. [@aha-redcross-2024-first-aid-full]

**Airway and seizure.** Unresponsive with absent or abnormal breathing (even gasps)? Start age-appropriate resuscitation on the back. Less alert from illness but breathing normally? Consider side-lying. Watch breathing. [@aha-redcross-2024-first-aid-full] Seizure? Ease them down, turn them onto their side, clear hazards, stay and never restrain. Nothing in the mouth during seizures or reduced alertness. Leave charcoal to clinicians using a protocol. [@aha-redcross-2024-first-aid-full] [@ontario-amatoxin]

**Any possible ingestion.** Rescue first in emergencies. Call poison control now for every possible wild mushroom ingestion, even in well children or with known species (US 1-800-222-1222). [@poisoncontrol-first-aid] [@poisoncontrol-mushroom-warning] Cannot reach poison control? Seek care now if risk is uncertain. Keep trying. [@aha-redcross-2024-first-aid-full] [@ontario-amatoxin] [@poisoncontrol-mushroom-warning] Never induce vomiting. [@poisoncontrol-first-aid]

**Liver risk after foraging (Philadelphia).** Evaluate and treat if vomiting starts >5 hours after ingestion, significant vomiting and diarrhea persist or worsen past 5 hours, labs show hepatitis or identification suggests a liver toxin. [@chop-hepatotoxic-mushrooms]

**Amatoxin risk.** Ontario flags gastrointestinal symptoms starting >6 hours after ingestion, elevated liver enzymes or a description, photo or specimen suggesting or confirming amatoxin exposure. [@ontario-amatoxin] Symptoms may ease as liver enzymes rise. [@sfdph-amatoxin-advisory-2026] Possible death cap or other amatoxin? Refer now for observation at a health facility and consult the on-call toxicologist even if the patient feels well. [@ontario-amatoxin]

**During evacuation.** Suspected liver toxicity? Trained clinicians should promptly restore volume intravenously and correct electrolyte deficits and hypoglycemia under age-specific protocols. [@chop-hepatotoxic-mushrooms] [@aha-redcross-2024-first-aid-full] Recheck alertness, breathing, pulse, urine output and, if equipped, glucose. Request advanced help for deterioration or missing support. [@aha-redcross-2024-first-aid-full] [@chop-hepatotoxic-mushrooms] [@merck-mushroom-syndromes] Suspect low glucose (shaking or sweating)? If fully alert and swallowing safely, encourage oral glucose now. Without tablets or gel, consider simple sugars such as juice. [@aha-redcross-2024-first-aid-full] Reduced alertness or unsafe swallow? Activate rescue now, support the airway and give no oral glucose or fluids. [@aha-redcross-2024-first-aid-full] Activate rescue if no improvement within 10 minutes of oral glucose. Never wait with danger signs. [@aha-redcross-2024-first-aid-full]

**Destination.** San Francisco advises monitored admission for suspected amatoxin poisoning and prompt transplant center transfer for suspected acute liver failure. [@sfdph-amatoxin-advisory-2026] For impaired hepatic synthesis, Philadelphia advises care by an experienced hepatologist at a liver transplant center, even in an alert patient with liver-related coagulopathy. [@chop-hepatotoxic-mushrooms] Direct transfer unsafe or unavailable? Stabilize at a reachable facility while arranging onward transfer. [@aha-redcross-2024-first-aid-full] [@chop-hepatotoxic-mushrooms] [@sfdph-amatoxin-advisory-2026]

**After apparent recovery.** Seek urgent reassessment for recurrent vomiting or diarrhea, scant urine, flank pain, muscle pain or weakness even days to weeks later. Emergency signs require rescue now. [@merck-mushroom-syndromes] [@aha-redcross-2024-first-aid-full] [@sfdph-amatoxin-advisory-2026]

## First minutes at the scene

Check for hazards, then assess responsiveness, breathing and injuries. Activate emergency services immediately for any abnormal responsiveness or breathing, major injury or potentially serious illness or injury. [@aha-redcross-2024-first-aid-full] A diner who wakes only to repeated prompting needs rescue even if the answers are correct. A weak pulse, pallor, severe pain, persistent vomiting or diarrhea and loss of balance or vision are also danger signs.

For poisoning, the National Capital Poison Center calls for immediate emergency help after collapse, any seizure, trouble breathing or inability to awaken. [@poisoncontrol-first-aid] This includes a brief seizure in someone with known epilepsy. Start lifesaving care as you activate rescue. If possible, have a companion call poison control at the same time. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid] [@poisoncontrol-mushroom-warning]

### Protect the airway

- **Unresponsive with absent or abnormal breathing, including gasping.** Place the patient on their back and follow the adult or pediatric cardiopulmonary resuscitation algorithm, including rescue breathing as indicated. A companion can follow dispatcher instructions. [@aha-redcross-2024-first-aid-full]
- **Seizure.** Help the person to the ground, turn them onto their side, clear hazards and stay. Do not restrain them or put anything in the mouth during the seizure or while responsiveness remains reduced afterward. [@aha-redcross-2024-first-aid-full] Recheck breathing as movements stop. A trained clinician should begin seizure care under the service protocol and check glucose if equipped. [@poisoncontrol-first-aid] [@merck-mushroom-syndromes]
- **Less alert from illness but breathing normally.** Consider the side-lying recovery position to help secretions drain. Watch breathing closely because this position can delay recognition of arrest. If the patient becomes unresponsive with absent or abnormal breathing, start resuscitation on the back. [@aha-redcross-2024-first-aid-full]

**After a fall.** For suspected spinal injury, call emergency services immediately and keep the patient as still as possible unless safety requires movement. The general first aid guidance discourages routine use of rigid collars and long spine boards. [@aha-redcross-2024-first-aid-full] Leave a responsive patient breathing normally as found if neck, back, hip or pelvic injury is possible. Move them from danger if safe for the rescuer. If resuscitation becomes necessary, place them on their back.

**Shock or breathlessness.** Let an alert, breathless patient choose the easiest position for breathing. In shock with normal alertness, lying flat is reasonable. If breathing is normal, consider side-lying for shock with active vomiting, diminished alertness or inability to observe continuously. [@aha-redcross-2024-first-aid-full]

**Field example.** An isolated forearm injury need not prevent side positioning in a vomiting patient in shock who breathes normally. Reassess breathing after any move. [@aha-redcross-2024-first-aid-full]

### When rescue is distant

The 2024 American Heart Association and American Red Cross first aid guideline assumes ready access to emergency services. Advanced training and local protocols take precedence over general first aid advice. Remote care may require adaptation. [@aha-redcross-2024-first-aid-full] The field examples in this chapter apply those principles to delayed rescue.

Stay with the patient if safe. Use speakerphone or have someone else call. A lone rescuer may need to address immediate threats to airway, breathing or circulation before leaving briefly to summon help. [@aha-redcross-2024-first-aid-full] Protect the patient from heat and cold. Tell rescuers how long transport may take and what support is missing.

Where phone coverage fails, a companion might relay a radio message or go for help. [@aha-redcross-2024-first-aid-full] If risk remains uncertain and poison control is unreachable, seek medical care now and keep trying en route. For potentially serious illness or suspected liver toxicity, start treatment and evacuation as you summon help. This includes a well child who may have eaten a death cap. [@aha-redcross-2024-first-aid-full] [@ontario-amatoxin] [@poisoncontrol-mushroom-warning] [@chop-hepatotoxic-mushrooms] Never wait for identification, test results or a callback.

## Find everyone exposed

In February 2026 the San Francisco Department of Public Health urged clinicians to ask about mushroom ingestion with acute gastrointestinal illness or abnormal liver enzymes and to contact California Poison Control immediately for suspected cases. [@sfdph-amatoxin-advisory-2026] Ask directly, “Did anyone eat wild mushrooms, even in a dish prepared by someone else?” A recent snack can distract from an earlier shared meal.

Record each diner’s age, amount and time eaten, symptom onset and course. Trace each dish separately, including mushrooms picked by others. [@poisoncontrol-first-aid] [@chop-hepatotoxic-mushrooms] [@cdc-amanita-mmwr-2026] Obtain immediate poison advice for each possible ingestion, including for anyone who has left camp. Use language assistance when needed while respecting privacy. [@poisoncontrol-mushroom-warning] [@aha-redcross-2024-first-aid-full]

**A child beside a mushroom patch.** Holding a mushroom does not establish ingestion. Use age-appropriate techniques and equipment. Involve a caregiver when possible. Infants require specialized handling and infant resuscitation techniques when indicated. [@aha-redcross-2024-first-aid-full] Ask the caregiver what they saw, what might be missing and whether the child responds and behaves as usual. If ingestion is possible, call poison control now, even if the amount is unknown and no photograph is available. Never induce vomiting. [@poisoncontrol-mushroom-warning] [@poisoncontrol-first-aid]

### Identification can change disposition

Death cap (*Amanita phalloides*) and western destroying angel (*Amanita ocreata*) are amatoxin hazards. Some *Galerina* and *Lepiota* species also contain amatoxins. [@ontario-amatoxin] [@cdc-amanita-mmwr-2026] A possible death cap in the meal is enough to act before symptoms develop. The Ontario Poison Centre calls for consultation with its on-call toxicologist for every suspected amatoxin ingestion and observation at a health care facility even if charcoal cannot be given. Toxicology staff should speak directly with the attending physician. [@ontario-amatoxin]

The National Capital Poison Center advises an immediate call even if the mushroom has been identified. For a stable patient, webPOISONCONTROL is an additional option only when a reliable expert has already established both genus and species beyond doubt. [@poisoncontrol-mushroom-warning] [@poisoncontrol-first-aid] The center can enlist a mycologist, a specialist in fungi. A genus alone, an app result or a confident amateur’s opinion cannot establish safety. Identifying one specimen leaves the rest of a mixed collection in question.

Follow the consulting center’s collection instructions without delaying care.

- **Philadelphia.** Treatment can start without a specimen. If available, photograph it from above, below and the side, record collection date, locality and habitat, and freeze it in a paper bag for possible inspection. [@chop-hepatotoxic-mushrooms]
- **Ontario.** Collect the whole mushroom including stalk and base when possible. Place it in a paper bag inside a protective container that is not airtight. Refrigeration is acceptable. Include the stem, both cap surfaces and, if possible, a scale in photos. [@ontario-amatoxin]

## Read the clock from ingestion

**Suspected liver toxicity.** The Children’s Hospital of Philadelphia (CHOP) Poison Control Center advises evaluation and treatment for suspected liver toxicity if new vomiting starts more than five hours after eating foraged mushrooms or significant vomiting and diarrhea persist or worsen beyond that point. Laboratory evidence of hepatitis or identification suggesting a hepatotoxic mushroom independently warrants the same care. [@chop-hepatotoxic-mushrooms]

**Possible amatoxin exposure.** Ontario flags gastrointestinal symptoms starting >6 hours after ingestion, elevated liver enzymes or a description, photo or specimen suggesting or confirming amatoxin exposure. [@ontario-amatoxin] Even delayed nausea or cramps alone can raise suspicion. Evidence of a different liver toxin does not establish amatoxin exposure.

### Two timing traps

**Persistence versus onset.** Consider two diners with early symptoms. One has mild cramps that continue past five hours. The other has significant vomiting and diarrhea that persist beyond that point. Both need immediate poison advice. Only the second meets Philadelphia’s persistence criterion and needs treatment on that basis. Severe pain or persistent losses warrant emergency care at any hour. [@chop-hepatotoxic-mushrooms] [@poisoncontrol-mushroom-warning] [@aha-redcross-2024-first-aid-full]

**At the boundary.** First vomiting at exactly 5 hours after ingestion falls outside Philadelphia’s onset criterion. At exactly 6 hours it warrants evaluation and treatment under that guide, although Ontario’s timing clue requires onset later than 6 hours. [@chop-hepatotoxic-mushrooms] [@ontario-amatoxin] Check the other triggers immediately. If identification suggests a liver toxin, treat either patient now.

### Improvement can conceal organ injury

After intestinal absorption, amatoxins enter hepatocytes and disrupt protein synthesis, causing cell death. Abdominal pain, vomiting and watery diarrhea can precede any laboratory sign of liver injury. [@cdc-amanita-mmwr-2026] [@sfdph-amatoxin-advisory-2026]

- Ontario describes typical gastrointestinal onset at 6–12 hours and hepatotoxicity at 24–96 hours after ingestion, sometimes with renal injury. [@ontario-amatoxin]
- San Francisco describes vomiting, severe cramps and watery diarrhea starting 6–24 hours after ingestion. Symptoms can ease at 18–36 hours as liver enzymes rise. Convulsions can accompany advanced injury. [@sfdph-amatoxin-advisory-2026]
- The US Centers for Disease Control and Prevention (CDC) describe liver injury, coagulopathy and acute kidney injury at 12–36 hours after ingestion. Liver function can worsen at 2–6 days, sometimes progressing to liver and kidney failure. [@cdc-amanita-mmwr-2026]

These clinical descriptions overlap. Neither early normal tests nor improvement after fluids excludes later organ injury. Continue monitored evaluation and pass on the original symptoms and meal history even when losses have stopped. [@ontario-amatoxin] [@sfdph-amatoxin-advisory-2026]

### The northern California outbreak

The May 2026 report counted 39 cases of suspected amatoxin poisoning in northern California, with 32 recoveries without transplant, 3 liver transplants and 4 deaths. Inclusion required hospitalization within a week of known or likely wild mushroom ingestion and liver injury consistent with amatoxin poisoning. Milder cases were probably underreported. [@cdc-amanita-mmwr-2026] Those counts cannot predict an individual forager’s risk.

Children and adults who ate western destroying angels developed abdominal pain, nausea, vomiting and diarrhea 8–12 hours after the meal. [@cdc-amanita-mmwr-2026] Other cases illustrate why every diner needs assessment and why the meal history matters at discharge.

In one family, a toddler recovered despite severe liver injury and coagulopathy, while an adult required transplantation. In another, relatives who ate smaller portions than the diner who died still developed liver injury. A different patient, discharged with a diagnosis of gastroenteritis, returned the next day and later died. [@cdc-amanita-mmwr-2026]

## Treatment during evacuation

### Replace losses and monitor perfusion

Begin resuscitation for severe losses within your training and continue during transport. Follow alertness, breathing, pulse, fluid losses and urine output. Check glucose if equipped. Escalate deterioration immediately. [@chop-hepatotoxic-mushrooms] [@aha-redcross-2024-first-aid-full] [@merck-mushroom-syndromes] Without monitors, repeat the examination and record changes. Request an equipped team en route if access or monitoring is inadequate. A companion can watch breathing and report changes while the clinician manages replacement.

**Restore circulation.** For suspected hepatotoxic ingestion, CHOP advises prompt intravenous (IV) boluses of 0.9% saline to restore circulating volume. Correct hypoglycemia and electrolyte deficits. Adjust ongoing IV fluid to promote brisk urine output while maintaining normal serum sodium. [@chop-hepatotoxic-mushrooms]

San Francisco calls for aggressive fluid resuscitation and electrolyte replacement in suspected amatoxin poisoning. [@sfdph-amatoxin-advisory-2026] Ontario specifies early, aggressive volume resuscitation for suspected amatoxin ingestion (3–6 L in an adult), then ongoing IV fluid targeting urine output of 2–3 mL/kg/hour. [@ontario-amatoxin] For a child, follow the service’s pediatric resuscitation protocol. The adult volume does not apply. [@aha-redcross-2024-first-aid-full]

**Response to fluids.** Reassess perfusion, breathing and losses after each intervention. Ongoing diarrhea may require further replacement. Scant urine despite restored perfusion warrants urgent evaluation for kidney injury. [@chop-hepatotoxic-mushrooms] [@ontario-amatoxin] [@aha-redcross-2024-first-aid-full] [@cdc-amanita-mmwr-2026] Review further fluid with the receiving physician if output remains low. The urine target alone cannot determine the next bolus.

**Vomiting.** CHOP lists ondansetron as an option for vomiting in patients without risk factors for a prolonged QT interval. [@chop-hepatotoxic-mushrooms] Use age-specific prescribing guidance. If the risk is present or unclear, continue fluid and electrolyte care and ask the treating physician about antiemetic choice.

### Recognize and treat low glucose

Monitor closely for hypoglycemia in suspected death-cap poisoning, even while replacing fluid and electrolyte losses. [@merck-mushroom-syndromes] Sweating, shaking, confusion or slurred speech can signal hypoglycemia. [@aha-redcross-2024-first-aid-full] Act on suspicion even without a meter. Reassess symptoms and check glucose when possible, including after apparent recovery. [@merck-mushroom-syndromes] [@aha-redcross-2024-first-aid-full]

**Safe swallow.** For suspected hypoglycemia in a fully alert patient who can swallow safely, encourage oral glucose immediately. Tablets are preferred when available. Gel is an option. If neither is available, simple dietary sugars such as apple juice are reasonable. [@aha-redcross-2024-first-aid-full]

**Field example.** A companion can offer oral glucose to a fully alert child who swallows safely while another rescuer seeks advice. Tell the dispatcher or poison center what is available and ask about the amount. Start first aid even if there is no chart or phone signal. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid] [@poisoncontrol-mushroom-warning] Clinicians with an applicable service protocol should follow it. Check the grams per tablet or serving.

**Oral quantities.** The 2024 guideline describes rapid correction with at least 20 g of oral glucose or its equivalent in food. Table 8 lists portions containing at least 15 g of simple sugars, such as 1 tablespoon of table sugar. These portions do not necessarily supply 20 g of glucose. Neither passage gives an age-specific pediatric dose. [@aha-redcross-2024-first-aid-full]

**Reassess after treatment.** Activate emergency services for failure to improve within 10 minutes of oral glucose. A seizure or inability to swallow requires immediate activation. Never give oral glucose to someone who is not awake or cannot swallow. [@aha-redcross-2024-first-aid-full] If symptoms recur, reassess the airway and glucose and escalate care.

**Deterioration.** New confusion or drowsiness requires immediate rescue even moments after treatment. Stop oral treatment as soon as alertness falls or swallowing becomes unsafe. Support the airway and withhold oral fluids and medicines, including glucose gel and tablets. [@aha-redcross-2024-first-aid-full]

**Advanced care.** Intravenous dextrose can be lifesaving for a hypoglycemic patient who cannot swallow. [@aha-redcross-2024-first-aid-full] Trained clinicians with IV access should follow their service’s pediatric or adult dextrose protocol and reassess glucose and responsiveness. Without access, request an equipped team en route. [@aha-redcross-2024-first-aid-full] [@chop-hepatotoxic-mushrooms] [@merck-mushroom-syndromes]

If a treatment protocol requires fasting, alert the treating clinician immediately to suspected hypoglycemia. Arrange prompt IV correction and monitoring while the clinician and toxicologist address the restriction. [@chop-hepatotoxic-mushrooms] [@ontario-amatoxin] [@aha-redcross-2024-first-aid-full]

### Sublingual sugar in children

For an awake child unwilling or unable to swallow glucose, the 2024 first aid guideline says a slurry of granulated sugar and water under the tongue may be reasonable. [@aha-redcross-2024-first-aid-full] Never force swallowing. Inability to swallow still requires immediate emergency activation. If airway protection is uncertain, defer the slurry and support the airway. Put nothing in the mouth during a seizure or while responsiveness is reduced. [@aha-redcross-2024-first-aid-full]

The supporting text describes this sublingual method with about 1 teaspoon of granulated sugar for responsive children unwilling to swallow. It gives no repeat schedule. [@aha-redcross-2024-first-aid-full]

## Monitor for organ failure and arrange transfer

With possible liver injury, reassess immediately and plan transfer if coagulation worsens, urine output falls or mental status changes. Continue stabilization. [@chop-hepatotoxic-mushrooms] [@sfdph-amatoxin-advisory-2026] [@cdc-amanita-mmwr-2026] [@aha-redcross-2024-first-aid-full] Any change from normal responsiveness in the field requires immediate emergency activation. [@aha-redcross-2024-first-aid-full]

**Two alert patients after apparent recovery.** Under San Francisco’s advisory, a stable patient with suspected amatoxin poisoning and intact liver function still needs monitored admission. [@sfdph-amatoxin-advisory-2026] A second patient feels equally well, but a rising international normalized ratio (INR) now suggests failing hepatic synthesis. For impaired hepatic synthesis, Philadelphia advises care by an experienced hepatologist at a liver transplant center, even in an alert patient with liver-related coagulopathy. [@chop-hepatotoxic-mushrooms] If that capability is missing, arrange transfer now.

**Acute liver failure.** Start transfer to a liver transplant center immediately if acute liver failure is suspected. Stabilize in parallel. Do not wait for a response to fluids, drug delivery or further decline in consciousness. [@sfdph-amatoxin-advisory-2026] [@chop-hepatotoxic-mushrooms] [@aha-redcross-2024-first-aid-full]

**Remote transport.** When direct transfer is unsafe or unavailable, arrange stabilization at a reachable facility while the rescue service and receiving team coordinate onward transfer. [@aha-redcross-2024-first-aid-full] [@chop-hepatotoxic-mushrooms] [@sfdph-amatoxin-advisory-2026] Continue monitoring and treatment on each leg.

**Handoff.** For suspected amatoxin poisoning, ask the hospital toxicologist and pharmacist immediately about eligibility for IV silibinin, supply and access procedures. Continue resuscitation and transfer while they check. [@chop-hepatotoxic-mushrooms] [@cdc-amanita-mmwr-2026] [@sfdph-amatoxin-advisory-2026]

Give meal and symptom times, co-diners, identification uncertainty, treatments and response, serial examinations and laboratory trends. Agree who will repeat tests and arrange the next leg. [@ontario-amatoxin] [@chop-hepatotoxic-mushrooms]

### At the receiving facility

In May 2026 the CDC described specialized urine testing and a commercially available point-of-care test, but no US-approved clinical test to confirm amatoxin ingestion. [@cdc-amanita-mmwr-2026] Begin treatment and indicated transfers on clinical suspicion. [@ontario-amatoxin] [@chop-hepatotoxic-mushrooms]

**Initial tests for suspected hepatotoxic ingestion.** When placing an IV, obtain a basic metabolic panel, liver and pancreatic enzymes, albumin, complete blood count, urinalysis, prothrombin time, partial thromboplastin time and INR. Add ammonia for depressed consciousness and consider lactate. Repeat chemistries and coagulation studies regularly. [@chop-hepatotoxic-mushrooms]

**Follow the trend.** In one adult in the western destroying angel cluster, both aminotransferases were initially normal. Both later rose sharply and the peak INR was markedly elevated. [@cdc-amanita-mmwr-2026] Through apparent recovery, keep following glucose, creatinine, aminotransferases and INR. The receiving physician and toxicologist set testing intervals according to the course and any treatment-specific schedule. [@chop-hepatotoxic-mushrooms] [@merck-mushroom-syndromes] [@sfdph-amatoxin-advisory-2026]

## Other patterns that change care

For most mushroom poisonings, give supportive care guided by symptoms while identification proceeds. [@merck-mushroom-syndromes] If poison control judges the exposure low risk, follow the individual plan and report changes. [@poisoncontrol-mushroom-warning] Early symptoms generally carry less risk, but *Amanita smithiana* can cause early vomiting and later renal failure. [@merck-mushroom-syndromes]

### Early cramps or hallucinations

Early cramps and diarrhea can reflect irritant gastroenteritis, as with *Chlorophyllum molybdites*. Psilocybin can cause hallucinations within 15–30 minutes, often with tachycardia and hypertension. Some children develop extreme fever. [@merck-mushroom-syndromes] Activate rescue for abnormal responsiveness, dangerous behavior, extreme fever or difficulty breathing. [@aha-redcross-2024-first-aid-full]

### Muscarinic poisoning

Some *Inocybe* and *Clitocybe* species can cause sweating, small pupils, copious bronchial secretions, wheezing, bradycardia and cramps. Muscarinic symptoms are often mild, usually beginning within 30 minutes and resolving within 12 hours. [@merck-mushroom-syndromes] For wheezing, a threatened airway or circulatory compromise, activate rescue immediately and support breathing and circulation. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full]

Merck lists atropine as an option for severe muscarinic symptoms. Wheezing and bradycardia are examples. [@merck-mushroom-syndromes]

**Field comparison.** A diner with mild cramps after an unidentified mushroom needs poison advice. Those symptoms alone do not establish severe muscarinic poisoning. A second diner has severe cramps after a confirmed muscarinic exposure. Activate rescue for severe pain. The clinician and toxicologist should weigh atropine even if cramping is the only manifestation. [@merck-mushroom-syndromes] [@aha-redcross-2024-first-aid-full] [@poisoncontrol-mushroom-warning]

**Treatment in transit.** For severe muscarinic toxicity, an equipped clinician may use the service’s adult or pediatric atropine protocol while seeking poison advice. Reassess breathing, secretions and circulation. If symptoms persist, escalate support and review the diagnosis and further dosing with toxicology. [@merck-mushroom-syndromes] [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full] Merck gives no atropine dose.

If atropine or a dosing protocol is unavailable, maintain emergency support and arrange urgent access to equipped care while contacting medical control. [@aha-redcross-2024-first-aid-full] [@merck-mushroom-syndromes]

### Gastrointestinal and neurologic toxicity from *Gyromitra*

With *Gyromitra*, hypoglycemia can accompany or closely follow gastroenteritis. Monitor glucose closely. Seizures can occur and hepatorenal syndrome may develop days later. Merck includes repeated charcoal as an option in initial care. [@merck-mushroom-syndromes] Use the low-glucose precautions above.

Assess airway safety and contraindications before considering charcoal. Discuss tolerance, dose and timing with toxicology. Merck gives no charcoal regimen for this exposure. The amatoxin schedules below address a different toxin. [@aha-redcross-2024-first-aid-full] [@merck-mushroom-syndromes]

**Pyridoxine.** Neurologic toxicity warrants pyridoxine even without a witnessed seizure. Gastroenteritis alone does not meet that indication. If the patient seizes, activate rescue and start airway and seizure care while arranging the infusion. [@merck-mushroom-syndromes] [@poisoncontrol-first-aid]

For *Gyromitra* neurologic toxicity, Merck specifies pyridoxine 70 mg/kg by slow IV infusion over 4–6 hours, with a maximum of 5 g per day. [@merck-mushroom-syndromes] Merck gives no repeat schedule.

An equipped clinician should start indicated pyridoxine promptly under the service protocol while seeking toxicology and pharmacy advice on dosing and preparation, particularly for a child. [@poisoncontrol-first-aid] [@aha-redcross-2024-first-aid-full] [@merck-mushroom-syndromes] Count all pyridoxine already given toward the daily maximum, including doses before transfer. If symptoms persist, maintain emergency support while the clinician and toxicologist reassess the diagnosis and further treatment. [@aha-redcross-2024-first-aid-full] [@merck-mushroom-syndromes]

If the drug or infusion equipment is unavailable, continue emergency care and arrange urgent access through the receiving team. [@merck-mushroom-syndromes] [@aha-redcross-2024-first-aid-full]

## Decisions for the receiving clinician and toxicologist

CHOP’s November 2016 guide draws on preclinical studies, observations and expert opinion. It leaves decisions to the treating clinician and does not establish a standard of care. [@chop-hepatotoxic-mushrooms] The May 2026 CDC report described no standardized regimen or US-approved therapy for amatoxin poisoning. N-acetylcysteine and high-dose penicillin G were used off-label. Evidence for N-acetylcysteine was inconclusive. All patients received IV fluids and electrolytes. Other treatments varied and often overlapped. [@cdc-amanita-mmwr-2026] The outbreak report cannot establish comparative benefit or identify a first-line antidote. Continue supportive care and transfer while exploring options. [@merck-mushroom-syndromes] [@sfdph-amatoxin-advisory-2026]

### Activated charcoal

**Airway safety.** If swallowing is unsafe or alertness falls, support the airway and defer oral charcoal. Before any dose, assess airway protection, contraindications, tolerance and the proposed route under the local decontamination protocol. [@ontario-amatoxin] [@aha-redcross-2024-first-aid-full] The poison center guides do not list all contraindications. Consider aspiration risk even with nasogastric access.

**A single dose to limit absorption.** Ontario advises considering a single dose of activated charcoal for all suspected amatoxin ingestions within 12 hours of ingestion if there are no contraindications. If selected, give 1 g/kg for children or 25 g for adults by mouth or nasogastric tube only as tolerated. These doses are already half the center’s usual amounts because the mass of toxin is small despite its potency. [@ontario-amatoxin]

At exactly 12 hours, assess eligibility now. Ontario does not further define that endpoint. Beyond the window the protocol neither recommends nor prohibits a single dose. Give the toxicologist the range of plausible ingestion times. The treating clinician and toxicologist decide whether to give charcoal while observation and supportive care continue.

**Established vomiting and diarrhea.** CHOP sees little role for further initial decontamination once significant vomiting and diarrhea are established. Discuss early presentations with a clinical toxicologist. [@chop-hepatotoxic-mushrooms] A patient with substantial losses may still fall within Ontario’s window. Weigh tolerance, contraindications and likely benefit with toxicology under the applicable protocol. Continue replacing losses.

**While awaiting advice.** Start consultation promptly. An equipped clinician can follow an established protocol while awaiting advice. If eligibility, dose or route is uncertain, defer charcoal while supporting the airway, replacing losses and arranging transfer. [@ontario-amatoxin] [@chop-hepatotoxic-mushrooms] [@aha-redcross-2024-first-aid-full] Never improvise a dose or route in camp.

**Fasting and repeat doses.** Ontario advises fasting after single-dose charcoal until liver enzymes normalize, with the on-call toxicologist involved in resuming intake. Repeated charcoal may be considered without contraindications, though gastrointestinal illness often limits tolerance. [@ontario-amatoxin] Ask the on-call toxicologist when to resume intake if enzymes have remained normal. Recheck airway protection, contraindications and tolerance before each further dose.

To interrupt recirculation of amatoxins in bile, CHOP suggests considering repeated activated charcoal if tolerated. Its regimen is 0.5 g/kg per dose up to 10 g by mouth or nasogastric tube every 4 hours. If also using oral silymarin, give it midway between charcoal doses. [@chop-hepatotoxic-mushrooms] If the patient is fasting, clarify any enteral therapy with the treating clinician and toxicologist before proceeding.

### Silibinin and other proposed therapies

The February 2026 San Francisco advisory asks clinicians to consider IV silibinin (Legalon SIL) within 24 hours for suspected amatoxin poisoning. [@sfdph-amatoxin-advisory-2026] The advisory times the illness from ingestion but gives no separate time origin or exclusion rule for treatment. At the boundary or later, still discuss eligibility with toxicology while care proceeds.

**US access.** According to the May 2026 CDC report, US hospitals did not routinely stock investigational silibinin. Access involved an emergency Investigational New Drug application to the Food and Drug Administration in coordination with the manufacturer. [@cdc-amanita-mmwr-2026] Have the receiving pharmacy verify the process and supply in real time.

**Historical dosing context.** CHOP’s 2016 guide considered early silibinin reasonable and described silibinin dihemisuccinate 5 mg/kg followed by a continuous infusion of 20 mg/kg/day. Its trial access instructions date from that period. The center did not vet the investigator’s separate protocol. [@chop-hepatotoxic-mushrooms] For actual use, the hospital toxicologist and pharmacist must confirm the formulation, initial infusion rate, preparation, monitoring and stopping plan under the applicable access protocol.

**Oral supplements.** CHOP notes that some authorities suggest oral silymarin, a milk thistle supplement, if IV silibinin is unavailable. Quality varies and gastroenteritis can limit tolerance. [@chop-hepatotoxic-mushrooms] A retail supplement cannot be assumed equivalent to the IV product. Continue supportive care while the treating physician and toxicologist consider alternatives.

### Experimental cyclosporine in Ontario

Ontario describes cyclosporine as experimental. Initiation is at the on-call toxicologist’s discretion in consultation with the attending physician. Obtain prior informed consent from the patient or substitute decision-maker. [@ontario-amatoxin]

The experimental protocol calls for fasting even if charcoal was omitted, with resumption in consultation with toxicology once liver enzymes normalize. It requires serial laboratory tests and cyclosporine trough levels just before subsequent doses. Obtain informed consent before collecting study samples. [@ontario-amatoxin] Use the full treatment, monitoring and sampling instructions on pages 3–4 of Ontario’s cyclosporine protocol if this option is selected. Its sampling schedule applies specifically to this treatment.

### N-acetylcysteine

CHOP considers IV N-acetylcysteine reasonable on case-series evidence. It does not routinely recommend high-dose penicillin G or ceftazidime because of weak evidence of benefit and potential toxicity, especially with renal impairment. [@chop-hepatotoxic-mushrooms]

**Off-label treatment.** The treating physician selects the off-label regimen with toxicology advice on duration and recovery endpoints and pharmacy support for weight-based dosing and dilution. [@cdc-amanita-mmwr-2026] [@chop-hepatotoxic-mushrooms] [@acetadote-pi-us] Continue supportive care while the team decides how to dose at extreme weights and when to stop if no liver injury appears.

CHOP’s 2016 example used IV N-acetylcysteine 150 mg/kg over 1 hour, then 12.5 mg/kg/hour for 4 hours, then 6.25 mg/kg/hour until recovery was evident. [@chop-hepatotoxic-mushrooms]

**Labeled indication.** The US indication for ACETADOTE (acetylcysteine injection) is to prevent or reduce liver injury after a potentially hepatotoxic amount of acetaminophen, whether an acute ingestion or repeated supratherapeutic ingestion. It covers adults and children weighing at least 5 kg. Dosing below 5 kg has not been studied. Pediatric use rests on clinical practice, with no adequate controlled pediatric studies. [@acetadote-pi-us]

The acetaminophen dosing tables and stopping rules do not establish a mushroom regimen.

### If the product is ACETADOTE

**Before infusion.** Prior hypersensitivity to acetylcysteine is a contraindication. Dilute ACETADOTE before IV use. Reduce total infusion volume for weight below 40 kg or any need for fluid restriction. Overload can cause hyponatremia, seizures and death. [@acetadote-pi-us] With prior hypersensitivity, withhold the product and discuss alternatives with toxicology while continuing supportive care.

At exactly 40 kg, weight alone does not trigger the volume warning. Fluid restriction still does. The separate weight bands for selecting a bag regimen concern acetaminophen poisoning.

**Dilution.** The label generally favors 0.45% sodium chloride injection. Consider 5% dextrose in water or sterile water for injection if sodium load is a concern. Account for clinical status, comorbidities and institutional protocol. Adjust final osmolarity to a physiologically safe level, generally at least 150 mOsmol/L in children. Consult pharmacy if unsure. [@acetadote-pi-us] The resuscitation saline above is not a labeled diluent. See section 2.3 and Table 1 of the July 2025 US prescribing information, including the pediatric footnote.

**Vial safety.** Use a fresh single-dose vial and inspect the solution for particles and discoloration. Slight pink or purple color after puncture does not itself imply deterioration. Discard any unused portion. Never use a previously opened vial for IV administration. [@acetadote-pi-us]

**Pump or dosing error.** If acetylcysteine overdose is suspected, stop administration immediately and treat according to clinical findings. Call the US Poison Center (1-800-222-1222) for ACETADOTE overdose advice, including whether hemodialysis should be considered. [@acetadote-pi-us] A pump error suggesting excess delivery warrants a new call even if the patient looks well and the poisoning has already been discussed.

Life-threatening complications of overdose include anaphylaxis, cerebral edema and hemolytic uremic syndrome. New mental status changes, abnormal pupils or seizures can signal cerebral edema. [@acetadote-pi-us]

### Reactions during and after infusion

Observe during and after infusion. In asthma, monitor closely from initiation throughout therapy. Isolated flushing and erythema often resolve despite continued infusion. Treat reactions beyond these skin changes as hypersensitivity. For a serious reaction, immediately stop the infusion and begin emergency treatment. [@acetadote-pi-us]

**Anaphylaxis.** Assess new wheezing, hypotension, throat tightness or facial swelling immediately. For anaphylaxis, activate emergency response and promptly give intramuscular epinephrine in the lateral thigh. [@aha-redcross-2024-first-aid-full] Maintain airway and circulatory support. For anaphylaxis that persists, escalate resuscitation and use the service’s age-specific protocol for further epinephrine. [@aha-redcross-2024-first-aid-full] [@acetadote-pi-us]

**Interruption and restart.** For milder hypersensitivity, temporarily interrupt the infusion, give an antihistamine or both according to severity. Consider cautious restart only after treatment for the reaction has begun and acute symptoms have resolved. Discontinue ACETADOTE and consider alternatives if severity increases at any time or if hypersensitivity recurs on restart. [@acetadote-pi-us]

For example, a clinician may choose an antihistamine during continued infusion for stable, mild hives. Intensifying hives require discontinuation even before the reaction becomes severe.

**First aid with an autoinjector.** For anaphylaxis in the field, activate emergency services immediately. Patients should use their epinephrine autoinjector if available, with help if needed. If the initial dose fails and help will take longer than 5–10 minutes to arrive, first aid providers may consider a repeat dose. [@aha-redcross-2024-first-aid-full] The time range describes expected rescue delay. Hospital redosing follows the treating team’s resuscitation protocol.

## Clearance and return precautions

CHOP advises against medical clearance after suspected hepatotoxic ingestion until the patient is asymptomatic and serum aminotransferases are documented normal at 24–36 hours. [@chop-hepatotoxic-mushrooms] Count from ingestion. If several meal times are plausible, the treating physician and toxicologist should settle the testing window while observation continues. Earlier normal results are insufficient. Persistent symptoms at either end of the interval preclude clearance.

The treating clinician and poison center should choose a setting able to observe the patient, repeat tests and escalate care. If those capabilities are lacking, arrange transfer while continuing treatment. [@ontario-amatoxin] [@chop-hepatotoxic-mushrooms] [@sfdph-amatoxin-advisory-2026] For example, a stable patient with a different suspected liver toxin may be observed in a capable facility chosen by the treating team. Suspected amatoxin exposure requires facility referral, with admission under the San Francisco advisory. Never wait out the interval in camp.

**Treatment endpoint.** After liver injury, CHOP advises continuing therapy until both falling aminotransferases and improving hepatic synthesis show clear recovery. [@chop-hepatotoxic-mushrooms] If enzymes fall but liver-related coagulopathy worsens, arrange transplant-center care immediately.

**Relapse.** If vomiting or diarrhea returns after apparent recovery, seek urgent reassessment for liver and kidney injury. [@sfdph-amatoxin-advisory-2026] [@cdc-amanita-mmwr-2026] Persistent losses, collapse, reduced responsiveness or abnormal breathing require emergency services immediately. [@aha-redcross-2024-first-aid-full] [@poisoncontrol-first-aid]

### Kidney injury after apparent recovery

- *Amanita smithiana* can cause vomiting within a few hours despite a usually later gastrointestinal presentation. Renal failure usually develops within 1–2 weeks of ingestion and often requires dialysis. [@merck-mushroom-syndromes]
- After *Cortinarius*, flank pain and reduced urine output may herald renal failure 3–20 days after ingestion. Recovery is often spontaneous, though permanent damage is possible. Merck notes that short-term dialysis may be needed if renal function fails to improve in 3–5 days. [@merck-mushroom-syndromes]

For possible nephrotoxic exposures, arrange renal follow-up with the receiving physician and toxicologist before discharge. New flank pain or reduced urine output warrants urgent reassessment even after normal liver tests. [@chop-hepatotoxic-mushrooms] [@merck-mushroom-syndromes] Specify where and when to repeat renal studies and how the patient will reach care. If follow-up is impractical, settle the observation setting before discharge.

With evolving renal failure, arrange access to renal care and possible dialysis during stabilization. Do not wait for several days of deterioration before referral. The receiving renal team decides whether and when to dialyze. [@merck-mushroom-syndromes] [@aha-redcross-2024-first-aid-full]

### Weakness or neurologic changes after discharge

Fatigue, muscle pain and weakness 24–72 hours after eating *Tricholoma* can signal rhabdomyolysis. Some *Russula* poisonings also injure myocardium, causing hypotension or arrhythmias. [@merck-mushroom-syndromes] Arrange urgent assessment for new weakness, muscle pain, palpitations, dizziness or visual disturbance. Activate rescue immediately for any potentially serious illness. [@aha-redcross-2024-first-aid-full] [@merck-mushroom-syndromes]

Delayed vertigo, ataxia, visual disturbance and somnolence can follow *Hapalopilus rutilans*. *Pleurocybella porrigens* can cause delayed encephalopathy, seizures and respiratory failure. [@merck-mushroom-syndromes] Call emergency services immediately for any abnormal responsiveness, including unusual drowsiness despite correct answers, or for loss of balance or vision. [@aha-redcross-2024-first-aid-full] A seizure, collapse or breathing difficulty still requires immediate rescue. [@poisoncontrol-first-aid] Protect the airway and watch breathing until help arrives.

## Applying the guidance locally

Philadelphia’s November 2016 guide, Ontario’s July 2022 protocol and the February 2026 San Francisco advisory address different settings. Check local guidance and access as care proceeds. [@chop-hepatotoxic-mushrooms] [@ontario-amatoxin] [@sfdph-amatoxin-advisory-2026]

### Prevention across regions

Death caps and western destroying angels can grow in parks as well as woodland. [@cdc-amanita-mmwr-2026] Edible look-alikes in another region can mislead an experienced forager. Supervise children outdoors to prevent ingestion. Eat only mushrooms identified as edible by an expert familiar with the region. Cooking cannot make a poisonous mushroom safe. [@poisoncontrol-mushroom-warning] During the Bay Area alert, San Francisco urged people to avoid picking or eating wild mushrooms altogether, including those gathered by friends or family. [@sfdph-amatoxin-advisory-2026]

Cooking fumes from some poisonous mushrooms can also cause poisoning. Move to fresh air immediately, avoid further exposure and ventilate the area if safe. Call emergency services first for breathing difficulty. Seek poison advice promptly. [@poisoncontrol-mushroom-warning] [@poisoncontrol-first-aid]

## References

- **chop-hepatotoxic-mushrooms** — Children’s Hospital of Philadelphia Poison Control Center, suspected hepatotoxic mushroom ingestion (accessed 2026-12-10)
- **ontario-amatoxin** — Ontario Poison Centre, amatoxin-containing mushrooms protocol (accessed 2026-12-10)
- **sfdph-amatoxin-advisory-2026** — San Francisco Department of Public Health, clinical advisory on mushroom poisoning, 2026 (accessed 2026-12-10)
- **poisoncontrol-mushroom-warning** — National Capital Poison Center, wild mushroom poisoning and identification (accessed 2026-12-10)
- **merck-mushroom-syndromes** — Merck Manual Professional, Mushroom Poisoning (accessed 2026-12-10)
- **poisoncontrol-first-aid** — National Capital Poison Center, First aid for poisonings (accessed 2026-12-10)
- **aha-redcross-2024-first-aid-full** — 2024 American Heart Association and American Red Cross Guidelines for First Aid (accessed 2026-12-10)
- **cdc-amanita-mmwr-2026** — Amanita Species Mushroom Poisonings — Northern California, November 2025–March 2026  | MMWR (accessed 2026-12-15)
- **acetadote-pi-us** — ACETADOTE (acetylcysteine) injection, US prescribing information (accessed 2026-12-15)
