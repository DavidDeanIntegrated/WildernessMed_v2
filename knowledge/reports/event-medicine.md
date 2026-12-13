---
id: event-medicine
title: Endurance Event and Adventure Race Medicine
domain: expedition
created: '2026-12-10'
last_updated: '2026-12-12'
evidence_through: '2026-12-12'
status: draft
sources:
- hoffman-ultrasupport-2020
- hoffman-ultra-remote-2014
- wms-heat-2024
- wms-eah-2020-full
- boston-marathon-eah
- hoffman-ultrasupport-2020-figure
- wms-heat-2024-figure
- wms-eah-2020-branches
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Collapse
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Overdrinking with bloating or confusion suggests exercise-associated hyponatremia
        (EAH). Check sodium in symptomatic at-risk runners if available. Otherwise
        assess intake, losses and signs.
      claim_ids:
      - E06
      source_ids:
      - wms-eah-2020-full
      display_source_ids: []
    immediate_actions:
    - text: Check response and breathing. In suspected arrest call emergency medical
        services (EMS), start compressions and use an automated external defibrillator.
        Check glucose in altered collapse if available.
      claim_ids:
      - E11
      source_ids:
      - hoffman-ultra-remote-2014
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E02
    label: Hot and altered
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Stabilize airway, breathing and circulation (ABCs). Cool suspected heat
        stroke on scene before evacuation when safe and feasible unless another life
        threat takes priority.
      claim_ids:
      - E04
      source_ids:
      - wms-heat-2024
      display_source_ids: []
    - text: Cool a hot, altered runner with suspected heat stroke at exactly 40 °C
        rectally, below it or without a reading. Assess other causes concurrently.
      claim_ids:
      - E25
      - E36
      - E24
      - N12
      source_ids:
      - wms-heat-2024
      - wms-heat-2024-figure
      display_source_ids: []
    - text: Immerse in ice water. Without ice, use the coldest water available. Support
        the head and protect the airway. If immersion is impractical, wet the whole
        body and fan.
      claim_ids:
      - E12
      source_ids:
      - wms-heat-2024
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets:
    - text: Monitor rectal temperature if available. Stop active cooling at 38.3–38.8
        °C and continue monitoring.
      claim_ids:
      - E26
      - N13
      source_ids:
      - wms-heat-2024
      display_source_ids: []
    - text: No core reading? Seek measurement during rescue. Have the clinician guide
        cooling by serial ABC and mental status checks. Neither elapsed time nor awakening
        establishes the target.
      claim_ids:
      - E52
      - E26
      source_ids:
      - wms-heat-2024
      display_source_ids: []
    contraindications: []
    warnings: []
  - id: E03
    label: Heat stroke disposition
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications: []
    evacuation_criteria:
    - text: Arrange emergency hospital transport now for suspected heat stroke. Activate
        EMS for inadequate cooling, persistent encephalopathy or suspected organ injury.
        Cool en route to target.
      claim_ids:
      - E13
      source_ids:
      - wms-heat-2024-figure
      - wms-heat-2024
      display_source_ids: []
    - text: Consider self-care only for healthy exertional cases adequately cooled
        under a medically supervised standing protocol, with baseline mentation and
        mobility within 2 h and a baseline exam at release.
      claim_ids:
      - E19
      - N05
      source_ids:
      - wms-heat-2024
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E04
    label: Adult severe EAH
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: If heat stroke and severe EAH may coexist, cool after stabilization while
        preparing intravenous (IV) hypertonic saline. Test sodium if available.
      claim_ids:
      - E14
      source_ids:
      - wms-eah-2020-full
      - wms-heat-2024
      display_source_ids: []
    - text: In adults with strongly suspected severe EAH, give 100 mL of 3% saline
        IV now for encephalopathy or for respiratory distress suggesting pulmonary
        edema without obvious hyperthermia, even if alert.
      claim_ids:
      - E15
      - N01
      - N02
      source_ids:
      - wms-eah-2020-full
      - wms-eah-2020-branches
      display_source_ids: []
    - text: Give the indicated first bolus without waiting for sodium. Reassess every
        10 min. At those intervals the adult bolus may be repeated for persistent
        neurologic symptoms, up to 3 doses total.
      claim_ids:
      - E43
      - N03
      - N04
      source_ids:
      - wms-eah-2020-full
      - wms-eah-2020-branches
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E05
    label: EAH transfer
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: For severe EAH without 3% saline or authorized staff, support ventilation
        as needed, cool if indicated and evacuate now. Consider an equipped intercept
        if it brings treatment sooner.
      claim_ids:
      - E49
      - E16
      source_ids:
      - wms-eah-2020-full
      - hoffman-ultrasupport-2020
      - wms-eah-2020-branches
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Confusion, ataxia, seizure or respiratory distress in suspected EAH calls
        for emergency transfer. Alert EMS and hospital to EAH and the danger of hypotonic
        fluids.
      claim_ids:
      - E16
      source_ids:
      - wms-eah-2020-full
      - wms-eah-2020-branches
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E06
    label: Fluid decisions
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Volume-loss shock may require isotonic IV resuscitation now. Reassess
        perfusion, breathing and mentation.
      claim_ids:
      - E44
      - E45
      source_ids:
      - wms-eah-2020-full
      display_source_ids: []
    - text: Restrict oral fluid in mild fluid-overload EAH until diuresis. Observe
        suspected mild EAH for at least 60 min after exercise. Escalate immediately
        for deterioration.
      claim_ids:
      - E29
      - N16
      source_ids:
      - wms-eah-2020-full
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications:
    - text: Withhold hypotonic drinks in suspected EAH. IV hypotonic fluids are contraindicated
        in suspected fluid-overload EAH.
      claim_ids:
      - E17
      source_ids:
      - wms-eah-2020-full
      display_source_ids: []
    warnings:
    - text: Restrict isotonic fluid in known or suspected severe hypervolemic EAH
        until urination begins.
      claim_ids:
      - E48
      source_ids:
      - wms-eah-2020-full
      display_source_ids: []
  - id: E07
    label: Children
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications: []
    evacuation_criteria:
    - text: For an altered child or one in respiratory distress, support ABCs, cool
        suspected heat stroke and call pediatric-capable transport now. Use pediatric
        orders or seek dosing advice during rescue.
      claim_ids:
      - E18
      - E16
      - E13
      source_ids:
      - wms-heat-2024
      - wms-eah-2020-full
      - hoffman-ultrasupport-2020
      - wms-eah-2020-branches
      - wms-heat-2024-figure
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E08
    label: Course coverage
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: For organized ultras, use Hoffman Fig. 1 (entrants, distance, remoteness,
        extremes). Level 3 is the floor. Track runners, plan transport, disclose care
        and meet local and sanctioning rules.
      claim_ids:
      - E01
      source_ids:
      - hoffman-ultrasupport-2020
      - hoffman-ultrasupport-2020-figure
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
---

## 30-Second Field Summary

**Collapse.** Check response and breathing. In suspected arrest call emergency medical services (EMS), start compressions and use an automated external defibrillator. Check glucose in altered collapse if available. [@hoffman-ultra-remote-2014] Overdrinking with bloating or confusion suggests exercise-associated hyponatremia (EAH). Check sodium in symptomatic at-risk runners if available. Otherwise assess intake, losses and signs. [@wms-eah-2020-full]

**Hot and altered.** Stabilize airway, breathing and circulation (ABCs). Cool suspected heat stroke on scene before evacuation when safe and feasible unless another life threat takes priority. [@wms-heat-2024] Cool a hot, altered runner with suspected heat stroke at exactly 40 °C rectally, below it or without a reading. Assess other causes concurrently. [@wms-heat-2024] [@wms-heat-2024-figure] Immerse in ice water. Without ice, use the coldest water available. Support the head and protect the airway. If immersion is impractical, wet the whole body and fan. [@wms-heat-2024] Monitor rectal temperature if available. Stop active cooling at 38.3–38.8 °C and continue monitoring. [@wms-heat-2024] No core reading? Seek measurement during rescue. Have the clinician guide cooling by serial ABC and mental status checks. Neither elapsed time nor awakening establishes the target. [@wms-heat-2024]

**Heat stroke disposition.** Arrange emergency hospital transport now for suspected heat stroke. Activate EMS for inadequate cooling, persistent encephalopathy or suspected organ injury. Cool en route to target. [@wms-heat-2024-figure] [@wms-heat-2024] Consider self-care only for healthy exertional cases adequately cooled under a medically supervised standing protocol, with baseline mentation and mobility within 2 h and a baseline exam at release. [@wms-heat-2024]

**Adult severe EAH.** If heat stroke and severe EAH may coexist, cool after stabilization while preparing intravenous (IV) hypertonic saline. Test sodium if available. [@wms-eah-2020-full] [@wms-heat-2024] In adults with strongly suspected severe EAH, give 100 mL of 3% saline IV now for encephalopathy or for respiratory distress suggesting pulmonary edema without obvious hyperthermia, even if alert. [@wms-eah-2020-full] [@wms-eah-2020-branches] Give the indicated first bolus without waiting for sodium. Reassess every 10 min. At those intervals the adult bolus may be repeated for persistent neurologic symptoms, up to 3 doses total. [@wms-eah-2020-full] [@wms-eah-2020-branches]

**EAH transfer.** Confusion, ataxia, seizure or respiratory distress in suspected EAH calls for emergency transfer. Alert EMS and hospital to EAH and the danger of hypotonic fluids. [@wms-eah-2020-full] [@wms-eah-2020-branches] For severe EAH without 3% saline or authorized staff, support ventilation as needed, cool if indicated and evacuate now. Consider an equipped intercept if it brings treatment sooner. [@wms-eah-2020-full] [@hoffman-ultrasupport-2020]

**Fluid decisions.** Withhold hypotonic drinks in suspected EAH. IV hypotonic fluids are contraindicated in suspected fluid-overload EAH. [@wms-eah-2020-full] Restrict isotonic fluid in known or suspected severe hypervolemic EAH until urination begins. [@wms-eah-2020-full] Volume-loss shock may require isotonic IV resuscitation now. Reassess perfusion, breathing and mentation. [@wms-eah-2020-full] Restrict oral fluid in mild fluid-overload EAH until diuresis. Observe suspected mild EAH for at least 60 min after exercise. Escalate immediately for deterioration. [@wms-eah-2020-full]

**Children.** For an altered child or one in respiratory distress, support ABCs, cool suspected heat stroke and call pediatric-capable transport now. Use pediatric orders or seek dosing advice during rescue. [@wms-heat-2024] [@wms-eah-2020-full] [@hoffman-ultrasupport-2020]

**Course coverage.** For organized ultras, use Hoffman Fig. 1 (entrants, distance, remoteness, extremes). Level 3 is the floor. Track runners, plan transport, disclose care and meet local and sanctioning rules. [@hoffman-ultrasupport-2020] [@hoffman-ultrasupport-2020-figure]

## Choose support for the course the runners will actually travel

The finish may be beside a hospital while the last runner on a ridge is hours from a road. One practical way to plan coverage is to scout difficult sectors with the people who would retrieve a patient there. Mark where a response team can enter, how a stretcher can leave, where radio coverage fails and when the last runners will pass. Pacers, volunteers and spectators may also need care. On a multiday course, plan shelter, food, sleep and relief for the night team. [@hoffman-ultra-remote-2014] [@hoffman-ultrasupport-2020]

### Minimum support for an organized ultramarathon

In Hoffman and colleagues’ 2020 consensus, a course is **remote** if large portions are inaccessible to any vehicle, communication may fail at medical stations or a lost runner would be difficult to locate. Extreme conditions include exceptional heat or cold, lightning risk and challenging water crossings. An urban course can still have extreme conditions. [@hoffman-ultrasupport-2020-figure]

- With up to 100 entrants, the minimum is level 3 through 80 km even in remote or extreme conditions. Beyond 80 km, use at least level 2 if remote or extreme and level 3 otherwise. [@hoffman-ultrasupport-2020-figure] [@hoffman-ultrasupport-2020]
- With 101–500 entrants, use at least level 1 for remote or extreme conditions and level 2 otherwise. Above 500 entrants, level 1 applies throughout. For stages use total race distance. [@hoffman-ultrasupport-2020-figure] [@hoffman-ultrasupport-2020]

Consider two 80 km races. At 100 entrants the minimum is level 3 on both routes. At 101 entrants it rises to level 1 on a remote route and level 2 on an urban route without extreme conditions. At 501 entrants both require level 1. [@hoffman-ultrasupport-2020-figure] [@hoffman-ultrasupport-2020] Local regulations and sanctioning rules can require additional support. Tell entrants which services they can expect. Registration is one opportunity to do so. [@hoffman-ultrasupport-2020]

**People and access.** Level 3 can operate without designated onsite clinicians. At every level, alert emergency transport and have it on standby or at the event, available within 15–60 min of most checkpoints. [@hoffman-ultrasupport-2020] Reaching a fallen runner, carrying the patient out and driving to hospital all take additional time. At level 2 a licensed physician directs care onsite or is available for consultation. Each required station has a physician, physician assistant, nurse practitioner or paramedic. [@hoffman-ultrasupport-2020]

At level 1, staff each required station with a physician and a second qualified clinician for up to 500 entrants. Add another such pair for each additional block of up to 1000 entrants. [@hoffman-ultrasupport-2020] The level 1 physician director must be onsite. The second clinician in each pair may be a nurse, physician assistant, paramedic, nurse practitioner or another physician. Count people who are rested and on duty. [@hoffman-ultrasupport-2020]

**Stations and supplies.** Level 2 requires a finish station and, for races over 80 km, an on-course station around or after midpoint. At level 1 provide services by about 80 km, every 30–60 km thereafter and at the finish. [@hoffman-ultrasupport-2020] For staged events, “finish” includes the end of each stage. Services can be distributed across stations if each service remains available at the recommended intervals. At level 1, intravenous (IV) fluids including hypertonic saline are required at the finish or stage end and are a consideration elsewhere. The lower levels can qualify without them. Identify who can give hypertonic saline, where it is stocked and how to get treatment to the patient if the nearest post has none.

At level 1, the consensus calls for a defibrillator at the finish and wherever more than 500 spectators may gather. For events with more than 1000 entrants, a finish-line point-of-care analyzer is a consideration. [@hoffman-ultrasupport-2020] Neither piece of equipment is assured at a trail checkpoint. For the complete station specifications and team skills, use Tables 1 and 2 of the 2020 consensus, including their stage-end and scope-of-practice footnotes. [@hoffman-ultrasupport-2020]

**Screening and prevention.** Level 1 calls for pre-race screening. Ask about conditions such as diabetes or previous heat stroke and consider how far the runner would be from treatment. When entry is in doubt, the medical director brings the runner, their clinician and the race director together to discuss the route, prior experience and risk. Close supervision or a companion may allow participation. The medical director makes the final entry decision. At levels 1 and 2, include volunteers in pre-race education. A runner may take hydration advice from the person filling cups. [@hoffman-ultrasupport-2020]

Teach runners and volunteers to avoid overdrinking. Drink to thirst or individualize intake using losses estimated during training. [@wms-eah-2020-full] For heat illness prevention, the Wilderness Medical Society (WMS) recommends drinking to thirst sufficiently to prevent more than 2% loss of body weight during activity. [@wms-heat-2024] Hoffman’s 2014 remote-race authors describe runners tolerating weight loss of several percent and caution against urging them to overdrink. At the aid station, assess the symptomatic runner before offering replacement fluid. Extra salt cannot prevent exercise-associated hyponatremia (EAH) in someone who continues to overdrink. [@hoffman-ultra-remote-2014] [@wms-eah-2020-full]

## Organize the response before the first call

Verify licensure and scope in each jurisdiction. Agree on access, transport and receiving facilities with the local services covering each sector. [@hoffman-ultrasupport-2020] [@hoffman-ultra-remote-2014] Hoffman’s 2020 Table 1 calls for advance notification of receiving hospitals at level 1 and describes it as optimal at the other levels. On a remote course, briefing emergency services and search and rescue is required at level 1 and a consideration at level 2. Include all jurisdictions on the route. [@hoffman-ultrasupport-2020]

Assign an EMS contact, plan backup communications and track runners and withdrawals. Match staff and supplies to station roles and anticipated conditions. [@hoffman-ultra-remote-2014] [@hoffman-ultrasupport-2020] A checkpoint log records when each runner arrived, when they left and whether they withdrew. The 2020 authors strongly suggest real-time Global Positioning System (GPS) tracking for a remote multiday level 1 ultra. If someone is overdue, report the last reliable contact to the designated coordinator and check for an unreported withdrawal. [@hoffman-ultrasupport-2020] [@hoffman-ultra-remote-2014]

**An overdue adventure-race team.** Hoffman’s 2014 group suggests adapting remote foot-race planning to multisport events. On a navigation leg, the team’s last checkpoint gives searchers a starting place, but the team may be on a different trail or riverbank. In this example, the event and rescue leads would agree on expected contacts, how to verify a missed report, who activates a search and how to proceed if tracking fails. Scout access for each boat or bike leg. The foot-race staffing levels alone cannot tell a team how to reach an injured paddler. [@hoffman-ultra-remote-2014] [@hoffman-ultrasupport-2020]

**From patient to receiving service.** An ambulance may collect a runner directly at a road crossing. When ground access is too slow, consider locally available marine or air transport. Plan how to manage simultaneous patients and how weather could affect access. [@hoffman-ultrasupport-2020] [@hoffman-ultra-remote-2014] Confirm with the local service who accepts a mission and how to request it. Agree on a ground route, rendezvous options and a place to continue care if aircraft cannot fly. Choose a destination able to manage the illness or injury, including trauma or critical care when needed. On a long carry, assign someone to monitor and treat the patient. Before moving staff, account for runners still in that sector and identify who can respond to a second casualty. [@hoffman-ultrasupport-2020] [@hoffman-ultra-remote-2014] [@wms-heat-2024]

**Children as entrants and pacers.** The 2020 authors describe uncertainty about the safety of participation and the need for screening. Consider the child’s development and experience and whether an adult should accompany them. An exhausted adult runner may be unable to care for a child pacer. For a remote course accepting children as entrants or pacers, our planning advice is to establish child-specific protocols and authority to treat and transfer before race day. [@hoffman-ultrasupport-2020] [@hoffman-ultra-remote-2014] [@wms-heat-2024] [@wms-eah-2020-full]

The event medical lead and the physician responsible for local EMS protocols should identify the responding service, trained personnel, equipment, weight-based orders and pediatric-capable destination. A small race may rely on local EMS. For a long carry with no radio link, the team needs access to its orders and a way to activate transfer offline. Have local medical direction establish the procedures for guardian contact, consent and emergency treatment in each jurisdiction. [@hoffman-ultrasupport-2020] [@hoffman-ultra-remote-2014]

## At the patient’s side

**Collapse during exertion.** Check responsiveness and breathing first. In suspected arrest one responder calls EMS and brings the automated external defibrillator while another starts cardiopulmonary resuscitation. Once immediate airway, breathing and circulation threats are addressed, look for injury and neurologic impairment. Ask a witness when the runner stopped, how they behaved, how much they drank and whether vomiting, diarrhea or heavy sweating increased losses. Check glucose promptly in altered collapse, rectal temperature if heat stroke is possible and sodium in symptomatic runners at risk of EAH when testing is available. Protect the analyzer and cartridges from temperature extremes. If the analyzer is at the finish, use the history and examination to guide immediate trail care. [@hoffman-ultra-remote-2014] [@wms-heat-2024] [@wms-eah-2020-full]

A lucid finisher who becomes light-headed on stopping and improves supine with legs elevated fits postural exercise-associated collapse once dangerous causes have been assessed. Offer modest oral fluid if indicated and safe, cool the skin as needed and reassess standing and walking. Persistent instability or impaired mentation calls for renewed emergency assessment. [@hoffman-ultra-remote-2014]

**Cold exposure after a night crossing.** Shelter a wet, shivering runner, remove wet clothing and insulate. Reassess breathing, circulation and alertness. Worsening weakness, confusion or loss of shivering while still cold suggests deterioration. Check glucose if available. For moderate or severe hypothermia, add active external rewarming, such as a circulating warm-water blanket, while continuing to prevent heat loss. [@hoffman-ultra-remote-2014] Request urgent supported evacuation for deterioration or when the team cannot provide the necessary rewarming and monitoring. Continue rewarming during the carry. [@hoffman-ultra-remote-2014] [@hoffman-ultrasupport-2020]

### Two alert runners with nausea

The first has taken little fluid, is thirsty and dizzy on standing, and has dry mucosa. For mild heat illness with volume loss, have the runner rest in shade. Cool and offer oral electrolyte fluid to comfort if swallowing is safe. Avoid forced drinking and watch for progression. [@wms-eah-2020-branches] [@wms-eah-2020-full] [@wms-heat-2024-figure] [@wms-heat-2024] If symptoms persist or worsen, consider other causes. For mild heat illness without improvement at 5 min, reassess from the start of the algorithm. At 15 min without improvement, arrange emergency hospital transport. [@wms-heat-2024-figure] [@wms-heat-2024] If confusion develops, immediately reassess airway, breathing and circulation and evaluate for heat stroke, severe EAH and other causes of collapse. After symptoms resolve, advise relative rest in a cool place, explain signs of recurrence and consider ending activity. [@wms-heat-2024-figure]

The second reports frequent drinking, bloating and headache. Vital signs are normal and standing produces no orthostatic symptoms. Ask about food, fluids and losses. Weight change can help, but urine output alone is unreliable in EAH. Withhold hypotonic drinks whenever EAH is suspected, even if volume status is uncertain. With mild fluid-overload EAH, restrict oral fluid until diuresis. If alert with minimal nausea and able to swallow, the patient may benefit from a salty snack or oral hypertonic solution. [@wms-eah-2020-full] [@wms-eah-2020-branches]

Observe suspected mild EAH for at least 60 min after exercise. Water in the gut can still be absorbed after running stops. Follow breathing, perfusion and mentation, and observe longer if symptoms, substantial intake or lack of a reliable observer warrant it. Arrange monitored transfer if the station cannot maintain observation or rescue. Confusion, ataxia, seizure or respiratory distress calls for immediate treatment and urgent transfer. Dyspnea and frothy sputum can signal pulmonary edema while the runner is still alert. [@wms-eah-2020-full] [@wms-eah-2020-branches]

**If oral treatment fails.** For an adult unable to tolerate oral treatment of mild EAH because of nausea or vomiting, the EAH figure allows an antiemetic, IV hypertonic saline or both. If heat illness is also a concern, its second footnote allows an antiemetic and/or 1–2 L IV fluid (normal saline or 5% dextrose in 0.9% saline). [@wms-eah-2020-branches] [@wms-eah-2020-full] Vomiting alone does not establish dehydration. In suspected EAH, weigh the risk of isotonic IV fluid against a clear indication. WMS cites cardiovascular instability and intractable vomiting as examples. Monitor neurologic status closely during infusion. [@wms-eah-2020-full]

In a perfused, overloaded runner, IV isotonic fluid can worsen dilution and cerebral edema. When the history and examination do not support moderate to severe heat illness or dehydration, avoid isotonic IV fluid and continue neurologic monitoring. Withhold IV hypotonic fluid in suspected fluid-overload EAH. Restrict isotonic fluid in known or suspected severe hypervolemic EAH until urination begins. [@wms-eah-2020-full]

A runner in shock after convincing volume loss may need isotonic IV resuscitation immediately. WMS identifies cardiovascular instability in the field guidance and explicitly names hypovolemic shock in hospital Table 4. Reassess perfusion, breathing and neurologic status as fluid goes in. If giving isotonic fluid, consider having hypertonic saline ready in case encephalopathy develops. [@wms-eah-2020-full] [@wms-eah-2020-branches]

### The hot, altered runner

**Begin cooling and mobilize transport.** In a patient with central nervous system changes, the WMS heat figure asks whether core temperature is confirmed or suspected to exceed 40 °C. [@wms-heat-2024-figure] [@wms-heat-2024] A reading of exactly 40 °C falls short of that figure criterion, but delay or prior cooling may mask a higher temperature. WMS recommends rectal temperature as the preferred field measurement. In a hyperthermic patient with altered sensorium and suspected heat stroke, it recommends active cooling even when core temperature is unknown or below the diagnostic threshold. [@wms-heat-2024] For a confused, hyperthermic runner at exactly 40 °C, stabilize immediate threats, start active cooling now and arrange emergency transport in parallel. Assess glucose, EAH, injury, seizure, altitude illness, infection and drug exposure as indicated. In a normothermic runner without a history suggesting hyperthermia, urgently pursue other causes of altered mentation. [@wms-heat-2024-figure] [@wms-eah-2020-full]

Remove insulating clothing and immerse the trunk and limbs in ice water, or the coldest water available. An attendant supports the head and protects the airway. A tarp can hold ice and water in place of a tub. Use natural water only with continuous attendance and protection against currents and submersion. If immersion is impractical, wet the whole body and fan. [@wms-heat-2024]

Follow airway, breathing, circulation, mentation and rectal temperature during cooling and extraction. Stop active cooling at 38.3–38.8 °C and continue observation. Persistent confusion at that temperature needs emergency evaluation. Begin indicated cooling even without a rectal thermometer. WMS gives no timed substitute for the measured endpoint. No core reading? Seek measurement during rescue. Have the clinician guide cooling by serial ABC and mental status checks. Neither elapsed time nor awakening establishes the target. [@wms-heat-2024] A runner who wakes up during immersion has improved. Continue assessing airway, breathing and circulation while arranging measurement. [@wms-heat-2024]

**Choose fluids while cooling proceeds.** For volume-depleted exertional heat stroke, WMS recommends initial IV isotonic rehydration with 1–2 L in adults or 20 mL/kg estimated body weight in children. [@wms-heat-2024] Use normal saline or lactated Ringer’s for that indication. Follow blood pressure, pulse and urine response. Oral fluids pose an aspiration risk with altered mentation, and overhydration can cause pulmonary edema, particularly with cardiac comorbidity. For an adult with low intake and findings favoring heat stroke, the EAH field figure pairs aggressive cooling with 1–2 L IV normal saline or dextrose in normal saline. It advises considering IV hypertonic saline if severe EAH develops. [@wms-eah-2020-branches] [@wms-eah-2020-full] Obtaining IV access must not delay whole-body cooling. [@wms-heat-2024]

**When EAH may coexist.** A hot, confused adult who has been drinking heavily may have both conditions. After stabilization, cool and arrange urgent transfer while checking sodium if available and preparing IV hypertonic saline. WMS Heat 2024 updates the 2019 *heat* guideline. Its Table 3 footnote indicates 3% saline when EAH is a concern as the cause of encephalopathy. Its hydration section advises empiric treatment when suspicion is high and sodium testing is unavailable. At intermediate suspicion, the treating clinician weighs intake, losses, examination and response during cooling and preparation. An empiric bolus can further raise sodium in a hypernatremic runner. [@wms-heat-2024] [@wms-eah-2020-full]

The WMS *EAH* 2019 update, published in 2020, gives the graded recommendation. For an adult with strongly suspected severe EAH and encephalopathy, with or without pulmonary edema, give **100 mL of 3% saline IV immediately** (grade 1C). Do not wait for a sodium result. A runner who remains lucid after overdrinking but now has frothy sputum and respiratory distress without obvious hyperthermia can also have severe EAH. The detailed EAH guidance supports the same immediate first bolus when suspicion is strong. Support ventilation and transfer urgently in either presentation. [@wms-eah-2020-full] [@wms-eah-2020-branches]

Reassess every 10 min. If confusion clears but marked ataxia persists, the EAH field figure permits another adult bolus for ongoing neurologic symptoms. Stop when neurologic symptoms subside or after 3 doses total. Persistent respiratory distress alone calls for continued respiratory support and urgent transfer. WMS Heat summarizes its repeat endpoint as resolution of altered mental status. [@wms-eah-2020-branches] [@wms-eah-2020-full] [@wms-heat-2024]

During transfer, a saline lock can preserve access when ongoing infusion has no indication. If EAH encephalopathy develops during isotonic or hypotonic infusion, stop that fluid and give the indicated hypertonic bolus. If the station lacks 3% saline or staff authorized to give it, support ventilation, cool suspected heat stroke and evacuate immediately. On a long carry, an equipped EMS intercept may bring treatment forward. If direct transport will reach a capable emergency department sooner, take that route. Warn both the crew and receiving facility about suspected EAH and the danger of hypotonic fluids. [@wms-eah-2020-full] [@hoffman-ultrasupport-2020]

**Children on the course.** An alert child with mild heat cramps who can swallow safely can take an oral electrolyte drink and rest in a cool place under observation for resolution. Altered mentation or respiratory distress calls for immediate airway, breathing and circulation support, cooling for suspected heat stroke and pediatric-capable transport. A companion can summon rescue, report intake and losses and help with cooling under direction. The clinician checks glucose and sodium if available. Withhold hypotonic drinks in suspected EAH and IV hypotonic fluid if overload is suspected. [@wms-heat-2024] [@wms-heat-2024-figure] [@wms-eah-2020-full]

The EAH field guideline gives no child-specific IV hypertonic dose. The responding clinician uses the service’s authorized pediatric order, or seeks dosing direction from pediatric or EMS medical control during rescue. If contact fails, continue supportive care and transport. The child’s weight-based *isotonic* heat-stroke rehydration volume has a different indication. See the chapters on heat illness and exercise-associated hyponatremia for continuing treatment. [@wms-eah-2020-full] [@wms-heat-2024]

**Heat stroke disposition.** If the team cannot cool rapidly, encephalopathy persists or organ injury is suspected, activate EMS immediately. Arrange transport at first suspicion while cooling proceeds. Hoffman’s 2014 remote-race table directs hospital transfer after initial stabilization. WMS Heat offers a weak suggestion for self-care in selected healthy exertional cases after adequate cooling under a pre-established, medically supervised protocol. Before race day, the event physician and EMS medical direction agree on which pathway each station can support. [@hoffman-ultra-remote-2014] [@wms-heat-2024] [@wms-heat-2024-figure]

At a prepared finish using the WMS pathway, a healthy runner who returns to baseline mentation and mobility within two hours may be considered for release. The physical examination must also be back to baseline **at release**. For example, transient tachycardia can resolve later during observation without excluding release. A persistently abnormal exam at disposition calls for transfer. The guideline specifies no fixed observation time. The same runner recovering at a post without the supervised protocol needs transfer to a facility capable of managing critical illness and organ injury. Transfer nonexertional cases and patients with comorbidities even after initial improvement. [@wms-heat-2024]

## When conditions change

The medical and race directors plan together for a course change, delay or cancellation. Consult permitting agencies and responders about nearby wildfire. Cancel if the race would burden the response. [@hoffman-ultrasupport-2020] A lightning hold protects runners only where they can shelter. Name who watches the weather, who orders a hold and how stations confirm receipt when the primary link fails. If a hold would leave people exposed, consider rerouting, delay or cancellation. Wind, rain and a sharp temperature drop can make a sector unsafe for runners and rescuers alike. [@hoffman-ultrasupport-2020]

A distant fire can commit the only ambulance. Even with the ambulance available and every road open, consider smoke exposure along the course for the hours runners will be there. Hoffman and colleagues advise counseling runners when the expected course air quality index (AQI) is 51–100. At a forecast 100–150, counsel and consider shortening or canceling. Above 150 with no improvement forecast, they suggest cancellation. [@hoffman-ultrasupport-2020] At exactly 150, shortening or cancellation remains a judgment for the directors. Notify entrants and volunteers early if the forecast may change the race. [@hoffman-ultrasupport-2020]

Under the remote race consensus, the medical director decides medical withdrawal after discussion with the runner and race director. Missing a published time cutoff independently ends competition. [@hoffman-ultra-remote-2014] [@hoffman-ultrasupport-2020] Hoffman and colleagues illustrate the safety decision with patellar tendon pain. Near the finish a runner might reasonably continue. Before an isolated mountain leg the same injury may warrant withdrawal. [@hoffman-ultrasupport-2020]

Publish the intervention policy before the race. The 2020 authors advise disqualification after interventions that may confer an advantage, including oxygen or IV fluid, and under applicable anti-doping rules. Symptom relief without performance benefit need not disqualify. [@hoffman-ultrasupport-2020] The authors give ondansetron for nausea as an example of symptom relief. Give indicated treatment promptly. The 2014 authors caution that a penalty can drive runners to conceal illness, while a perceived advantage can draw requests for unnecessary treatment. [@hoffman-ultra-remote-2014]

Medical withdrawal settles race eligibility. If the runner declines recommended evacuation, explain the risk, record the assessment and disposition, and follow the local service’s consent and refusal procedure. Seek local medical direction promptly if capacity or emergency-treatment authority is in doubt. The event guidance gives no jurisdiction-wide authority to compel transport. [@hoffman-ultra-remote-2014] [@hoffman-ultrasupport-2020]

## Handoff and follow-up

Record every medication given and any significant problem requiring more than a cursory assessment or intervention. Include times, reassessments and disposition. Documenting routine blister care is optional. [@hoffman-ultra-remote-2014] [@hoffman-ultrasupport-2020] Keep records secure through confidential disposal and use secure communications for patient details. [@hoffman-ultrasupport-2020]

Give the transport crew the history, serial findings, suspected diagnoses, treatments and response. The crew follows its standing orders. Its medical control may authorize a change. [@hoffman-ultrasupport-2020] Include the location and timeline, cooling method and serial core temperatures, sodium and glucose when measured, and the type, volume and timing of fluids. Severe EAH needs a facility able to measure sodium promptly and provide critical care. Confirm who will monitor the patient and who can continue cooling or give the next indicated bolus. Agreement on transit capabilities before race day matters most where the crew may lose contact with medical control. [@wms-eah-2020-full] [@wms-heat-2024] [@hoffman-ultrasupport-2020]

**What outcomes tell the event team.** In the 2002 Boston Marathon, 766 runners enrolled and 488 runners provided usable finish-line samples. Of those sampled, 13% had sodium at or below the study cutoff of 135 mmol/L. [@boston-marathon-eah] In this Boston cohort, finish-line weight gain was independently associated with hyponatremia. EAH can also occur in a runner who loses weight. [@boston-marathon-eah] [@wms-eah-2020-full] WMS defines EAH as a serum or plasma sodium below 135 mmol/L during or up to 24 h after prolonged activity. Neurologic and respiratory findings determine field urgency. [@wms-eah-2020-full] Exactly 135 mmol/L counted in the Boston cohort but falls outside the WMS definition. That value alone gives no indication for hypertonic saline. [@boston-marathon-eah] [@wms-eah-2020-full]

Hoffman and colleagues report fewer race-day encounters at one ultra after combined education and screening, and less EAH at another after hydration education. The effect of screening alone remains uncertain. Civilian and military cooling series cited by WMS reported no deaths or lingering morbidity after immediate supervised treatment. Those settings offer little evidence about release after a remote carry. Comparative outcomes for staffing levels and transport modes also remain uncertain. [@hoffman-ultrasupport-2020] [@wms-heat-2024]

Follow up with runners referred, transported or particularly ill or injured. In the debrief, compare the locations and times of their calls with the availability of responders, cooling, saline and transport. A delay on a single ridge may identify exactly where the next race needs a different radio link, a staffed station or an evacuation route. [@hoffman-ultrasupport-2020] [@hoffman-ultra-remote-2014]

## References

- **hoffman-ultrasupport-2020** — Hoffman et al., Recommendations on the Appropriate Level of Medical Support at Ultramarathons (accessed 2026-12-10)
- **hoffman-ultra-remote-2014** — Hoffman et al., Medical Services at Ultra-Endurance Foot Races in Remote Environments (accessed 2026-12-10)
- **wms-heat-2024** — Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Treatment of Heat Illness: 2024 Update
- **wms-eah-2020-full** — Wilderness Medical Society Clinical Practice Guidelines for the Management of Exercise-Associated Hyponatremia: 2019 Update
- **boston-marathon-eah** — Hyponatremia among Runners in the Boston Marathon
- **hoffman-ultrasupport-2020-figure** — Hoffman et al., Recommendations on the Appropriate Level of Medical Support at Ultramarathons — selected figure labels, paths and footnotes (accessed 2026-12-12)
- **wms-heat-2024-figure** — Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Treatment of Heat Illness: 2024 Update — selected figure labels, paths and footnotes (accessed 2026-12-12)
- **wms-eah-2020-branches** — Wilderness Medical Society Clinical Practice Guidelines for the Management of Exercise-Associated Hyponatremia: 2019 Update — selected figure labels, paths and footnotes (accessed 2026-12-12)
