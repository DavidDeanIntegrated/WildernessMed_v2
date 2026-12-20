---
id: trauma-hemorrhage
title: Hemorrhage Control — Tourniquets and Hemostatic Dressings
domain: trauma
created: '2026-12-10'
last_updated: '2026-12-15'
evidence_through: '2026-12-15'
status: draft
sources:
- acs-acep-naemsp-hemorrhage-2023
- aha-redcross-2024-first-aid-full
- arc-tourniquet-first-aid
- arc-hemorrhage-first-aid
- wms-wound-2014-full
- icar-medcom-multiple-trauma-2020-body
- nice-ng39-trauma-recommendations
- usfs-ems-tourniquet-2026
- cyklokapron-injection-us
- aha-heartsaver-changes-2025
- usfs-ems-txa-july26
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Act now
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Pooling, spurting, rapid or continuous flow, bleeding despite pressure
        or faintness signal danger.
      claim_ids:
      - H06
      source_ids:
      - aha-redcross-2024-first-aid-full
      - arc-hemorrhage-first-aid
      display_source_ids: []
    immediate_actions:
    - text: Once safe, press firmly on compressible bleeding and call emergency services
        now.
      claim_ids:
      - H01
      - H222
      - H16
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Unresponsive with absent or abnormal breathing? Position supine and follow
        the cardiopulmonary resuscitation algorithm.
      claim_ids:
      - H58
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Major loss, suspected internal bleeding or shock? Evacuate now, even after
        control. Don’t wait for consultation.
      claim_ids:
      - H13
      - H47
      - H131
      - H222
      source_ids:
      - aha-redcross-2024-first-aid-full
      - icar-medcom-multiple-trauma-2020-body
      - acs-acep-naemsp-hemorrhage-2023
      - wms-wound-2014-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: No signal? Send a helper if safe. Alone, lifesaving airway or bleeding
        care may come before leaving to call.
      claim_ids:
      - H223
      - H222
      - H116
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
  - id: E02
    label: Adult with life-threatening limb bleeding
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Civilian first aid starts with pressure. If life-threatening limb bleeding
        persists, apply a tourniquet now, preferably commercial.
      claim_ids:
      - H16
      - H139
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: For life-threatening compressible arterial limb bleeding, US joint guidance
        calls for a tourniquet if pressure fails or is impossible.
      claim_ids:
      - H156
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      display_source_ids: []
    - text: For life-threatening arterial limb bleeding, the Wilderness Medical Society
        (WMS) advises trained, equipped rescuers to consider a tourniquet first.
      claim_ids:
      - H216
      - H28
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    - text: No usable tourniquet? Press directly. Continue during placement if feasible
        without delaying it.
      claim_ids:
      - H120
      - H89
      - H182
      source_ids:
      - arc-tourniquet-first-aid
      - arc-hemorrhage-first-aid
      - acs-acep-naemsp-hemorrhage-2023
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E03
    label: Children
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Smaller losses can threaten infants and young children. Hypotension is
        late in children.
      claim_ids:
      - H73
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      - arc-hemorrhage-first-aid
      display_source_ids: []
    immediate_actions:
    - text: Press at or just above the injury first. Persistent life-threatening limb
        bleeding needs a fitting tourniquet. Adult-band advice excludes children under
        2 years.
      claim_ids:
      - H17
      - N10
      - H70
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      display_source_ids: []
    - text: Poor fit or failed occlusion? Press now. If the band is too large, clinicians
        pack large, deep wounds. Recheck often.
      claim_ids:
      - H88
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E04
    label: Windlass tourniquet
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Place 2–3 inches from the wound toward the trunk, off wound and joints.
        Follow device instructions.
      claim_ids:
      - H03
      - N01
      source_ids:
      - arc-tourniquet-first-aid
      display_source_ids: []
    - text: Prefer bare skin. US joint guidance reserves high and tight on the injured
        limb for sources unsafe or impossible to locate.
      claim_ids:
      - H09
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      display_source_ids: []
    - text: Buckle, pull tight, twist despite pain until bleeding stops or the rod
        turns no further. Clip securely.
      claim_ids:
      - H18
      source_ids:
      - arc-tourniquet-first-aid
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets:
    - text: Clinicians tighten until bleeding stops and the distal pulse disappears.
        Record time, keep the band visible and recheck both endpoints after moves
        and en route.
      claim_ids:
      - H05
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      display_source_ids: []
    contraindications: []
    warnings: []
  - id: E05
    label: First tourniquet fails
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: If bleeding persists after tightening, US joint guidance calls for a second
        band now, 2–3 inches from the first toward the trunk.
      claim_ids:
      - H14
      - N09
      - H61
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      display_source_ids: []
    - text: WMS places the second band immediately adjacent to the first on the side
        toward the trunk.
      claim_ids:
      - H30
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    - text: Still bleeding at maximum tension? Red Cross first aid permits a second
        band above the first toward the heart without specifying a distance.
      claim_ids:
      - H04
      source_ids:
      - arc-tourniquet-first-aid
      display_source_ids: []
    - text: Avoid joints and keep the first band tight. Recheck both bands and bleeding.
        Clinicians also check the distal pulse.
      claim_ids:
      - H220
      - H75
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      - arc-tourniquet-first-aid
      display_source_ids: []
    - text: No spare, no safe fit or continued bleeding? Press directly and summon
        help.
      claim_ids:
      - H68
      - H89
      - H94
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      - wms-wound-2014-full
      - arc-tourniquet-first-aid
      - icar-medcom-multiple-trauma-2020-body
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E06
    label: Tourniquet safety and conversion
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: First aiders leave bands tight. Never loosen for pain or routine checks.
        Clinicians unsure about exchange or release should maintain control and seek
        direction now. See “A long carry”.
      claim_ids:
      - H217
      - H110
      - H76
      - H35
      - H38
      - H195
      source_ids:
      - arc-tourniquet-first-aid
      - acs-acep-naemsp-hemorrhage-2023
      - wms-wound-2014-full
      - icar-medcom-multiple-trauma-2020-body
      display_source_ids: []
    - text: No reliable systolic reading? Even a reassuring clinical trend leaves
        US joint conversion eligibility unverified. Keep the band tight. Monitor during
        transport while seeking medical direction now.
      claim_ids:
      - H57
      - H11
      - H12
      - H111
      - H47
      - H76
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      - icar-medcom-multiple-trauma-2020-body
      - arc-hemorrhage-first-aid
      display_source_ids: []
  - id: E07
    label: Deep compressible wounds
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: For life-threatening bleeding, the Red Cross advises trained packing of
        suitable scalp, neck, shoulder, groin or back wounds, or limb wounds if no
        tourniquet is available.
      claim_ids:
      - H02
      source_ids:
      - arc-hemorrhage-first-aid
      display_source_ids: []
    - text: Press gauze or clean cloth deep against the source. Fill under pressure,
        cover and press with both hands until controlled.
      claim_ids:
      - H160
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      display_source_ids: []
    - text: Neck bleeding? Call now. Protect airway. No neck tourniquet. Joint guidance
        allows safe focal pressure or prompt trained packing where suitable. No timed
        trial. WMS favors pressure on the agent.
      claim_ids:
      - H198
      - H196
      - H197
      - H02
      - H214
      source_ids:
      - arc-hemorrhage-first-aid
      - acs-acep-naemsp-hemorrhage-2023
      - wms-wound-2014-full
      - icar-medcom-multiple-trauma-2020-body
      display_source_ids: []
    - text: Possible chest or abdominal penetration? Evacuate now. Limit packing to
        compressible external tissue.
      claim_ids:
      - H24
      - H47
      - H131
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      - arc-hemorrhage-first-aid
      - aha-redcross-2024-first-aid-full
      - icar-medcom-multiple-trauma-2020-body
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E08
    label: Hemostatic gauze, surface or packed
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: US joint guidance calls for at least 3 minutes of direct pressure after
        hemostatic gauze placement, including in children.
      claim_ids:
      - H19
      - N11
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      display_source_ids: []
    - text: WMS places the agent first, directly in the wound, with at least 5 minutes
        of pressure.
      claim_ids:
      - H20
      - N12
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Follow product and service instructions. Unsure or still bleeding? Keep
        pressing and seek help. Never delay a lifesaving tourniquet.
      claim_ids:
      - H21
      - H141
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      - wms-wound-2014-full
      - icar-medcom-multiple-trauma-2020-body
      display_source_ids: []
  - id: E09
    label: Surface pads and objects
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Check circulation before and after wrapping a controlled wound. Rebleeding?
        Remove the roller wrap, keep only the original surface pad and press at once.
      claim_ids:
      - H23
      - H219
      source_ids:
      - arc-hemorrhage-first-aid
      - acs-acep-naemsp-hemorrhage-2023
      - arc-tourniquet-first-aid
      display_source_ids: []
    - text: Leave embedded objects in place. Press and secure padding around them.
        Seek care. Place any needed limb tourniquet above the object.
      claim_ids:
      - H15
      source_ids:
      - arc-hemorrhage-first-aid
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E10
    label: Chest injury
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Open chest wound? Call now. Leave exposed or use clean, dry nonocclusive
        gauze or a vented seal. Monitor breathing. If worse, loosen or remove the
        dressing.
      claim_ids:
      - H22
      source_ids:
      - aha-redcross-2024-first-aid-full
      display_source_ids: []
    - text: Severe respiratory or circulatory compromise? Call for trauma help. Qualified
        mountain teams immediately decompress suspected tension pneumothorax.
      claim_ids:
      - H184
      - H92
      - H193
      source_ids:
      - icar-medcom-multiple-trauma-2020-body
      - nice-ng39-trauma-recommendations
      display_source_ids: []
    - text: Monitor for recurrence. If decompression fails or is unavailable, support
        breathing, request skilled help and evacuate now.
      claim_ids:
      - H189
      - H67
      - H47
      source_ids:
      - icar-medcom-multiple-trauma-2020-body
      - nice-ng39-trauma-recommendations
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E11
    label: Shock and handoff
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Fast weak pulse, rapid breathing, clammy pallor or confusion? Check for
        recurrent or hidden loss. Request blood-capable rescue. Insulate and monitor
        breathing, pulse and alertness.
      claim_ids:
      - H25
      - H42
      - H47
      - H59
      - H75
      source_ids:
      - arc-hemorrhage-first-aid
      - acs-acep-naemsp-hemorrhage-2023
      - icar-medcom-multiple-trauma-2020-body
      display_source_ids: []
    - text: Suspected pelvic fracture? Trained teams wrap over the greater trochanters
        without overtightening.
      claim_ids:
      - H87
      - H134
      - H100
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      - icar-medcom-multiple-trauma-2020-body
      display_source_ids: []
    - text: Major loss or traumatic brain injury? Relay injury time and prior tranexamic
        acid now for urgent clinician review of the “within 3 hours” window.
      claim_ids:
      - H130
      - H50
      - H51
      - H172
      - N55
      source_ids:
      - acs-acep-naemsp-hemorrhage-2023
      - icar-medcom-multiple-trauma-2020-body
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E12
    label: Destination
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications: []
    evacuation_criteria:
    - text: Major trauma usually needs a major trauma center. Regional plans may direct
        urgent treatment first at a trauma unit.
      claim_ids:
      - H26
      source_ids:
      - nice-ng39-trauma-recommendations
      display_source_ids: []
    - text: Evacuate despite control for vessel, nerve, tendon or joint injury, open
        fracture, large foreign body or hypothermia.
      claim_ids:
      - H27
      source_ids:
      - wms-wound-2014-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
---

## 30-Second Field Summary

**Act now.** Pooling, spurting, rapid or continuous flow, bleeding despite pressure or faintness signal danger. [@aha-redcross-2024-first-aid-full] [@arc-hemorrhage-first-aid] Once safe, press firmly on compressible bleeding and call emergency services now. [@aha-redcross-2024-first-aid-full] Unresponsive with absent or abnormal breathing? Position supine and follow the cardiopulmonary resuscitation algorithm. [@aha-redcross-2024-first-aid-full] Major loss, suspected internal bleeding or shock? Evacuate now, even after control. Don’t wait for consultation. [@aha-redcross-2024-first-aid-full] [@icar-medcom-multiple-trauma-2020-body] [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full] No signal? Send a helper if safe. Alone, lifesaving airway or bleeding care may come before leaving to call. [@aha-redcross-2024-first-aid-full]

**Adult with life-threatening limb bleeding.** Civilian first aid starts with pressure. If life-threatening limb bleeding persists, apply a tourniquet now, preferably commercial. [@aha-redcross-2024-first-aid-full] For life-threatening compressible arterial limb bleeding, US joint guidance calls for a tourniquet if pressure fails or is impossible. [@acs-acep-naemsp-hemorrhage-2023] For life-threatening arterial limb bleeding, the Wilderness Medical Society (WMS) advises trained, equipped rescuers to consider a tourniquet first. [@wms-wound-2014-full] No usable tourniquet? Press directly. Continue during placement if feasible without delaying it. [@arc-tourniquet-first-aid] [@arc-hemorrhage-first-aid] [@acs-acep-naemsp-hemorrhage-2023]

**Children.** Smaller losses can threaten infants and young children. Hypotension is late in children. [@acs-acep-naemsp-hemorrhage-2023] [@arc-hemorrhage-first-aid] Press at or just above the injury first. Persistent life-threatening limb bleeding needs a fitting tourniquet. Adult-band advice excludes children under 2 years. [@acs-acep-naemsp-hemorrhage-2023] Poor fit or failed occlusion? Press now. If the band is too large, clinicians pack large, deep wounds. Recheck often. [@acs-acep-naemsp-hemorrhage-2023]

**Windlass tourniquet.** Place 2–3 inches from the wound toward the trunk, off wound and joints. Follow device instructions. [@arc-tourniquet-first-aid] Prefer bare skin. US joint guidance reserves high and tight on the injured limb for sources unsafe or impossible to locate. [@acs-acep-naemsp-hemorrhage-2023] Buckle, pull tight, twist despite pain until bleeding stops or the rod turns no further. Clip securely. [@arc-tourniquet-first-aid] Clinicians tighten until bleeding stops and the distal pulse disappears. Record time, keep the band visible and recheck both endpoints after moves and en route. [@acs-acep-naemsp-hemorrhage-2023]

**First tourniquet fails.** If bleeding persists after tightening, US joint guidance calls for a second band now, 2–3 inches from the first toward the trunk. [@acs-acep-naemsp-hemorrhage-2023] WMS places the second band immediately adjacent to the first on the side toward the trunk. [@wms-wound-2014-full] Still bleeding at maximum tension? Red Cross first aid permits a second band above the first toward the heart without specifying a distance. [@arc-tourniquet-first-aid] Avoid joints and keep the first band tight. Recheck both bands and bleeding. Clinicians also check the distal pulse. [@acs-acep-naemsp-hemorrhage-2023] [@arc-tourniquet-first-aid] No spare, no safe fit or continued bleeding? Press directly and summon help. [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full] [@arc-tourniquet-first-aid]

**Tourniquet safety and conversion.** First aiders leave bands tight. Never loosen for pain or routine checks. Clinicians unsure about exchange or release should maintain control and seek direction now. See “A long carry”. [@arc-tourniquet-first-aid] [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full] [@icar-medcom-multiple-trauma-2020-body] No reliable systolic reading? Even a reassuring clinical trend leaves US joint conversion eligibility unverified. Keep the band tight. Monitor during transport while seeking medical direction now. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

**Deep compressible wounds.** For life-threatening bleeding, the Red Cross advises trained packing of suitable scalp, neck, shoulder, groin or back wounds, or limb wounds if no tourniquet is available. [@arc-hemorrhage-first-aid] Press gauze or clean cloth deep against the source. Fill under pressure, cover and press with both hands until controlled. [@acs-acep-naemsp-hemorrhage-2023] Neck bleeding? Call now. Protect airway. No neck tourniquet. Joint guidance allows safe focal pressure or prompt trained packing where suitable. No timed trial. WMS favors pressure on the agent. [@arc-hemorrhage-first-aid] [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full] [@icar-medcom-multiple-trauma-2020-body] Possible chest or abdominal penetration? Evacuate now. Limit packing to compressible external tissue. [@acs-acep-naemsp-hemorrhage-2023] [@arc-hemorrhage-first-aid] [@aha-redcross-2024-first-aid-full] [@icar-medcom-multiple-trauma-2020-body]

**Hemostatic gauze, surface or packed.** US joint guidance calls for at least 3 minutes of direct pressure after hemostatic gauze placement, including in children. [@acs-acep-naemsp-hemorrhage-2023] WMS places the agent first, directly in the wound, with at least 5 minutes of pressure. [@wms-wound-2014-full] Follow product and service instructions. Unsure or still bleeding? Keep pressing and seek help. Never delay a lifesaving tourniquet. [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full] [@icar-medcom-multiple-trauma-2020-body]

**Surface pads and objects.** Check circulation before and after wrapping a controlled wound. Rebleeding? Remove the roller wrap, keep only the original surface pad and press at once. [@arc-hemorrhage-first-aid] Leave embedded objects in place. Press and secure padding around them. Seek care. Place any needed limb tourniquet above the object. [@arc-hemorrhage-first-aid]

**Chest injury.** Open chest wound? Call now. Leave exposed or use clean, dry nonocclusive gauze or a vented seal. Monitor breathing. If worse, loosen or remove the dressing. [@aha-redcross-2024-first-aid-full] Severe respiratory or circulatory compromise? Call for trauma help. Qualified mountain teams immediately decompress suspected tension pneumothorax. [@icar-medcom-multiple-trauma-2020-body] [@nice-ng39-trauma-recommendations] Monitor for recurrence. If decompression fails or is unavailable, support breathing, request skilled help and evacuate now. [@icar-medcom-multiple-trauma-2020-body] [@nice-ng39-trauma-recommendations]

**Shock and handoff.** Fast weak pulse, rapid breathing, clammy pallor or confusion? Check for recurrent or hidden loss. Request blood-capable rescue. Insulate and monitor breathing, pulse and alertness. [@arc-hemorrhage-first-aid] [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body] Suspected pelvic fracture? Trained teams wrap over the greater trochanters without overtightening. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body] Major loss or traumatic brain injury? Relay injury time and prior tranexamic acid now for urgent clinician review of the “within 3 hours” window. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

**Destination.** Major trauma usually needs a major trauma center. Regional plans may direct urgent treatment first at a trauma unit. [@nice-ng39-trauma-recommendations] Evacuate despite control for vessel, nerve, tendon or joint injury, open fracture, large foreign body or hypothermia. [@wms-wound-2014-full]

## Recognize major loss, even when the wound looks dry

One hiker’s shallow cut stops oozing under a hand. Another has left a pool of blood on the trail and feels faint, though little fresh blood shows through the clothing. Treat the second patient for major loss now. Expose the source and look for other wounds. [@arc-tourniquet-first-aid]

Rapid or continuous flow, spurting, bleeding despite pressure, drowsiness, dizziness, chest pain or collapse after bleeding all signal danger. Death can follow within minutes. [@aha-redcross-2024-first-aid-full] [@arc-hemorrhage-first-aid]

Blood loss reduces cardiac output and oxygen delivery. A rapid weak pulse, fast breathing, pale or cool moist skin, thirst and altered responsiveness suggest shock. [@icar-medcom-multiple-trauma-2020-body] [@arc-hemorrhage-first-aid] Follow the trend through every transfer. Add serial blood pressures and pulse oximetry when available. Blood pressure is only a surrogate for perfusion. If blood pressure readings are unreliable or unavailable, track alertness, breathing, skin and pulse. Cold and anemia limit the value of capillary refill. [@icar-medcom-multiple-trauma-2020-body] [@arc-hemorrhage-first-aid]

**The quiet child.** Smaller losses can threaten infants and young children. Hypotension is late in children. [@acs-acep-naemsp-hemorrhage-2023] [@arc-hemorrhage-first-aid]

The July 2026 US Forest Service major trauma protocol lists pallor, altered mentation, changes in peripheral pulses or refill, rapid breathing and tachycardia as earlier clues to pediatric hypovolemia. [@usfs-ems-tourniquet-2026] For example, a pale child who stops interacting during the carry needs immediate reassessment and shock care even with a normal pressure.

### Organize the rescue

The 2020 International Commission for Mountain Emergency Medicine (ICAR MedCom) review addresses physicians and other advanced rescuers. Its recommendations draw partly on expert opinion and extrapolation to mountain care. In mountain multiple trauma, prioritize rescuer safety. Consider rapid removal from danger. Once safe, control massive external bleeding before the rest of the primary survey. [@icar-medcom-multiple-trauma-2020-body]

On a safe ledge, for example, one rescuer can compress the wound while another calls emergency medical services (EMS) and assesses airway and breathing. Unresponsive with absent or abnormal breathing? Position supine and follow the cardiopulmonary resuscitation algorithm. [@aha-redcross-2024-first-aid-full]

For potentially serious injury, activate emergency services immediately. Stay with the patient until trained help arrives when safe. [@aha-redcross-2024-first-aid-full] Use speakerphone for dispatcher coaching. A lone rescuer may need to open the airway or compress catastrophic bleeding before leaving briefly to signal. Summoning help need not wait for successful control. [@aha-redcross-2024-first-aid-full]

Without a signal, one companion might go for radio contact while another maintains pressure. Check for other wounds and reassess bleeding after moves. [@aha-redcross-2024-first-aid-full] [@arc-hemorrhage-first-aid] [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

Major loss, suspected internal bleeding or shock? Evacuate now, even after control. Don’t wait for consultation. [@aha-redcross-2024-first-aid-full] [@icar-medcom-multiple-trauma-2020-body] [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full]

### Position and airway

If neck, back, hip or pelvic injury is suspected and the patient is responsive and breathing normally, first aiders should leave the patient as found unless the area is unsafe. [@aha-redcross-2024-first-aid-full] An alert patient struggling to breathe should be free to choose the position that makes breathing easiest. [@aha-redcross-2024-first-aid-full]

For an alert person in shock who can safely be positioned and is breathing comfortably, lying supine is reasonable. The first aid option of raising the feet applies only in the absence of trauma. [@aha-redcross-2024-first-aid-full] Vomiting or declining alertness changes the airway risk. For a normally breathing person in shock at risk of airway obstruction or without continuous observation, the recovery position can help protect the airway. It may be unsuitable with spinal, hip or pelvic injury. [@aha-redcross-2024-first-aid-full]

**Airway threatened.** Summon skilled assistance immediately and keep the airway open with minimal movement. For airway obstruction, ICAR MedCom starts with a jaw thrust while minimizing neck movement. It advises oxygen, especially at high altitude, and consideration of advanced airway support for seriously impaired gas exchange. [@icar-medcom-multiple-trauma-2020-body]

### Preparation and exposure protection

**Before the trip.** Keep tourniquets immediately accessible and refresh bleeding-control skills regularly. [@acs-acep-naemsp-hemorrhage-2023] For example, practice reaching the kit one-handed, applying the model carried and finding the spare. Rehearse calling for help from a dead zone.

**Blood exposure.** Use gloves if available. Start lifesaving care immediately even without them, then wash your hands thoroughly afterward. [@arc-tourniquet-first-aid] A plastic bag can serve as a barrier, or an able patient can press with their own hand. [@arc-hemorrhage-first-aid]

## Match control to the source

### Direct pressure and the surface dressing

Support the injured part on a firm, flat surface and press directly over the source. The Red Cross favors a hemostatic dressing if available. [@arc-hemorrhage-first-aid]

Press firmly through cloth or gauze until bleeding stops, you are relieved, you cannot continue from exhaustion or the scene becomes unsafe. Apply an indicated limb tourniquet promptly. Keep pressure as feasible until it controls bleeding, even after it arrives. If alone, free your hands to apply the device as needed without delaying control. [@arc-hemorrhage-first-aid]

**Waiting for equipment.** If there is no tourniquet or it has yet to arrive, use direct pressure. [@arc-tourniquet-first-aid] The Red Cross duration guidance extends compression until the band has actually stopped the bleeding. [@arc-hemorrhage-first-aid]

**When it arrives.** Keep pressing during placement when hands are available. A lone rescuer may need both hands to apply the tourniquet immediately. Resume pressure at once if control fails. [@arc-hemorrhage-first-aid] [@arc-tourniquet-first-aid] [@acs-acep-naemsp-hemorrhage-2023]

### Hemostatic gauze, surface or packed

The 2023 US joint statement comes from the American College of Surgeons Committee on Trauma, American College of Emergency Physicians and National Association of EMS Physicians. US joint guidance calls for at least 3 minutes of direct pressure after hemostatic gauze placement, including in children. [@acs-acep-naemsp-hemorrhage-2023]

The 2014 Wilderness Medical Society (WMS) update favors impregnated gauze because brisk flow can wash powder away and some powders carry an embolization risk. WMS places the agent first, directly in the wound, with at least 5 minutes of pressure. [@wms-wound-2014-full] An ordinary pad underneath would separate the agent from the source.

These are minimum holds. If the wound is still bleeding, continue compression as feasible and escalate. When product instructions and service procedures conflict or are unavailable, ask medical control which hold applies while maintaining pressure and evacuating. [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full]

If a limb wound continues to bleed heavily, apply an indicated tourniquet without waiting for the minimum hold to elapse. The joint statement warns against delaying a second tourniquet while arterial bleeding continues. [@acs-acep-naemsp-hemorrhage-2023]

### Ordinary dressings and embedded objects

**Soak-through.** Keep the original pad and avoid stacking. If blood soaks through during manual pressure, you may add and replace one extra pad. [@arc-hemorrhage-first-aid] Escalate brisk loss immediately. If life-threatening limb bleeding persists without a usable tourniquet, continue pressure and pack a suitable deep wound if trained. If compression is unsafe or impossible, expedite trauma rescue. [@acs-acep-naemsp-hemorrhage-2023] [@arc-hemorrhage-first-aid] [@icar-medcom-multiple-trauma-2020-body]

**Dressing choice.** The 2024 civilian first aid guideline supports hemostatic dressings as an adjunct to direct pressure and gives weaker support to a pressure dressing once bleeding stops. [@aha-redcross-2024-first-aid-full] WMS favors a pressure dressing for maintenance in most wounds. [@wms-wound-2014-full]

**Wrapping and rebleeding.** Use a roller bandage to secure the dressing firmly once bleeding stops. Check circulation before and after wrapping a controlled wound. Rebleeding? Remove the roller wrap, keep only the original surface pad and press at once. [@arc-hemorrhage-first-aid] Add no more layers. Leave deep packing and any tourniquet in place during this surface maneuver. [@arc-hemorrhage-first-aid] [@acs-acep-naemsp-hemorrhage-2023] [@arc-tourniquet-first-aid]

**Distal circulation.** Check color, warmth and sensation beyond the injury. Ask about numbness or tingling. [@arc-hemorrhage-first-aid] A hand or foot that becomes cold or numb under an ordinary wrap needs immediate reassessment for constriction or deeper injury. Maintain focal pressure and evacuate urgently for suspected vascular compromise. [@arc-hemorrhage-first-aid] [@wms-wound-2014-full]

**Embedded objects.** Removal can abruptly worsen bleeding. Leave embedded objects in place. Press and secure padding around them. Seek care. Place any needed limb tourniquet above the object. [@arc-hemorrhage-first-aid]

**When hands are scarce.** The civilian guideline allows consideration of a pressure bandage or mechanical device when manual compression is impractical. It finds the benefit of pressure points uncertain. [@aha-redcross-2024-first-aid-full] WMS advises against pressure points because they can delay effective care. [@wms-wound-2014-full]

### Packing a deep wound

**Red Cross first aid.** For life-threatening bleeding, the Red Cross advises trained packing of suitable scalp, neck, shoulder, groin or back wounds, or limb wounds if no tourniquet is available. [@arc-hemorrhage-first-aid] Its bleeding instructions also call for direct pressure and set no timed trial before packing.

**US clinician consensus.** Identify the source, judge severity and start direct pressure where feasible. For life-threatening external hemorrhage, if direct pressure alone fails or is impossible, the joint statement recommends packing suitable wounds and using limb tourniquets for compressible arterial bleeding. [@acs-acep-naemsp-hemorrhage-2023]

A shallow groin cut that stops oozing under a hand may need only a dressing and observation for recurrence while you assess underlying injury. For example, pack a deep, compressible groin wound that continues to pour blood despite direct pressure when there is no room for a limb tourniquet. Plain gauze is an option. [@acs-acep-naemsp-hemorrhage-2023]

**Technique for a compressible external wound.** Press gauze or clean cloth deep against the source. Fill under pressure, cover and press with both hands until controlled. [@acs-acep-naemsp-hemorrhage-2023] If blood wells from the side wall of a tract, for example, maintain contact there as you fill the wound. Packing past the source can leave the vessel uncompressed. For hemostatic gauze, observe the applicable pressure minimum above. [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full]

**A tourniquet arrives after packing.** If life-threatening limb bleeding persists despite packing, apply a suitable tourniquet as soon as it arrives. If only scant oozing remains, maintain pressure and reassess. [@aha-redcross-2024-first-aid-full] [@arc-tourniquet-first-aid] [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full] Either patient may be in shock from earlier loss. Continue urgent evacuation after major bleeding, even with a dry wound. [@icar-medcom-multiple-trauma-2020-body]

**Choosing gauze.** Some products concentrate clotting factors. Others promote coagulation or adhere to tissue to form a barrier. [@acs-acep-naemsp-hemorrhage-2023] In a randomized emergency department trial of limb stab wounds, early control was more frequent with a hemostatic dressing plus pressure than with pressure alone. The civilian review found no first aid comparison establishing a best dressing. [@aha-redcross-2024-first-aid-full]

In mountain multiple trauma, ICAR MedCom recommends considering hemostatic dressings in preference to plain gauze. [@icar-medcom-multiple-trauma-2020-body] The mountain review favors chitosan gauze. Its Table 3 illustrates differences in compression time between products. Check the instructions for the actual dressing carried.

### Where external packing ends

Consider two back wounds. In an open laceration a trained rescuer may be able to compress the bleeding vessel directly. A puncture at the same site may lead into the chest or abdomen. The Red Cross includes the back among packing sites, but neither that list nor the joint external bleeding technique specifies a safe depth or guides packing inside a body cavity. [@arc-hemorrhage-first-aid] [@acs-acep-naemsp-hemorrhage-2023]

**When the tract is uncertain.** If internal bleeding is possible, arrange emergency transfer for definitive control. Maintain safe pressure on accessible external bleeding. The trauma team directs any deeper intervention. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body] For a possible open chest wound, use the chest pathway below. [@aha-redcross-2024-first-aid-full]

### Neck bleeding

WMS describes neck wounds and other noncompressible sites as unsuitable for direct pressure or tourniquets. It discusses hemostatic dressings in this setting and calls for pressure on the agent itself. [@wms-wound-2014-full] Its recommendation describes possible benefit where conventional methods are ineffective. It specifies no preliminary trial of ordinary pressure.

For life-threatening external neck bleeding, the joint algorithm includes direct pressure or packing. It permits junctional tourniquets only at the axilla or groin. [@acs-acep-naemsp-hemorrhage-2023] The Red Cross specifically includes the neck among sites for trained packing of life-threatening bleeding. [@arc-hemorrhage-first-aid]

**Field application.** Activate emergency evacuation immediately. Never put a tourniquet around the neck. A trained rescuer following WMS can place hemostatic gauze directly against an accessible external source and maintain pressure on it for the WMS minimum described above. Without an agent, a trained rescuer can use plain gauze or clean cloth under the joint packing technique. [@wms-wound-2014-full] [@acs-acep-naemsp-hemorrhage-2023]

If the source is inaccessible or the rescuer lacks packing skills, seek skilled help immediately. Maintain any safe external control within training, watch breathing continuously and treat airway obstruction at once. A companion can activate rescue and relay changes while the clinician works. [@aha-redcross-2024-first-aid-full] [@icar-medcom-multiple-trauma-2020-body]

### Junctional and trunk devices

For life-threatening external torso or junctional bleeding, joint guidance includes direct pressure and packing. It finds insufficient evidence for routine civilian use of junctional tourniquets. [@acs-acep-naemsp-hemorrhage-2023] ICAR MedCom suggests considering junctional tourniquets for axillary or inguinal bleeding and specialized expandable sponges for noncompressible trunk bleeding. [@icar-medcom-multiple-trauma-2020-body] The mountain recommendation is weak and rests on limited evidence.

The bleeding site and the site of vascular compression can differ. The joint statement describes a pneumatic belt placed on the abdomen for aortic compression. Its recommended durations are under 1 hour for aortic occlusion and under 4 hours for axillary or iliac occlusion. [@acs-acep-naemsp-hemorrhage-2023]

A separate pelvic belt uses pads or a bladder to occlude the iliac or femoral artery. The joint statement describes use for less than 4 hours. Evidence for junctional devices is limited even in larger children and teenagers. [@acs-acep-naemsp-hemorrhage-2023] Distinguish the arterial device from a binder used to stabilize a fractured pelvis.

Plan for a long carry before reaching these limits. The specialist team needs the device instructions and service protocol to decide eligibility and arrange alternative control. The stated durations give no release procedure. Maintain feasible external control and expedite transfer while arranging specialist care. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

### When a wound may enter the chest

Air drawn through a chest wall defect during inspiration suggests pleural communication. Activate rescue immediately. First aiders may leave the wound exposed or use clean, dry nonocclusive gauze or a vented seal. Trapped air can cause fatal tension pneumothorax. Watch breathing closely. If breathing worsens, loosen or remove the dressing and escalate immediately. [@aha-redcross-2024-first-aid-full]

**Chest injury with shock.** Assess breathing and use pulse oximetry when available. Massive hemothorax can cause both severe respiratory distress and major blood loss and requires immediate evacuation to a trauma center. [@icar-medcom-multiple-trauma-2020-body]

Consider a patient with chest bruising and major leg bleeding. Blood loss may explain hypotension, but assess for tension pneumothorax while controlling the limb bleeding. Severe distress with oxygenation that fails to improve or deteriorates heightens concern for tension. [@icar-medcom-multiple-trauma-2020-body]

**Advanced mountain rescue.** In mountain multiple trauma, ICAR MedCom calls for immediate consideration of tension pneumothorax with severe respiratory or circulatory compromise. When tension is suspected in that setting, decompress the pleural cavity immediately. [@icar-medcom-multiple-trauma-2020-body] A qualified operator should not wait for a saturation reading or imaging.

**Choice of procedure.** Needle decompression is a possible rapid first step in the mountain guidance, with more failures than tube thoracostomy. ICAR MedCom recommends minithoracostomy and gives weaker support to a pigtail catheter. In a spontaneously breathing patient, thoracostomy can create a sucking wound or cause a pneumothorax with respiratory compromise if tension was absent. [@icar-medcom-multiple-trauma-2020-body]

**National Institute for Health and Care Excellence (NICE).** For prehospital triage or intervention, assess suspected pneumothorax clinically. Consider extended focused assessment with sonography for trauma as an adjunct only if an equipped specialist team is immediately available and transfer will not be delayed. A negative chest scan cannot exclude pneumothorax. [@nice-ng39-trauma-recommendations]

For suspected tension pneumothorax, NICE requires hemodynamic instability or severe respiratory compromise before prehospital decompression. [@nice-ng39-trauma-recommendations] If expertise is available, NICE directs teams to use open thoracostomy instead of needle decompression. In spontaneously breathing patients follow with a chest drain through the thoracostomy. [@nice-ng39-trauma-recommendations]

**During evacuation.** Monitor for recurrent tension pneumothorax after decompression. [@nice-ng39-trauma-recommendations] If the patient fails to improve or decompression is unavailable, request a capable trauma team immediately. Reassess for tension and blood loss, support breathing and circulation, maintain external control and expedite transfer. [@icar-medcom-multiple-trauma-2020-body] [@nice-ng39-trauma-recommendations]

See the next chapter on chest and abdominal trauma for further assessment and procedural technique.

## Make a limb tourniquet effective

### When to reach for the device

**Civilian first aid.** The 2024 American Heart Association and American Red Cross guideline strongly recommends a tourniquet for life-threatening limb bleeding uncontrolled by direct pressure. Tighten until bleeding stops. [@aha-redcross-2024-first-aid-full] It assumes ready EMS access. Local protocols and advanced training take precedence over general first aid. The civilian bleeding guideline excludes tactical rescue, military conflict and mass casualties. [@aha-redcross-2024-first-aid-full]

The 2025 Heartsaver interim instructor update repeats the pressure condition and spells out the improvised band width in inches under “2024 Changes”. [@aha-heartsaver-changes-2025] The clinical authority here is the 2024 guideline. [@aha-redcross-2024-first-aid-full]

**Red Cross public instructions.** The Red Cross tourniquet page calls for use in life-threatening arm or leg bleeding and describes trained responders as ideal. [@arc-tourniquet-first-aid] The Red Cross bleeding page pairs direct pressure with a tourniquet for trained responders facing life-threatening limb bleeding. [@arc-hemorrhage-first-aid] Neither page specifies a timed pressure trial.

**US clinician consensus.** For life-threatening compressible arterial limb bleeding, US joint guidance calls for a tourniquet if pressure fails or is impossible. [@acs-acep-naemsp-hemorrhage-2023] In a child, start with pressure as described below.

**Wilderness care.** WMS advises appropriately trained rescuers with suitable equipment to consider a tourniquet first for life-threatening arterial limb bleeding. [@wms-wound-2014-full]

Lower-pressure bleeding often responds to compression alone. WMS supports a tourniquet for limb bleeding that fails to decrease substantially with less aggressive measures. [@wms-wound-2014-full]

For mountain multiple trauma, ICAR MedCom recommends direct compression first, then a modern windlass tourniquet for uncontrolled limb bleeding. [@icar-medcom-multiple-trauma-2020-body]

**During extraction.** The joint statement cautions against both delaying a lifesaving tourniquet and applying one when simpler methods such as pressure or packing suffice. [@acs-acep-naemsp-hemorrhage-2023]

Under the joint approach, a small wound that stays controlled beneath a pressure dressing needs no tourniquet for a rope transfer. If life-threatening arterial limb bleeding resumes whenever the rescuer lets go, apply a tourniquet before the move. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

### A small child and a large adolescent

Start with pressure at or immediately proximal to the injury. If exsanguinating limb bleeding continues, the joint statement calls for a suitable tourniquet. From age 2 years, an adult model may work if it fits and occludes. [@acs-acep-naemsp-hemorrhage-2023] Younger children fall outside that equipment recommendation. Place the pediatric patient’s tourniquet 2–3 inches proximal to the bleeding site. Recheck position and control frequently. [@acs-acep-naemsp-hemorrhage-2023]

**If the strap gaps on an infant**, press directly at once. When the device is too large, a trained rescuer should also pack a large, deep wound. [@acs-acep-naemsp-hemorrhage-2023]

**If bleeding continues under a fully tightened band on a large adolescent**, resume direct pressure immediately. A second band may fit. The Red Cross option below has no adult-only restriction. [@acs-acep-naemsp-hemorrhage-2023] [@arc-tourniquet-first-aid]

### Placement, tension and reassessment

Expose the limb and apply on bare skin whenever possible. The joint adult technique specifies a minimum distance of 2–3 inches proximal to the wound. [@acs-acep-naemsp-hemorrhage-2023] Red Cross first aid specifies **2–3 inches** from the wound toward the heart. Avoid the wound and joints. Follow the manufacturer’s instructions. Warn the patient about pain, fasten the buckle and pull out all slack. Twist the windlass rod despite pain until bleeding stops or the rod turns no further, then clip it securely. [@arc-tourniquet-first-aid]

**Source hidden.** When locating the source is unsafe or impossible, the joint technique allows placement as high and tight as possible on the injured limb. Reserve this approach for those circumstances. [@acs-acep-naemsp-hemorrhage-2023]

**Check the result.** For an indicated arterial tourniquet, tighten until bleeding stops and the distal pulse disappears. Arterial inflow against obstructed venous return can increase bleeding. [@acs-acep-naemsp-hemorrhage-2023]

**Document the time.** Record the application time, preferably on the patient or device. Leave the tourniquet visible. [@acs-acep-naemsp-hemorrhage-2023]

**Dry wound, persistent pulse.** Reassess the indication and correct inadequate tension if occlusion is still needed. Under the joint technique a pulse alone neither calls for a second band nor justifies release. [@acs-acep-naemsp-hemorrhage-2023]

### When the first tourniquet fails

Have a helper maintain pressure if possible. The guidance differs on how far above the first band to place the second.

- If bleeding persists after tightening, US joint guidance calls for a second band now, 2–3 inches from the first toward the trunk. [@acs-acep-naemsp-hemorrhage-2023]
- WMS places the second band immediately adjacent to the first on the side toward the trunk. [@wms-wound-2014-full] The extra width helps occlude the artery.
- Still bleeding at maximum tension? Red Cross first aid permits a second band above the first toward the heart without specifying a distance. [@arc-tourniquet-first-aid]

Avoid joints and keep the first band tight. Recheck both bands and bleeding. Clinicians also check the distal pulse. [@acs-acep-naemsp-hemorrhage-2023] [@arc-tourniquet-first-aid] For example, if the measured distance would put the second band on the knee, a team following WMS may have room for adjacent placement clear of the joint. The joint statement gives no alternate spacing for that situation. [@wms-wound-2014-full] [@acs-acep-naemsp-hemorrhage-2023]

No spare, no safe fit or continued bleeding? Press directly and summon help. [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full] [@arc-tourniquet-first-aid] Recheck the wound, distal pulse and device after each move and en route. [@acs-acep-naemsp-hemorrhage-2023]

### Equipment limits and inherited devices

A commercial tourniquet is probably superior to an improvised one. For improvisation, the first aid guideline considers a band at least 2 inches wide reasonable. [@aha-redcross-2024-first-aid-full] [@aha-heartsaver-changes-2025] WMS specifies a windlass and at least 4 cm of band width. A belt pulled tight by hand cannot reliably occlude an artery. [@wms-wound-2014-full] Width alone cannot guarantee control. Narrow bands increase pain and tissue injury. [@aha-redcross-2024-first-aid-full]

The association between prehospital placement and improved survival comes largely from observational studies. Much of the comparison between commercial and improvised devices comes from simulations and healthy adult volunteers. Pediatric head-to-head studies were lacking in the civilian review. [@aha-redcross-2024-first-aid-full]

**A bystander placed the band.** Ask what the rescuer saw before application. A trained clinician should reassess a bystander tourniquet for need, hemostasis and distal pulse. If still indicated, follow local guidance. If never or no longer indicated, the joint statement refers clinicians to its conversion instructions. [@acs-acep-naemsp-hemorrhage-2023]

When the original indication is doubtful, the usual conversion criteria may not fit. Maintain control and obtain immediate medical direction during transport if orders leave removal unclear. [@acs-acep-naemsp-hemorrhage-2023]

### Replacing an improvised device

**Replacement preserves arterial occlusion.** Conversion shifts control to a dressing or hemostatic agent. The joint statement discourages improvised tourniquets because they may fail. If improvisation is unavoidable, weigh that risk against the likely benefit. [@acs-acep-naemsp-hemorrhage-2023]

**Exchange and removal.** Once a commercial device is available, the joint statement calls for immediate placement proximal to the wound and removal of the improvised band. [@acs-acep-naemsp-hemorrhage-2023] The same statement warns against removing a tourniquet in shock or with ongoing uncontrolled bleeding. [@acs-acep-naemsp-hemorrhage-2023]

For a stable patient with an indicated improvised band, the practical sequence is to secure the commercial device, check control and remove the improvised one, then immediately recheck bleeding and pulse. If control is incomplete, keep working to stop the bleeding with pressure and effective tourniquet placement. [@acs-acep-naemsp-hemorrhage-2023]

**Bleeding controlled, shock persists.** For example, confusion and poor perfusion after bleeding stops still warrant shock care. The new device may be working perfectly while removal of the original remains in question. [@acs-acep-naemsp-hemorrhage-2023] [@arc-hemorrhage-first-aid] Section 4 III gives no stability condition for exchange. Section 4 IV leaves open whether the warning includes a redundant band while arterial occlusion continues. [@acs-acep-naemsp-hemorrhage-2023]

**While seeking direction.** Secure commercial control as soon as possible for an indicated improvised band. If shock or uncontrolled bleeding persists, preserve occlusion and resolve removal immediately through orders or medical control. [@acs-acep-naemsp-hemorrhage-2023]

If contact fails, follow service orders for that situation, sustain arterial control and continue emergency transport. Tell the receiving clinician which bands remain and when each went on. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

## A long carry and the decision to convert

Prolonged occlusion risks ischemic injury. Release can restart fatal bleeding. WMS describes minimal complication risk through 2 hours of application, with individual variation in limb tolerance. [@wms-wound-2014-full] Neither elapsed time nor a cold foot alone warrants release. WMS advises against intermittent release to perfuse the limb. [@wms-wound-2014-full]

**US clinician precautions.** The joint statement also warns against loosening for pain or removing a band during shock or uncontrolled bleeding. [@acs-acep-naemsp-hemorrhage-2023]

### Temporary rescue control and professional conversion

**Who can act?** Red Cross first aiders leave tourniquets tight. Only medical professionals may loosen or remove them. [@arc-tourniquet-first-aid] The US joint statement reserves conversion from either commercial or improvised tourniquets to a pressure dressing or hemostatic agent for trained medical professionals. [@acs-acep-naemsp-hemorrhage-2023] A failed call by itself gives no authority to release a tourniquet.

**Urgent movement.** A team may need to move a patient off an unstable slope before it can secure a dressing. WMS supports temporary tourniquet use by trained rescuers with suitable equipment when logistics demand immediate control, including urgent movement or mass casualties. For this brief maneuver, release as soon as a proper dressing is in place and retighten if bleeding recurs. [@wms-wound-2014-full]

WMS specifies appropriate training without naming a medical credential for this short maneuver. A companion trained only in ordinary first aid should leave the device tight. A rescue team must establish what its own protocol permits. [@arc-tourniquet-first-aid] [@wms-wound-2014-full]

**Prolonged use.** Once application exceeds 2 hours, WMS advises leaving the device in place until definitive medical evaluation. [@wms-wound-2014-full] At exactly two hours this restriction has yet to apply. Time alone never authorizes release.

**Mass casualties.** When casualties exceed resources, the joint statement sets aside its usual algorithm and prioritizes rapid hemorrhage control by triage acuity. [@acs-acep-naemsp-hemorrhage-2023]

### Joint criteria for prolonged transport

For a correctly indicated commercial or improvised tourniquet, the joint statement requires all of the following before considering conversion. Expected transport to immediate surgical support exceeds 2 hours. Time since application is less than 6 hours. There is no shock and no complete or near-complete amputation. The wound can be watched for rebleeding throughout transport. [@acs-acep-naemsp-hemorrhage-2023]

**Two clocks.** Exactly two hours to surgical capability fails the transport test. Exactly six hours since application fails the elapsed-time test. If the time of application is unknown, ask the first rescuer. If timing or any other criterion remains uncertain, maintain occlusion and seek medical direction during evacuation. [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full] [@icar-medcom-multiple-trauma-2020-body]

**Measured pressure.** For conversion, the joint statement defines shock as systolic pressure below 90 mm Hg at ages 10–64 years or below 110 mm Hg at age 65 years and older. [@acs-acep-naemsp-hemorrhage-2023]

For example, at age 64 a systolic pressure of 90 mm Hg meets the pressure criterion. At age 65 the same reading excludes conversion. At 110 mm Hg the older patient meets only the pressure part of the test. A falling pressure or declining alertness after major loss calls for immediate shock care even if the last reading met the pressure criterion. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body] [@arc-hemorrhage-first-aid]

**When the cuff fails.** In that older patient, follow changes in alertness, pulse and skin to detect worsening perfusion. No reliable systolic reading? Even a reassuring clinical trend leaves US joint conversion eligibility unverified. Keep the band tight. Monitor during transport while seeking medical direction now. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

**Younger children.** The joint conversion criteria give no systolic threshold below age 10 years. [@acs-acep-naemsp-hemorrhage-2023] The statement applies the same conversion principles to children. Keep the device effective, monitor and evacuate while asking pediatric medical control immediately how to assess shock for conversion. Do not extrapolate the adult threshold. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

**Interrupted observation.** Even with a qualifying pressure and both times in range, a rope lowering that will hide the wound prevents observation for rebleeding. Keep the band tight through the move and reassess as soon as the wound is accessible. [@acs-acep-naemsp-hemorrhage-2023]

### Where release advice differs

For mountain multiple trauma, ICAR MedCom suggests release only after arrival at definitive care and advises against releasing to check for bleeding. [@icar-medcom-multiple-trauma-2020-body]

Consider an intact limb just over two hours after appropriate application. The patient has no shock, meets the age-specific pressure criterion, and faces more than two hours of travel to surgical help. The crew can watch the wound throughout the carry. The joint criteria allow a trained clinician to consider conversion. WMS advises continued occlusion pending definitive medical evaluation. [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full] [@icar-medcom-multiple-trauma-2020-body]

**Applying these recommendations.** Follow applicable orders. If they leave release uncertain, maintain effective occlusion and consult medical control during urgent evacuation. WMS leaves open whether remote assessment qualifies as definitive evaluation. [@acs-acep-naemsp-hemorrhage-2023] [@wms-wound-2014-full] [@icar-medcom-multiple-trauma-2020-body] If contact fails and authority remains unclear, continue effective occlusion and transport.

### Authorized joint procedure

1. **Prepare a backup.** Place a new backup loosely 2–4 inches proximal to the wound. If the original occupies that area, put the backup proximal to the original. [@acs-acep-naemsp-hemorrhage-2023] If you cannot place the backup safely or watch for rebleeding throughout transport, keep the original tight and expedite evacuation. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]
2. **Establish compression.** Apply a pressure dressing, with hemostatic gauze if desired and available. Observe the minimum compression time for hemostatic gauze. Release the original windlass and monitor for immediate and delayed bleeding throughout transport. [@acs-acep-naemsp-hemorrhage-2023] A dry wound can bleed again as arterial spasm resolves.
3. **Restore occlusion if needed.** If bleeding recurs despite the dressing, tighten the new backup first. If bleeding continues, tighten the original if commercial and replace any improvised device with a commercial one. Reassess all tightened devices for control. [@acs-acep-naemsp-hemorrhage-2023] If equipment fails, maintain direct pressure while securing further help and continuing emergency transport. [@acs-acep-naemsp-hemorrhage-2023] [@arc-tourniquet-first-aid] [@icar-medcom-multiple-trauma-2020-body]

If shock complicates replacement, maintain control and address removal of the improvised device as in **Replacing an improvised device**. [@acs-acep-naemsp-hemorrhage-2023]

### US Forest Service EMS example, July 2026

This example applies only to Forest Service crews under the relevant orders. Protocol changes require initial approval by the unit or regional medical advisors and final approval by the National EMS Medical Director. Forest Service procedure 1430 makes application a standing order for all its EMS providers. Conversion lists all EMS levels without that standing-order designation. General policy favors continuing treatment unless online medical control directs discontinuation, subject to specific protocols. [@usfs-ems-tourniquet-2026]

Standing orders may proceed before medical control contact. Unless specified otherwise, carry them out in sequence. [@usfs-ems-tourniquet-2026]

**Initial control.** Procedure 1430 covers massive life-threatening limb bleeding, including traumatic arm or leg amputation, and limb bleeding in austere conditions with limited resources or ability to apply direct pressure. Avoid application when other measures suffice. Lifesaving use has no absolute contraindication. [@usfs-ems-tourniquet-2026]

**Routine placement.** Expose the injury and place the band directly on skin 2–3 inches above the wound, off joints. Remove slack, tighten until bleeding stops and the distal pulse is absent, secure the device and record the time. [@usfs-ems-tourniquet-2026]

**Rapid placement.** When threats or difficulty locating the source demand rapid placement, procedure 1430 directs crews to go high and tight on the injured limb. [@usfs-ems-tourniquet-2026]

#### Reassessing an inherited or high tourniquet

Reassess a tourniquet applied by law enforcement, a bystander or a first responder, or placed high and tight in austere conditions. Check that bleeding has stopped and distal pulses are absent. Apply direct pressure if needed. Step 4 directs crews to place a second tourniquet either on bare skin 2–3 inches above the wound or alongside a correctly positioned first device. [@usfs-ems-tourniquet-2026]

**Incomplete control.** For ongoing bleeding, press as needed and apply the second device promptly. Recheck bleeding and pulse. A persistent distal pulse indicates inadequate tension even with a dry wound. [@usfs-ems-tourniquet-2026] Correct inadequate tension and reassess. Step 4 applies in this reassessment sequence.

The service notes that severe thigh bleeding often requires a second device and placement may need to be more proximal. [@usfs-ems-tourniquet-2026]

Here the measured option starts at the wound. The US joint technique measures from the first band and specifies failed hemostasis. Its trigger and distance do not define Forest Service policy. [@acs-acep-naemsp-hemorrhage-2023]

**Effective first band.** Bleeding has stopped and the distal pulse is absent. Step 3 qualifies direct pressure with “if needed.” Step 4 directs a second device without a failure condition. The precaution against unnecessary application leaves a question when the first device is fully effective. [@usfs-ems-tourniquet-2026]

Maintain control and urgent transport. Follow explicit agency orders. If they leave duplication unresolved, ask online medical control immediately whether to add another band. If unreachable, follow section 0020 below. [@usfs-ems-tourniquet-2026] [@icar-medcom-multiple-trauma-2020-body]

#### Medical direction and failed contact under section 0020

Check the patient care protocol as well as the procedure. A listed provider level alone does not establish a standing order to discontinue treatment. Contact online medical control for concerns about care or transport, absent or inadequate guidance, or when directed. A designated communication-failure order requires reasonable unsuccessful contact attempts and documentation. [@usfs-ems-tourniquet-2026]

In the United States, follow the local EMS medical advisor’s contact plan. If local options fail, national medical control is available as backup. Leave a detailed message if unanswered. Abroad, direction defaults to the National Medical Director and practice is capped at emergency medical technician level. [@usfs-ems-tourniquet-2026] For international deployment, notify the EMS program office on receipt of the assignment as specified in section 0020.

**Failed contact.** Use the applicable protocol, local communication-failure policy and best judgment. Record all contact attempts, care and reasoning in the patient care report. Keep trying even after delivery. Medical-control-only orders still require approval. [@usfs-ems-tourniquet-2026] If authority to discontinue remains uncertain, keep the device effective and proceed with urgent evacuation while seeking direction. [@usfs-ems-tourniquet-2026] [@icar-medcom-multiple-trauma-2020-body]

#### Forest Service conversion

**Eligibility.** Check discontinuation authority first. If other measures can control bleeding, procedure 1430 calls for every effort to convert before 2 hours of use. Shock, amputation, inability to monitor closely for rebleeding, more than 6 hours on, or tactical or medical reasons against transition preclude removal. [@usfs-ems-tourniquet-2026]

Exactly two hours misses the early goal. Exactly six hours does not meet the service time exclusion, though it fails the joint criterion. At either boundary, assess every other exclusion and follow the applicable orders. If eligibility remains uncertain, maintain control and seek direction during evacuation.

**Authorized procedure.** Pack with gauze and maintain pressure until bleeding can be controlled. Apply a pressure bandage. Release slowly over 1 minute while watching for rebleeding and continue to reassess. If bleeding is uncontrolled, retighten and leave the device for removal at definitive care. [@usfs-ems-tourniquet-2026]

After successful conversion, loosen the device and move it just above the dressing for possible reuse. Document findings, treatments and times regardless of outcome. [@usfs-ems-tourniquet-2026]

## Shock care during evacuation

### A dry wound and a deteriorating patient

After a fall, a packed groin wound stays dry but the patient becomes pale and less responsive. Recheck external control, airway and breathing immediately. Look for other wounds, major chest injury and concealed abdominal or pelvic loss. For suspected hemorrhagic shock, request blood-capable rescue while controlling external loss and evacuating urgently. Do not wait for blood or imaging to become available. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

**Consider the pelvis.** Suspect pelvic fracture after severe blunt trauma or with pain on pelvic examination, hypotension, an examination compromised by altered mentation or distracting injury, or lower limb amputation from blast or high-energy trauma. The joint statement recommends circumferential compression for suspected fracture. [@acs-acep-naemsp-hemorrhage-2023]

The field examination may not distinguish a stable from an unstable pattern. ICAR MedCom suggests a carefully positioned pelvic binder for pelvic fracture and stresses the need for training. [@icar-medcom-multiple-trauma-2020-body] A concerning mechanism alone can meet the joint indication even if the following examination reveals no movement.

**Examination.** During the secondary survey, compress the iliac crests toward the midline without distracting the pelvis. Instability or crepitus calls for a circumferential wrap. [@acs-acep-naemsp-hemorrhage-2023]

**Placement.** Center the circumferential wrap over the greater trochanters. [@acs-acep-naemsp-hemorrhage-2023] Avoid overtightening and watch for pressure injury during prolonged use. [@acs-acep-naemsp-hemorrhage-2023]

**Possible abdominal organ injury.** A binder aims to close a disrupted pelvic ring. Internal organ bleeding can coexist and may require surgery or interventional radiology. If a suitable binder or trained operator is unavailable, continue external control, protect perfusion and temperature and expedite transfer. [@icar-medcom-multiple-trauma-2020-body] [@acs-acep-naemsp-hemorrhage-2023]

### Protect temperature and perfusion

For severe bleeding the joint statement recommends maintaining normal body temperature. [@acs-acep-naemsp-hemorrhage-2023] Extricate a hypothermic trauma patient from the cold. Combine a vapor barrier and whole-body insulation with external warming. [@icar-medcom-multiple-trauma-2020-body] Shelter the patient and insulate from the ground. External heat works particularly well over the chest, back and axillae. Guard against burns, especially from chemical packs near supplemental oxygen. Keep tourniquets visible and wounds accessible through the wrap. [@icar-medcom-multiple-trauma-2020-body] [@acs-acep-naemsp-hemorrhage-2023]

### Blood and fluids

**Blood available.** For signs of hemorrhagic shock, the joint statement recommends prehospital blood products whenever available through a coordinated field and hospital transfusion protocol. [@acs-acep-naemsp-hemorrhage-2023] The pressure thresholds for tourniquet conversion do not determine transfusion eligibility.

**Product choice.** Whole blood is preferred to packed red cells. When using components and both plasma and packed red cells are available, give both in a 1:1 ratio starting with plasma. [@acs-acep-naemsp-hemorrhage-2023]

**Calcium during transfusion.** The joint statement links transfusion to hypocalcemia and recommends calcium gluconate replacement according to the number of units transfused. [@acs-acep-naemsp-hemorrhage-2023]

Follow the service transfusion protocol for selection, storage, warming and calcium replacement. Track each unit and manage and report complications through the program. [@acs-acep-naemsp-hemorrhage-2023] Tell the receiving team what calcium has already been given. If the protocol leaves replacement unclear, notify the transfusion clinician immediately while continuing hemorrhage control and transport.

**Possible pregnancy.** An early pregnancy may be unrecognized. Exposure to Rhesus (Rh) positive blood can cause maternal sensitization. Most systems described in the joint statement favor indicated transfusion despite that risk. After Rh-positive transfusion, coordinate with the trauma center so patients of childbearing potential receive Rh immune globulin if indicated. [@acs-acep-naemsp-hemorrhage-2023]

**Blood unavailable.** Continue control, warming and urgent transport. Qualified mountain teams use their service resuscitation protocol. With no access or equipment, maintain feasible compression and monitor clinical perfusion while requesting advanced support. [@icar-medcom-multiple-trauma-2020-body]

**Access for mountain multiple trauma.** Establish at least one large-bore intravenous line for fluids. If fluid and drug delivery are required and intravenous access remains impossible after 3 attempts, establish intraosseous access. Volume delivery by this route is slower. [@icar-medcom-multiple-trauma-2020-body] Access for fluids does not establish the route for a particular drug.

**Crystalloid timing.** ICAR MedCom recommends judicious rapid volume replacement to restore cardiac preload, with timing tied to bleeding control. Cold fluids can worsen hypothermia and coagulopathy. [@icar-medcom-multiple-trauma-2020-body]

ICAR MedCom specifies a normal saline bolus to effect after control of bleeding. For balanced crystalloid such as lactated Ringer’s, it specifies a bolus with bleeding control. Excess saline risks kidney injury and metabolic acidosis. Excess balanced fluid may worsen traumatic brain injury. [@icar-medcom-multiple-trauma-2020-body]

For example, a casualty still bleeding into the abdomen and one with a controlled limb wound may both have poor perfusion. The first needs rapid definitive control. The second may receive saline to effect under protocol. Table 4 gives no routine rapid saline order during uncontrolled loss. It leaves the exact timing of balanced fluid during partial control to clinical judgment. [@icar-medcom-multiple-trauma-2020-body]

In practice, reassess bleeding, alertness, pulse and response after each bolus, including blood pressure when available. The resuscitation clinician directs fluid choice, volume and repetition under the service protocol. [@icar-medcom-multiple-trauma-2020-body]

### Pressure goals and brain injury

For previously normotensive patients, ICAR MedCom sets a general mean arterial pressure goal of at least 65 mm Hg. Follow consciousness and clinical perfusion as well as blood pressure. [@icar-medcom-multiple-trauma-2020-body]

**Uncontrolled bleeding.** ICAR MedCom allows permissive hypotension during uncontrolled hemorrhage. For traumatic brain injury it separately suggests a systolic pressure of at least 110 mm Hg. [@icar-medcom-multiple-trauma-2020-body]

The joint statement describes minimizing crystalloid and accepting lower pressures only under local protocols in patients without brain injury who maintain mental status. [@acs-acep-naemsp-hemorrhage-2023] Declining alertness during a carry requires immediate reassessment of bleeding, oxygenation and perfusion. Reconsider any permissive hypotension strategy with the resuscitation clinician.

**When brain injury coexists.** Reduced pressure can aggravate cerebral ischemia. ICAR MedCom describes the conflict between the two goals as unstudied in adults. Maintain oxygenation, protect cerebral perfusion and expedite rescue while the trauma physician directs resuscitation for the combined injuries. Children also need timely hemodynamic support. [@icar-medcom-multiple-trauma-2020-body]

### Tranexamic acid

Tranexamic acid (TXA) slows fibrin breakdown. It cannot close an injured vessel. [@cyklokapron-injection-us] Relay the injury time and any prior dose at first contact. Control bleeding and evacuate while the clinical team assesses eligibility. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

#### Choose one authorized course

The US joint statement addresses severe, life-threatening external bleeding. Its resuscitation section also discusses truncal injury. For suspected isolated internal bleeding, the trauma prescriber should check eligibility immediately under the applicable pathway. Continue external control where possible and expedite definitive care. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

**Authorization.** Before dosing, check eligibility, contraindications, prior exposure, product, dose, route, dilution, final concentration, rate and full course. A prescriber-approved standing order covering this patient and product can supply direction where permitted. [@cyklokapron-injection-us] [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

For US CYKLOKAPRON, review the product exclusions below. Both initial infusions described here deliver more drug per minute than the labeled diluted rates. Confirm the intended off-label rate. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body] [@cyklokapron-injection-us]

- **US clinician consensus.** The joint statement advises considering prehospital tranexamic acid within 3 hours of injury. It describes 1–2 g by intravenous infusion in 100 mL of normal saline or lactated Ringer’s over 10 minutes. [@acs-acep-naemsp-hemorrhage-2023] The authors described the evidence as evolving.
- **Advanced mountain rescue.** For mountain multiple trauma, ICAR MedCom recommends tranexamic acid within 3 hours of trauma and describes 1 g intravenously over 10 minutes followed by 1 g intravenously over 8 hours. [@icar-medcom-multiple-trauma-2020-body]

**Already treated.** Together the two mountain infusions deliver 2 g. [@icar-medcom-multiple-trauma-2020-body] A patient who received the full joint infusion has no second dose scheduled under that statement. A patient who finished only the mountain loading infusion still needs the follow-on infusion under that course. Verify what was ordered and delivered before continuing. Neither society gives a universal trauma maximum or a rescue dose for ongoing loss. Reassess control and expedite definitive treatment. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

**At the time boundary.** Both societies say “within 3 hours” without specifying inclusion of the exact boundary or whether the initial infusion must finish by then. Neither supports a later start. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body] The mountain continuation does not extend the window for starting treatment.

At exactly three hours, with uncertain injury time or if the loading infusion would cross the boundary, use the authorized order if it resolves that question. Teams authorized to proceed without live contact need not wait for a call.

If orders leave a dose in doubt, withhold that dose and contact the trauma prescriber immediately. Involve pharmacy for preparation or dosing questions. Maintain bleeding control and evacuation even if contact fails. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body] [@cyklokapron-injection-us]

**Children.** Use the authorized pediatric trauma pathway for children. Neither society regimen specifies a pediatric adjustment. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body] [@cyklokapron-injection-us] If eligibility or dosing is unclear, seek pediatric trauma direction immediately during rescue.

#### Forest Service EMS example for TXA, July 2026

**Authority.** This example applies only to Forest Service teams operating under the relevant orders. Under General Considerations on page 14, the specific patient care protocol sets the dose. Medication pages are informational. Expanded scope requires additional training and sign-off by the local EMS medical advisor. [@usfs-ems-txa-july26]

**Who can give trauma TXA.** The trauma chart marks TXA for advanced emergency medical technicians, Parkmedics and paramedics. All three require expanded scope. The emergency medical technician entry on page 286 covers expanded topical use only. [@usfs-ems-txa-july26] [@usfs-ems-tourniquet-2026] On international deployment the emergency medical technician ceiling rules out this expanded intravenous or intraosseous trauma role. See **Medical direction and failed contact** for scope and contact requirements. [@usfs-ems-txa-july26]

**Acting on orders.** Proceed promptly when orders clearly authorize this clinician to treat this patient with the verified product, dose, route and rate. Retrieving the medication page is not an additional condition. If uncertain, contact online medical control immediately while continuing care and transport. [@usfs-ems-txa-july26] [@usfs-ems-tourniquet-2026] [@icar-medcom-multiple-trauma-2020-body]

Use the complete patient care protocol for the resuscitation sequence. If the brain injury branch applies, the chart directs the crew to traumatic brain injury protocol 2307. Follow that protocol for the next decision. The mountain recommendation does not establish agency authority. [@usfs-ems-txa-july26] [@usfs-ems-tourniquet-2026] [@icar-medcom-multiple-trauma-2020-body]

**Adult eligibility.** The trauma indications in entry 3175 on page 286 specify age 15 years or older, traumatic hemorrhagic shock and injury within the last 3 hours. They also require obvious external wound bleeding from neck to mid-thigh, suspected severe internal injury from blunt or penetrating trauma, or both. [@usfs-ems-txa-july26]

The vital sign criterion is sustained heart rate above 110 beats/min or sustained systolic pressure at or below 90 mm Hg, or both. The page advises TXA as soon as possible when all criteria are met. [@usfs-ems-txa-july26] It does not define how long the abnormality must persist.

For example, a sustained heart rate of 110 beats/min falls short. At that rate, sustained systolic pressure of 90 mm Hg meets the vital sign criterion. All other indications still apply. [@usfs-ems-txa-july26]

**Exclusions.** Entry 3175 lists nonhemorrhagic shock, hemorrhagic shock stabilized by other hemostatic interventions and age under 15 years as contraindications. Its pediatric row says “Not Indicated” for ages 0–14 years. [@usfs-ems-txa-july26]

A patient whose shock has resolved after hemostasis falls under the stabilization exclusion. Persistent shock despite a dry wound warrants an immediate search for concealed loss. If ongoing hemorrhage is uncertain, seek medical direction now while continuing shock care and evacuation. [@usfs-ems-txa-july26] [@usfs-ems-tourniquet-2026] [@icar-medcom-multiple-trauma-2020-body]

**Adult trauma pathway.** In major trauma protocol 2300 on page 231, the shock or hypotension pathway leads from the saline box to TXA for uncontrolled bleeding with shock. For eligible adults the chart specifies 2 g intravenously or intraosseously in 100 mL of normal saline over 10 minutes. [@usfs-ems-txa-july26] Hypotension alone does not meet the TXA condition. The box gives no repeat schedule or cumulative maximum.

**Product check.** For US CYKLOKAPRON, intraosseous use falls outside the intravenous-only label. The agency’s adult trauma infusion also exceeds the label’s diluted rates. Verify explicit authority for the actual formulation, route and rate. [@usfs-ems-txa-july26] [@cyklokapron-injection-us]

If the only access is intraosseous and the order covers intravenous use alone, do not change routes on your own. Request immediate prescriber direction and pharmacy support for the available product while continuing rescue. [@usfs-ems-txa-july26] [@cyklokapron-injection-us] [@usfs-ems-tourniquet-2026] [@icar-medcom-multiple-trauma-2020-body]

**Pediatric conflict.** The pediatric TXA line on page 231 reads “20 mg/kg bolus” despite the age contraindication. It gives no separate pediatric route, rate, maximum or repeat schedule. The intravenous or intraosseous instruction appears on the adult line. [@usfs-ems-txa-july26] The pediatric saline entry above it gives a volume in milliliters per kilogram.

Page 15 uses prepuberty only when no specific age is given. Definitions can vary by protocol, procedure or drug dose. [@usfs-ems-txa-july26]

A pubertal 14-year-old still falls under the medication page’s contraindication. Turning 15 satisfies only the age criterion. [@usfs-ems-txa-july26]

**Field decision for a child.** A dose line does not settle eligibility. Unless authorized agency direction resolves the conflict, withhold the disputed dose and contact online medical control immediately for a pediatric trauma decision. Continue bleeding control, shock care and evacuation. [@usfs-ems-txa-july26] [@usfs-ems-tourniquet-2026] [@icar-medcom-multiple-trauma-2020-body]

Refer the age conflict and any proposed pediatric regimen to the agency medical director for policy review. At handoff, identify the protocol used, medical direction received, dose delivered, route and time.

**Time boundary.** The agency wording also leaves the exact three-hour boundary and an infusion crossing it unresolved. Apply the timing check above. [@usfs-ems-txa-july26]

If contact fails, follow section 0020 and local failed-contact orders. Continue authorized care and relay unresolved questions to the receiving trauma clinician. [@usfs-ems-tourniquet-2026]

### US CYKLOKAPRON injection

The US indication for CYKLOKAPRON injection is short-term use around tooth extraction in hemophilia to reduce or prevent bleeding and reduce replacement needs. Trauma use is off-label. [@cyklokapron-injection-us] The US label’s dental regimen and renal table do not establish a trauma dose.

**Route and exclusions.** CYKLOKAPRON is intravenous only. Verify the route and mark syringes for intravenous use. Never inject intrathecally or epidurally. Subarachnoid hemorrhage, active intravascular clotting and hypersensitivity to tranexamic acid or any ingredient are contraindications. [@cyklokapron-injection-us] Wrong-route injection can be fatal. The full contraindications include hypersensitivity even though the label highlights refer to severe reactions.

**Brain injury.** ICAR MedCom also recommends tranexamic acid within 3 hours of trauma for patients with traumatic brain injury. [@icar-medcom-multiple-trauma-2020-body] This recommendation supplies no additional dose. A head injury alone does not establish subarachnoid hemorrhage. If that diagnosis is in question, alert the trauma prescriber immediately to resolve product eligibility before dosing. Continue bleeding control, support oxygenation and expedite transfer. [@cyklokapron-injection-us] [@icar-medcom-multiple-trauma-2020-body]

**Label rates.** For diluted CYKLOKAPRON, the US label specifies 5 mL/min at 10 mg/mL or 2.5 mL/min at 20 mg/mL. For undiluted 100 mg/mL it lists 0.5 mL/min, never above 1 mL/min because of hypotension risk. [@cyklokapron-injection-us] These rates do not supply a trauma order.

**Preparation.** The label uses actual body weight for its dental dose. For trauma, use the verified off-label order. A bag size alone cannot define the final concentration. Check the exact product and complete preparation instructions in section 2.3, including Table 2. Before adding CYKLOKAPRON to a compatible diluent, withdraw a volume equal to the drug volume from the bag. [@cyklokapron-injection-us]

Use aseptic technique. Inspect for particles and discoloration whenever possible. Discard a vial with visible particles. Gently invert the diluted bag without shaking and discard unused drug in the vial. [@cyklokapron-injection-us]

**Storage.** If the diluted solution is not used immediately, the US label permits storage at 20–25 °C for up to 4 hours. [@cyklokapron-injection-us] If storage conditions or the proposed rate are in doubt, clarify them with the prescriber and pharmacist immediately before proceeding.

**Interactions and admixtures.** Avoid concurrent prothrombotic products such as factor IX complex concentrates, anti-inhibitor coagulant concentrates and hormonal contraceptives because of thrombosis risk. Never mix CYKLOKAPRON with blood or penicillin solutions. [@cyklokapron-injection-us] The mixing restriction applies even when the patient needs both tranexamic acid and transfusion.

**Individual risk.** The US label requires dose reduction for renal impairment based on serum creatinine. In older patients take care with dosing and consider monitoring renal function. In pregnancy the treating physician weighs maternal need against potential fetal risk. [@cyklokapron-injection-us] If the authorized course does not resolve a renal adjustment, seek immediate prescriber and pharmacist input before dosing. The label’s limited pediatric data concern dental extraction in hemophilia.

**Monitoring.** Ask about vision and watch for seizures and allergic reactions. If blood pressure falls, immediately reassess hemorrhage and perfusion and check the infusion rate. [@cyklokapron-injection-us] [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body] For a seizure history, twitching, myoclonic movements or signs of focal seizures, the label advises considering electroencephalography. Flag these findings at transfer if testing is unavailable. [@cyklokapron-injection-us]

**When to stop.** Stop CYKLOKAPRON for seizures, visual or ocular symptoms, or changes on eye examination. Report any eye symptom or vision change to the treating clinician and arrange complete ophthalmologic evaluation, including a dilated retinal examination. For serious hypersensitivity, stop, treat immediately and do not restart. [@cyklokapron-injection-us]

For example, new blurred vision during infusion warrants stopping immediately even if no eye examination is possible. Communicate the symptom, amount infused and need for follow-up at transfer. [@cyklokapron-injection-us]

**Counseling.** The US label advises patients to report symptoms suggesting thrombosis, seizures or hypersensitivity. It advises those using hormonal contraception to use effective nonhormonal contraception during therapy. [@cyklokapron-injection-us]

## Destination and transfer of care

### Decide early and keep treating

Major trauma usually needs a major trauma center. Regional plans may direct urgent treatment first at a trauma unit. [@nice-ng39-trauma-recommendations] In mountain multiple trauma, plan rapid transfer to a high-level trauma center early. ICAR MedCom recommends helicopter bypass of smaller hospitals to reach a distant high-level center. Maintain continuous monitoring and treatment throughout transport. [@icar-medcom-multiple-trauma-2020-body]

The transport clinician should weigh urgent treatment needs, time to definitive care and flight risk under regional orders. [@nice-ng39-trauma-recommendations] [@icar-medcom-multiple-trauma-2020-body] For example, a nearby unit may offer urgent treatment the crew cannot provide. If that treatment can safely wait or be given in flight, direct transport may save critical time. Follow binding network instructions and keep treating while coordinating the choice.

**Air or ground.** ICAR MedCom recommends helicopter transport for hemodynamic instability or spinal injury, and for traumatic brain injury if flight saves time to definitive care. Balance benefit against flight risk. Use a light, stable stretcher and avoid vertical carriage because it can precipitate hypotension. [@icar-medcom-multiple-trauma-2020-body]

Consider weather, visibility, access and time saved. For mountain rescue, consider the risk that a pneumothorax may expand during substantial altitude gain. [@icar-medcom-multiple-trauma-2020-body] If flight is unsafe or unavailable, organize ground rescue immediately. Keep treating and evacuating even if contact fails. [@icar-medcom-multiple-trauma-2020-body] [@aha-redcross-2024-first-aid-full] [@nice-ng39-trauma-recommendations]

### Wounds that still need evacuation

**Stable after control.** Once bleeding control permits, check distal perfusion, sensation, movement and tendon function. [@wms-wound-2014-full] [@arc-hemorrhage-first-aid] Evacuate despite control for vessel, nerve, tendon or joint injury, open fracture, large foreign body or hypothermia. [@wms-wound-2014-full]

Complex wounds left without primary closure, substantial devitalized tissue, palpable soft-tissue gas or systemic toxicity also warrant evacuation. [@wms-wound-2014-full]

Other WMS indications include mammalian bites, any bite with possible rabies exposure and tetanus-prone wounds requiring immunization. Evacuate for early infection if appropriate antibiotics are unavailable or for infection progressing despite antibiotics. [@wms-wound-2014-full]

For a small cut with normal function and durable hemostasis, proceed to routine wound assessment if there is no other referral indication. See the wound management chapter for cleaning, closure, bite and infection risks and tetanus assessment.

### Reassessment and handoff

**During transfer.** After any move, check the source again. A soaked dressing, a loosened strap or a change in responsiveness calls for immediate reassessment of control and perfusion. [@acs-acep-naemsp-hemorrhage-2023] [@arc-hemorrhage-first-aid] [@icar-medcom-multiple-trauma-2020-body] If monitoring equipment is unavailable, keep following breathing, responsiveness, skin and pulse. [@arc-hemorrhage-first-aid] [@icar-medcom-multiple-trauma-2020-body]

**Suggested handoff.** Record the initial findings and changes, control measures, times and any return of bleeding for the receiving team. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body] [@arc-hemorrhage-first-aid] Include mechanism, apparent initial loss, possible hidden sources, retained objects and packing. Give device locations and times, exchanges or conversion attempts, drugs and blood given. State explicitly when a time is unknown.

If considering conversion, report the last reliable systolic pressure or the lack of one, the clinical trend and any gap in observation expected during the remaining transport. Identify the orders in use and questions still awaiting medical direction. Recheck control with the receiving team after moving the patient. [@acs-acep-naemsp-hemorrhage-2023] [@icar-medcom-multiple-trauma-2020-body]

### Ultrasound in the field

Focused assessment with sonography for trauma (FAST) can identify free fluid. For mountain multiple trauma with shock, ICAR MedCom recommends considering FAST without delaying hospital arrival. Its discussion allows a delay only when the result is critical to deciding whether to start a lifesaving intervention. A negative FAST can miss internal bleeding after blunt abdominal trauma. [@icar-medcom-multiple-trauma-2020-body]

For example, a scan to refine destination should not hold up departure. An equipped mountain team evaluating possible tamponade may judge a brief scan essential to decide whether to intervene immediately. Never postpone an already indicated emergency intervention for imaging. NICE’s separate prehospital chest pathway requires no delay to transfer. [@icar-medcom-multiple-trauma-2020-body] [@nice-ng39-trauma-recommendations]

### Hospital imaging for suspected hemorrhage

**NICE guidance.** Obtain urgent imaging for suspected hemorrhage with immediate interpretation by a suitably trained clinician. If the patient is hemodynamically unstable and not responding to volume resuscitation, limit imaging to the minimum needed to direct intervention. [@nice-ng39-trauma-recommendations]

**Response to resuscitation.** If the patient with suspected hemorrhage responds to resuscitation or is hemodynamically normal, consider immediate computed tomography (CT). A negative FAST cannot exclude intraperitoneal or retroperitoneal bleeding. [@nice-ng39-trauma-recommendations]

For example, a patient whose perfusion improves with resuscitation may still be unstable. The trauma team can consider immediate CT for this responder before vital signs normalize. [@nice-ng39-trauma-recommendations]

**Imaging sequence.** In major trauma, do not use FAST to decide who needs CT. If immediate CT is indicated, proceed without preceding FAST or other diagnostic imaging. [@nice-ng39-trauma-recommendations]

## References

- **acs-acep-naemsp-hemorrhage-2023** — Prehospital Hemorrhage Control and Treatment by Clinicians: A Joint Position Statement (accessed 2026-12-10)
- **aha-redcross-2024-first-aid-full** — 2024 American Heart Association and American Red Cross Guidelines for First Aid (accessed 2026-12-10)
- **arc-tourniquet-first-aid** — American Red Cross — How to Apply a Tourniquet (accessed 2026-12-10)
- **arc-hemorrhage-first-aid** — American Red Cross — Bleeding (Life-Threatening External) (accessed 2026-12-10)
- **wms-wound-2014-full** — Wilderness Medical Society Practice Guidelines for Basic Wound Management in the Austere Environment: 2014 Update
- **icar-medcom-multiple-trauma-2020-body** — Multiple trauma management in mountain environments - a scoping review : Evidence based guidelines of the International Commission for Mountain Emergency Medicine (ICAR MedCom). Intended for physicians and other advanced life support personnel (accessed 2026-12-12)
- **nice-ng39-trauma-recommendations** — NICE NG39, Major trauma: assessment and initial management. Selected recommendations from the NICE guidance page, accessed 12 December 2026 (accessed 2026-12-12)
- **usfs-ems-tourniquet-2026** — USDA Forest Service EMS Protocols and Procedures, July 2026, selected pages (accessed 2026-12-12)
- **cyklokapron-injection-us** — cyklokapron injection us, DailyMed US prescribing information (accessed 2026-12-12)
- **aha-heartsaver-changes-2025** — 2025 American Heart Association interim training materials, Heartsaver lesson plan changes (accessed 2026-12-12)
- **usfs-ems-txa-july26** — USDA Forest Service EMS Protocols and Procedures, July 2026, medication page 3175 and major trauma protocol (accessed 2026-12-15)
