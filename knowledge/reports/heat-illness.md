---
id: heat-illness
title: Heat Illness and Exertional Heat Stroke
domain: heat
created: '2026-09-08'
last_updated: '2026-09-08'
evidence_through: '2026-09-08'
status: published
sources:
- wms-heat-2024
- sccm-heatstroke-2025-summary
- doi-10-1097-ccm-0000000000006551
- doi-10-1136-emermed-2024-214795
- doi-10-1249-jsr-0000000000001058
- doi-10-1016-j-wem-2018-10-004
- doi-10-4085-1062-6050-50-9-07
- doi-10-1016-j-wem-2019-11-003
- doi-10-1016-j-resuscitation-2020-01-007
- doi-10-3390-medicina56110589
- doi-10-1113-ep088458
- doi-10-1007-s00421-023-05290-5
- doi-10-1249-mss-0000000000000409
- doi-10-1136-military-2022-002133
- doi-10-4085-1062-6050-52-7-08
- doi-10-1249-mss-0000000000000693
- doi-10-1016-j-wem-2023-08-002
- doi-10-4085-1062-6050-52-5-05
- doi-10-1177-10806032251332283
- doi-10-55460-rwus-ae68
- doi-10-1136-emermed-2025-214905
related:
- heat-hyponatremia
- heat-acclimatization
verification:
  automated: true
  verdict: pass_with_revisions
  sha256: 6fa2ac94b4065d30be5d173600f59850db698a2413fa8e166e6b43d73dec5244
  raw_verdict: pass_with_revisions
  raw_sha256: 6fa2ac94b4065d30be5d173600f59850db698a2413fa8e166e6b43d73dec5244
  verified_on: '2026-09-08'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Suspected exertional heat stroke
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Severe hyperthermia with central nervous system dysfunction; temperature
        alone is not diagnostic.
      claim_ids:
      - claim-03
      source_ids:
      - wms-heat-2024
      - doi-10-1249-jsr-0000000000001058
      - doi-10-1136-emermed-2024-214795
      display_source_ids: []
    - text: Rectal temperature is the preferred field core-temperature measurement.
      claim_ids:
      - claim-10
      source_ids:
      - wms-heat-2024
      display_source_ids: []
    immediate_actions:
    - text: Begin active cooling immediately on clinical suspicion.
      claim_ids:
      - claim-08
      source_ids:
      - wms-heat-2024
      display_source_ids: []
      qualifier: even when core temperature is unavailable or measured below the customary
        threshold
    - text: Prioritize ice- or cold-water immersion.
      claim_ids:
      - claim-05
      source_ids:
      - doi-10-1097-ccm-0000000000006551
      - sccm-heatstroke-2025-summary
      - wms-heat-2024
      display_source_ids: []
      qualifier: where immersion is available
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications:
    - text: Cardiac arrhythmias and cardiogenic shock are the main relative contraindications
        to cold-water immersion.
      claim_ids:
      - claim-47
      source_ids:
      - doi-10-1136-emermed-2024-214795
      display_source_ids: []
      qualifier: UK prehospital consensus; use shade, strip, spray and fan when immersion
        is contraindicated or not possible
    warnings:
    - text: Temporal, axillary, oral, and tympanic readings should not replace rectal
        temperature.
      claim_ids:
      - claim-11
      source_ids:
      - wms-heat-2024
      display_source_ids: []
    - text: During water immersion, protect the patient against currents, keep the
        head above water, and never leave the patient alone because of the risk of
        aspiration and drowning.
      claim_ids:
      - claim-46
      source_ids:
      - wms-heat-2024
      display_source_ids: []
  - id: E02
    label: Cooling and transport
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Stabilize airway, breathing, and circulation before specific cooling therapy.
      claim_ids:
      - claim-12
      source_ids:
      - wms-heat-2024
      display_source_ids: []
      qualifier: when immediately life-threatening complications are present
    - text: Start cooling on scene and continue it during transport.
      claim_ids:
      - claim-09
      source_ids:
      - wms-heat-2024
      display_source_ids: []
      qualifier: when logistically possible and no immediately life-threatening complication
        prevents it
    medications: []
    evacuation_criteria: []
    treatment_targets:
    - text: 'WMS active-cooling target: 38.3–38.8 °C.'
      claim_ids:
      - claim-36
      - num-16
      source_ids:
      - wms-heat-2024
      display_source_ids: []
    - text: 'SCCM final core-temperature target: below 39 °C.'
      claim_ids:
      - claim-37
      - num-17
      source_ids:
      - sccm-heatstroke-2025-summary
      display_source_ids: []
    contraindications: []
    warnings: []
  - id: E03
    label: Possible exercise-associated hyponatremia
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Exercise-associated hyponatremia can mimic heat exhaustion or heat stroke.
      claim_ids:
      - claim-15
      source_ids:
      - wms-heat-2024
      - doi-10-1016-j-wem-2019-11-003
      display_source_ids: []
      qualifier: particularly when point-of-care sodium testing is unavailable
    immediate_actions: []
    medications:
    - drug: 3% saline
      role_claim_ids: []
      regimens:
      - numeric_claim_id: num-15
        supporting_claim_ids: []
        indication: suspected severe exercise-associated hyponatremia
        population: patients with high clinical suspicion for severe exercise-associated
          hyponatremia
        dose: 100 mL per bolus, up to 3 boluses
        route: intravenous
        frequency: every 10 min
        qualifier: until altered mental status resolves
        source_ids:
        - wms-heat-2024
        display_source_ids: []
    evacuation_criteria:
    - text: Rapid transfer to a medical facility when severe exercise-associated hyponatremia
        is strongly suspected without point-of-care testing.
      claim_ids:
      - claim-43
      source_ids:
      - wms-heat-2024
      display_source_ids: []
      qualifier: together with starting 3% saline treatment
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E04
    label: Higher-level care
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications: []
    evacuation_criteria:
    - text: Transport patients with nonexertional heat stroke or important comorbidities.
      claim_ids:
      - claim-30
      source_ids:
      - wms-heat-2024
      display_source_ids: []
      qualifier: even after a favorable initial response to cooling
    - text: Healthy exertional heat-stroke patients who receive adequate field cooling
        and return to baseline mental status and mobility within 2 h may be released
        to self-care without hospital transfer.
      claim_ids:
      - claim-32
      - num-32
      source_ids:
      - wms-heat-2024
      display_source_ids: []
      qualifier: only within an appropriately supervised field protocol
    treatment_targets: []
    contraindications: []
    warnings: []
published: '2026-09-08'
acceptance:
  status: accepted
  physician_reviewed: true
  publication_basis: adjudicated_final_acceptance
  candidate_sha256: f46f9685c881ac1f3456b9b265d4220b8a2cdcf1e07981a57b09245de64939ae
---

## 30-Second Field Summary

- **Suspected exertional heat stroke:** Hyperthermia plus central nervous system dysfunction—confusion, behavioral change, ataxia, seizure, or coma—is the critical pattern. Measure rectal temperature, but begin active cooling immediately on clinical suspicion; an unavailable or subthreshold reading must not delay treatment. Use ice- or cold-water immersion when available; keep the head above water and never leave the patient alone. [@wms-heat-2024] [@doi-10-1249-jsr-0000000000001058]
- **Cooling and transport:** Stabilize immediately life-threatening airway, breathing, or circulation problems, then cool on scene when logistically possible and continue cooling during transport. WMS targets 38.3–38.8 °C; SCCM targets a final core temperature below 39 °C. [@wms-heat-2024] [@sccm-heatstroke-2025-summary]
- **Possible exercise-associated hyponatremia:** Heat exhaustion, heat stroke, and exercise-associated hyponatremia overlap clinically. If severe exercise-associated hyponatremia is strongly suspected without point-of-care sodium testing, WMS specifies 3% saline, 100 mL IV every 10 min, for up to 3 boluses or until altered mental status resolves, with rapid transfer. [@wms-heat-2024] [@doi-10-1016-j-wem-2019-11-003]
- **Higher-level care:** Transfer patients with nonexertional heat stroke or important comorbidities even after an initially favorable response. The WMS field-release exception applies only to healthy EHS patients who were adequately cooled and returned to baseline mental status and mobility within 2 h; no other field-discharge pathway is described. [@wms-heat-2024]

## Why It Matters

Heat stroke is not simply an extreme temperature. It is a time-dependent systemic injury in which hyperthermia, circulatory strain, inflammation, endothelial dysfunction, and direct thermal damage converge. Large observational series summarized by WMS report an overall case fatality near 5%, poor neurologic outcomes in approximately 16% of survivors, and mortality of 33% among patients presenting with hypotension. These figures span heterogeneous heat-stroke populations, but they convey the stakes: both the magnitude and duration of hyperthermia matter. [@wms-heat-2024]

Exertional heat stroke (EHS) is the central wilderness emergency because metabolic heat production can continue to overwhelm heat loss even in temperate weather. Classic or nonexertional heat stroke, by contrast, follows passive environmental exposure and disproportionately affects older or medically vulnerable patients. The immediate thermal problem is shared, but resuscitation access, comorbidity, disposition, and the evidence supporting immersion differ between these populations. [@wms-heat-2024] [@doi-10-1136-emermed-2024-214795]

## Epidemiology and Risk Factors

Exertional heat illness appears in running, football, military training, firefighting, manual labor, and other sustained physical activity. It is not restricted to hot climates: exertional heat illness has occurred in relatively cool conditions when metabolic heat production, clothing, equipment, and individual susceptibility combine unfavorably. [@doi-10-1249-jsr-0000000000001058] [@doi-10-1136-emermed-2024-214795]

Risk is usually cumulative rather than attributable to one isolated factor. A systematic review found that the primary evidence for many traditional individual risk factors is incomplete and that illness commonly emerges when several factors coexist. [@doi-10-1113-ep088458] Relevant factors identified by WMS and ACSM include inadequate acclimatization, low fitness, elevated body mass index, preceding illness, dehydration, recent heat strain, restrictive clothing or protective equipment, high environmental heat stress, and drugs that impair thermoregulation or increase heat production. A previous heat injury is a relative risk factor for recurrence. [@wms-heat-2024] [@doi-10-1249-jsr-0000000000001058]

Dehydration increases physiologic strain by reducing plasma volume and sweat output, but it is neither necessary nor sufficient for EHS. Heat stroke occurs in both euhydrated and dehydrated people, and adequate hydration cannot compensate indefinitely for high metabolic heat production, environmental heat gain, humidity, or impermeable clothing. [@wms-heat-2024] [@doi-10-1249-jsr-0000000000001058]

## Pathophysiology

The governing problem is a mismatch between heat production and heat loss. Exercise generates metabolic heat; the body responds by raising cardiac output, directing blood toward skin, and increasing sweating. Cutaneous vasodilation facilitates radiation, convection, and conduction in a favorable environment, while evaporation becomes progressively more important as ambient temperature approaches or exceeds skin temperature. High humidity narrows the vapor-pressure gradient needed for evaporation, and occlusive clothing traps both heat and moisture. Skin can then cease to function as an effective radiator and may become a route of environmental heat gain. [@wms-heat-2024]

That compensation has a circulatory price. Cutaneous blood flow rises substantially during heat stress while renal and splanchnic perfusion fall. Exercise simultaneously demands muscle blood flow. If plasma volume contracts or cardiac output cannot meet these competing requirements, tissue perfusion and blood-pressure regulation deteriorate. This helps explain weakness, gastrointestinal symptoms, syncope, and shock, but dehydration is only one contributor: severe EHS can occur without it. [@wms-heat-2024] [@doi-10-1249-jsr-0000000000001058]

Beyond a critical thermal burden, injury is no longer merely hemodynamic. Heat and ischemia may disrupt intestinal barrier integrity, and increased permeability may let gut endotoxin reach the circulation, where it amplifies cytokine and acute-phase responses. Skeletal muscle stressed by exertion and heat contributes additional inflammatory mediators. Endothelial and microcirculatory injury then promote coagulopathy, tissue hypoperfusion, and further thermoregulatory failure. At sufficiently high temperature and duration, WMS describes direct thermal injury and cell death by apoptosis or necrosis adding organ injury independent of the inflammatory pathway, with protein denaturation offered as an overlapping hypothesis; the cited evidence for these steps is experimental rather than from human EHS. These overlapping processes can culminate in rhabdomyolysis, acute kidney and liver injury, disseminated intravascular coagulation, shock, cerebral dysfunction, and multiorgan failure. [@wms-heat-2024] [@doi-10-1249-jsr-0000000000001058]

This model is useful but incomplete. The relative contributions of gastrointestinal permeability, systemic inflammation, direct thermal cytotoxicity, coagulopathy, and individual susceptibility have not been resolved in affected humans. Nor does temperature alone explain who becomes ill: asymptomatic athletes may exceed the customary diagnostic threshold, whereas a patient measured after delayed or partial cooling may have severe illness below it. [@wms-heat-2024] [@doi-10-1136-emermed-2024-214795]

## Clinical Presentation

Heat illness is a spectrum, but the categories describe clinically distinct patterns:

- **Heat edema** is dependent-extremity swelling caused by interstitial fluid accumulation in the setting of hydrostatic pressure, vascular leak, and cutaneous vasodilation. [@wms-heat-2024]
- **Exercise-associated muscle cramps** are painful involuntary contractions during or immediately after exercise. Generalized heat cramps have historically been associated with fluid and electrolyte depletion, whereas focal exercise-associated cramps may reflect altered neuromuscular control. Which mechanism dominates in an individual patient remains unsettled. [@wms-heat-2024]
- **Heat syncope** is transient loss of consciousness with relatively rapid return to normal mentation during heat exposure. Peripheral vasodilation, orthostatic pooling, dehydration, medication effects, age, and reduced cardiac reserve may contribute. [@wms-heat-2024]
- **Exercise-associated collapse** is loss of postural tone, with or without loss of consciousness, attributed to impaired baroreflexes and lower-extremity venous pooling after exercise, without hyperthermia or dehydration. [@wms-heat-2024] [@doi-10-1249-jsr-0000000000001058]
- **Heat exhaustion** produces weakness, fatigue, thirst, headache, nausea, dizziness, muscle aches, anxiety, or syncope without the encephalopathy defining heat stroke. WMS describes core temperature as potentially above 37 °C but below 40 °C. Heat exhaustion may progress to heat stroke, although EHS can also appear abruptly without a recognizable exhaustion phase. [@wms-heat-2024]
- **Exertional heat injury** is distinguished by ACSM as laboratory evidence of gastrointestinal, renal, hepatic, or muscle injury with hyperthermia but without the CNS disturbance of EHS. It may be recognized only retrospectively after biochemical testing. [@doi-10-1249-jsr-0000000000001058]
- **Exertional heat stroke** combines hyperthermia with CNS dysfunction. Manifestations include subtle personality or behavioral change, confusion, agitation, aggression, delirium, ataxia, recurrent vomiting, incontinence, seizure, coma, or loss of consciousness. Sweating may persist; pale skin, apparent shivering, or absent sweating does not exclude the diagnosis. [@doi-10-1136-emermed-2024-214795] [@doi-10-1249-jsr-0000000000001058]

WMS classically defines heat stroke as core temperature above 40 °C with CNS dysfunction. The UK Faculty of Pre-Hospital Care defines severe exertional heat illness as CNS dysfunction associated with core temperature above 40 °C during or immediately after physical activity. ACSM describes EHS as CNS disturbance with hyperthermia, usually a rectal temperature above 40 °C. All three caution, in different language, that temperature cannot stand alone: asymptomatic exertional hyperthermia may exceed 40 °C, and treatment must not be withheld from a clinically suspected case because cooling, delay, or peripheral measurement has produced a lower value. [@wms-heat-2024] [@doi-10-1136-emermed-2024-214795] [@doi-10-1249-jsr-0000000000001058]

## Field Assessment

The primary survey comes first: when an immediately life-threatening airway, breathing, or circulation problem is present, stabilize it before proceeding to specific cooling therapy. Once severe exertional heat illness is suspected, the UK consensus supports conducting cooling in parallel with assessment and resuscitation. [@wms-heat-2024] [@doi-10-1136-emermed-2024-214795]

Assessment covers the circumstances of collapse, exposure and exertion, mental status, mobility, vital signs, trauma, and available point-of-care data. A brief cognitive examination matters because the earliest CNS abnormality may be behavioral rather than comatose. [@doi-10-1249-jsr-0000000000001058] [@doi-10-1136-emermed-2024-214795]

Rectal temperature is the preferred field estimate of core temperature in suspected heat illness. WMS specifically states that temporal, axillary, oral, and tympanic readings are less accurate and should not replace it. ACSM likewise identifies aural, oral, temporal or forehead, and axillary measurements as inaccurate for decision-making in a collapsed athlete. The UK consensus does not recommend tympanic, oral, or noncontact infrared skin thermometers for suspected exertional heat illness; it specifies a flexible rectal thermistor inserted to 15 cm, while noting that rigid devices may cause local injury. [@wms-heat-2024] [@doi-10-1249-jsr-0000000000001058] [@doi-10-1136-emermed-2024-214795]

WMS strongly recommends immediate empiric active cooling in a hyperthermic patient with altered sensorium and suspected heat stroke when core temperature is unavailable or measured below 40 °C. [@wms-heat-2024]

## Differential Diagnosis

The differential for collapse or encephalopathy during or after exertion includes exercise-associated hyponatremia, sudden cardiac arrest, hypoglycemia, trauma or concussion, exercise-associated postural hypotension, hypothermia, toxicologic hyperthermia, fever, neuroleptic malignant syndrome, and other causes of seizure or altered mental status. [@doi-10-1249-jsr-0000000000001058] [@doi-10-1136-emermed-2024-214795]

Exercise-associated hyponatremia (EAH) is the pivotal treatment-altering mimic. It can overlap with heat exhaustion through headache, nausea, weakness, dizziness, and collapse, or resemble heat stroke through obtundation, seizure, or coma. EAH is defined as serum or plasma sodium below 135 mmol/L during or up to 24 h after prolonged activity, but field testing is often unavailable. Point-of-care sodium, when available, can therefore materially change fluid treatment. [@doi-10-1016-j-wem-2019-11-003] [@wms-heat-2024]

A delayed or peripheral temperature below the customary heat-stroke threshold does not settle the distinction. Conversely, encephalopathy without marked hyperthermia raises the likelihood of EAH, hypoglycemia, trauma, or another cause; WMS frames EAH as altered mental status without another explanation such as hypoglycemia, trauma, or hyperthermia above 40 °C. The full management of EAH belongs in the dedicated hyponatremia chapter. [@wms-heat-2024] [@doi-10-1016-j-wem-2019-11-003]

## Management

### Immediate Cooling

Cooling should begin immediately on clinical suspicion of heat stroke, once exertion has stopped, and should not be delayed for temperature measurement. SCCM strongly recommends active over passive cooling, although the certainty of evidence is very low. WMS strongly recommends beginning cooling despite absent core thermometry or a measured temperature below the customary threshold; this recommendation carries moderate-quality evidence. [@sccm-heatstroke-2025-summary] [@doi-10-1097-ccm-0000000000006551] [@wms-heat-2024]

Passive measures—removal from the heat source, shade, and reduction of insulating clothing—reduce further heat gain but are not sufficient treatment for heat stroke. Shade is described by WMS as most effective when ambient temperature is below 20 °C. [@wms-heat-2024]

### Cold/Ice-Water Immersion

Ice- or cold-water immersion is the preferred cooling method because it provides rapid conductive and convective transfer across a large body surface. WMS gives this a strong recommendation with high-quality evidence; SCCM identifies it as the most rapid available approach in a good-practice statement. If ice-water immersion is not logistically possible, WMS recommends the coldest available water. [@wms-heat-2024] [@sccm-heatstroke-2025-summary]

Immersion carries its own field safeguards. WMS directs that the patient be protected against currents when a natural body of water is used, that the head not go underwater, and that the victim never be left alone because of the risk of aspiration and drowning. The UK consensus identifies cardiac arrhythmias and cardiogenic shock as the main relative contraindications to cold-water immersion and recommends shade, strip, spray, and fan for severe exertional heat illness when immersion is contraindicated or not possible. [@wms-heat-2024] [@doi-10-1136-emermed-2024-214795]

The clinical evidence is compelling but not randomized. In 274 road-race EHS cases, mean initial rectal temperature was 41.44 ± 0.63 °C, average cooling rate was 0.22 ± 0.11 °C/min, and survival was 100%; the uncontrolled event-medical-tent design limits causal inference. [@doi-10-1249-mss-0000000000000409] A systematic review of case reports and series associated cooling faster than 0.15 °C/min with survival without complications, but its findings remain vulnerable to selection, publication, and diagnostic misclassification bias. [@doi-10-3390-medicina56110589]

SCCM prioritizes methods achieving at least 0.155 °C/min and reaching the target temperature within 30 min of recognition. Its evidence synthesis reports weighted mean rates of 0.178 °C/min for immersion at 1–5 °C, 0.154 °C/min at 9–12 °C, and 0.102 °C/min at 14–17 °C. These are pooled measured rates, not guarantees for an individual patient. [@sccm-heatstroke-2025-summary]

Body size changes cooling time. In a small laboratory study of exercise-induced hyperthermia—not clinical EHS—football linemen immersed in 10 °C water cooled at 0.156 ± 0.06 °C/min, whereas cross-country runners cooled at 0.255 ± 0.05 °C/min. This supports real-time temperature monitoring rather than assuming that one immersion duration fits every patient. [@doi-10-4085-1062-6050-52-7-08]

When rectal monitoring is unavailable, one derived and field-validated analysis found that immersion for 11–12 min in water at or below 9 °C, or 18–19 min in water at 10–26 °C, was effective in more than 90% of represented EHS cases whose pre-immersion rectal temperatures were 39.5–42.8 °C. These fixed durations are a fallback derived from laboratory data and validated against road-race cases; they do not replace real-time rectal monitoring when it is available. [@doi-10-1007-s00421-023-05290-5]

### Alternative Cooling Methods

If immersion or another conductive method is unavailable, WMS recommends evaporative or convective cooling as second-line therapy, a strong recommendation based on low-quality evidence. Expose and wet as much skin as possible and generate continuous airflow. [@wms-heat-2024]

A tarp, plastic sheet, or body bag can contain water around the patient when a tub is unavailable. Field performance depends on water volume, temperature, body coverage, and agitation of the water. In healthy hyperthermic participants wearing wildland-firefighter clothing, a limited-water tarp method using 11 L of 25 ± 1 °C water cooled at 0.076 ± 0.042 °C/min and did not outperform dousing followed by a light breeze, which cooled at 0.088 ± 0.046 °C/min. Neither result came from clinical EHS. [@doi-10-1016-j-wem-2023-08-002]

If ice packs are used, WMS recommends covering the entire body rather than relying on the neck, axillae, and groin. If too few packs are available for whole-body coverage, WMS recommends the cheeks, palms, and soles rather than major-vessel sites; both recommendations are strong but supported by low-quality evidence. [@wms-heat-2024]

Cold IV fluid is not an adequate primary cooling method. WMS recommends against cold IV fluid as the primary modality and against body-cavity lavage, noninvasive external cooling systems, endovascular cooling devices, or cooling blankets as first-line treatment. These recommendations range from moderate- to low-quality evidence. [@wms-heat-2024]

### Cooling Endpoint

Use continuous rectal monitoring when feasible. WMS recommends active cooling to 38.3–38.8 °C, a strong recommendation based on moderate-quality evidence. SCCM identifies a final core temperature below 39 °C in a good-practice statement. The UK Faculty of Pre-Hospital Care recommends stopping cold-water immersion at 38.5–39 °C, a Grade C consensus recommendation, and its narrative guidance adds continuous core-temperature monitoring for at least 30 min afterward because of rebound hyperthermia or overshoot hypothermia. [@wms-heat-2024] [@sccm-heatstroke-2025-summary] [@doi-10-1136-emermed-2024-214795]

These endpoints are close but not identical. They should be applied as source-specific protocols rather than averaged into a new threshold.

### Fluids and Electrolytes

Fluids support circulation and correct volume depletion; they do not remove the primary thermal insult as rapidly as whole-body immersion. Establishing hydration must not delay cooling. For heat stroke, WMS recommends IV rather than oral rehydration because altered mental status and seizure risk make oral administration hazardous. [@wms-heat-2024]

For adults with heat stroke who may be volume depleted, WMS recommends an initial 1–2 L of isotonic 0.9% sodium chloride or lactated Ringer’s solution IV. For pediatric patients, it specifies 20 mL/kg estimated body weight IV. These are strong recommendations based on low-quality evidence for the volumes; optimal fluid type and total volume remain uncertain. Heat stroke can occur without dehydration, and indiscriminate volume loading risks fluid overload or worsening unrecognized hyponatremia. [@wms-heat-2024]

For dehydration accompanying mild or moderate heat illness, oral fluid replacement is first-line, a strong WMS recommendation based on moderate-quality evidence. [@wms-heat-2024]

### Exercise-Associated Hyponatremia

Do not reflexively treat every collapsed endurance participant with large-volume isotonic fluid when EAH is plausible. The UK consensus states that where EAH may not be easily excluded, IV fluids should be administered with extreme caution, and ACSM states that the risks of vigorous IV fluid administration in the field include dilutional hyponatremia and fluid overload. [@doi-10-1136-emermed-2024-214795] [@doi-10-1249-jsr-0000000000001058]

When point-of-care testing is unavailable and severe EAH is strongly suspected, WMS specifies up to 3 boluses of 3% saline, 100 mL IV each, every 10 min or until altered mental status resolves, together with rapid transfer to a medical facility. [@wms-heat-2024]

### Medications

Antipyretics target fever physiology, not the heat-load problem of EHS. Ibuprofen and aspirin inhibit prostaglandin formation, while acetaminophen lowers the hypothalamic thermoregulatory set point. In exercise-induced hyperthermia, that set point is not elevated as it is in fever, so these drugs leave the causal process untouched. SCCM advises avoiding routine acetaminophen, NSAIDs, and salicylates for temperature reduction; WMS recommends against antipyretic therapy and notes theoretical renal, coagulation, and hepatic harms. [@wms-heat-2024] [@sccm-heatstroke-2025-summary]

Dantrolene has not improved cooling rate or outcome in the heat-stroke trial summarized by WMS. Its molecular target and therapeutic rationale are not detailed in these heat-stroke recommendations, and the clinical evidence does not support benefit: SCCM recommends against its use with a strong recommendation based on very low-certainty evidence, while WMS also recommends against it. [@wms-heat-2024] [@sccm-heatstroke-2025-summary] [@doi-10-1097-ccm-0000000000006551]

WMS's narrative notes that shivering, agitation, or combativeness during cooling of encephalopathic heat-stroke patients can often be controlled pharmacologically with benzodiazepines or opiates; the guideline gives no regimen and grades no recommendation for this. Their role is supportive—facilitating cooling and safe care—not temperature reduction. [@wms-heat-2024]

SCCM states that prophylactic antibiotics and prophylactic antiseizure medications should be used only in research. The UK prehospital consensus states that antipyretics, dantrolene, steroids, antibiotics, and depolarizing neuromuscular blocking drugs are not recommended in the prehospital management of exertional heat illness, a Grade D consensus position. [@sccm-heatstroke-2025-summary] [@doi-10-1136-emermed-2024-214795]

## Evacuation Decision

When logistically possible and no immediately life-threatening complication prevents it, begin cooling on scene before evacuation and continue the best available cooling during transport. This is the setting-specific meaning of “cool first, transport second”: it prioritizes uninterrupted effective cooling without subordinating resuscitation of an immediate airway, breathing, or circulation threat. [@wms-heat-2024]

WMS's field-release exception is permissive and narrow: it applies only to healthy EHS patients who were adequately cooled in the field and returned to baseline mental status and mobility within 2 h, and WMS defines no other field-discharge pathway. WMS recommends transport to a higher level of care for patients with nonexertional heat stroke or important comorbidities even after an initially favorable response to treatment. [@wms-heat-2024]

The UK consensus recommends hospital transfer after cooling for severe exertional heat illness, a Grade D position. ACSM similarly favors emergency-department evaluation after onsite cooling, especially outside experienced systems. [@doi-10-1136-emermed-2024-214795] [@doi-10-1249-jsr-0000000000001058]

WMS allows a narrower exception: healthy EHS patients who receive adequate field cooling and return to baseline mental status and mobility within 2 h may be released directly to self-care without hospital transfer under an appropriately supervised field protocol. This is a weak recommendation based on moderate-quality evidence derived from organized athletic and military systems; it is not a general wilderness discharge rule, and optimal observation and discharge criteria remain unvalidated. [@wms-heat-2024]

## Prevention

Use wet-bulb globe temperature as the preferred environmental heat-risk metric when available; WMS grades this as a strong recommendation with high-quality evidence. Heat index is the second-line metric when WBGT is unavailable, supported by a strong recommendation with moderate-quality evidence. [@wms-heat-2024]

Before planned exposure, WMS recommends screening for important preexisting conditions, including elevated body mass index, and treating prior heat injury as a relative recurrence risk. It also recommends avoiding medications that limit thermoregulatory responses. The latter two recommendations rest on low-quality evidence. [@wms-heat-2024]

For full acclimatization, WMS recommends heat-exposed exertion for 1–2 h daily for at least 7 days; this is a strong recommendation based on low-quality evidence. [@wms-heat-2024] Enter activity euhydrated and drink to thirst during exertion, with intake sufficient to prevent more than 2% body-weight loss; this carries a strong recommendation with moderate-quality evidence. [@wms-heat-2024]

Plan rest according to exertional demand and environmental heat, optimize cooling during rest, and remove insulating gear when feasible. These are strong WMS recommendations resting on low-quality evidence; optimal work-rest dosing remains poorly defined. [@wms-heat-2024]

After EHS, ACSM recommends refraining from exercise for at least 7 days after release from initial medical care. Once end-organ function has returned to normal, it recommends gradually increasing exercise duration, intensity, and heat exposure over 2 to 4 weeks. If vigorous activity and adaptation to exercise-heat stress have not been restored within 4 to 6 weeks, it recommends specialist evaluation, potentially including heat-tolerance testing. These are consensus recommendations, and the evidence base for return-to-activity protocols remains limited. [@doi-10-1249-jsr-0000000000001058]

## Evidence Summary

The most consistent recommendations across WMS, SCCM, ACSM, and the UK prehospital consensus are immediate active cooling, preference for whole-body ice- or cold-water immersion, rectal core-temperature measurement, and avoidance of delay for transport or nonessential procedures. [@wms-heat-2024] [@sccm-heatstroke-2025-summary] [@doi-10-1249-jsr-0000000000001058] [@doi-10-1136-emermed-2024-214795]

Confidence in the direction of benefit exceeds confidence in precise effect estimates. SCCM’s recommendation for active over passive cooling is strong despite very low certainty. WMS grades immersion strongly with high-quality evidence, but much of the clinical outcome literature remains observational. Randomized trials in actual EHS are generally infeasible, so guideline judgments combine case series, systematic reviews, exercise-hyperthermia experiments, physiologic reasoning, and consensus. [@wms-heat-2024] [@doi-10-1097-ccm-0000000000006551] [@doi-10-3390-medicina56110589]

## Controversies

**Diagnosis by threshold.** A core temperature above 40 °C is customary diagnostic wording, but temperature alone is insufficient. CNS dysfunction separates severe disease from tolerated exertional hyperthermia, and treatment cannot depend on capturing an untreated peak temperature. [@wms-heat-2024] [@doi-10-1249-jsr-0000000000001058]

**Cooling-rate target.** SCCM prioritizes at least 0.155 °C/min, while ACSM describes rates above 0.15 °C/min as desirable. The association with uncomplicated survival is largely observational, and the optimal human rate has not been established prospectively. [@sccm-heatstroke-2025-summary] [@doi-10-1249-jsr-0000000000001058] [@doi-10-3390-medicina56110589]

**Cooling endpoint.** WMS recommends 38.3–38.8 °C, the UK consensus 38.5–39 °C for cold-water immersion, and SCCM a final core temperature below 39 °C. These modest differences reflect separate evidence assessments and protocols. [@wms-heat-2024] [@doi-10-1136-emermed-2024-214795] [@sccm-heatstroke-2025-summary]

**Fixed immersion times.** Derived durations may help when rectal monitoring is impossible, but morphology and clinical circumstances alter cooling. Real-time rectal monitoring remains the standard when feasible. [@doi-10-1007-s00421-023-05290-5] [@doi-10-4085-1062-6050-52-7-08]

**Transport after recovery.** UK and ACSM guidance generally favors hospital assessment after severe EHI; WMS permits selected healthy EHS patients to avoid transfer after adequate cooling and rapid complete recovery within an experienced protocol. The evidence does not establish universal field-discharge criteria. [@wms-heat-2024] [@doi-10-1136-emermed-2024-214795] [@doi-10-1249-jsr-0000000000001058]

**Classic heat stroke.** SCCM supports similar cooling strategies for classic and exertional heat stroke, and WMS recommends immersion as first-line treatment for nonexertional heat stroke. Whether immersion’s speed outweighs impaired monitoring or resuscitation access in older, medically complex patients remains debated. [@sccm-heatstroke-2025-summary] [@wms-heat-2024]

**Heat cramps and malignant-hyperthermia susceptibility.** Electrolyte-depletion and altered-neuromuscular-control models may describe different cramp phenotypes. A proposed relationship between malignant-hyperthermia susceptibility and EHS also remains controversial. [@wms-heat-2024] [@doi-10-1249-jsr-0000000000001058]

## Knowledge Gaps

Prospective clinical comparisons of cooling methods in actual EHS are scarce. The effects of modality, rate, duration, and combined cooling on neurologic and organ outcomes remain incompletely quantified, particularly in women, children, older adults, patients with comorbidities, and people with high body mass.

No validated rapid field instrument grades EHI severity, and no validated biomarker predicts morbidity, mortality, persistent heat intolerance, or safe return to activity. Optimal observation duration and field-discharge criteria after successful cooling are likewise unknown.

The ideal crystalloid type and volume are unsettled, especially when EAH cannot be excluded. Pharmacologic attempts to modify inflammatory or coagulation pathways remain investigational, and no drug has demonstrated reversal of the core heat-stroke process.

Remote-environment studies have not adequately established the comparative effectiveness and tolerability of improvised cooling methods across variations in water volume, water temperature, staffing, climate, clothing, and body morphology. Work-rest schedules and return-to-activity protocols also lack strong prospective validation. The role and accessibility of heat-tolerance testing remain unsettled.

## Field Mistakes to Avoid

- **Waiting for an ideal temperature measurement before cooling.** Clinical suspicion with hyperthermia and altered sensorium is enough to begin active cooling. [@wms-heat-2024]
- **Using oral, tympanic, temporal, axillary, or noncontact skin temperature as reassurance.** These readings do not reliably replace rectal core temperature in suspected exertional heat illness. [@wms-heat-2024] [@doi-10-1136-emermed-2024-214795]
- **Treating transport as the first thermal intervention.** When logistically possible and no immediate life threat prevents it, cool on scene and continue cooling during transport. [@wms-heat-2024]
- **Allowing IV access or fluid administration to delay whole-body cooling.** Fluids are supportive, not definitive thermal treatment. [@wms-heat-2024]
- **Assuming dehydration must be present.** WMS states that heat stroke can occur in both euhydration and dehydration. [@wms-heat-2024]
- **Giving large-volume isotonic fluid reflexively when EAH is plausible.** EAH overlaps clinically with heat illness and requires materially different treatment. [@wms-heat-2024] [@doi-10-1016-j-wem-2019-11-003]
- **Using a few ice packs over the neck, axillae, and groin as definitive cooling.** Whole-body immersion is preferred; if packs are used, maximize body coverage. [@wms-heat-2024]
- **Importing fever treatment into heat stroke.** Antipyretics do not address the underlying heat-load mechanism, and dantrolene has not shown clinical benefit. [@wms-heat-2024] [@sccm-heatstroke-2025-summary]

## Board / Teaching Pearls

- Heat stroke is hyperthermia **plus CNS dysfunction**, not a temperature reading in isolation. [@wms-heat-2024]
- A patient may have EHS below 40 °C after delayed measurement or partial cooling; an asymptomatic athlete may exceed 40 °C without heat stroke. [@wms-heat-2024] [@doi-10-1249-jsr-0000000000001058]
- Rectal temperature is the field standard, but inability to obtain it must not delay cooling. [@wms-heat-2024]
- Cold-water immersion treats the causal thermal burden; fluids support circulation but must not postpone cooling. [@wms-heat-2024]
- Dehydration is a risk amplifier, not a diagnostic requirement. [@wms-heat-2024]
- Exercise-associated hyponatremia is the high-stakes mimic because indiscriminate fluid treatment can worsen it. [@wms-heat-2024] [@doi-10-1016-j-wem-2019-11-003]
- “Cool first, transport second” applies when effective onsite cooling is feasible and no immediately life-threatening complication prevents it; it is not permission to defer necessary resuscitation. [@wms-heat-2024]
- Cooling endpoints differ slightly by authority; each is applied as its own source-specific protocol rather than blended into an invented target. [@wms-heat-2024] [@sccm-heatstroke-2025-summary] [@doi-10-1136-emermed-2024-214795]

## References

- **wms-heat-2024** — *Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Treatment of Heat Illness: 2024 Update*
- **sccm-heatstroke-2025-summary** — *2025 SCCM Guideline for the Treatment of Heat Stroke: Official SCCM Summary Infographic*
- **doi-10-1097-ccm-0000000000006551** — *Society of Critical Care Medicine Guidelines for the Treatment of Heat Stroke*
- **doi-10-1136-emermed-2024-214795** — *Faculty of Pre-Hospital Care: Consensus Statement on the Pre-Hospital Management of Exertional Heat Illness*
- **doi-10-1249-jsr-0000000000001058** — *ACSM Expert Consensus Statement on Exertional Heat Illness: Recognition, Management, and Return to Activity*
- **doi-10-1016-j-wem-2019-11-003** — *Wilderness Medical Society Clinical Practice Guidelines for the Management of Exercise-Associated Hyponatremia: 2019 Update*
- **doi-10-1113-ep088458** — *Individual Risk Factors Associated with Exertional Heat Illness: A Systematic Review*
- **doi-10-1007-s00421-023-05290-5** — *Recommended Water Immersion Duration for the Field Treatment of Exertional Heat Stroke When Rectal Temperature Is Unavailable*
- **doi-10-1249-mss-0000000000000409** — *Effectiveness of Cold Water Immersion in the Treatment of Exertional Heat Stroke at the Falmouth Road Race*
- **doi-10-4085-1062-6050-52-7-08** — *Cold-Water Immersion Cooling Rates in Football Linemen and Cross-Country Runners with Exercise-Induced Hyperthermia*
- **doi-10-1016-j-wem-2023-08-002** — *Tarp-Assisted Cooling for Exertional Heat Stroke Treatment in Wildland Firefighting*
- **doi-10-3390-medicina56110589** — *Exertional Heat Stroke, Modality Cooling Rate, and Survival Outcomes: A Systematic Review*