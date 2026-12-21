---
id: marine-trauma
title: 'Marine Animal Trauma: Bites, Penetrating Wounds and Coral Injuries'
domain: marine
created: '2026-12-10'
last_updated: '2026-12-12'
evidence_through: '2026-12-12'
status: draft
sources:
- anzcor-bleeding
- hawaii-shark-trauma
- anzcor-marine-envenomation
- dan-coral-cuts
- wms-wound-2014-full
- cdc-vibrio-clinical
- cdc-tetanus-wound-guidance
- wms-drowning-2024
- who-bec-trauma
- aast-trauma-antibiotic-prophylaxis-2024
- chq-water-wounds-2026
- cdc-tetanus-vaccine-recommendations
- aha-heartsaver-changes-2025
- doi-10-1177-10806032241248422
- doxycycline-hyclate-capsules-us-label
- fortaz-ceftazidime-injection-us
- ibuprofen-otc-200-us
- tylenol-extra-strength-us-2026
- aha-2025-part10-drowning-section
- aha-redcross-2024-first-aid-full
- naemsp-traumatic-pneumothorax-full
- rcuk-paediatric-life-support-2025
- nice-ng39-trauma-recommendations
- acs-acep-naemsp-hemorrhage-2023
- chq-water-wounds-v7-grid
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Major hemorrhage
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Call an ambulance now for shark or propeller trauma. Stop catastrophic
        bleeding first. Press at the source or around impaled objects. Start CPR if
        unresponsive and not breathing normally.
      claim_ids:
      - T01
      source_ids:
      - anzcor-bleeding
      display_source_ids: []
    - text: For pediatric hemorrhagic shock, a qualified clinician activates the pediatric
        hemorrhage protocol, limits crystalloid and gives blood as soon as available.
      claim_ids:
      - T66
      source_ids:
      - rcuk-paediatric-life-support-2025
      - who-bec-trauma
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Pallor, a weak rapid pulse or declining alertness despite a dry dressing
        suggests hidden bleeding. Keep warm, give nothing by mouth and transfer urgently
        for blood and surgery.
      claim_ids:
      - T41
      source_ids:
      - who-bec-trauma
      - anzcor-bleeding
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E02
    label: Limb or junctional hemorrhage
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: In ANZCOR first aid, a trained rescuer may apply a tourniquet for life-threatening
        limb bleeding despite pressure. Tighten above the wound until bleeding stops.
      claim_ids:
      - T02
      source_ids:
      - anzcor-bleeding
      display_source_ids: []
    - text: Correct a failing device. If still bleeding, add a second, preferably
        proximal. Keep devices visible and report times. ANZCOR first aiders retain
        them until specialist care.
      claim_ids:
      - T16
      source_ids:
      - anzcor-bleeding
      display_source_ids: []
    - text: If pressure fails in life-threatening bleeding and a tourniquet cannot
        fit, is unavailable or fails despite correct use, a trained rescuer may add
        hemostatic gauze with pressure. Leave it in place.
      claim_ids:
      - T04
      source_ids:
      - anzcor-bleeding
      display_source_ids: []
    - text: WMS supports primary tourniquet use by trained rescuers for life-threatening
        arterial limb bleeding, or temporary use for immediate movement or mass casualties.
      claim_ids:
      - T19
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    - text: Once alternative control is in place, WMS permits trained rescuers to
        release a short-term stopgap. Watch the wound and retighten immediately for
        rebleeding.
      claim_ids:
      - T20
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    - text: Beyond 2 hours WMS advises retaining the tourniquet until definitive evaluation.
        Never loosen it for intermittent perfusion.
      claim_ids:
      - T21
      - N04
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    - text: At exactly 2 hours WMS sets no clock-based rule. Maintain hemostasis while
        the trained rescuer assesses whether monitored stopgap release is feasible.
      claim_ids:
      - T90
      - N04
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E03
    label: Fish spines
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Call an ambulance now for fish stings. Start CPR if unresponsive and not
        breathing normally. For a stable stung hand or foot, use hot water no hotter
        than the rescuer comfortably tolerates.
      claim_ids:
      - T15
      source_ids:
      - anzcor-marine-envenomation
      display_source_ids: []
    - text: A trunk sting can cause internal bleeding even without a retained barb.
        Treat bleeding and shock during urgent surgical transfer. Leave an embedded
        barb in place and press on surrounding pads.
      claim_ids:
      - T03
      source_ids:
      - anzcor-marine-envenomation
      - anzcor-bleeding
      - who-bec-trauma
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications:
    - text: Avoid pressure immobilization for fish stings.
      claim_ids:
      - T50
      source_ids:
      - anzcor-marine-envenomation
      display_source_ids: []
    warnings: []
  - id: E04
    label: After submersion
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Open the airway. For apnea with a definite pulse give breaths. In drowning
        arrest WMS directs professionals to ventilate first, then give breaths and
        compressions before defibrillator use.
      claim_ids:
      - T45
      source_ids:
      - wms-drowning-2024
      - aha-2025-part10-drowning-section
      display_source_ids: []
    - text: In drowning with respiratory distress or arrest, give the highest available
        oxygen. Trained rescuers support ventilation with positive pressure and change
        methods if breaths fail to raise the chest.
      claim_ids:
      - T44
      source_ids:
      - wms-drowning-2024
      display_source_ids: []
    - text: Without oxygen, use bag-mask breaths with air if skilled, mouth-to-mask
        or mouth-to-mouth. Lay rescuers unable to give breaths can give compressions
        in arrest.
      claim_ids:
      - T82
      source_ids:
      - wms-drowning-2024
      - aha-2025-part10-drowning-section
      display_source_ids: []
    - text: For example, in drowning arrest with exsanguination, two rescuers can
        divide CPR and bleeding control. Alone, summon help, begin the maneuver at
        hand and address the other threat urgently.
      claim_ids:
      - T47
      - T17
      - T45
      source_ids:
      - anzcor-bleeding
      - wms-drowning-2024
      - aha-2025-part10-drowning-section
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: After drowning, abnormal lung sounds, severe cough, airway foam, frothy
        sputum, depressed mentation or hypotension warrant immediate evacuation to
        advanced care unless risks outweigh benefit.
      claim_ids:
      - T08
      source_ids:
      - wms-drowning-2024
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E05
    label: Limb and wound disposition
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Check pulse, refill and sensation. Expect no pulse below a working tourniquet.
        For fracture ischemia, trained clinicians reduce, splint and recheck now.
        Persistent ischemia → urgent vascular care.
      claim_ids:
      - T81
      source_ids:
      - who-bec-trauma
      - acs-acep-naemsp-hemorrhage-2023
      display_source_ids: []
    - text: Arrange rapid orthopedic transfer for every open fracture. Control bleeding,
        irrigate, dress and splint. Give protocol-selected systemic antibiotics promptly
        or arrange the first dose en route.
      claim_ids:
      - T68
      source_ids:
      - who-bec-trauma
      - wms-wound-2014-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Evacuate for tendon, joint, nerve or vessel damage, a large foreign body,
        major devitalization or a complex wound left open.
      claim_ids:
      - T09
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    - text: Evacuate for concurrent hypothermia, mammalian bites, possible rabies
        inoculation or tetanus-prone wounds needing immunization.
      claim_ids:
      - T43
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E06
    label: Penetrating chest or neck wound
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: For a sucking chest wound give available oxygen and transfer now for drainage.
        With spontaneous breathing, leave open, use clean dry nonocclusive gauze or
        consider a vented seal.
      claim_ids:
      - T78
      source_ids:
      - aha-redcross-2024-first-aid-full
      - who-bec-trauma
      - naemsp-traumatic-pneumothorax-full
      display_source_ids: []
    - text: Watch breathing continuously. Loosen or remove the dressing if breathing
        worsens. With positive-pressure breaths avoid seals, watch for blockage by
        blood or dressings and remove any occluding cover.
      claim_ids:
      - T79
      source_ids:
      - naemsp-traumatic-pneumothorax-full
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Unilateral loss of air entry with severe respiratory compromise or shock
        suggests tension. If it persists after relieving any occlusion, a trained,
        equipped clinician decompresses now per protocol.
      claim_ids:
      - T80
      source_ids:
      - nice-ng39-trauma-recommendations
      - naemsp-traumatic-pneumothorax-full
      - who-bec-trauma
      display_source_ids: []
    - text: Reassess breathing and perfusion en route for chest drainage. Without
        decompression capability, give available oxygen, assist inadequate breathing
        and request advanced retrieval now.
      claim_ids:
      - T94
      source_ids:
      - who-bec-trauma
      - naemsp-traumatic-pneumothorax-full
      display_source_ids: []
    - text: Penetrating neck wounds need immediate airway-capable surgical transfer.
        Stabilize any object, press externally, keep the airway clear and insert nothing.
      claim_ids:
      - T77
      source_ids:
      - who-bec-trauma
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E07
    label: Infection
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Suspect Vibrio in infected coastal wounds, especially with bullae or liver
        disease. Start protocol-appropriate antibiotics now and transfer urgently
        for surgical care without awaiting tests or advice.
      claim_ids:
      - T13
      source_ids:
      - cdc-vibrio-clinical
      display_source_ids: []
    - text: For example, if the boat lacks the needed antibiotic or oxygen, request
        an equipped intercept or earliest access ashore. Continue available care and
        transport.
      claim_ids:
      - T67
      - T13
      source_ids:
      - who-bec-trauma
      - cdc-vibrio-clinical
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Evacuate for early infection without appropriate antibiotics or progression
        despite them. Fever, confusion, shock or palpable tissue gas warrants urgent
        transfer.
      claim_ids:
      - T42
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
---

## 30-Second Field Summary

**Major hemorrhage.** Call an ambulance now for shark or propeller trauma. Stop catastrophic bleeding first. Press at the source or around impaled objects. Start CPR if unresponsive and not breathing normally. [@anzcor-bleeding] Pallor, a weak rapid pulse or declining alertness despite a dry dressing suggests hidden bleeding. Keep warm, give nothing by mouth and transfer urgently for blood and surgery. [@who-bec-trauma] [@anzcor-bleeding] For pediatric hemorrhagic shock, a qualified clinician activates the pediatric hemorrhage protocol, limits crystalloid and gives blood as soon as available. [@rcuk-paediatric-life-support-2025] [@who-bec-trauma]

**Limb or junctional hemorrhage.** In ANZCOR first aid, a trained rescuer may apply a tourniquet for life-threatening limb bleeding despite pressure. Tighten above the wound until bleeding stops. [@anzcor-bleeding] Correct a failing device. If still bleeding, add a second, preferably proximal. Keep devices visible and report times. ANZCOR first aiders retain them until specialist care. [@anzcor-bleeding] If pressure fails in life-threatening bleeding and a tourniquet cannot fit, is unavailable or fails despite correct use, a trained rescuer may add hemostatic gauze with pressure. Leave it in place. [@anzcor-bleeding] WMS supports primary tourniquet use by trained rescuers for life-threatening arterial limb bleeding, or temporary use for immediate movement or mass casualties. [@wms-wound-2014-full] Once alternative control is in place, WMS permits trained rescuers to release a short-term stopgap. Watch the wound and retighten immediately for rebleeding. [@wms-wound-2014-full] Beyond 2 hours WMS advises retaining the tourniquet until definitive evaluation. Never loosen it for intermittent perfusion. [@wms-wound-2014-full] At exactly 2 hours WMS sets no clock-based rule. Maintain hemostasis while the trained rescuer assesses whether monitored stopgap release is feasible. [@wms-wound-2014-full]

**Fish spines.** Call an ambulance now for fish stings. Start CPR if unresponsive and not breathing normally. For a stable stung hand or foot, use hot water no hotter than the rescuer comfortably tolerates. [@anzcor-marine-envenomation] Avoid pressure immobilization for fish stings. [@anzcor-marine-envenomation] A trunk sting can cause internal bleeding even without a retained barb. Treat bleeding and shock during urgent surgical transfer. Leave an embedded barb in place and press on surrounding pads. [@anzcor-marine-envenomation] [@anzcor-bleeding] [@who-bec-trauma]

**After submersion.** Open the airway. For apnea with a definite pulse give breaths. In drowning arrest WMS directs professionals to ventilate first, then give breaths and compressions before defibrillator use. [@wms-drowning-2024] [@aha-2025-part10-drowning-section] In drowning with respiratory distress or arrest, give the highest available oxygen. Trained rescuers support ventilation with positive pressure and change methods if breaths fail to raise the chest. [@wms-drowning-2024] Without oxygen, use bag-mask breaths with air if skilled, mouth-to-mask or mouth-to-mouth. Lay rescuers unable to give breaths can give compressions in arrest. [@wms-drowning-2024] [@aha-2025-part10-drowning-section] For example, in drowning arrest with exsanguination, two rescuers can divide CPR and bleeding control. Alone, summon help, begin the maneuver at hand and address the other threat urgently. [@anzcor-bleeding] [@wms-drowning-2024] After drowning, abnormal lung sounds, severe cough, airway foam, frothy sputum, depressed mentation or hypotension warrant immediate evacuation to advanced care unless risks outweigh benefit. [@wms-drowning-2024]

**Limb and wound disposition.** Check pulse, refill and sensation. Expect no pulse below a working tourniquet. For fracture ischemia, trained clinicians reduce, splint and recheck now. Persistent ischemia → urgent vascular care. [@who-bec-trauma] [@acs-acep-naemsp-hemorrhage-2023] Arrange rapid orthopedic transfer for every open fracture. Control bleeding, irrigate, dress and splint. Give protocol-selected systemic antibiotics promptly or arrange the first dose en route. [@who-bec-trauma] [@wms-wound-2014-full] Evacuate for tendon, joint, nerve or vessel damage, a large foreign body, major devitalization or a complex wound left open. [@wms-wound-2014-full] Evacuate for concurrent hypothermia, mammalian bites, possible rabies inoculation or tetanus-prone wounds needing immunization. [@wms-wound-2014-full]

**Penetrating chest or neck wound.** For a sucking chest wound give available oxygen and transfer now for drainage. With spontaneous breathing, leave open, use clean dry nonocclusive gauze or consider a vented seal. [@aha-redcross-2024-first-aid-full] [@who-bec-trauma] [@naemsp-traumatic-pneumothorax-full] Watch breathing continuously. Loosen or remove the dressing if breathing worsens. With positive-pressure breaths avoid seals, watch for blockage by blood or dressings and remove any occluding cover. [@naemsp-traumatic-pneumothorax-full] [@aha-redcross-2024-first-aid-full] Unilateral loss of air entry with severe respiratory compromise or shock suggests tension. If it persists after relieving any occlusion, a trained, equipped clinician decompresses now per protocol. [@nice-ng39-trauma-recommendations] [@naemsp-traumatic-pneumothorax-full] [@who-bec-trauma] Reassess breathing and perfusion en route for chest drainage. Without decompression capability, give available oxygen, assist inadequate breathing and request advanced retrieval now. [@who-bec-trauma] [@naemsp-traumatic-pneumothorax-full] Penetrating neck wounds need immediate airway-capable surgical transfer. Stabilize any object, press externally, keep the airway clear and insert nothing. [@who-bec-trauma]

**Infection.** Suspect Vibrio in infected coastal wounds, especially with bullae or liver disease. Start protocol-appropriate antibiotics now and transfer urgently for surgical care without awaiting tests or advice. [@cdc-vibrio-clinical] Evacuate for early infection without appropriate antibiotics or progression despite them. Fever, confusion, shock or palpable tissue gas warrants urgent transfer. [@wms-wound-2014-full] For example, if the boat lacks the needed antibiotic or oxygen, request an equipped intercept or earliest access ashore. Continue available care and transport. [@who-bec-trauma] [@cdc-vibrio-clinical]

## At the water’s edge

A swimmer who reaches the boat under their own power may still have a divided artery, a second wound under a wetsuit or a lung injury from submersion. Get the patient onto a safe working surface and summon emergency medical services (EMS). On recovery, expose the limbs and torso and reassess breathing and perfusion. Ask witnesses whether the patient went under and how they were breathing on rescue. [@who-bec-trauma] [@wms-drowning-2024]

The Australian and New Zealand Committee on Resuscitation (ANZCOR) treats shark or propeller trauma, amputation or partial amputation above the wrist or ankle, bleeding resistant to pressure, and bleeding with shock as severe hemorrhage. In bleeding first aid, ANZCOR puts control of life-threatening hemorrhage before airway and breathing. For most lesser bleeds, establish the airway and begin resuscitation if indicated. [@anzcor-bleeding] For first aid, unresponsiveness with absent or abnormal breathing calls for cardiopulmonary resuscitation (CPR). [@anzcor-bleeding]

### Breathing after submersion

Consider a swimmer whose leg bleeding is now controlled. Loss of ventilation during submersion can cause profound hypoxemia before the heart stops. The Wilderness Medical Society (WMS) distinguishes loss of breathing from loss of circulation. After submersion, an apneic patient with a definite pulse needs immediate rescue breaths. In hypoxic cardiac arrest, WMS directs professional rescuers to open the airway and give positive-pressure breaths before starting compressions. [@wms-drowning-2024] In drowning with respiratory distress or arrest, give the highest available oxygen. Trained rescuers support ventilation with positive pressure and change methods if breaths fail to raise the chest. [@wms-drowning-2024] Use a bag and mask only with maintained competency. If oxygen runs out, the bag works with ambient air. If equipment is absent or ineffective, use mouth-to-mask or mouth-to-mouth breaths. A clinician can consider noninvasive mask ventilation for an alert, cooperative patient breathing spontaneously with mild to moderate symptoms. Declining consciousness or vomiting increases aspiration risk and calls for immediate reassessment of airway support. [@wms-drowning-2024]

In drowning arrest the 2025 American Heart Association guideline says trained rescuers may reasonably start with breaths if this does not delay compressions. Start CPR with breaths before applying an automated external defibrillator. [@aha-2025-part10-drowning-section] The 2025 Heartsaver instructor material reproduces the 2024 drowning update, which describes compressions alone as reasonable when a rescuer is untrained, unwilling or unable to give breaths. [@aha-heartsaver-changes-2025] In the 2025 guideline, if a rescuer cannot, will not or does not know how to give breaths, compressions alone until help arrives are reasonable for adults and may be reasonable for children. The 2025 pediatric fallback is extrapolated from adult data. [@aha-2025-part10-drowning-section]

With active exsanguination as well as drowning arrest, a companion can maintain pressure while a second rescuer ventilates and compresses. Neither guideline specifies the first maneuver when only one person is there. For a lone rescuer, our practical approach is to summon help, start the lifesaving maneuver immediately within reach and address the other threat as soon as possible. [@anzcor-bleeding] [@wms-drowning-2024]

## Keeping hemorrhage controlled during extraction

Press directly on the bleeding point. If a pad soaks through, add a second and tighten the dressing. If loss continues, expose the site as necessary to find the source. A stack of pads bridging a deep gap can exert little useful pressure. An impaled object may be limiting blood loss. Stabilize it with pads on either side and press on the pads. [@anzcor-bleeding]

A trained clinician can pack a deep, compressible soft-tissue wound, such as a groin laceration, to bring pressure to the bleeding point. A puncture of the neck exposes the airway to both external pressure and an expanding hematoma. Penetrating neck wounds need immediate airway-capable surgical transfer. Stabilize any object, press externally, keep the airway clear and insert nothing. [@who-bec-trauma] Maintain cervical spine precautions where indicated and watch for swelling, voice change or increasing difficulty breathing during transfer. [@who-bec-trauma]

### Limb and junctional bleeding

ANZCOR suggests an arterial tourniquet for life-threatening limb bleeding that persists under direct pressure. This first-aid recommendation covers adults, children and infants and rests on very low-certainty evidence. In its austere wound guideline, WMS supports primary tourniquet control of life-threatening arterial limb bleeding. A rescuer moving a surfer off rocks may also need a tourniquet just long enough to move the patient and secure an effective pressure dressing. The World Health Organization and International Committee of the Red Cross (WHO–ICRC) Basic Emergency Care course directs first-contact clinicians to use a tourniquet for an amputated limb or uncontrolled limb bleeding. [@anzcor-bleeding] [@wms-wound-2014-full] [@who-bec-trauma]

Follow the device instructions or, if these are missing, place it 5 cm above the bleeding point. Avoid joints, the wound and clothing if possible. Keep the tourniquet visible. [@anzcor-bleeding] Tighten until bleeding stops. An absent distal pulse confirms arterial occlusion. WMS places a second tourniquet immediately adjacent and proximal to the first if proper application of the first has failed to stop the bleeding. [@wms-wound-2014-full] With a persistent pulse or renewed bleeding, check position and tension. Correcting a loose device may restore control. Note the time each device went on and recheck the wound after every move. [@anzcor-bleeding]

Prefer a manufactured windlass tourniquet. If none is available and pressure fails, ANZCOR favors a broad improvised band tightened with a windlass over continued life-threatening loss. A venous blood-drawing strap is unsuitable. Venous obstruction with continued arterial inflow can increase bleeding. [@anzcor-bleeding] In small children, assess fit and actual hemostasis. The US EMS statement excepts children under 2 years from its advice on using adult tourniquets. If the device is too large or fails to occlude arterial flow, maintain direct pressure. [@acs-acep-naemsp-hemorrhage-2023]

A limb tourniquet cannot compress a source in the groin, axilla or trunk. Maintain focal pressure where effective. If bleeding remains life-threatening and a tourniquet cannot be used or has failed, ANZCOR suggests hemostatic gauze in trained hands, based on low to very low-certainty evidence. Hold it against the bleeding point with pressure, secure it and leave it until definitive care. On a limb, leave a correctly applied but insufficient tourniquet in place while adding this control. At the neck use external pressure with the airway free. At an open chest wound preserve air egress, as described below. [@anzcor-bleeding] [@who-bec-trauma] [@naemsp-traumatic-pneumothorax-full]

### A tourniquet in transit

In ANZCOR civilian first aid, retain even a partly effective device until specialist care and supplement inadequate control. Once alternative control is in place, WMS permits trained rescuers to release a short-term stopgap. Watch the wound and retighten immediately for rebleeding. [@wms-wound-2014-full] Bleeding that remains controlled after release no longer requires occlusion. Beyond 2 hours WMS advises retaining the tourniquet until definitive evaluation. Never loosen it for intermittent perfusion. [@wms-wound-2014-full] At exactly 2 hours WMS sets no clock-based rule. Maintain hemostasis while the trained rescuer assesses whether monitored stopgap release is feasible. [@wms-wound-2014-full] If the start time or adequacy of the dressing is uncertain, maintain hemostasis during transfer and ask medical control whether conversion is appropriate. [@anzcor-bleeding] [@wms-wound-2014-full]

Professional conversion during prolonged civilian transport has its own criteria. US EMS conversion requires a trained medical professional, anticipated transport over 2 hours to surgical support, application under 6 hours, no shock, no complete or near-complete amputation, and continuous observation for rebleeding during transport. The joint statement excludes systolic pressure <90 mmHg at ages 10–64 years or <110 mmHg from age 65 years. It gives no cutoff here for younger children. Keep control and seek pediatric direction for them. Place the loose backup 2 to 4 inches proximal to the wound, or proximal to the original if it occupies that site. [@acs-acep-naemsp-hemorrhage-2023] Meeting a pressure threshold alone never establishes eligibility. If a pressure reading is unavailable, do not infer absence of shock from alertness alone. Maintain control while medical control assesses eligibility.

With the backup in place, the team applies a pressure dressing before releasing the first, watches continuously and tightens the backup immediately for rebleeding. If bleeding continues, retighten the original commercial device or replace an improvised one with a commercial tourniquet, then check hemostasis again. [@acs-acep-naemsp-hemorrhage-2023]

### Shock with a dry dressing

A weak rapid pulse, cool skin, delayed refill, rapid breathing or declining alertness can signal loss into the chest, abdomen, pelvis or thigh. Look beneath the patient for pooled blood and recheck every dressing. With severe bleeding, keep the patient warm, check vital signs frequently and give oxygen if trained and equipped. Give nothing by mouth, including medications. [@anzcor-bleeding] Have the patient lie down when feasible and arrange immediate transfer for blood and surgery. Qualified clinicians obtain intravenous (IV) access for poor perfusion or ongoing loss and resuscitate under the service’s hemorrhage protocol. The 2023 US prehospital hemorrhage statement recommends blood products for patients in hemorrhagic shock when available through a transfusion protocol. [@acs-acep-naemsp-hemorrhage-2023]

A child can maintain normal blood pressure despite blood loss. A weak pulse, cool extremities or declining alertness can precede hypotension. [@who-bec-trauma] [@acs-acep-naemsp-hemorrhage-2023] For a child with suspected major bleeding, a companion can press the wound, keep the child warm and call for help. A qualified clinician activates the pediatric hemorrhage pathway during extraction. If blood is unavailable, request it at the earliest capable intercept or facility. Report the child’s weight, perfusion and nutritional status. Malnutrition requires adjusted fluids. Have the pediatric resuscitation clinician select the fluid and amount while pressure, warming and rapid transport continue. [@who-bec-trauma]

For a normally nourished child, the Resuscitation Council UK (RCUK) pathway guides fluid choice while blood is being obtained. For pediatric hypovolemic shock, RCUK uses 10 mL/kg crystalloid boluses. Balanced isotonic crystalloid is first line. Use normal saline if balanced fluid is unavailable. In severe traumatic brain injury or diabetic ketoacidosis, RCUK notes that normal saline may be preferred. [@rcuk-paediatric-life-support-2025] In pediatric hemorrhagic shock, RCUK limits crystalloid to a maximum of 20 mL/kg and calls for blood as soon as available. Reassess perfusion and look for overload after each bolus. [@rcuk-paediatric-life-support-2025] If shock resolves, stop boluses. New crackles or worsening breathing require assessment for overload and chest injury before more fluid. With persistent shock, recheck hemostasis and expedite blood. The pediatric team also initiates early tranexamic acid under its protocol for life-threatening traumatic hemorrhage or a child requiring transfusion after trauma. [@rcuk-paediatric-life-support-2025]

Trend heart rate, blood pressure, oxygen saturation and response to treatment when equipment permits. Without monitors, follow alertness, pulse quality, skin perfusion, respiratory effort and chest rise with assisted breaths. Continue indicated oxygen and ventilation through handover.

In pregnancy, ask about gestation, abdominal pain and vaginal bleeding. WHO–ICRC advises left lateral positioning during transport, particularly beyond midpregnancy to relieve uterine compression of the vena cava. Maintain spinal alignment when indicated and arrange early handover to a center with obstetric care. [@who-bec-trauma] [@wms-drowning-2024]

## Decide where the patient needs to go

A major trauma center is usually the destination. When urgent treatment is needed sooner, the regional trauma network may route the patient through an intermediate trauma unit. [@nice-ng39-trauma-recommendations] Give dispatch the landing site and the capability needed now, including hemorrhage surgery, blood, advanced airway management or chest drainage. [@who-bec-trauma]

**A warm hand with a motor deficit.** Once bleeding is controlled, compare distal color, warmth, refill, pulses, sensation and active movement. Document sensation before local anesthesia and any limits imposed by pain or a tourniquet. In a warm hand, inability to extend a finger after a deep forearm bite still warrants evacuation for nerve or tendon assessment. Repeat the exam after splinting. Report a deteriorating pulse immediately and request vascular or hand surgery as indicated. [@wms-wound-2014-full] [@who-bec-trauma] [@hawaii-shark-trauma]

Of the 12 patients treated at the Hawai‘i referral center, 5 patients had nerve injuries. The authors advise looking for nerve damage even when arterial flow is preserved. [@hawaii-shark-trauma] The nerve and vascular injury rows in the study table exclude traumatic and secondary amputations. The mean time from injury to arrival at the first emergency department was 63 minutes in the referral cohort. Rescuers used tourniquets for limb wounds and pressure or hemostatic dressings for proximal or truncal wounds. [@hawaii-shark-trauma] These observations describe the patients who reached the referral center. Separate statewide fatality records cannot establish which device would have fit or whether it would have changed survival. [@hawaii-shark-trauma]

**A cough after rescue.** Crackles, severe cough, frothy sputum, airway foam, depressed mentation or hypotension warrant immediate evacuation to advanced care unless transport risks outweigh the potential benefit. Continue breathing support. An alert swimmer with normal lung sounds and only a mild cough may have other options if the injury itself allows. [@wms-drowning-2024]

- **At the scene.** With normal lung sounds and no symptom beyond a mild cough, consider release from drowning care. Ideally a companion watches for 4–6 hours. Advise seeking medical help if symptoms develop. [@wms-drowning-2024] Give the patient return instructions directly if no companion can stay.
- **Field observation.** When evacuation is difficult or would compromise the expedition, consider observing mild symptoms with normal mentation for 4–6 hours. Evacuate promptly for deterioration unless transport risks outweigh benefit. [@wms-drowning-2024] Follow breathing effort, cough, lung sounds, alertness and perfusion.
- **When symptoms clear en route.** If evacuation began for mild drowning symptoms and the patient remains asymptomatic for 4–6 hours, WMS suggests considering cancellation and resumption of activity. [@wms-drowning-2024] Continue transfer if a deep wound or other injury independently requires it. [@wms-wound-2014-full]
- **Emergency department.** After 4–6 hours of emergency department observation, discharge may be reasonable if mentation is normal, respiratory function has normalized and there has been no respiratory deterioration. [@wms-drowning-2024]

## Fish spines and coral

### A stung foot and a penetrating chest wound

A stonefish sting can cause excruciating pain, swelling and gray-blue skin. A stingray barb can cut a vessel, penetrate an organ or leave a fragment in the tract. Call an ambulance, observe breathing and responsiveness, and start CPR for unresponsiveness with abnormal breathing. For a stable hand or foot sting, heat can relieve pain during transport preparations. ANZCOR’s summary lists 45°C for 20 minutes for stonefish and stingray pain. Test the water first and use a lower temperature if needed to stay within the rescuer’s comfort limit. [@anzcor-marine-envenomation] Avoid pressure immobilization. Persistent pain needs examination for tissue damage or fragments and facility analgesia. Stonefish antivenom is available in some settings. [@anzcor-marine-envenomation]

A small chest or abdominal puncture can conceal internal injury even when the barb has fallen out. Leave an embedded barb in place, press over surrounding pads and reassess breathing, tenderness, abdominal distention and perfusion. Start transfer for surgical care immediately. Air moving through the chest wall, sometimes audible as sucking or visible as bubbling blood, adds a breathing emergency. [@anzcor-marine-envenomation] [@who-bec-trauma]

**Air entering through the chest wall.** In first aid for a spontaneously breathing patient, the American Heart Association and American Red Cross permit leaving the wound open, using a clean dry nonocclusive dressing or applying a vented seal. [@aha-redcross-2024-first-aid-full] Give available oxygen and arrange rapid transfer for chest drainage. WHO–ICRC teaches a three-sided dressing with continuous observation. The National Association of EMS Physicians (NAEMSP) advises against that dressing and allows a vented seal with spontaneous breathing. A seal that fills with blood may prevent air escaping. Watch breathing continuously. Loosen or remove the dressing if breathing worsens. With positive-pressure breaths avoid seals, watch for blockage by blood or dressings and remove any occluding cover. [@naemsp-traumatic-pneumothorax-full] [@aha-redcross-2024-first-aid-full] Never insert an instrument through the wound to vent the chest. [@who-bec-trauma] [@naemsp-traumatic-pneumothorax-full]

**Air trapped under pressure.** A stable patient with diminished breath sounds after a puncture needs oxygen, observation and transport for chest drainage. A simple pneumothorax alone does not warrant prehospital decompression, including before most air transfers. During spontaneous breathing, severe dyspnea may precede hypotension. With assisted breaths, a suddenly stiff bag and rapidly failing pulse may be the first clues. Check air entry, chest movement, breathing effort and perfusion even without oximetry or ultrasound. [@naemsp-traumatic-pneumothorax-full] [@nice-ng39-trauma-recommendations]

Unilateral loss of air entry with severe respiratory compromise or shock suggests tension. If it persists after relieving any occlusion, a trained, equipped clinician decompresses now per protocol. [@nice-ng39-trauma-recommendations] [@naemsp-traumatic-pneumothorax-full] [@who-bec-trauma] Begin treatment on clinical findings without waiting for imaging or consultation. NAEMSP favors needle decompression in most EMS circumstances. UK major trauma guidance prefers open thoracostomy when expertise is available, followed by a drain in spontaneously breathing patients. For a child, request pediatric-capable retrieval and use the pediatric trauma protocol. [@rcuk-paediatric-life-support-2025] Assess air entry, ease of ventilation and circulation after intervention. A hiss of air alone cannot confirm success. If shock persists after chest decompression, check for failed or recurrent tension and other causes, including hemorrhage. Continue support and escalate under the retrieval service’s protocol. [@naemsp-traumatic-pneumothorax-full]

Reassess breathing and perfusion en route for chest drainage. Without decompression capability, give available oxygen, assist inadequate breathing and request advanced retrieval now. [@who-bec-trauma] [@naemsp-traumatic-pneumothorax-full]

### Coral abrasion or envenomation

A scrape on hard coral can drive living material into the skin. Divers Alert Network (DAN) advises scrubbing a nonstinging cut with soap and water, flushing, using a half-strength peroxide solution followed by water, then antiseptic ointment and a dry nonadherent dressing. WMS prefers plain potable water for austere wound irrigation, with an exception for rabies risk. Start cleaning and flushing now. The treating clinician can decide whether to add the coral-specific rinse. Cover with a clean nonadherent dressing when available. DAN permits leaving a cleaned superficial scrape open when supplies are lacking. [@dan-coral-cuts] [@wms-wound-2014-full]

Retained coral material can sustain inflammation and form granulomas. A persistent red, nodular, sometimes painless wound after aquatic exposure also raises the possibility of Mycobacterium marinum. [@dan-coral-cuts] Seek assessment for drainage, spreading redness, streaking, regional nodes or fever. Tell the clinician and laboratory about aquatic exposure if a chronic nodular lesion requires culture, since routine culture may miss *M. marinum*.

Blisters hours after brushing fire coral, sometimes recurring after apparent healing, suggest nematocyst envenomation. DAN describes household white vinegar as a reasonable soak for fire coral. See the marine envenomation chapter for species-specific first aid and the drowning chapter for continuing care after submersion. [@dan-coral-cuts] [@anzcor-marine-envenomation] [@wms-drowning-2024]

## Clean the wound and preserve function

Remove reactive or contaminated material after hemostasis only if removal is easy and low risk. Leave large objects beside or entering vital structures or body cavities, including the eye, in place. [@wms-wound-2014-full] Use clean gloves and instruments. Loose sand that washes away can be managed at the landing site. Do not extend a wound to find a fragment that gentle exploration cannot show. WMS notes that a superficial wound smaller than 1 cm without gross contamination is unlikely to benefit from irrigation. [@wms-wound-2014-full]

For indicated irrigation, WMS recommends potable water as soon as practical and at least 1 L. Its general recommendation is 6–12 pounds per square inch (psi), especially for open fractures. Very high pressure risks tissue damage. [@wms-wound-2014-full] A syringe with an IV catheter can supply pressure. In WMS Table 2, a clean cut receives low pressure and low volume. A dirty wound receives high pressure and low volume. The matrix allows primary closure in both groups after assessment. The table defines low volume as at most 1 L. For contaminated wounds the WMS matrix specifies high pressure and high volume (more than 1 L) with delayed primary closure. It classifies animal and human bites away from the face as contaminated. [@wms-wound-2014-full] WMS Table 2 classifies wounds presenting after 8–12 hours as contaminated, or after 24 hours on the face. Groin and axillary wounds and compression-induced stellate wounds are at least dirty. When categories overlap, use the dirtier one. [@wms-wound-2014-full]

A facial bite seen promptly needs inspection for depth, contamination and viability. The facial exception to the bite rule does not make a late or visibly contaminated facial bite clean. WMS supports primary closure of most clean wounds up to 6 hours after injury, or up to 10 hours on the face or scalp. [@wms-wound-2014-full] Beyond those windows, assess the individual wound. The evidence does not establish one safe closure time for every site. [@wms-wound-2014-full]

Pack grossly contaminated wounds open for delayed closure or healing by secondary intention. Leave significant devitalized tissue open. Preserve tissue of uncertain viability for skilled reassessment. [@wms-wound-2014-full] A shallow wound with residual sand and intact function may need dressing, reassessment and delayed closure. Deep penetration, a large retained fragment, threatened structures, substantial devitalization or a complex wound left open requires evacuation for surgical assessment. A shark attack independently warrants emergency transport. When a mammalian bite could transmit rabies, wash promptly with soap and water or a suitable virucidal irrigant, defer closure and seek public-health advice during evacuation. Evacuate for concurrent hypothermia, mammalian bites, possible rabies inoculation or tetanus-prone wounds needing immunization. [@wms-wound-2014-full]

### Pain during assessment and transport

Support and splint the injury. Reassess distal function and pain after positioning or treatment. Withhold oral medication in severe hemorrhage. For minor pain in an alert patient who can swallow, check weight, pregnancy, allergies, other medicines and doses already taken. Read the directions on the product in the kit. [@anzcor-bleeding] [@doi-10-1177-10806032241248422]

**Acetaminophen.** When oral acetaminophen is feasible, WMS prefers it. Across all routes the daily maximum is the lower of 60 mg/kg and 4 g, in four divided doses. [@doi-10-1177-10806032241248422] US Tylenol Extra Strength contains 500 mg of acetaminophen per caplet. From age 12 the label directs two caplets by mouth every 6 hours while symptoms last. The limit is six caplets (3,000 mg) in 24 hours unless a doctor directs otherwise. [@tylenol-extra-strength-us-2026] For example, at 50 kg the WMS limit works out to 3,000 mg daily and 750 mg per divided dose. Two 500 mg caplets would exceed that single dose even if the day’s total stayed within the label limit. [@doi-10-1177-10806032241248422] [@tylenol-extra-strength-us-2026] If the fixed caplet dose exceeds the divided dose, use a suitable strength and directions or obtain an individualized dose from a clinician. Keep the product’s daily cap even when the patient’s weight allows a larger amount. [@tylenol-extra-strength-us-2026] [@doi-10-1177-10806032241248422]

Avoid the caplets with allergy to an ingredient or concurrent use of another acetaminophen product. Ask a doctor before use with liver disease, and a doctor or pharmacist with warfarin. The label warns of liver injury with three or more alcoholic drinks daily. Ask a health professional in pregnancy or breastfeeding and a doctor about dosing under age 12. For a skin reaction, stop and seek help immediately. Suspected overdose needs immediate medical or poison-center help even if the patient feels well. [@tylenol-extra-strength-us-2026]

**Ibuprofen.** WMS recommends nonsteroidal anti-inflammatory drugs as first-line analgesics in the absence of contraindications, at the lowest effective dose for the shortest time. Avoid them in pregnancy, known renal dysfunction, or a history of bariatric surgery or gastrointestinal bleeding. [@doi-10-1177-10806032241248422] Volume depletion adds renal risk. For adult analgesia, WMS describes ibuprofen 200–400 mg orally every 6 hours as needed. [@doi-10-1177-10806032241248422] The US HEB ibuprofen label starts at 200 mg orally every 4–6 hours from age 12. If one tablet does not relieve symptoms, two may be used. The limit without a doctor’s direction is six tablets (1,200 mg) in 24 hours. [@ibuprofen-otc-200-us] For children under 12 the HEB label directs caregivers to ask a doctor. Do not give this product after an allergic reaction to ibuprofen or another pain reliever or fever reducer, or immediately before or after heart surgery. [@ibuprofen-otc-200-us]

Ask a doctor before ibuprofen if any stomach bleeding warning applies. These include age 60 or older, prior ulcers or bleeding, anticoagulants, steroids, other nonsteroidal anti-inflammatory drugs, three or more alcoholic drinks daily, or use beyond directions. [@ibuprofen-otc-200-us] The label also calls for a doctor before use with prior serious analgesic side effects, stomach problems including heartburn, hypertension, heart disease, cirrhosis, kidney disease, asthma, prior stroke or diuretic use. Ask a doctor or pharmacist if taking other medicines, particularly aspirin for prevention of infarction or stroke, or under treatment for a serious condition. The ibuprofen label directs pregnant or breastfeeding patients to ask a health professional before use. At 20 weeks of pregnancy or later, use requires specific direction from a doctor. [@ibuprofen-otc-200-us]

**When pain persists or changes.** Recheck perfusion, splint pressure, deep injury, retained material and infection before increasing analgesia. Both labels direct users to stop and ask a doctor if pain worsens or lasts more than 10 days, fever worsens or lasts more than 3 days, redness or swelling is present, or new symptoms appear. Tylenol limits use to 10 days unless a doctor directs otherwise. [@tylenol-extra-strength-us-2026] [@ibuprofen-otc-200-us] A new motor deficit, rapidly spreading inflammation or systemic illness requires assessment now.

Stop ibuprofen and seek medical help immediately for any allergic reaction, including hives. Faintness, bloody vomit, bloody or black stools, persistent stomach pain, chest pain, dyspnea or stroke symptoms require stopping and medical evaluation. Suspected overdose needs immediate help. [@ibuprofen-otc-200-us] [@wms-wound-2014-full]

For severe pain during extraction, arrange clinician-delivered analgesia. An experienced provider using an opioid must be able to recognize respiratory depression and support the airway. Consider naloxone availability for nonoral opioids. [@doi-10-1177-10806032241248422]

## Preventing infection in a fresh wound

**A shallow scrape and an open fracture.** A cleaned superficial abrasion with intact function and no independent transfer indication can receive local care and surveillance. A laceration near a fracture should be presumed to communicate with bone. Control bleeding. Before splinting, check distal pulse, refill and sensation. A cold poorly perfused foot calls for immediate reduction and splinting by a trained clinician, with the distal examination repeated immediately afterward. A well-perfused foot can proceed to irrigation, dressing and splinting. In either case, assess tetanus status and arrange rapid orthopedic transfer, with urgent vascular care for persistent ischemia. An absent pulse below a working tourniquet is expected. Maintain hemostasis and report the limits of that examination. [@who-bec-trauma] [@wms-wound-2014-full]

WMS indicates systemic antibiotics for open fractures and for mammalian bites to the hand. [@wms-wound-2014-full] Give the locally authorized first dose for an open fracture promptly. If none is available, request equipped retrieval or the earliest facility able to give it. [@who-bec-trauma]

**Adult water contamination.** Give the receiving clinician the type of water, wound depth, tissue loss and contamination on the first call. In its trauma consensus, the American Association for the Surgery of Trauma (AAST) generally advises against prophylaxis for simple lacerations unless wound or host factors increase risk. For trauma patients aged 16 years and older at risk from water contamination, AAST recommends 3–5 days of prophylaxis. For salt water it lists doxycycline plus ceftazidime, or a fluoroquinolone. [@aast-trauma-antibiotic-prophylaxis-2024] For fresh water its options are ciprofloxacin, levofloxacin or a third- or fourth-generation cephalosporin. For a devitalized bite, clean and leave the wound open, initiate exposure-appropriate prophylaxis under the trauma service’s protocol and arrange surgical debridement. The Hawai‘i cohort describes multidrug prophylaxis without a comparison group. [@aast-trauma-antibiotic-prophylaxis-2024] [@hawaii-shark-trauma]

**Adult open extremity fracture.** For an open extremity fracture at age 16 or older, start antibiotics within 1 hour of injury. Cover gram-positive organisms for Gustilo I and II and add gram-negative coverage for III. AAST describes 24 hours of fracture prophylaxis and allows shorter courses. [@aast-trauma-antibiotic-prophylaxis-2024] Even a small open fracture can be type III when grossly contaminated. Arrange washout and debridement within 24 hours of an open fracture. AAST advises against continuing fracture prophylaxis beyond 24 hours after soft-tissue coverage. [@aast-trauma-antibiotic-prophylaxis-2024] For a seawater open fracture, tell the trauma service the injury time, soil or water exposure, allergy history and first dose given. Ask which regimen covers the exposure and fracture grade, and when prophylaxis should stop given the operative findings. Give the indicated first dose even if presentation is late. The water course and fracture course have separate indications and the consensus supplies no universal combined regimen. [@aast-trauma-antibiotic-prophylaxis-2024]

### A child with a water-exposed wound

Children’s Health Queensland (CHQ) v7.0 advises pre-emptive antibiotics for severe water-contaminated injuries. Its course is 3 days without infection and 5 days for suspected infection when no pathogen has been identified. [@chq-water-wounds-2026] Cleaning and surveillance usually suffice for an uncomplicated scrape. A deep bite reaching a tendon needs surgical assessment even in an afebrile child. CHQ uses empiric water-wound pathways for prophylaxis and for established infection pending organism identification. [@chq-water-wounds-2026]

**Localized injury without systemic features.** For localized wounds needing antibiotics, CHQ lists oral doxycycline plus cefalexin for seawater, or oral trimethoprim-sulfamethoxazole for fresh, brackish or aquarium water. With soil or sewage contamination, it lists oral trimethoprim-sulfamethoxazole plus oral metronidazole. [@chq-water-wounds-2026] Check the formulation, weight band and maximum for each agent against CHQ page 4 if this is the treating service’s pathway. [@chq-water-wounds-2026]

**Deep or systemic injury.** Bone, joint or tendon involvement or systemic features indicate IV therapy. CHQ also considers IV therapy for high-risk children, including those with diabetes or immunocompromise. In the deep-injury or systemic-illness table, CHQ groups shark and crocodile bites with soil or sewage exposure even when the bite occurred offshore. [@chq-water-wounds-2026] For deep or systemic shark wounds without septic shock, CHQ lists IV cefepime plus metronidazole when there is no risk for methicillin-resistant Staphylococcus aureus (MRSA). With MRSA risk it pairs IV cefepime with IV lincomycin or clindamycin. [@chq-water-wounds-2026]

For a deep fin-spine wound in seawater without soil or sewage contamination, CHQ pairs IV ciprofloxacin with flucloxacillin in the absence of MRSA risk, or with lincomycin or clindamycin when there is risk. In septic shock this branch pairs IV ciprofloxacin with vancomycin and calls for infectious diseases input. [@chq-water-wounds-2026]

A shocked child just pulled from the water after a bite needs immediate assessment and control of blood loss. A child with an infected bite and septic shock needs pediatric sepsis treatment, prompt IV antibiotics, and urgent surgical care. Activate retrieval while treatment begins. For septic shock after a deep shark bite or soil or sewage exposure, the CHQ table places IV cefepime, vancomycin and either lincomycin or clindamycin with infectious diseases consultation in the MRSA risk row. A separate row for septic shock with penicillin anaphylaxis substitutes meropenem for cefepime and retains consultation. The no-risk cell has no separate shock instruction. If MRSA risk is absent or unclear, use the local pediatric sepsis pathway immediately with urgent infectious diseases advice while arranging transfer. [@chq-water-wounds-2026] [@chq-water-wounds-v7-grid] Switch to oral treatment as soon as clinically feasible and tailor therapy to culture and susceptibility. [@chq-water-wounds-2026]

Queensland’s dose table covers children older than 1 month through 18 years with normal renal function. Its oral doxycycline bands begin at 10 kg. [@chq-water-wounds-2026] For an infant aged 1 month or younger, a child with renal impairment or one outside the drug’s listed weight bands, obtain an individual agent, dose and interval from the pediatric team and pharmacist. Use available age-appropriate sepsis care for a systemically ill child during that call. At ages where adult and pediatric pathways overlap, give the receiving service the age and weight and ask which pathway applies. Include the decision and first dose in the handover. [@chq-water-wounds-2026] [@rcuk-paediatric-life-support-2025]

## Tetanus after injury

Under US Centers for Disease Control and Prevention (CDC) wound guidance, punctures, saliva-contaminated bites, open fractures and devitalized wounds are dirty or major wounds. Ask specifically about human immunodeficiency virus (HIV) infection. Clean the wound and assess vaccine history, HIV status and severe immunodeficiency. Provide indicated vaccine and tetanus immune globulin (TIG). CDC advises against antibiotics for tetanus prevention. [@cdc-tetanus-wound-guidance]

**Vaccine.** If the vaccination history is unknown or the primary series is absent or incomplete, give indicated age-appropriate vaccine for any wound. After a complete series, give a booster at 5 or more years for dirty or major wounds and at 10 or more years for clean minor wounds. [@cdc-tetanus-wound-guidance]

**Passive protection.** Give TIG 250 international units intramuscularly for a dirty or major wound with unknown, absent or incomplete vaccination, HIV or severe immunodeficiency. A clean minor wound never needs TIG. [@cdc-tetanus-wound-guidance]

A patient who completed the primary series and has a dirty puncture is due a booster on the fifth anniversary of the last dose. Before that anniversary, someone with HIV or severe immunodeficiency still needs TIG for the puncture. Arrange access to indicated products during transfer if they are unavailable in the field. [@cdc-tetanus-wound-guidance]

The 2014 WMS wound table excludes toxoid before 6 weeks of age. For an unvaccinated younger infant with a dirty puncture, give indicated TIG and arrange pediatric care for the vaccine schedule. [@cdc-tetanus-wound-guidance] [@wms-wound-2014-full] At exactly 6 weeks this exclusion no longer applies. An eligible unvaccinated infant with the same puncture needs age-appropriate toxoid as well as TIG. [@wms-wound-2014-full] [@cdc-tetanus-wound-guidance]

In the US, eligible children under 7 years receive diphtheria and tetanus toxoids and acellular pertussis vaccine (DTaP). From age 7 use Tdap or Td according to vaccination history and the age-appropriate schedule. [@cdc-tetanus-vaccine-recommendations] Tdap is the reduced-antigen tetanus, diphtheria and acellular pertussis vaccine. Td contains tetanus and diphtheria toxoids. A severe allergic reaction to a prior dose or a vaccine component contraindicates further doses of that vaccine. For a pertussis-specific contraindication at age 7 or older, CDC specifies Td instead of Tdap. [@cdc-tetanus-vaccine-recommendations] For a younger child with a pertussis-specific contraindication, have the pediatric immunization clinician select the product using CDC’s special guidance. Clarify the responsible component while providing indicated wound care and TIG. [@cdc-tetanus-vaccine-recommendations]

**When retrieval is delayed.** WMS 2014 Table 1 gives toxoid and immune globulin to all immunocompromised patients and differs from CDC on booster intervals. WMS 2014 advises temporizing oral antibiotics when evacuation of an unimmunized patient with a tetanus-prone wound will be delayed or logistically difficult. [@wms-wound-2014-full] In a service following US CDC guidance, antibiotics have no role solely to prevent tetanus. If evacuation will be difficult for that unimmunized patient, ask the treating physician whether the WMS temporizing approach applies under the service’s protocol. Clean the wound and expedite indicated vaccine and TIG while resolving the question, including when a vaccine allergy is reported. Fracture prophylaxis and treatment of infection are separate antibiotic indications. [@cdc-tetanus-wound-guidance] [@wms-wound-2014-full]

## Treating an infected coastal wound

Yesterday’s coral cut is now intensely painful and red beyond its edges. Ask about salt or brackish water, raw seafood juices, progression, liver disease and immunocompromise. Fever, hemorrhagic bullae, hypotension or confusion raise concern for invasive *Vibrio vulnificus*. Start appropriate antibiotics at suspicion and transfer urgently for surgical assessment. Support perfusion during retrieval. If the kit lacks a suitable antibiotic, arrange access to the first dose en route or at the earliest capable facility. [@cdc-vibrio-clinical] [@who-bec-trauma]

Culture the wound or hemorrhagic bullae. Obtain blood cultures for fever, hemorrhagic bullae or signs of sepsis. Send V. vulnificus isolates to a public health laboratory. [@cdc-vibrio-clinical] Collect specimens without delaying treatment or departure. Early antibiotics and early surgery improve survival in Vibrio wound infection. The surgical team should debride necrotic tissue. Severe infection may require fasciotomy or amputation. [@cdc-vibrio-clinical] Evacuate for early wound infection without appropriate antibiotics, progression despite antibiotics, fever or other systemic toxicity, palpable soft-tissue gas or concurrent hypothermia. [@wms-wound-2014-full] These are wound indications. WMS advises against empiric antibiotics solely for initial drowning care. [@wms-drowning-2024]

**A first dose for suspected Vibrio infection.** Intramuscular (IM) delivery depends on the presentation stocked. For suspected adult Vibrio wound infection, CDC recommends a third-generation cephalosporin such as ceftazidime 1–2 g IV or IM every 8 hours, plus doxycycline 100 mg orally or IV twice daily for 7–14 days. [@cdc-vibrio-clinical] CDC alternatives include a third-generation cephalosporin plus a fluoroquinolone (for example, ciprofloxacin 500 mg orally twice daily in an adult), or a fluoroquinolone alone. Adjust dosing for renal and hepatic function. [@cdc-vibrio-clinical] Neither the US FORTAZ bulk-package label nor the doxycycline capsule label lists *V. vulnificus* wound infection as a specific indication. [@fortaz-ceftazidime-injection-us] [@doxycycline-hyclate-capsules-us-label]

The FORTAZ pharmacy bulk package is restricted to pharmacy-prepared intravenous admixtures and requires further dilution. Its label prefers intravenous delivery in severe infection, especially with shock. [@fortaz-ceftazidime-injection-us] IM administration needs a suitable presentation. Ceftazidime or cephalosporin hypersensitivity contraindicates FORTAZ. Check the nature of a penicillin reaction and renal function. Renal accumulation can cause neurotoxicity. The prescriber should consult the label’s impaired renal function table for maintenance dosing. Hepatic dysfunction alone requires no adjustment on this label. [@fortaz-ceftazidime-injection-us]

The US doxycycline hyclate capsule is oral. Tetracycline hypersensitivity is a contraindication. For children aged 8 years or younger the label reserves use for severe or life-threatening illness when expected benefit outweighs risk, particularly without alternatives. [@doxycycline-hyclate-capsules-us-label] The label warns about tooth development during the latter half of pregnancy and in young children. Its cholera indication concerns a different disease. IV doxycycline requires an injectable formulation. In pregnancy, significant allergy or organ impairment, give the treating team the relevant history and available formulations. Ask which agent, route and dose can safely start now. Initiate appropriate available therapy under clinical protocol while arranging higher care. [@doxycycline-hyclate-capsules-us-label] [@fortaz-ceftazidime-injection-us] [@cdc-vibrio-clinical]

**A child with suspected invasive disease.** For children, CDC lists a third-generation cephalosporin plus either doxycycline or a fluoroquinolone. Adverse-effect concerns sometimes limit those options. Trimethoprim-sulfamethoxazole plus an aminoglycoside is an alternative. [@cdc-vibrio-clinical] CHQ’s discussion of dental safety in children younger than 8 cites short courses of doxycycline (under 21 days). [@chq-water-wounds-2026] The CHQ weight bands describe empiric water-wound care. For invasive *Vibrio*, CDC refers prescribers to the American Academy of Pediatrics *Red Book*, “Other Vibrio.” Give pediatric trauma and infectious diseases clinicians the suspected organism, age, weight, allergy history, renal function if known, perfusion and drugs on hand. Ask for the first safe regimen, dose and interval. Start appropriate available empiric therapy under the pediatric sepsis protocol during retrieval for surgical care. Narrow treatment to culture and susceptibility findings. [@cdc-vibrio-clinical] [@chq-water-wounds-2026]

## Handoff and prevention

At the boat-to-ambulance transfer, assign someone to maintain pressure and breathing support while another clinician reports. Include recovery and landing locations, times of injury and submersion, initial breathing, each wound and distal examination, tourniquet times and effects, current perfusion and respiratory support. Name the water exposure, drug allergies, immunization history and times of antibiotics and analgesia. Say what the team needs next. For example, if the boat lacks the needed antibiotic or oxygen, request an equipped intercept or earliest access ashore. Continue available care and transport. [@who-bec-trauma] [@cdc-vibrio-clinical]

Hawaiian shark safety advice reproduced by Scala and colleagues includes swimming with companions near assistance, following lifeguard advice, avoiding murky stream mouths after heavy rain and leaving calmly if a shark appears. [@hawaii-shark-trauma] Divers Alert Network advises avoiding coral contact, wearing a wetsuit or dive skin when feasible, carrying marine first-aid supplies and letting wounds heal before diving again. [@dan-coral-cuts] A practical application for a remote trip is to stow bleeding-control equipment within reach of the recovery crew and agree who can give rescue breaths and where an ambulance can meet the boat. [@anzcor-bleeding] [@wms-drowning-2024]

## References

- **anzcor-bleeding** — ANZCOR 9.1.1 First Aid for Management of Bleeding (accessed 2026-12-10)
- **hawaii-shark-trauma** — Shark-related injuries in Hawaii treated at a level 1 trauma center, original series (accessed 2026-12-10)
- **anzcor-marine-envenomation** — ANZCOR Guideline 9.4.5: First Aid Management of Marine Envenomation (accessed 2026-12-10)
- **dan-coral-cuts** — Divers Alert Network: Coral Scrapes and Cuts (accessed 2026-12-10)
- **wms-wound-2014-full** — Wilderness Medical Society Practice Guidelines for Basic Wound Management in the Austere Environment: 2014 Update
- **cdc-vibrio-clinical** — CDC clinical overview of vibriosis (accessed 2026-12-10)
- **cdc-tetanus-wound-guidance** — Clinical Guidance for Wound Management to Prevent Tetanus (accessed 2026-12-10)
- **wms-drowning-2024** — Wilderness Medical Society Clinical Practice Guidelines for the Treatment and Prevention of Drowning: 2024 Update
- **who-bec-trauma** — WHO–ICRC Basic Emergency Care: Trauma (accessed 2026-12-10)
- **aast-trauma-antibiotic-prophylaxis-2024** — Antibiotic prophylaxis in injury: an American Association for the Surgery of Trauma Critical Care Committee clinical consensus document - PMC (accessed 2026-12-12)
- **chq-water-wounds-2026** — Children's Health Queensland CHQ-GDL-63000 Management of water-immersed wound infections in children v7.0 (accessed 2026-12-12)
- **cdc-tetanus-vaccine-recommendations** — Tetanus Vaccine Recommendations | Tetanus | CDC (accessed 2026-12-12)
- **aha-heartsaver-changes-2025** — 2025 American Heart Association interim training materials, Heartsaver lesson plan changes (accessed 2026-12-12)
- **doi-10-1177-10806032241248422** — Wilderness Medical Society Clinical Practice Guidelines for the Treatment of Acute Pain in Austere Environments: 2024 Update
- **doxycycline-hyclate-capsules-us-label** — Doxycycline hyclate oral capsules, US prescribing information, DailyMed (accessed 2026-12-12)
- **fortaz-ceftazidime-injection-us** — fortaz ceftazidime injection us, DailyMed US prescribing information (accessed 2026-12-12)
- **ibuprofen-otc-200-us** — US OTC ibuprofen 200 mg tablet, DailyMed product label (accessed 2026-12-10)
- **tylenol-extra-strength-us-2026** — US OTC Tylenol Extra Strength 500 mg caplet label, July 2026 (accessed 2026-12-10)
- **aha-2025-part10-drowning-section** — Part 10: Adult and Pediatric Special Circumstances of Resuscitation: 2025 AHA Guidelines for CPR and ECC — Drowning section (extracted from the official Circulation PDF)
- **aha-redcross-2024-first-aid-full** — 2024 American Heart Association and American Red Cross Guidelines for First Aid (accessed 2026-12-10)
- **naemsp-traumatic-pneumothorax-full** — Traumatic Pneumothorax Care: NAEMSP position statement and resource document (accessed 2026-12-10)
- **rcuk-paediatric-life-support-2025** — Paediatric life support (accessed 2026-12-10)
- **nice-ng39-trauma-recommendations** — NICE NG39, Major trauma: assessment and initial management. Selected recommendations from the NICE guidance page, accessed 12 December 2026 (accessed 2026-12-12)
- **acs-acep-naemsp-hemorrhage-2023** — Prehospital Hemorrhage Control and Treatment by Clinicians: A Joint Position Statement (accessed 2026-12-10)
- **chq-water-wounds-v7-grid** — Children's Health Queensland CHQ-GDL-63000 Management of water-immersed wound infections in children v7.0 — visual check of page 3 (accessed 2026-12-20)
