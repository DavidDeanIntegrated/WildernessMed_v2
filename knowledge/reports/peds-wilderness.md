---
id: peds-wilderness
title: Pediatric Wilderness Medicine
domain: populations
created: '2026-12-10'
last_updated: '2026-12-10'
evidence_through: '2026-12-10'
status: draft
sources:
- rcuk-paediatric-life-support-2025
- cdc-yellow-book-infants-children
- cdc-high-altitude-travel-2026
- idsa-infectious-diarrhea-2017-full
- cdc-travel-health-kits-2026
- cdc-traveling-with-children-caregivers
- who-bec-abcde
- idsa-diarrhea-2017-fluid-table
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: First look
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Look first at behavior, breathing and body color. Get immediate medical
        help for signs of critical illness. Assess airway, breathing, circulation,
        disability and exposure and treat threats as found.
      claim_ids:
      - P01
      source_ids:
      - rcuk-paediatric-life-support-2025
      display_source_ids: []
    - text: Ask the caregiver what is different from usual and, in an emergency, for
        the child’s weight. If unknown, use a length-based method, ideally adjusted
        for body habitus.
      claim_ids:
      - P02
      source_ids:
      - rcuk-paediatric-life-support-2025
      display_source_ids: []
    - text: Arrange urgent help for a child who is difficult to rouse, breathing ineffectively
        or poorly perfused. Reassess after intervention. A normal blood pressure can
        accompany compensated shock.
      claim_ids:
      - P03
      source_ids:
      - rcuk-paediatric-life-support-2025
      display_source_ids: []
    - text: Treat life threats as soon as they are recognized within the responder’s
        scope. Activate emergency help early and continue treatment and reassessment
        through transfer.
      claim_ids:
      - P44
      source_ids:
      - rcuk-paediatric-life-support-2025
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E02
    label: Diarrhea requiring medical care
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: CDC advises caregivers to get immediate medical attention for a child
        with diarrhea and any fever, bloody stools or apparent dehydration.
      claim_ids:
      - P23
      source_ids:
      - cdc-traveling-with-children-caregivers
      display_source_ids: []
    - text: Seek medical care for bloody diarrhea, moderate or severe dehydration,
        or vomiting that prevents oral hydration. Severe dehydration is an emergency.
      claim_ids:
      - P05
      source_ids:
      - cdc-yellow-book-infants-children
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Seek medical care for diarrhea with fever above 38.5°C. The clinician
        text is ambiguous at exactly 38.5°C. CDC separately advises caregivers to
        seek immediate care for any fever with diarrhea.
      claim_ids:
      - P26
      - N01
      source_ids:
      - cdc-yellow-book-infants-children
      - cdc-traveling-with-children-caregivers
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E03
    label: Initial rehydration
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: For mild or moderate diarrheal dehydration, use reduced-osmolarity ORS
        first when it can be taken safely and tolerated. Choose isotonic IV fluid
        for ileus. Continue breastfeeding when safe.
      claim_ids:
      - P04
      source_ids:
      - idsa-infectious-diarrhea-2017-full
      display_source_ids: []
    - text: Consider initial NG ORS for moderate dehydration with oral intolerance,
        or for a child with normal mental status too weak or unwilling to drink adequately.
        Enteral delivery must be safe.
      claim_ids:
      - P38
      source_ids:
      - idsa-infectious-diarrhea-2017-full
      display_source_ids: []
    - text: In a child with ketonemia and poor ORS tolerance, initial IV hydration
        may help the child tolerate ORS. Reassess intake and hydration during treatment.
      claim_ids:
      - P43
      source_ids:
      - idsa-infectious-diarrhea-2017-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: In known hyponatremia with edema, the IDSA table’s general assurance about
        oral rehydration does not apply. Seek individualized clinical guidance.
      claim_ids:
      - P34
      source_ids:
      - idsa-diarrhea-2017-fluid-table
      display_source_ids: []
  - id: E04
    label: Severe diarrheal dehydration or hypovolemic shock
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: For severe diarrheal dehydration or hypovolemic shock from diarrheal losses,
        trained clinicians give isotonic IV crystalloid. Activate emergency care.
        An oral trial is unnecessary.
      claim_ids:
      - P15
      source_ids:
      - idsa-infectious-diarrhea-2017-full
      - idsa-diarrhea-2017-fluid-table
      display_source_ids: []
    - text: Severe diarrheal dehydration is an emergency that usually requires fluid
        by intravenous or intraosseous access. Arrange emergency care and use the
        route appropriate to provider training and equipment.
      claim_ids:
      - P30
      source_ids:
      - cdc-yellow-book-infants-children
      display_source_ids: []
    - text: If a child cannot protect the airway, withhold oral fluid and get emergency
        help. Trained clinicians use a safe parenteral route for dehydration. Do not
        try oral fluids in an obtunded child.
      claim_ids:
      - P33
      source_ids:
      - idsa-infectious-diarrhea-2017-full
      display_source_ids: []
    - text: In shock, limit IV access efforts to 5 minutes or 2 attempts. Trained
        clinicians use IO rescue access if IV fails or the chance of successful IV
        access is minimal.
      claim_ids:
      - P35
      - N04
      - N05
      source_ids:
      - rcuk-paediatric-life-support-2025
      display_source_ids: []
    - text: For altered mentation with failed ORS, give isotonic IV fluid within scope.
        Do not try ORS with an unsafe airway. Severe diarrheal dehydration, shock
        from fluid loss or ileus also warrants IV.
      claim_ids:
      - P42
      source_ids:
      - idsa-infectious-diarrhea-2017-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E05
    label: After rehydration
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: After rehydration, resume maintenance fluids. Replace ongoing losses after
        each diarrheal stool or vomiting episode with ORS if the child can drink safely.
        Continue until losses stop.
      claim_ids:
      - P36
      source_ids:
      - idsa-infectious-diarrhea-2017-full
      - idsa-diarrhea-2017-fluid-table
      display_source_ids: []
    - text: After severe dehydration, if the child cannot drink during maintenance,
        IDSA Table 7 lists NG or IV replacement. Choose within clinical scope according
        to gut function and airway safety.
      claim_ids:
      - P37
      source_ids:
      - idsa-diarrhea-2017-fluid-table
      - idsa-infectious-diarrhea-2017-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E06
    label: Illness after ascent
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: After ascent, altered appetite, sleep, play or behavior can signal altitude
        illness in a preverbal child. Prefer gradual ascent.
      claim_ids:
      - P06
      source_ids:
      - cdc-yellow-book-infants-children
      display_source_ids: []
    - text: With uncomplicated AMS, do not ascend to sleep higher. Descend if symptoms
        worsen despite rest or treatment at the same elevation. New neurologic or
        pulmonary findings need separate assessment.
      claim_ids:
      - P14
      source_ids:
      - cdc-high-altitude-travel-2026
      display_source_ids: []
    - text: Suspect HACE after ascent when neurologic function or mental status deteriorates.
        In a remote setting, initiate descent as soon as safely feasible while summoning
        help and supporting vital functions.
      claim_ids:
      - P20
      source_ids:
      - cdc-high-altitude-travel-2026
      display_source_ids: []
    - text: With remote HACE, use available oxygen and dexamethasone during descent
        within scope. If descent is not feasible, give dexamethasone with either oxygen
        or portable hyperbaric treatment, as available.
      claim_ids:
      - P24
      source_ids:
      - cdc-high-altitude-travel-2026
      display_source_ids: []
    - text: When descent for suspected HAPE is indicated but cannot begin immediately,
        use available oxygen or portable hyperbaric treatment while arranging descent.
      claim_ids:
      - P40
      source_ids:
      - cdc-high-altitude-travel-2026
      display_source_ids: []
    - text: In mild HAPE with access to sustained oxygen, CDC says some patients may
        recover at the same elevation with oxygen over 2–4 days and bed rest. An altitude
        clinic or hospital is an example.
      claim_ids:
      - P41
      - N06
      source_ids:
      - cdc-high-altitude-travel-2026
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: After ascent, disproportionate dyspnea, cough or reduced exercise capacity
        can suggest HAPE. In remote terrain, usually begin urgent descent, give available
        oxygen and minimize exertion.
      claim_ids:
      - P39
      source_ids:
      - cdc-high-altitude-travel-2026
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E07
    label: Water supervision
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: When infants and toddlers are near water, keep an adult who can swim within
        arm’s reach. Supervise older swimmers closely without distraction.
      claim_ids:
      - P07
      source_ids:
      - cdc-yellow-book-infants-children
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
---

## 30-Second Field Summary

**First look.** Look first at behavior, breathing and body color. Get immediate medical help for signs of critical illness. Assess airway, breathing, circulation, disability and exposure and treat threats as found. [@rcuk-paediatric-life-support-2025] Ask the caregiver what is different from usual and, in an emergency, for the child’s weight. If unknown, use a length-based method, ideally adjusted for body habitus. [@rcuk-paediatric-life-support-2025] Arrange urgent help for a child who is difficult to rouse, breathing ineffectively or poorly perfused. Reassess after intervention. A normal blood pressure can accompany compensated shock. [@rcuk-paediatric-life-support-2025] Treat life threats as soon as they are recognized within the responder’s scope. Activate emergency help early and continue treatment and reassessment through transfer. [@rcuk-paediatric-life-support-2025]

**Diarrhea requiring medical care.** CDC advises caregivers to get immediate medical attention for a child with diarrhea and any fever, bloody stools or apparent dehydration. [@cdc-traveling-with-children-caregivers] Seek medical care for bloody diarrhea, moderate or severe dehydration, or vomiting that prevents oral hydration. Severe dehydration is an emergency. [@cdc-yellow-book-infants-children] Seek medical care for diarrhea with fever above 38.5°C. The clinician text is ambiguous at exactly 38.5°C. CDC separately advises caregivers to seek immediate care for any fever with diarrhea. [@cdc-yellow-book-infants-children] [@cdc-traveling-with-children-caregivers]

**Initial rehydration.** For mild or moderate diarrheal dehydration, use reduced-osmolarity ORS first when it can be taken safely and tolerated. Choose isotonic IV fluid for ileus. Continue breastfeeding when safe. [@idsa-infectious-diarrhea-2017-full] In known hyponatremia with edema, the IDSA table’s general assurance about oral rehydration does not apply. Seek individualized clinical guidance. [@idsa-diarrhea-2017-fluid-table] Consider initial NG ORS for moderate dehydration with oral intolerance, or for a child with normal mental status too weak or unwilling to drink adequately. Enteral delivery must be safe. [@idsa-infectious-diarrhea-2017-full] In a child with ketonemia and poor ORS tolerance, initial IV hydration may help the child tolerate ORS. Reassess intake and hydration during treatment. [@idsa-infectious-diarrhea-2017-full]

**Severe diarrheal dehydration or hypovolemic shock.** For severe diarrheal dehydration or hypovolemic shock from diarrheal losses, trained clinicians give isotonic IV crystalloid. Activate emergency care. An oral trial is unnecessary. [@idsa-infectious-diarrhea-2017-full] [@idsa-diarrhea-2017-fluid-table] Severe diarrheal dehydration is an emergency that usually requires fluid by intravenous or intraosseous access. Arrange emergency care and use the route appropriate to provider training and equipment. [@cdc-yellow-book-infants-children] If a child cannot protect the airway, withhold oral fluid and get emergency help. Trained clinicians use a safe parenteral route for dehydration. Do not try oral fluids in an obtunded child. [@idsa-infectious-diarrhea-2017-full] In shock, limit IV access efforts to 5 minutes or 2 attempts. Trained clinicians use IO rescue access if IV fails or the chance of successful IV access is minimal. [@rcuk-paediatric-life-support-2025] For altered mentation with failed ORS, give isotonic IV fluid within scope. Do not try ORS with an unsafe airway. Severe diarrheal dehydration, shock from fluid loss or ileus also warrants IV. [@idsa-infectious-diarrhea-2017-full]

**After rehydration.** After rehydration, resume maintenance fluids. Replace ongoing losses after each diarrheal stool or vomiting episode with ORS if the child can drink safely. Continue until losses stop. [@idsa-infectious-diarrhea-2017-full] [@idsa-diarrhea-2017-fluid-table] After severe dehydration, if the child cannot drink during maintenance, IDSA Table 7 lists NG or IV replacement. Choose within clinical scope according to gut function and airway safety. [@idsa-diarrhea-2017-fluid-table] [@idsa-infectious-diarrhea-2017-full]

**Illness after ascent.** After ascent, altered appetite, sleep, play or behavior can signal altitude illness in a preverbal child. Prefer gradual ascent. [@cdc-yellow-book-infants-children] With uncomplicated AMS, do not ascend to sleep higher. Descend if symptoms worsen despite rest or treatment at the same elevation. New neurologic or pulmonary findings need separate assessment. [@cdc-high-altitude-travel-2026] Suspect HACE after ascent when neurologic function or mental status deteriorates. In a remote setting, initiate descent as soon as safely feasible while summoning help and supporting vital functions. [@cdc-high-altitude-travel-2026] With remote HACE, use available oxygen and dexamethasone during descent within scope. If descent is not feasible, give dexamethasone with either oxygen or portable hyperbaric treatment, as available. [@cdc-high-altitude-travel-2026] After ascent, disproportionate dyspnea, cough or reduced exercise capacity can suggest HAPE. In remote terrain, usually begin urgent descent, give available oxygen and minimize exertion. [@cdc-high-altitude-travel-2026] When descent for suspected HAPE is indicated but cannot begin immediately, use available oxygen or portable hyperbaric treatment while arranging descent. [@cdc-high-altitude-travel-2026] In mild HAPE with access to sustained oxygen, CDC says some patients may recover at the same elevation with oxygen over 2–4 days and bed rest. An altitude clinic or hospital is an example. [@cdc-high-altitude-travel-2026]

**Water supervision.** When infants and toddlers are near water, keep an adult who can swim within arm’s reach. Supervise older swimmers closely without distraction. [@cdc-yellow-book-infants-children]

## Age changes how illness announces itself

A school-age child may describe headache, nausea and dizziness. A toddler may stop playing, refuse food or become inconsolable. Ask a caregiver how the child ordinarily interacts, walks, eats, sleeps and urinates, then ask what changed and when. Keep the child close to a familiar adult when circumstances permit. Observe spontaneous movement, posture, attention and breathing before a frightening examination alters them. An infant quiet in a carrier can be comfortable, exhausted or losing respiratory reserve. The context and serial observations decide which explanation fits. [@rcuk-paediatric-life-support-2025] [@cdc-yellow-book-infants-children]

Build the plan around the youngest or most dependent traveler. Ask who can carry the child when walking is no longer possible, how the family will obtain safe water and food, and how care will continue if the primary caregiver becomes ill. Families may find a recent weight useful for trip planning. The weight used for an emergency medication must be established for that patient and drug. Before departure review routine immunizations, including catch-up needs, and assess itinerary-specific vaccine indications with the child’s clinician. [@cdc-yellow-book-infants-children] Review chronic conditions and known emergency plans. Pack usual and prescribed emergency medicines for the child’s condition and suitable delivery supplies. [@cdc-travel-health-kits-2026] For children with specific chronic conditions, have an emergency plan for sudden deterioration. Ensure caregivers know the plan and have training in initial lifesaving procedures. [@rcuk-paediatric-life-support-2025] A camp medication box stocked for adults may have neither the needed concentration nor a way to measure it. [@cdc-yellow-book-infants-children] [@cdc-travel-health-kits-2026] [@rcuk-paediatric-life-support-2025]

## Recognize failing compensation before transport starts

The Resuscitation Council UK early-recognition approach asks about behavior, breathing and body color. Check distress, flaring, retractions, grunting, respiratory effort and air movement. In children with darker skin, the palms, soles and mucous membranes can help identify pallor or cyanosis. An unusually agitated child can be critically ill. An ill child who becomes quiet with decreasing chest movement and reduced responsiveness may be tiring. Look at respiratory rate and effort together. A falling rate with minimal air entry is different from a comfortable child whose breathing normalizes after treatment. [@rcuk-paediatric-life-support-2025]

For a child who appears seriously ill or injured, call for help and start a structured assessment immediately. A trained clinician supports airway patency, effective oxygenation and ventilation, and perfusion within their scope. For a critically ill or severely injured child, check blood glucose during assessment of disability when measurement is available. [@rcuk-paediatric-life-support-2025] Assess neurologic status, look for injury or illness while limiting exposure, and repeat the examination after each intervention. In compensated shock, tachycardia, weak peripheral pulses and poor peripheral perfusion can coexist with a normal blood pressure. Time, transport and access to rescue all matter. Waiting for hypotension before asking for evacuation can exhaust the available margin. Use age-specific reference values and interpret several findings together. [@rcuk-paediatric-life-support-2025]

Check a drug’s pediatric weight basis, maximum, formulation and local guidance. In high-BMI children RCUK generally uses ideal weight for most resuscitation drugs and individual exceptions matter. [@rcuk-paediatric-life-support-2025] In the field, a recently measured weight reported by a parent is often more useful than a guess based on age. Record whether it was measured or estimated. Before administering a liquid, determine the required amount of active drug, confirm its concentration and use a suitable measuring device. At handover convey relevant history and examination findings, interventions already given, the plan and outstanding concerns. [@who-bec-abcde] In a medication handover, for example, the amount given and what happened afterward help the receiving clinician interpret the examination. A remembered household spoonful or the volume alone can be misleading when formulations differ. [@rcuk-paediatric-life-support-2025] [@cdc-travel-health-kits-2026]

## Intake, output and safe oral replacement

Diarrhea or vomiting can threaten a young child through fluid loss before the cause is known. Ask about drinks actually retained, breastfeeding, ongoing stool or emesis, behavior and urine output. Dry mucosa, reduced turgor, delayed refill, cool extremities, marked reduction in urine, irritability or lethargy and a sunken fontanelle where present support concern. Continue breastfeeding when the child can safely feed. Older infants and children already receiving semisolids or solid foods can continue their usual age-appropriate diet as tolerated during diarrhea. Avoid excess simple sugars that can worsen osmotic losses. [@cdc-yellow-book-infants-children] Mix oral rehydration salts with the amount of safe water specified on the packet. [@cdc-yellow-book-infants-children] In known hyponatremia with edema, the IDSA table’s general assurance about oral rehydration does not apply. Seek individualized clinical guidance. [@idsa-diarrhea-2017-fluid-table] Consider initial NG ORS for moderate dehydration with oral intolerance, or for a child with normal mental status too weak or unwilling to drink adequately. Enteral delivery must be safe. [@idsa-infectious-diarrhea-2017-full] In a child with ketonemia and poor ORS tolerance, initial IV hydration may help the child tolerate ORS. Reassess intake and hydration during treatment. [@idsa-infectious-diarrhea-2017-full] Shock, ileus or unsafe airway protection changes the route decision. [@idsa-infectious-diarrhea-2017-full]

CDC advises caregivers to get immediate medical attention for a child with diarrhea and any fever, bloody stools or apparent dehydration. [@cdc-traveling-with-children-caregivers] The clinician-facing Yellow Book gives a more specific referral list. Seek medical care for bloody diarrhea, moderate or severe dehydration, or vomiting that prevents oral hydration. Severe dehydration is an emergency. [@cdc-yellow-book-infants-children] Seek medical care for diarrhea with fever above 38.5°C. The clinician text is ambiguous at exactly 38.5°C. CDC separately advises caregivers to seek immediate care for any fever with diarrhea. [@cdc-yellow-book-infants-children] [@cdc-traveling-with-children-caregivers] Assess illness severity and the exposure history independently. A febrile infant with abnormal behavior, difficulty breathing or poor circulation needs urgent care irrespective of apparent improvement after a drink. For severe diarrheal dehydration or hypovolemic shock from diarrheal losses, trained clinicians give isotonic IV crystalloid. Activate emergency care. An oral trial is unnecessary. [@idsa-infectious-diarrhea-2017-full] [@idsa-diarrhea-2017-fluid-table] Severe diarrheal dehydration is an emergency that usually requires fluid by intravenous or intraosseous access. Arrange emergency care and use the route appropriate to provider training and equipment. [@cdc-yellow-book-infants-children] In shock, limit IV access efforts to 5 minutes or 2 attempts. Trained clinicians use IO rescue access if IV fails or the chance of successful IV access is minimal. [@rcuk-paediatric-life-support-2025] If a child cannot protect the airway, withhold oral fluid and get emergency help. Trained clinicians use a safe parenteral route for dehydration. Do not try oral fluids in an obtunded child. [@idsa-infectious-diarrhea-2017-full] For altered mentation with failed ORS, give isotonic IV fluid within scope. Do not try ORS with an unsafe airway. Severe diarrheal dehydration, shock from fluid loss or ileus also warrants IV. [@idsa-infectious-diarrhea-2017-full] Treat life threats as soon as they are recognized within the responder’s scope. Activate emergency help early and continue treatment and reassessment through transfer. [@rcuk-paediatric-life-support-2025] In severe dehydration continue IV fluid until pulse, perfusion and mental status normalize and the child is awake without aspiration risk or ileus. ORS may then replace the remaining deficit. [@idsa-infectious-diarrhea-2017-full] After rehydration, resume maintenance fluids. Replace ongoing losses after each diarrheal stool or vomiting episode with ORS if the child can drink safely. Continue until losses stop. [@idsa-infectious-diarrhea-2017-full] [@idsa-diarrhea-2017-fluid-table] After severe dehydration, if the child cannot drink during maintenance, IDSA Table 7 lists NG or IV replacement. Choose within clinical scope according to gut function and airway safety. [@idsa-diarrhea-2017-fluid-table] [@idsa-infectious-diarrhea-2017-full] If a child can drink some ORS, reassess the amount actually retained, continued losses and current signs of dehydration. The severe-dehydration table does not set a universal NG or IV threshold for partial intake. [@idsa-diarrhea-2017-fluid-table] For example, a caregiver may report a return to normal interaction and a wet diaper after the child kept down oral fluid. These are relevant observations to include in the handover. [@who-bec-abcde] [@cdc-yellow-book-infants-children] [@idsa-infectious-diarrhea-2017-full] [@rcuk-paediatric-life-support-2025]

## Altitude, animals, insects and water

After ascent, altered appetite, sleep, play or behavior can signal altitude illness in a preverbal child. Prefer gradual ascent. [@cdc-yellow-book-infants-children] Irritability on arrival at a mountain camp is nonspecific. Ask whether it began after ascent and whether the child is also eating less, playing less or showing a change in breathing. Reassess for infection, fatigue and other causes while treating altitude illness as a real possibility. With uncomplicated AMS, do not ascend to sleep higher. Descend if symptoms worsen despite rest or treatment at the same elevation. New neurologic or pulmonary findings need separate assessment. [@cdc-high-altitude-travel-2026] After ascent, disproportionate dyspnea, cough or reduced exercise capacity can suggest HAPE. In remote terrain, usually begin urgent descent, give available oxygen and minimize exertion. [@cdc-high-altitude-travel-2026] When descent for suspected HAPE is indicated but cannot begin immediately, use available oxygen or portable hyperbaric treatment while arranging descent. [@cdc-high-altitude-travel-2026] Have the child carried or assisted when possible to limit exertion during descent. In mild HAPE with access to sustained oxygen, CDC says some patients may recover at the same elevation with oxygen over 2–4 days and bed rest. An altitude clinic or hospital is an example. [@cdc-high-altitude-travel-2026] A short emergency oxygen supply does not support that plan. In remote terrain prioritize descent and minimize exertion. A preverbal child cannot reliably report progression of headache. The caregiver’s observation and the feasibility of prompt descent belong in the decision about that night’s sleeping location. [@cdc-yellow-book-infants-children]

Use screened accommodation or mosquito netting, long clothing as conditions allow and correctly labeled repellent. Permethrin belongs on gear or fabric, never on skin. [@cdc-yellow-book-infants-children] An adult should put repellent on their own hands before applying it to a child’s face. Avoid the child’s hands, eyes, mouth, cuts and irritated skin. [@cdc-traveling-with-children-caregivers] Do not use oil of lemon eucalyptus or para-menthane-diol (PMD) on a child younger than 3 years. [@cdc-traveling-with-children-caregivers] Fever or flu-like symptoms after travel in a malaria-risk area warrant prompt assessment and access to malaria testing. Select prophylaxis for the destination and the child’s age and weight. [@cdc-yellow-book-infants-children] Young children can present with nonspecific illness and can deteriorate rapidly. Tell the receiving service which malaria areas the family visited and which prevention medicines the child actually took. Children also approach animals or conceal scratches. Wash bite and scratch wounds as soon as possible with soap and water, or povidone-iodine if available, for at least 20 minutes. [@cdc-yellow-book-infants-children] For mammal bites or scratches, obtain prompt medical assessment for rabies post-exposure prophylaxis, tetanus prevention and wound care. [@cdc-yellow-book-infants-children] A well-appearing child may need urgent exposure management long before any illness could reveal the risk. [@cdc-yellow-book-infants-children]

Around a stream crossing, swimming hole or dock, assign an adult to supervision and make transfers of that duty explicit. A tired parent preparing meals cannot reliably observe an infant playing at the water’s edge. Children and weak swimmers should wear a lifejacket whenever boating. Consider bringing suitable devices if unavailable at the destination. [@cdc-yellow-book-infants-children] For the road evacuation, check the compatible child restraint in advance. An excellent walking safety plan can end with an unsafe emergency journey if the receiving vehicle is equipped only for adults. [@cdc-yellow-book-infants-children] [@cdc-travel-health-kits-2026]

## Two changes in behavior, two decisions

A young child arrives at a higher camp tired and irritable, improves with rest, and resumes normal activity. Do not ascend to sleep at a higher elevation while symptoms suggest altitude illness. Repeat the assessment before committing to the next camp. A child at the same site who becomes increasingly difficult to rouse with slow irregular breathing needs immediate emergency help and trained support of airway and ventilation while evacuation is arranged. Suspect HACE after ascent when neurologic function or mental status deteriorates. In a remote setting, initiate descent as soon as safely feasible while summoning help and supporting vital functions. [@cdc-high-altitude-travel-2026] With remote HACE, use available oxygen and dexamethasone during descent within scope. If descent is not feasible, give dexamethasone with either oxygen or portable hyperbaric treatment, as available. [@cdc-high-altitude-travel-2026] Quietness in the first case was a finding to reassess. In the second, its association with failing respiration changes the urgency. Send the measured observations and their sequence with the child. [@cdc-high-altitude-travel-2026] [@cdc-yellow-book-infants-children] [@rcuk-paediatric-life-support-2025]

## References

- **rcuk-paediatric-life-support-2025** — Paediatric life support
- **cdc-yellow-book-infants-children** — Traveling Safely with Infants and Children
- **cdc-high-altitude-travel-2026** — High-Altitude Travel and Altitude Illness
- **idsa-infectious-diarrhea-2017-full** — 2017 IDSA Clinical Practice Guidelines for the Diagnosis and Management of Infectious Diarrhea, full society text
- **cdc-travel-health-kits-2026** — Travel Health Kits
- **cdc-traveling-with-children-caregivers** — Traveling with Children, CDC Travelers’ Health: caregiver advice on diarrhea
- **who-bec-abcde** — WHO–ICRC Basic Emergency Care: ABCDE and SAMPLE history approach
- **idsa-diarrhea-2017-fluid-table** — IDSA infectious diarrhea guideline, Table 7, fluid and nutritional management of diarrhea (journal page e70)
