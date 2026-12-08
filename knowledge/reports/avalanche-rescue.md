---
id: avalanche-rescue
title: Avalanche Burial, Rescue, and Resuscitation
domain: avalanche
created: '2026-09-09'
last_updated: '2026-10-03'
evidence_through: '2026-09-09'
status: published
sources:
- wms-avalanche-2024
- doi-10-1016-j-resuscitation-2023-109708
- erc-2025-avalanche-hypothermia-section
- doi-10-1089-ham-2023-0068
- doi-10-1016-j-resuscitation-2019-04-025
- doi-10-1016-j-dib-2019-104913
- doi-10-1016-j-resuscitation-2016-06-001
- doi-10-1016-j-resuscitation-2019-05-037
- doi-10-1016-j-resplu-2025-100922
- doi-10-1089-ham-2023-0058
- doi-10-1177-10806032231220403
- doi-10-1177-10806032251337476
- doi-10-3390-ijerph19095257
- doi-10-1016-j-wem-2010-04-004
- doi-10-1016-j-resuscitation-2018-02-026
related:
- cold-hypothermia
- avalanche-terrain
verification:
  automated: true
  verdict: research_required
  sha256: 5224fabfcb7d1ee4e74dfdbd4d0e0dedcf2914da4ad53f45d017d4a1de0d6689
  raw_verdict: research_required
  raw_sha256: 5224fabfcb7d1ee4e74dfdbd4d0e0dedcf2914da4ad53f45d017d4a1de0d6689
  verified_on: '2026-10-03'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Companion rescue
    kind: situation
    immediate_actions:
    - text: Locate and extricate the buried victim as quickly as possible, and mobilise
        professional rescue early without delaying immediate companion rescue.
      claim_ids:
      - c57
      - c8
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
      - wms-avalanche-2024
    - text: Search with an avalanche transceiver, pinpoint with a collapsible probe
        held perpendicular to the surface, and excavate with a scooped metal avalanche
        shovel using strategic shoveling.
      claim_ids:
      - c58
      - c9
      - c11
      - c12
      source_ids:
      - wms-avalanche-2024
    warnings:
    - text: After an avalanche, ongoing hazards may include additional avalanches,
        austere weather, and rescuer exhaustion, hypothermia or frostbite.
      claim_ids:
      - av-rescuer-hazards
      source_ids:
      - wms-avalanche-2024
    - text: Rescuer safety comes first; if the risks to rescuers are unacceptably
        high, delay the rescue until conditions improve or the risks are mitigated.
      claim_ids:
      - c54
      qualifier: personal safety is the first priority of each rescuer
      source_ids:
      - wms-avalanche-2024
    - text: GPS transceivers, cellular or satellite phones, or VHF/UHF radios are
        not substitutes for an avalanche transceiver during companion rescue.
      claim_ids:
      - c10
      source_ids:
      - wms-avalanche-2024
  - id: E02
    label: Short burial without signs of life
    kind: syndrome
    diagnostic_clues:
    - text: Burial time ≤60 minutes with no signs of life indicates presumed asphyxia
        for initial avalanche resuscitation.
      claim_ids:
      - c51
      - n1
      qualifier: regardless of airway patency
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
    immediate_actions:
    - text: Presume asphyxia and provide rescue breaths as soon as possible.
      claim_ids:
      - c13
      - n1
      qualifier: burial time ≤60 minutes, no signs of life, regardless of airway patency
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
      - erc-2025-avalanche-hypothermia-section
  - id: E03
    label: Prolonged burial
    kind: situation
    diagnostic_clues:
    - text: Determine airway patency when the face is exposed.
      claim_ids:
      - c15
      - n2
      qualifier: burial time >60 minutes; if there are no signs of life and the airway
        is patent, obtain core temperature promptly
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
    - text: Check carefully for signs of life for up to one minute.
      claim_ids:
      - c52
      - n4
      qualifier: burial time >60 minutes
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
      - erc-2025-avalanche-hypothermia-section
  - id: E04
    label: Potential hypothermic cardiac arrest
    kind: syndrome
    immediate_actions:
    - text: Resuscitate and transport to a hospital with ECLS-rewarming capability.
      claim_ids:
      - c17
      - n3
      qualifier: no signs of life, patent airway, and core temperature <30 °C
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
      - erc-2025-avalanche-hypothermia-section
    - text: Burial >60 minutes without signs of life with VF or PEA regardless of
        airway patency, unless core temperature can exclude hypothermic arrest, resuscitate
        and transport to an ECLS hospital.
      claim_ids:
      - av-icar-vfpea
      - av-n-vfpea-60
      qualifier: ICAR 2023 (1B).
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
    - text: Burial >60 minutes with a witnessed arrest, unless core temperature can
        be measured to exclude hypothermic arrest, resuscitate and transport to a
        hospital with ECLS rewarming capability.
      claim_ids:
      - av-icar-witnessed
      - av-n-wit-60
      qualifier: ICAR 2023 (1A); use the HOPE non-asphyxia scenario (1A).
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
    evacuation_criteria:
    - text: Continue CPR during transfer to a hospital with extracorporeal rewarming
        capability.
      claim_ids:
      - c43
      qualifier: when avalanche cardiac arrest may have been caused by hypothermia
      source_ids:
      - wms-avalanche-2024
      - doi-10-1016-j-resuscitation-2023-109708
    treatment_targets:
    - text: Treat as potentially hypothermic cardiac arrest unless core temperature
        excludes it.
      claim_ids:
      - c18
      - n83
      qualifier: burial >60 minutes, no signs of life, and patent or undocumented
        airway
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
      - erc-2025-avalanche-hypothermia-section
    warnings:
    - text: It is reasonable to withhold adrenaline and other CPR drugs until core
        temperature reaches 30 °C.
      claim_ids:
      - c46
      - n9
      source_ids:
      - erc-2025-avalanche-hypothermia-section
    - text: If ECLS access is delayed, ERC states it may be reasonable to give adrenaline
        1 mg even at a lower core temperature in an attempt to achieve ROSC.
      claim_ids:
      - c46
      - n8
      source_ids:
      - erc-2025-avalanche-hypothermia-section
    - text: After 30 °C, double the intervals between drug doses compared with normothermia
        (adrenaline every 6–10 min); use standard drug protocols at 35 °C.
      claim_ids:
      - c46
      - n9
      - n10
      - n11
      source_ids:
      - erc-2025-avalanche-hypothermia-section
    - text: If VF or pulseless VT persists after three shocks, further attempts may
        be delayed until core temperature is >30 °C.
      claim_ids:
      - n6
      qualifier: ERC 2025.
      source_ids:
      - erc-2025-avalanche-hypothermia-section
    - text: ERC bases drug dose and defibrillation on core temperature or, if that
        is not available, on burial duration.
      claim_ids:
      - av-erc-proxy
      source_ids:
      - erc-2025-avalanche-hypothermia-section
  - id: E05
    label: Survivor of critical burial
    kind: syndrome
    diagnostic_clues:
    - text: Respiratory distress after critical burial should raise concern for avalanche-associated
        pulmonary edema and prompt hospital admission.
      claim_ids:
      - c29
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
    evacuation_criteria:
    - text: Transport to an emergency department for advanced assessment and observation.
      claim_ids:
      - c28
      qualifier: after any critical burial, even when rescue appears successful
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
      - wms-avalanche-2024
  - id: E06
    label: Withholding or termination
    kind: principle
    contraindications:
    - text: Do not start CPR when decapitation, truncal transection, or a whole body
        that is decomposed is present.
      claim_ids:
      - c36
      source_ids:
      - erc-2025-avalanche-hypothermia-section
    - text: Do not attempt resuscitation after burial >60 minutes with an obstructed
        airway and asystole.
      claim_ids:
      - c19
      - n5
      source_ids:
      - doi-10-1016-j-resuscitation-2023-109708
      - erc-2025-avalanche-hypothermia-section
    warnings:
    - text: Consider termination if ROSC is absent after 30 minutes in either WMS
        pathway.
      claim_ids:
      - c39
      - n75
      - n76
      qualifier: pulseless and apneic, with burial ≤60 minutes and core temperature
        ≥30 °C, or burial >60 minutes with an obstructed airway; depending on local
        protocols.
      source_ids:
      - wms-avalanche-2024
published: '2026-10-03'
acceptance:
  status: accepted
  physician_reviewed: true
  publication_basis: adjudicated_final_acceptance
  candidate_sha256: bda1b6f3a0176f9e2a2780b48f93de573d3ff242c5d37d27c504ae8ee2adcd13
---

## 30-Second Field Summary

- **Companion rescue:** Rescuer safety and secondary-avalanche risk come first. Mobilize professional rescue early without delaying immediate companion rescue; locate with a transceiver, probe perpendicular to the surface, and excavate rapidly with strategic shoveling.[@wms-avalanche-2024] [@doi-10-1016-j-resuscitation-2023-109708]
- **Short burial without signs of life:** At burial time ≤60 minutes, presume asphyxia and provide rescue breaths as soon as possible, regardless of apparent airway patency.[@doi-10-1016-j-resuscitation-2023-109708] [@erc-2025-avalanche-hypothermia-section]
- **Prolonged burial:** At burial time >60 minutes, determine airway patency when the face is exposed. Check carefully for signs of life for up to one minute; if there are none and the airway is patent, obtain core temperature promptly.[@doi-10-1016-j-resuscitation-2023-109708] [@erc-2025-avalanche-hypothermia-section]
- **Potential hypothermic cardiac arrest:** A victim without signs of life, with a patent airway and core temperature <30 °C, should be resuscitated and transported under CPR to an ECLS-capable hospital.[@doi-10-1016-j-resuscitation-2023-109708]
- **Survivor of critical burial:** Transport every critically buried victim to an emergency department for advanced assessment and observation. Respiratory distress should raise concern for avalanche-associated pulmonary edema and warrants hospital admission.[@doi-10-1016-j-resuscitation-2023-109708] [@wms-avalanche-2024]
- **Withholding or termination:** Do not start CPR for lethal injury. For burial >60 minutes with an obstructed airway and asystole, ICAR advises against resuscitation. WMS provides separate, protocol-dependent termination pathways for selected arrests that remain without ROSC after 30 minutes; for burial >60 minutes with VF, PEA or a witnessed arrest, ICAR instead recommends resuscitation and ECLS transport unless core temperature excludes hypothermic arrest.[@erc-2025-avalanche-hypothermia-section] [@doi-10-1016-j-resuscitation-2023-109708] [@wms-avalanche-2024]

## Why It Matters

Avalanche burial creates an unusually compressed sequence of threats. Asphyxia is the predominant cause of death, trauma is second, and isolated hypothermia causes few deaths.[@doi-10-1016-j-resuscitation-2023-109708] [@wms-avalanche-2024] This ordering matters: most buried patients do not have time to become profoundly hypothermic before oxygen failure becomes fatal. Yet in the selected victim who continues to breathe long enough to cool before arrest, hypothermia can preserve the possibility of neurologically favorable survival and justify prolonged resuscitation and extracorporeal rewarming.[@erc-2025-avalanche-hypothermia-section]

The management problem is therefore not simply “avalanche plus hypothermia.” It is the rapid distinction among asphyxial arrest, potentially hypothermic arrest, lethal trauma, and combinations of these. Burial duration, signs of life, airway patency, core temperature, cardiac rhythm, and whether arrest was witnessed provide the structure for that decision.[@doi-10-1016-j-resuscitation-2023-109708]

## Epidemiology and Risk Factors

In the ICAR scoping review, asphyxia accounted for 65–100% of avalanche deaths across included studies, trauma for 5–29%, and hypothermia for 0–4%.[@doi-10-1016-j-resuscitation-2023-109708] These are population observations, not field termination criteria.

Survival falls steeply with continued critical burial. WMS reports survival greater than 90% when critically buried victims are extricated within about 15 minutes, but about 30% after approximately 30 minutes.[@wms-avalanche-2024] An Austrian-Swiss cohort found a second decline to 25–28% survival at approximately 35 minutes.[@doi-10-1016-j-resuscitation-2016-06-001] These curves explain the urgency of companion rescue but cannot decide an individual patient’s resuscitation.

Airway patency and an air pocket alter the trajectory. ICAR defines an **air pocket** as any space in front of the mouth and nose in a victim with a patent airway. An **obstructed airway** requires both mouth and nose to be completely filled with compacted snow or debris; absent documentation, patency is unknown and the airway is presumed patent.[@doi-10-1016-j-resuscitation-2023-109708] Greater burial depth is associated with higher mortality, and in volunteer studies denser snow was associated with faster declines in oxygen saturation; ICAR advises that neither snow density nor burial depth should change an individual victim’s medical management.[@doi-10-1016-j-resuscitation-2023-109708]

## Pathophysiology

ICAR defines critical burial as burial with the head and chest under snow; victims not buried or only partially buried survive far more often than critically buried victims, and WMS describes survival as nearly certain when the head and chest are out of the snow unless trauma contributes.[@doi-10-1016-j-resuscitation-2023-109708] [@wms-avalanche-2024] The Austrian–Swiss survival-curve study used complete burial for burial of the head and chest, the same anatomy as ICAR's critical burial.[@doi-10-1016-j-resuscitation-2016-06-001] Critical burial places the head and chest beneath the snow. If snow or debris blocks the upper airway, oxygen delivery fails directly. If the airway remains open but the victim breathes into a small enclosed space, exhaled gas accumulates while available oxygen falls. Dense or poorly porous snow limits exchange with the surrounding snowpack, and compacted snow may also restrict chest expansion. The combined result is increasing work of breathing, hypoxia, hypercapnia, respiratory failure, and ultimately asphyxial cardiac arrest.[@wms-avalanche-2024] Human volunteer and experimental studies support this sequence, but their controlled air pockets and burial conditions cannot reproduce every real avalanche.[@doi-10-1016-j-resuscitation-2023-109708]

A patent airway therefore matters, but it is not synonymous with adequate ventilation. An air pocket improves prognosis, especially during longer burial, yet severe asphyxia can still develop despite one.[@doi-10-1016-j-resuscitation-2023-109708] Conversely, survival after prolonged burial is possible when gas exchange persists. The historical report of survival after 20 h of critical burial, with an air pocket and an epitympanic temperature of 22.5 °C, demonstrates possibility rather than typical prognosis.[@doi-10-1177-10806032231220403]

Cooling creates the central paradox. Reported cooling rates vary from 0.1 °C h−1 to 9 °C h−1 and are usually reported as 1 °C h−1 to 3 °C h−1; at least 1 h of burial is usually required to reach a core temperature <30 °C.[@wms-avalanche-2024] Thus, asphyxia commonly kills before severe cooling develops. When cooling does precede arrest, however, reduced oxygen demand can make prolonged resuscitation neurologically survivable.[@erc-2025-avalanche-hypothermia-section] Which process came first—critical hypoxia or protective cooling—is the decisive physiologic question, and the field algorithm uses imperfect proxies to answer it.

Trauma can act independently or accelerate the respiratory pathway. Collision with rocks or trees can produce immediately lethal injury, and hypothermia may coexist with trauma and complicate the course; ICAR notes that invasive procedures such as thoracostomies may precipitate bleeding and complicate ECLS rewarming in hypothermic arrest.[@doi-10-1016-j-resuscitation-2023-109708] WMS adds that altered consciousness and chest injury may further decrease survival by accelerating asphyxiation.[@wms-avalanche-2024]

WMS describes pulmonary edema after critical burial as possibly noncardiogenic, triggered by high negative intrathoracic pressure from upper airway obstruction, aspiration, or pulmonary contusion.[@wms-avalanche-2024] It has occurred after burial as short as 3–5 minutes and usually resolves with treatment within 24 hours, although those observations do not identify one mechanism as dominant in every patient.[@doi-10-1016-j-resuscitation-2023-109708]

## Clinical Presentation

The recovered patient may be alert, confused, unconscious, apneic, pulseless, or apparently dead. ICAR defines signs of life to include responsiveness short of complete unresponsiveness, visible movement, respirations, or a palpable central pulse.[@doi-10-1016-j-resuscitation-2023-109708] Profound hypothermia may make pulse and respiration difficult to detect, while trauma and asphyxia may impair consciousness independently of temperature.[@erc-2025-avalanche-hypothermia-section]

Respiratory distress after critical burial should raise concern for avalanche-associated pulmonary edema and prompt admission to an appropriate hospital.[@doi-10-1016-j-resuscitation-2023-109708] Severe trauma should be suspected particularly when the avalanche occurred in steep terrain containing rocks or trees.[@doi-10-1016-j-resuscitation-2023-109708]

## Field Assessment

Record the burial duration, degree of burial, airway status when the face is exposed, presence of an air pocket, signs of life, core temperature when indicated, initial rhythm, suspected trauma, and whether arrest was witnessed. Use an avalanche-specific resuscitation algorithm and checklist when possible; WMS strongly recommends this despite low-quality evidence.[@wms-avalanche-2024]

The algorithms use burial duration, airway status and, where it can be measured, core temperature, which ICAR uses to confirm or exclude hypothermic arrest; how burial duration is timed, and how to act when it can only be estimated, is not defined in the sources reviewed. For burial >60 minutes, inspect the mouth and nose when the face is exposed and classify the airway according to the ICAR definitions. If airway status was not observed, document **unknown patency** and presume patency rather than obstruction.[@doi-10-1016-j-resuscitation-2023-109708]

If severe hypothermia is suspected, check pulse and especially respiration for up to one minute before diagnosing cardiac arrest.[@doi-10-1016-j-resuscitation-2023-109708] [@erc-2025-avalanche-hypothermia-section] In a victim buried >60 minutes who has no signs of life and a patent airway, obtain a timely core-temperature measurement.[@doi-10-1016-j-resuscitation-2023-109708] Esophageal temperature, with the probe tip in the lower third of the esophagus, is preferred during cardiac arrest or when an advanced airway is present.[@doi-10-1016-j-resuscitation-2023-109708] [@erc-2025-avalanche-hypothermia-section]

## Differential Diagnosis

The principal diagnostic categories are:

- asphyxial respiratory or cardiac arrest;
- hypothermic cardiac arrest in which cooling preceded arrest;
- traumatic cardiac arrest or lethal traumatic injury;
- mixed trauma, asphyxia, and hypothermia;
- avalanche-associated pulmonary edema after successful extrication;
- nonavalanche tree-well or deep-snow burial, whose mechanism and operational context differ from avalanche burial.[@doi-10-1016-j-resuscitation-2023-109708] [@wms-avalanche-2024]

The avalanche algorithms are built around avalanche-specific mechanisms; the guidelines reviewed do not address primary cardiac events.

## Management

### Scene Safety and Companion Rescue

Personal safety and rescue-team safety precede victim care. If risk to rescuers is unacceptably high, WMS advises delaying rescue until conditions improve or risk can be sufficiently mitigated; this is expert consensus rather than trial evidence.[@wms-avalanche-2024] Terrain assessment and secondary-avalanche tactics are addressed in the companion avalanche-terrain chapter.

Companions should locate and extricate buried victims as rapidly as possible, while professional rescue is mobilized early without delaying immediate companion rescue; ICAR grades both recommendations 1B.[@doi-10-1016-j-resuscitation-2023-109708] Use a current avalanche transceiver, then probe perpendicular to the surface in a concentric pattern after the closest transceiver reading, and excavate with strategic downhill shoveling; these WMS recommendations are strong but supported by low- to moderate-quality evidence.[@wms-avalanche-2024] Cellular or satellite phones, GPS transceivers, or VHF/UHF radios should not substitute for an avalanche transceiver during companion location; this is a weak recommendation based on low-quality evidence.[@wms-avalanche-2024]

### Extrication and Initial Assessment

Prioritize exposure of the face, airway, and chest. Chest compressions may begin before full extrication and can be effective in atypical positions when access is restricted; this is an ICAR 2A recommendation based substantially on simulation.[@doi-10-1016-j-resuscitation-2023-109708]

Before CPR, assess for lethal injury. ERC lists decapitation, truncal transection, and a whole body that is decomposed as reasons not to start CPR.[@erc-2025-avalanche-hypothermia-section] WMS also identifies trauma incompatible with life and a whole body frozen as definite signs of death supporting withholding or termination.[@wms-avalanche-2024]

### Airway, Breathing and Air Pocket

For burial ≤60 minutes with no signs of life, presume asphyxia and provide rescue breaths as soon as possible, regardless of airway patency; ICAR grades this 1A.[@doi-10-1016-j-resuscitation-2023-109708] This is why ventilation has unusual priority in avalanche resuscitation: the intervention addresses the dominant reversible mechanism rather than treating the event as a primary cardiac arrest.

For burial >60 minutes, determine airway patency when the face is exposed.[@doi-10-1016-j-resuscitation-2023-109708] A patent or undocumented airway preserves the possibility that ventilation continued long enough for significant cooling. A documented obstructed airway instead supports an asphyxial pathway, although rhythm and temperature remain relevant within the current algorithm.

### Cardiac Arrest and the On-Site Algorithm

For burial >60 minutes, no signs of life, and a patent or undocumented airway, treat the patient as potentially having hypothermic cardiac arrest unless measured core temperature excludes it.[@doi-10-1016-j-resuscitation-2023-109708] A victim without signs of life, with a patent airway and core temperature <30 °C, should be resuscitated and transported to a hospital with ECLS-rewarming capability.[@doi-10-1016-j-resuscitation-2023-109708]

For burial >60 minutes with an obstructed airway and asystole, ICAR recommends that resuscitation not be attempted.[@doi-10-1016-j-resuscitation-2023-109708] For burial >60 minutes without signs of life and with VF or PEA, ICAR recommends considering hypothermic arrest regardless of airway patency and, unless core temperature can exclude it, resuscitation and transport to an ECLS-capable hospital (1B).[@doi-10-1016-j-resuscitation-2023-109708] After burial >60 minutes with a witnessed arrest, ICAR likewise treats hypothermia as a likely cause and recommends resuscitation and ECLS transport unless core temperature excludes hypothermic arrest (1A); the HOPE score should then use the non-asphyxia scenario (1A).[@doi-10-1016-j-resuscitation-2023-109708]

For burial >60 minutes without signs of life, ICAR recommends starting ECG monitoring, ideally with defibrillator pads, as soon as the thorax is accessible and ideally before moving the victim (1C).[@doi-10-1016-j-resuscitation-2023-109708] At the rescuer's discretion, ICAR also allows hypothermic arrest to be considered after burial ≤60 minutes in a victim with a patent airway and no signs of life when very rapid cooling is possible, such as inadequate clothing, a lean victim, an environment favouring rapid cooling, or burial after exertion (2C).[@doi-10-1016-j-resuscitation-2023-109708]

### CPR, Defibrillation and Medications

Continuous CPR is preferred in hypothermic cardiac arrest. WMS recommends that, if available, mechanical chest compressions be used for technically difficult or long transports (strong recommendation, low-quality evidence), and ERC also supports their use in this setting.[@wms-avalanche-2024] [@erc-2025-avalanche-hypothermia-section]

When continuous CPR is unsafe or technically impossible and body temperature is <28 °C, delayed or intermittent CPR may be used.[@wms-avalanche-2024] [@erc-2025-avalanche-hypothermia-section] Without a mechanical chest-compression device, WMS describes at least 5 min of CPR alternating with interruptions of ≤5 min when core temperature is <28 °C or hypothermic arrest is likely; if core temperature is <20 °C, necessary pauses may extend to ≤10 min.[@wms-avalanche-2024]

ERC states that the effectiveness of amiodarone is reduced in severe hypothermic cardiac arrest; it gives no avalanche-specific antiarrhythmic regimen.[@erc-2025-avalanche-hypothermia-section] Defibrillation guidance below 30 °C has differed. ERC 2025 permits three shocks for persistent ventricular fibrillation or pulseless ventricular tachycardia, after which further attempts may be delayed until core temperature is >30 °C.[@erc-2025-avalanche-hypothermia-section] WMS advises defibrillation according to local protocols and continued CPR after unsuccessful defibrillation until core temperature is ≥30 °C.[@wms-avalanche-2024] The optimal initiation temperature, shock energy, and number of shocks below 30 °C remain unestablished.[@wms-avalanche-2024] When core temperature is not available, ERC bases drug dose and defibrillation on burial duration; the ERC text does not state the burial-duration cut-off.[@erc-2025-avalanche-hypothermia-section]

ERC states that it is reasonable to withhold adrenaline and other CPR drugs until core temperature reaches 30 °C because metabolism is slowed and evidence of efficacy is limited, largely to animal studies.[@erc-2025-avalanche-hypothermia-section] If ECLS access is delayed, ERC states that it may be reasonable to administer **adrenaline 1 mg**, even at a lower core temperature, in an attempt to achieve ROSC.[@erc-2025-avalanche-hypothermia-section] Once core temperature reaches 30 °C but normothermia has not been achieved, drug intervals should be doubled; ERC gives **adrenaline every 6–10 min** as the example. Standard drug protocols resume at 35 °C.[@erc-2025-avalanche-hypothermia-section] This is conditional guideline advice, not a settled universal regimen: survival benefit in severe hypothermia is unproven, metabolism is delayed, and adrenaline may cause myocardial injury or impair neurologic recovery.[@erc-2025-avalanche-hypothermia-section]

An EtCO2 <10 mm Hg should not be used to predict a fatal outcome in hypothermic avalanche cardiac arrest; WMS grades this strong recommendation as high-quality evidence.[@wms-avalanche-2024]

### Hypothermia and Core Temperature

Core temperature changes the interpretation of arrest and the receiving destination. A value <30 °C in a victim without signs of life and with a patent airway supports resuscitation and ECLS-center transport.[@doi-10-1016-j-resuscitation-2023-109708] In a patient with spontaneous circulation, ERC includes core temperature <30 °C among indicators of cardiac instability warranting hospital rewarming and timely ECMO-center consultation.[@erc-2025-avalanche-hypothermia-section]

Detailed staging, temperature measurement, insulation, and rewarming are covered in the hypothermia chapter. In avalanche care, the essential point is that consciousness-based staging can be confounded by asphyxia and trauma.[@erc-2025-avalanche-hypothermia-section]

### Trauma

Suspect severe trauma in steep terrain containing rocks or trees. Begin trauma treatment according to trauma guidelines and provide spinal motion restriction when indicated during extrication, packaging, and transport; ICAR grades these recommendations 1C.[@doi-10-1016-j-resuscitation-2023-109708] ICAR also states that chest compressions can be given effectively before complete extrication (2A); an explicit ranking of spinal precautions against airway access, CPR and extrication is not given in the sources reviewed.[@doi-10-1016-j-resuscitation-2023-109708] ICAR states that trauma should be considered a likely cause of a witnessed arrest after burial ≤60 minutes or with core temperature >30 °C (1B), and that in victims without signs of life with a patent airway buried >60 minutes or with temperature <30 °C, chest decompression should be considered only for clinically suspected chest trauma (1C).[@doi-10-1016-j-resuscitation-2023-109708]

WMS suggests withholding resuscitation when a critically buried victim’s cardiac arrest is caused by trauma; this is a weak recommendation based on low-quality evidence, and no survivor of traumatic avalanche cardiac arrest has been reported.[@wms-avalanche-2024]

### Serum Potassium, HOPE Score and Prognostication

In hospital, estimate ECLS eligibility with the HOPE score rather than serum potassium alone.[@doi-10-1016-j-resuscitation-2023-109708] [@wms-avalanche-2024] The score discriminates survivors from nonsurvivors better than potassium alone, but it was not developed specifically for avalanche victims.[@wms-avalanche-2024]

If the victim may not have been asphyxiated despite full burial, ICAR advises using the non-asphyxia scenario, which decreases the risk of underestimating survival after rewarming (1C).[@doi-10-1016-j-resuscitation-2023-109708] If HOPE cannot be calculated, ICAR permits the combination of potassium <7 mmol/L and core temperature <30 °C to identify candidates for ECLS rewarming.[@doi-10-1016-j-resuscitation-2023-109708] WMS recommends withholding resuscitation and not initiating ECLS rewarming when serum potassium is >7 mmol L−1.[@wms-avalanche-2024] WMS also states that the HOPE score is currently the best tool and that serum potassium alone should be used for triage only if the HOPE score cannot be used;[@wms-avalanche-2024] how its >7 mmol/L withholding recommendation and that preference interact for an individual decision is left unstated by WMS and unresolved here. ICAR's combined potassium and core-temperature criterion applies when the HOPE score cannot be determined.[@doi-10-1016-j-resuscitation-2023-109708] WMS states that the HOPE score has been externally validated, discriminates survivors better than potassium alone and is available at hypothermiascore.org; ICAR notes that HOPE codes a fully snow-covered head as an asphyxia-related mechanism and that few avalanche victims were in its validation study, so it should be used cautiously.[@wms-avalanche-2024] [@doi-10-1016-j-resuscitation-2023-109708] The HOPE derivation study reports that the score uses age, sex, core temperature at admission, serum potassium, mechanism of cooling, and CPR duration (abstract only).[@doi-10-1016-j-resuscitation-2018-02-026]

### Extracorporeal Rewarming and Destination

When avalanche cardiac arrest may have been caused by hypothermia, attempt prolonged resuscitation, continue CPR during transfer, and transport to a hospital with extracorporeal rewarming capability.[@wms-avalanche-2024] [@doi-10-1016-j-resuscitation-2023-109708]

WMS recommends transfer to an ECLS-capable facility, if possible within 6 h, for a hypothermic avalanche victim in cardiac arrest or with hemodynamic instability.[@wms-avalanche-2024] For a victim with spontaneous circulation, WMS states that transport to an ECLS facility may be beneficial when core temperature is <30 °C with hemodynamic instability, including systolic blood pressure <90 mm Hg or ventricular arrhythmias.[@wms-avalanche-2024] ERC defines instability warranting hospital rewarming and ECMO-center consultation to include heart rate <45/min, systolic blood pressure <90 mmHg, ventricular arrhythmia, or core temperature <30 °C.[@erc-2025-avalanche-hypothermia-section]

If ECLS is not available within 6 h, WMS recommends taking the victim to a closer hospital for non-ECLS rewarming, and ERC states that non-extracorporeal rewarming may be used.[@wms-avalanche-2024] [@erc-2025-avalanche-hypothermia-section]

### Withholding and Terminating Resuscitation

Current algorithms use explicit criteria rather than the aphorism that no patient is dead until warm. Do not initiate CPR for lethal injuries specified by ERC, and withhold or terminate for definite signs of death recognized by WMS.[@erc-2025-avalanche-hypothermia-section] [@wms-avalanche-2024]

ICAR advises against resuscitation for burial >60 minutes with an obstructed airway and asystole.[@doi-10-1016-j-resuscitation-2023-109708] It also permits rescuers to withhold CPR after burial >60 minutes when cardiac arrest was unwitnessed and the rhythm is asystole, especially during difficult rescue or limited on-scene resources; this is a weak 2B recommendation.[@doi-10-1016-j-resuscitation-2023-109708] WMS and ERC, writing about hypothermic arrest generally, state that unwitnessed arrest with asystole does not by itself preclude ECLS rewarming.[@wms-avalanche-2024] [@erc-2025-avalanche-hypothermia-section] ERC's avalanche subsection adds that unwitnessed asystolic avalanche victims have a poor chance of survival even when guidelines are followed.[@erc-2025-avalanche-hypothermia-section]

WMS advises considering termination, depending on local protocols, when a pulseless and apneic victim remains without ROSC after 30 minutes in either of two separate circumstances:

- burial ≤60 minutes with core temperature ≥30 °C, regardless of rhythm; or
- burial >60 minutes with an obstructed airway, regardless of rhythm.[@wms-avalanche-2024]

These are termination pathways after attempted resuscitation, not substitutes for ICAR’s initial ventilation instruction after short burial. The second WMS pathway conflicts with ICAR in two situations. With VF or PEA after burial >60 minutes, ICAR recommends resuscitation and ECLS transport regardless of airway patency unless core temperature excludes hypothermic arrest (1B). After a witnessed arrest with burial >60 minutes, ICAR recommends the same unless core temperature excludes hypothermic arrest (1A); that rule does not mention airway status, and a witnessed arrest with an obstructed airway in asystole would also meet ICAR's 1A rule against attempting resuscitation, which ICAR does not reconcile.[@doi-10-1016-j-resuscitation-2023-109708] WMS's own narrative notes that victims with witnessed arrest should undergo immediate CPR and that CPR and ALS may need to continue beyond 60 min after a witnessed arrest following extrication.[@wms-avalanche-2024]

### Multiple Burials and Triage

When multiple victims are buried and too few rescuers are available, ERC recommends the AvaLife algorithm to prioritize excavation and resuscitation.[@erc-2025-avalanche-hypothermia-section] AvaLife prioritizes victims buried <1.5 m for excavation in this resource-shortage setting.[@erc-2025-avalanche-hypothermia-section] [@doi-10-3390-ijerph19095257] AvaLife itself advises limiting CPR for normothermic patients to 6 min in multiple burials when resources are short, and uses a separate ≥150 cm burial-depth criterion to order excavation.[@doi-10-3390-ijerph19095257] WMS summarizes the two together, as a 6-min CPR limit for normothermic victims buried ≥150 cm.[@wms-avalanche-2024] These simulation-derived reverse-triage rules apply only to multiple burials with inadequate resources, not to a single victim or a scene with sufficient rescuers.

### Nonavalanche Snow Burial

Nonavalanche tree-well or deep-snow burial commonly involves inverted entrapment in loose snow and difficult self-extrication. Current WMS guidance favors avoiding the hazard, maintaining voice and visual contact, and keeping skis or snowboard attached if buried; evidence is low quality or expert consensus.[@wms-avalanche-2024] WMS calls the question of keeping skis or snowboards attached unclear and favors keeping them attached only weakly;[@wms-avalanche-2024] in reported cases, victims who kicked off their skis sank deeper,[@doi-10-1016-j-wem-2010-04-004] and attached equipment may remain visible.[@wms-avalanche-2024]

A small volunteer simulation found slower cooling but earlier hypoxemia during simulated tree-well burial than during simulated avalanche burial. The study used healthy volunteers, standardized positions, and an air-diverting device, so the physiologic difference requires confirmation in actual victims.[@doi-10-1177-10806032251337476]

## Evacuation Decision

- **Any critically buried victim:** transport to an emergency department for advanced assessment and observation, even after apparently successful rescue.[@doi-10-1016-j-resuscitation-2023-109708] [@wms-avalanche-2024]
- **Respiratory distress after critical burial:** hospital admission is indicated because avalanche-associated pulmonary edema is a concern.[@doi-10-1016-j-resuscitation-2023-109708]
- **Potential hypothermic arrest:** continue CPR during transfer to an ECLS-rewarming hospital.[@wms-avalanche-2024] [@doi-10-1016-j-resuscitation-2023-109708]
- **Hypothermic arrest or hemodynamic instability:** WMS recommends ECLS-capable transfer if possible within 6 h (strong recommendation, high-quality evidence); if that is unavailable, use a closer hospital for non-ECLS rewarming.[@wms-avalanche-2024] [@erc-2025-avalanche-hypothermia-section]
- **Severe hypothermia with spontaneous circulation:** with core temperature <30 °C, WMS states that ECLS-center transport may be beneficial with hemodynamic instability, including systolic blood pressure <90 mm Hg or ventricular arrhythmias; ERC also lists heart rate <45/min and treats core temperature <30 °C itself as instability warranting hospital rewarming and ECMO-center consultation.[@wms-avalanche-2024] [@erc-2025-avalanche-hypothermia-section]
- **Significant trauma:** transfer to a trauma center if feasible.[@wms-avalanche-2024]

## Prevention

Travelers in avalanche terrain should attend accredited training, use educational resources and avalanche advisories, and regularly practice rescue skills; WMS makes a strong recommendation based on low-quality evidence.[@wms-avalanche-2024] They should carry a current avalanche transceiver and know how to use it, carry a collapsible probe and scooped metal avalanche shovel, use an avalanche airbag and practice deployment, and wear a helmet.[@wms-avalanche-2024] WMS states that airbags are the only avalanche safety devices that can prevent burial, that inflated airbags were associated with lower mortality in a North American study, and that noninflation was a problem with airbag use.[@wms-avalanche-2024] Travelers should cross dangerous slopes one at a time while being watched by a partner, moving between safer areas.[@wms-avalanche-2024]

If caught, immediately attempt to escape the moving snow or use any available motion to avoid critical burial. If engulfed, protect the airway and attempt to create an air pocket by placing an arm across the face with the elbow over the mouth; both are strong WMS recommendations based on low-quality evidence.[@wms-avalanche-2024]

## Evidence Summary

The principal current authorities are ICAR MedCom’s avalanche-specific on-site recommendations and the ERC special-circumstances guideline incorporating that algorithm, supplemented by the broader WMS guideline.[@doi-10-1016-j-resuscitation-2023-109708] [@erc-2025-avalanche-hypothermia-section] [@wms-avalanche-2024]

ICAR's 1A recommendations include immediate rescue breathing for victims without signs of life after burial ≤60 minutes, determination of airway patency after burial >60 minutes, not attempting resuscitation with an obstructed airway and asystole after burial >60 minutes, and ECLS transport after a witnessed arrest with burial >60 minutes unless core temperature excludes hypothermic arrest. Rapid companion extrication, prolonged assessment for signs of life, and transport of selected potentially hypothermic arrests are generally strong recommendations, but much of their evidentiary base is observational.[@doi-10-1016-j-resuscitation-2023-109708]

WMS recommendations range from strong recommendations supported by high-quality evidence for rejecting low EtCO2 as a fatal prognostic marker, to low-quality or consensus recommendations for much of technical rescue and prevention.[@wms-avalanche-2024] AvaLife triage relies heavily on simulation and field testing rather than patient outcomes,[@doi-10-3390-ijerph19095257] and ICAR's statement that compressions can be given effectively in an atypical position before complete extrication (2A) rests on manikin studies.[@doi-10-1016-j-resuscitation-2023-109708]

## Controversies

**Defibrillation below 30 °C.** WMS summarizes differing prior strategies, whereas ERC 2025 retains the approach of three shocks followed by delaying further attempts until core temperature is >30 °C when ventricular fibrillation or pulseless ventricular tachycardia persists.[@wms-avalanche-2024] [@erc-2025-avalanche-hypothermia-section]

**Adrenaline in severe hypothermia.** ERC generally considers it reasonable to withhold CPR drugs until 30 °C, but allows adrenaline 1 mg at a lower temperature when ECLS access is delayed. This conditional exception rests on limited evidence and does not establish a survival benefit.[@erc-2025-avalanche-hypothermia-section]

**ECLS effectiveness.** Guidelines recommend ECLS transport for selected potentially hypothermic arrests, yet a Swiss retrospective cohort found no survivor among patients transported with ongoing CPR. The authors judged the data insufficient for definite conclusions but suggested that the benefit of ECLS for victims already in arrest when found is widely overestimated; current guidelines still recommend ECLS transport for selected arrests.[@doi-10-1016-j-resplu-2025-100922]

**Prolonged burial with an obstructed airway.** WMS advises considering termination after 30 minutes without ROSC for burial >60 minutes with an obstructed airway, regardless of rhythm.[@wms-avalanche-2024] ICAR recommends resuscitation and ECLS transport after burial >60 minutes with VF or PEA regardless of airway patency (1B), and after a witnessed arrest (1A; the rule does not mention airway status), unless core temperature excludes hypothermic arrest.[@doi-10-1016-j-resuscitation-2023-109708] The WMS recommendation box does not carve out these arrests, although its narrative notes that CPR may need to continue beyond 60 min after a witnessed arrest.[@wms-avalanche-2024]

**HOPE coding.** ICAR directs clinicians to use the non-asphyxia scenario when asphyxia is uncertain, and the corrected WMS body text agrees. A WMS recommendation box says the opposite. The discrepancy is unresolved within that guideline.[@doi-10-1016-j-resuscitation-2023-109708] [@wms-avalanche-2024]

**Multiple-burial triage.** AvaLife’s depth and CPR-duration rules are designed for inadequate rescue resources and are based on retrospective data and simulation. Generalizing them to ordinary single-patient care would change their meaning.[@doi-10-3390-ijerph19095257]

## Knowledge Gaps

No randomized patient trial establishes the optimal avalanche-resuscitation algorithm. Most recommendations arise from retrospective cohorts, case reports, volunteer or manikin experiments, simulations, and expert consensus.[@doi-10-1016-j-resuscitation-2023-109708]

The optimal duration of resuscitation outside defined ICAR and WMS pathways remains uncertain. Field core-temperature measurement is inconsistently available, and the effects of measurement error on triage are incompletely quantified. ECLS benefit is particularly uncertain in victims already arrested when discovered rather than collapsing after rescue.

The HOPE score needs avalanche-specific validation, especially for the airway and asphyxia variables. Air-diverting devices, automatically deflating airbags, airbag design, helmets, mechanical CPR, probing, and shoveling all lack robust comparative patient-outcome evidence. The mechanism and time course of nonavalanche snow-burial death, and the best self-extrication behavior, also remain unsettled.

## Field Mistakes to Avoid

- Delaying immediate companion rescue while waiting for professional rescuers.[@doi-10-1016-j-resuscitation-2023-109708]
- Substituting a phone, radio, satellite device, or GPS transceiver for an avalanche transceiver during victim location.[@wms-avalanche-2024]
- Treating a short-burial arrest as purely cardiac and neglecting rescue breaths.[@doi-10-1016-j-resuscitation-2023-109708]
- Calling an undocumented airway obstructed rather than recording unknown patency and presuming patency.[@doi-10-1016-j-resuscitation-2023-109708]
- Using burial depth or snow density to alter an individual victim’s medical management.[@doi-10-1016-j-resuscitation-2023-109708]
- Diagnosing arrest too quickly when severe hypothermia may make vital signs faint.[@erc-2025-avalanche-hypothermia-section]
- Using EtCO2 <10 mm Hg to declare hypothermic avalanche arrest futile.[@wms-avalanche-2024]
- Applying AvaLife reverse-triage thresholds outside a multiple-burial incident with inadequate rescuers.[@erc-2025-avalanche-hypothermia-section] [@doi-10-3390-ijerph19095257]
- Treating population survival percentages as individual termination rules.

## Board / Teaching Pearls

- Asphyxia dominates avalanche mortality; hypothermia is uncommon as an isolated cause of death but can make selected arrests survivable.[@doi-10-1016-j-resuscitation-2023-109708]
- The key sequence is **burial duration → signs of life → airway patency → core temperature and rhythm**.[@doi-10-1016-j-resuscitation-2023-109708]
- After burial ≤60 minutes with no signs of life, ventilation comes first because asphyxia is presumed regardless of airway patency.[@doi-10-1016-j-resuscitation-2023-109708]
- After burial >60 minutes, a patent or undocumented airway preserves the possibility of hypothermic arrest; an obstructed airway with asystole supports withholding resuscitation; with VF or PEA, ICAR considers hypothermic arrest regardless of airway patency.[@doi-10-1016-j-resuscitation-2023-109708]
- A patent airway is not proof of adequate ventilation, and an air pocket is prognostic rather than an assurance of survival.
- Core temperature <30 °C in a victim without signs of life and with a patent airway supports resuscitation and ECLS transport.[@doi-10-1016-j-resuscitation-2023-109708]
- HOPE is preferred over potassium alone for in-hospital ECLS decisions.[@wms-avalanche-2024]
- Every critically buried survivor still needs emergency-department assessment and observation.[@doi-10-1016-j-resuscitation-2023-109708]

## References

- **wms-avalanche-2024.** *Wilderness Medical Society Clinical Practice Guidelines for Prevention and Management of Avalanche and Nonavalanche Snow Burial Accidents: 2024 Update.*
- **doi-10-1016-j-resuscitation-2023-109708.** *On-site treatment of avalanche victims: Scoping review and 2023 recommendations of the International Commission for Mountain Emergency Medicine (ICAR MedCom).*
- **erc-2025-avalanche-hypothermia-section.** *European Resuscitation Council Guidelines 2025: Special Circumstances in Resuscitation — Accidental hypothermia and avalanche rescue section.*
- **doi-10-1016-j-resuscitation-2016-06-001.** *Burial duration, depth and air pocket explain avalanche survival patterns in Austria and Switzerland.*
- **doi-10-1016-j-resplu-2025-100922.** *Management and outcome of patients with cardiac arrest after avalanche accidents in the Swiss Alps: A retrospective analysis.*
- **doi-10-3390-ijerph19095257.** *AvaLife—A New Multi-Disciplinary Approach Supported by Accident and Field Test Data to Optimize Survival Chances in Rescue and First Aid of Avalanche Patients.*
- **doi-10-1016-j-wem-2010-04-004.** *Non-avalanche-related snow immersion deaths: tree well and deep snow immersion asphyxiation.*
- **doi-10-1177-10806032251337476.** *Simulated Avalanche vs Tree-Well Burial Effects on Human Physiology.*
- **doi-10-1177-10806032231220403.** *Surviving 20 Hours of Critical Avalanche Burial and a Core Temperature of 22.5 °C.*
- **doi-10-1016-j-resuscitation-2018-02-026.** *Hypothermia outcome prediction after extracorporeal life support for hypothermic cardiac arrest patients: The HOPE score.*