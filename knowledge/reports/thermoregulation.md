---
id: thermoregulation
title: Thermoregulation in Extreme Environments
domain: foundations
created: '2026-10-05'
last_updated: '2026-10-05'
evidence_through: '2026-10-04'
status: published
sources:
- wms-heat-2024
- doi-10-1016-j-eclinm-2024-102886
- doi-10-1152-physrev-00047-2021
- doi-10-3390-ijerph17217795
- doi-10-3390-ijerph182010606
- web-1a1f33aef9d5
- doi-10-1016-b978-0-444-63912-7-00001-1
- doi-10-1016-b978-0-444-63912-7-00023-0
- doi-10-1016-j-autneu-2016-02-002
- doi-10-1016-j-autneu-2016-02-009
- doi-10-1016-j-autneu-2016-03-001
- doi-10-1055-s-2007-971985
- doi-10-1113-ep086283
- doi-10-1113-ep087718
- doi-10-1113-ep088458
- doi-10-4085-1062-6050-44-2-124
- doi-10-1152-japplphysiol-00578-2026
- doi-10-1152-japplphysiol-00202-2003
- pmid-9213088
- doi-10-1113-ep092242
- web-ae0d9a9d102b
- doi-10-1080-23328940-2021-1903145
- web-ccb1e0bd14c4
- web-ee5ab7b49e7c
- doi-10-1080-23328940-2015-1135688
- pmid-3297725
- doi-10-1152-physrev-00038-2020
- wms-hypothermia-2019-fulltext
- doi-10-1152-ajpregu-00109-2011
- doi-10-2165-00007256-200737080-00002
- doi-10-1371-journal-pone-0345346
- doi-10-1007-s40279-017-0808-x
related:
- cold-hypothermia
- heat-illness
verification:
  automated: true
  verdict: pass
  sha256: 163f0663abd1c65e50b51239d1749512c2214fe50e8ba94853a39d9852e3ca6c
  raw_verdict: pass
  raw_sha256: 163f0663abd1c65e50b51239d1749512c2214fe50e8ba94853a39d9852e3ca6c
  verified_on: '2026-10-05'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Compensable or not
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Heat balance can occur at an elevated, steady core temperature; an elevated
        core temperature alone is not diagnostic of heat illness in an asymptomatic
        exercising person.
      claim_ids:
      - c06
      - gap-q1-heat-balance-compensability-rb-1
      source_ids:
      - wms-heat-2024
      - doi-10-1152-physrev-00047-2021
      - doi-10-1113-ep092242
      - web-ae0d9a9d102b
      display_source_ids: []
    - text: Rectal temperature is the preferred field measure of core temperature.
      claim_ids:
      - c08
      source_ids:
      - wms-heat-2024
      display_source_ids: []
      qualifier: when assessing heat illness
    immediate_actions: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: WMS advises clothing and equipment that shield external heat while preserving
        heat loss; high humidity, restricted air movement, or impermeable clothing
        can make heat stress uncompensable.
      claim_ids:
      - c20
      - c03
      source_ids:
      - wms-heat-2024
      - doi-10-1152-physrev-00047-2021
      display_source_ids: []
  - id: E02
    label: Cold-water immersion
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: WMS recommends ice-water immersion for heat stroke; a 2026 review describes
        accidental cold-water immersion causing fatal cold shock, swimming failure,
        or collapse during rescue before hypothermia.
      claim_ids:
      - c29
      - c48
      source_ids:
      - wms-heat-2024
      - doi-10-1152-japplphysiol-00578-2026
      display_source_ids: []
  - id: E03
    label: Cold defense
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Cold induces peripheral vasoconstriction and shivering; WMS notes that
        shivering can occur below 32 °C, usually with altered mental status, and that
        temperature categories overlap.
      claim_ids:
      - ta03
      - c04
      - tn11
      source_ids:
      - wms-hypothermia-2019-fulltext
      - web-1a1f33aef9d5
      - doi-10-1016-j-autneu-2016-02-009
      display_source_ids: []
    immediate_actions: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
published: '2026-10-05'
---

## 30-Second Field Summary

- **Compensable or not:** Heat balance can occur at an elevated, steady core temperature; an elevated core temperature alone is not diagnostic of heat illness in an asymptomatic exercising person. Rectal temperature is the preferred field measure of core temperature when assessing heat illness. WMS advises clothing and equipment that shield external heat while preserving heat loss; high humidity, restricted air movement, or impermeable clothing can make heat stress uncompensable. [@doi-10-1152-physrev-00047-2021] [@doi-10-1113-ep092242] [@wms-heat-2024]
- **Cold-water immersion:** WMS recommends ice-water immersion for heat stroke; a 2026 review describes accidental cold-water immersion causing fatal cold shock, swimming failure, or collapse during rescue before hypothermia. [@wms-heat-2024] [@doi-10-1152-japplphysiol-00578-2026]
- **Cold defense:** Cold induces peripheral vasoconstriction and shivering; WMS notes that shivering can occur below 32 °C, usually with altered mental status, and that temperature categories overlap. [@wms-hypothermia-2019-fulltext] [@web-1a1f33aef9d5] [@doi-10-1016-j-autneu-2016-02-009]

## Why It Matters

Thermoregulation is a negotiation between heat produced within the body, heat exchanged at its surface, and the circulation that connects deep tissues to that surface. Neither a hot skin nor abundant sweat proves that the negotiation is succeeding. Conversely, cold-induced vasoconstriction helps preserve core heat partly by allowing exposed digits to cool. The response that protects one compartment can endanger another. [@doi-10-1152-physrev-00047-2021] [@doi-10-1113-ep087718] [@web-ccb1e0bd14c4]

This chapter explains those trade-offs; the heat-illness, cold-hypothermia, and cold-frostbite clinical chapters address their condition-specific treatment. No cooling, rewarming, or evacuation protocol follows from heat balance alone. [@wms-heat-2024] [@wms-hypothermia-2019-fulltext]

## Epidemiology and Risk Factors

Exposure is only part of risk. Exertional heat illness can occur in an environment that ordinarily permits heat balance when individual risks coincide; primary evidence does not support treating any single characteristic as a complete predictor. [@doi-10-1113-ep088458] Body size and composition affect both heat storage and available exchange area, while fitness, sex-related differences, age, health, and workload modify the response. Older adults may have delayed or diminished heat-loss and cold-defense responses, yet studies accounting for fitness, body composition, and chronic disease find that age alone need not greatly reduce thermal tolerance. Children have functional defenses that can be more readily exhausted. [@doi-10-1152-physrev-00047-2021] [@doi-10-1016-b978-0-444-63912-7-00023-0] [@doi-10-1152-japplphysiol-00202-2003] Disease can act on specific effectors. Diabetes is associated with microvascular dysfunction that could impair the skin blood flow response to heat stress, and maximal cutaneous vasodilatory responses are lower in diabetes; after spinal cord injury, thermoregulatory sweating is commonly absent in skin below the lesion, which reduces the surface available for evaporative heat loss, although the extent depends on lesion level and completeness and incomplete lesions can leave a patchy pattern with some sweating below the lesion. How much either mechanism changes an individual's heat tolerance is not established by these findings. [@doi-10-1152-physrev-00047-2021]

Medication effects are similarly specific. In randomized heat-stress experiments, drugs with high anticholinergic burden increased core temperature by +0.42 °C in analyses at air temperatures ≥30 °C, with reduced sweating; this evidence was limited to intramuscular atropine. Tested nonselective beta blockers, adrenaline, and anti-Parkinson agents also increased core temperature. The review judged evidence for the specified core-temperature analyses moderate, not evidence that these drugs caused clinical heat illness. Pooled tested antidepressants showed no detectable core-temperature effect with moderate-certainty evidence; the corresponding evidence for tested diuretics was very low certainty. Neither finding establishes safety across those drug classes or in older, chronically ill people during prolonged exposure. [@doi-10-1016-j-eclinm-2024-102886]

## Pathophysiology

**The accounting.** In humans, the rate of heat storage equals metabolic heat production—metabolic energy expenditure minus energy leaving as external work—less heat lost by dry exchange, evaporation, and respiration. If production exceeds total loss, body heat content increases and core temperature tends to rise. If loss catches up, core temperature can stabilize *above* its resting level: an elevated steady temperature is not itself proof of failed regulation. [@doi-10-1152-physrev-00047-2021] [@doi-10-1113-ep092242]

| Avenue | What crosses the boundary | What changes its direction or effectiveness |
|---|---|---|
| Radiation | Energy exchanged with surrounding radiating surfaces without contact | Skin can gain heat from the sun or lose it to cooler surroundings; air temperature alone does not describe radiant load. [@doi-10-1152-physrev-00047-2021] [@web-ae0d9a9d102b] |
| Convection | Heat exchanged with air or water moving past the skin | Air movement removes the warmed boundary layer; moving air can increase dry exchange, while the temperature gradient determines whether that exchange gains or loses heat. Movement in water can also increase exchange. [@doi-10-1152-physrev-00047-2021] [@doi-10-1080-23328940-2015-1135688] |
| Conduction | Heat transferred across direct contact | Contact with cold ground removes heat; water conducts heat much better than air, which makes immersion a potent thermal exposure. [@doi-10-1080-23328940-2015-1135688] |
| Evaporation | Heat consumed as liquid water becomes vapor | It removes heat only when moisture evaporates. Humid air, restricted airflow, or a vapor-resistant garment can make sweat production ineffective as cooling. [@doi-10-1152-physrev-00047-2021] [@wms-heat-2024] |

As work increases metabolic heat production, or hot surroundings reduce dry heat loss or turn it into gain, the *required* evaporative loss rises. Balance is possible only if the environment can accept that vapor **and** the person can supply the required sweat and skin wetness. If either capacity fails, actual evaporation falls short and heat accumulates despite an active sweating response. Humidity reduces the skin-to-air vapor-pressure gradient; impermeable equipment raises resistance to vapor transfer. Wind can increase exchange by disturbing the air layer at the skin, but its net thermal effect depends on the relevant temperature and vapor gradients, not wind alone. [@doi-10-1152-physrev-00047-2021] [@doi-10-1113-ep092242] [@wms-heat-2024]

In the cold, clothing insulation limits convective and conductive heat loss, but wet clothing provides considerably less insulation than dry clothing and increases cooling risk; wind increases convective heat loss in the cold. [@web-1a1f33aef9d5] [@doi-10-1152-physrev-00047-2021] In the heat, wet, high-contact fabric can support evaporation when the vapor-pressure gradient permits it, while the net benefit of completely wetting a clothed runner remains uncertain. The reviewed sources do not quantify the combined effect of wind and wet clothing in cold field conditions. [@pmid-3297725] [@doi-10-1152-physrev-00047-2021]

**Sensing and response.** Deep-body temperatures supply major feedback to thermoregulatory control; skin temperatures modify the response and can provide earlier information about environmental change. Central integration, especially involving the hypothalamus, connects those inputs to sweat glands, cutaneous vessels, skeletal muscle, and behavior. Behavior changes the exposure itself, for example by seeking shelter or adding protective clothing, and can reduce the need for autonomic defenses. [@web-1a1f33aef9d5] [@doi-10-1080-23328940-2021-1903145] Most of the detailed preoptic circuitry comes from animal studies, and how human networks integrate signals and command individual effectors remains unresolved. Current accounts describe a set of interacting effector loops rather than a single thermostat that returns every challenged person to one fixed temperature. [@doi-10-1016-b978-0-444-63912-7-00001-1] [@doi-10-1152-ajpregu-00109-2011] [@doi-10-1152-physrev-00047-2021]

In humans under heat stress, sympathetic sudomotor activity drives eccrine sweating, and cutaneous vasodilation brings heat-bearing blood toward the surface. The neural organization of active vasodilation, including whether it has a postganglionic nerve pool distinct from the sudomotor pathway, is not fully resolved. Neither a capable gland nor ample skin flow can force heat into an environment unable to receive it. [@doi-10-1152-physrev-00047-2021] [@doi-10-1016-j-autneu-2016-03-001]

Cold reverses the balance of priorities. Sympathetic cutaneous vasoconstriction reduces blood flow between core and shell, conserving deep-body heat while permitting skin and digits to cool. Shivering raises metabolic heat production through muscle contraction, and its intensity grows with the severity of cold stress: resting shivering produces about 200 to 250 W in cold air and often more than 350 W during cold-water immersion, and vigorous shivering can raise heat production 5 to 6 times the resting metabolic rate, up to 50% of maximal metabolic rate. Cold-activated brown adipose tissue and skeletal muscle can also contribute non-shivering heat. Those responses consume resources and may not match loss, particularly in water. Whether fatigue or fuel depletion generally predicts shivering failure in field hypothermia remains disputed. [@doi-10-1113-ep087718] [@doi-10-1080-23328940-2021-1903145] [@wms-hypothermia-2019-fulltext]

**Compensation and failure, in compact form:**

`exertion or external heat → greater evaporative requirement → sweating + skin blood flow → environmental or circulatory limit → heat storage and rising core temperature` [@doi-10-1152-physrev-00047-2021] [@doi-10-1113-ep092242] [@doi-10-1016-j-autneu-2016-03-001]

`cold exposure → vasoconstriction + shivering → conserved or generated core heat, but cooler peripheral tissue → systemic heat loss or local injury if defense is insufficient` [@doi-10-1016-j-autneu-2016-02-009] [@web-ccb1e0bd14c4]

During exercise in heat, skin and working muscle both demand blood flow. Redistribution toward skin can reduce venous return; sweating can reduce circulating volume. Stroke volume may fall, and a faster heart rate may not fully sustain cardiac output, particularly with dehydration. Reduced central blood volume is a traditional explanation; shortened ventricular filling as heart rate rises is another proposed contributor. The resulting circulatory strain can constrain heat delivery to skin, but its independent contribution to any individual's core-temperature rise cannot be read directly from dehydration alone: environmental exchange and heat production still determine storage. [@doi-10-1016-j-autneu-2016-02-002] [@doi-10-1152-physrev-00038-2020] [@doi-10-3390-ijerph17217795]

Repeated exercise in heat commonly expands plasma volume, advances sweating onset, increases sweating, and lowers heart rate and core temperature during comparable exercise. Lower sweat sodium is possible, not universal. For exercise-heat acclimation in hot-dry and hot-humid environments, a time-course review reports that about two-thirds to 75% of the physiological adjustments and improvements in performance are seen in 4 to 6 days, and that acclimation is nearly complete after 7 to 10 days of exposure; these figures describe the studied protocols, not a universal completion time. [@doi-10-1055-s-2007-971985] Without continued heat exposure the acquired adaptations decay. A systematic review and meta-analysis (12 studies with quantitative decay data; at least 5 days of acclimation and at least 7 days of decay) expressed decay as the percentage of the acquired adaptation lost, rather than as a change in raw heart rate or temperature. End-exercise heart-rate adaptations decreased by 2.3% and end-exercise core-temperature adaptations by 2.6% per day, about 2.5% per decay day. Sweat-rate decay was unrelated to the number of days without heat. [@doi-10-1007-s40279-017-0808-x] On that estimate, a well-acclimated individual may lose 30–35% of the heart-rate and core-temperature adaptations in the 2 weeks after regular heat exposure stops, and re-acclimation induced these adaptations 8–12 times faster than they decayed. Retention differs between people, protocols, and environments. [@doi-10-1152-physrev-00038-2020] [@doi-10-1007-s40279-017-0808-x] [@doi-10-1016-j-autneu-2016-02-002] [@doi-10-1371-journal-pone-0345346]

Repeated cold exposure may instead blunt cold sensation, shivering, or cold-shock responses, or produce more metabolic or insulative responses under different exposures. Time-course data are limited: habituation likely develops between the 3rd and 11th exposure, cardiorespiratory cold-shock responses are significantly reduced by the 4th or 5th repeated immersion, and some components may remain habituated for up to 14 months. [@doi-10-1080-23328940-2021-1903145] A weaker sensation is not proof of better heat conservation, and overall physiological cold adaptation appears limited as protection against cold injury. [@doi-10-1080-23328940-2021-1903145] [@web-1a1f33aef9d5]

## Clinical Presentation

The heat-balance model explains a *risk*, not a diagnosis. An asymptomatic exercising person may have an elevated core temperature; heat stroke instead combines hyperthermia with central nervous system dysfunction. Heat exhaustion may precede heat stroke, but an identifiable exhaustion phase need not occur. [@wms-heat-2024]

In accidental cold-water immersion, the first clinical problem need not be low core temperature. An involuntary gasp, hyperventilation, and cardiovascular response can occur initially; peripheral cooling can impair swimming before hypothermia dominates. Water cools the body faster than air at the same temperature, but these observations do not supply a universal rate of core cooling. A 2026 review frames the threats in four stages (cold shock, swimming failure, hypothermia, and circum-rescue collapse) and attributes circum-rescue collapse primarily to the abrupt loss of hydrostatic pressure on extraction; this is the review's principal mechanism, not a proven explanation for every collapse. [@doi-10-1080-23328940-2021-1903145] [@doi-10-1152-japplphysiol-00578-2026]

In hands and feet, vasoconstriction conserves central heat at the cost of falling local perfusion and skin temperature. Transient cold-induced vasodilation may warm a digit, but does not reliably predict its protection. Persistently reduced nutritional flow can contribute to nonfreezing injury; freezing injury involves tissue cooling below its freezing point and crystal formation. These are related consequences of cold exposure, not interchangeable diagnoses. [@web-ccb1e0bd14c4] [@doi-10-1080-23328940-2021-1903145]

## Field Assessment

Core and skin temperatures answer different questions. Deep-body measurement sites differ in accuracy and response time, and none is ideal in every setting; peripheral skin can cool rapidly toward ambient temperature while core heat is conserved, so skin temperature is a poor measure of core temperature. [@doi-10-1152-physrev-00047-2021] [@doi-10-3390-ijerph182010606]

For suspected heat illness, the Wilderness Medical Society recommends **rectal temperature as the preferred field measure of core temperature**—a strong recommendation based on moderate-quality evidence. Rectal readings can lag rapid thermal changes, and rectal measurement raises privacy and hygiene challenges; these limitations do not make oral, surface, axillary, or routine ear readings equivalent substitutes. Esophageal and ingestible thermistors have been validated and measure core temperature accurately, but WMS describes them as impractical in most wilderness settings. A specially insulated tympanic thermistor is distinct from an infrared ear monitor, which can be affected by the ear canal and has substantial error risk. Intestinal measurement agreed closely with rectal temperature in an indoor exercise-device study, not a heat-stroke outcome or wilderness validation study. [@wms-heat-2024] [@doi-10-3390-ijerph182010606] [@doi-10-4085-1062-6050-44-2-124]

## Differential Diagnosis

Thermal exposure and altered mentation do not uniquely identify heat stroke. The heat-illness guideline recommends considering exercise-associated hyponatremia during assessment, particularly when altered mental status has another possible explanation; the recommendation has no separately stated grade. This chapter cannot resolve that differential from heat-exchange physiology alone. [@wms-heat-2024] Syncope during heat exposure also has circulatory contributors, including peripheral pooling, that differ from failure to dissipate heat. [@wms-heat-2024]

## Management

The physiological rationale for cooling heat stroke is to make heat loss exceed ongoing heat gain; the rationale for insulating a cold-exposed person is to increase resistance to outward heat transfer, limiting convective and conductive losses that endogenous heat production cannot meet. [@web-1a1f33aef9d5] Because water conducts heat much better than air, immersion transfers heat rapidly, which is the physical basis for immersion cooling of a hyperthermic patient. [@doi-10-1080-23328940-2015-1135688] [@wms-heat-2024] Neither statement specifies a treatment protocol: cooling, rewarming, and their sequencing are set out in the heat-illness and cold-hypothermia clinical chapters.

The word *immersion* covers two different situations. Therapeutic immersion uses water's strong heat-transfer capacity to cool a hyperthermic patient; unplanned cold-water entry exposes a person to cold shock and impaired swimming as well as subsequent cooling. Cold-exposure care is addressed in the cold-hypothermia and cold-frostbite chapters. [@wms-heat-2024] [@doi-10-1080-23328940-2021-1903145] [@doi-10-1152-japplphysiol-00578-2026]

## Evacuation Decision

Heat storage, skin temperature, or the presence of shivering alone cannot establish a disposition threshold. The heat-illness and cold-hypothermia clinical chapters address evacuation and field disposition in their respective clinical contexts; this physiology chapter supplies no independent criterion. [@wms-heat-2024] [@wms-hypothermia-2019-fulltext]

## Prevention

Environmental heat risk has multiple components: air temperature, humidity, radiation, and airflow interact with work and clothing. WMS prefers wet-bulb globe temperature as the available environmental heat-risk metric because it integrates several of these components, but no environmental metric by itself measures an individual's evaporative or circulatory capacity. [@wms-heat-2024] [@doi-10-1152-physrev-00047-2021]

The physiology above explains why fitness, prior acclimatization, hydration, medications, and rest breaks each change heat tolerance. The heat-illness chapter sets out the corresponding prevention recommendations; this chapter does not prescribe schedules or fluid amounts. [@wms-heat-2024]

## Evidence Summary

The heat-illness recommendations above come from a graded WMS practice guideline; much of its field-treatment evidence relies on case series or exercise-hyperthermia models rather than randomized trials in heat-stroke patients. The heat-balance account rests chiefly on physiological investigations and reviews, not graded clinical-outcome studies. Cold adaptation and immersion mechanisms likewise draw substantially on reviews and exposure studies; physiological improvement does not by itself establish prevention of injury. [@wms-heat-2024] [@doi-10-1152-physrev-00047-2021] [@doi-10-1080-23328940-2021-1903145] [@web-1a1f33aef9d5]

The medication meta-analysis grades *measured thermal responses*. Its predominantly healthy, young, male participants and generally short exposures limit translation to clinical heat-illness incidence, chronic disease, polypharmacy, and prolonged passive heat. [@doi-10-1016-j-eclinm-2024-102886]

## Controversies

A single hypothalamic set point is not required to explain temperature regulation: current accounts describe independent, interacting thermoeffector loops, and the traditional model of an individual hypothalamic set point is being questioned. Whether and how specific human networks implement feedback and feedforward control remains unsettled; the detailed circuits come mainly from animal work and have not been demonstrated in humans. [@doi-10-1016-b978-0-444-63912-7-00001-1] [@doi-10-3390-ijerph182010606] [@doi-10-1152-physrev-00047-2021]

Rectal temperature illustrates the difference between clinical utility and physiological perfection. A measurement review emphasizes its latency during rapid change, while WMS still favors it as the practical field measure in heat illness. Those positions address different questions. [@doi-10-3390-ijerph182010606] [@wms-heat-2024]

Similarly, the WMS guidance on medications that might limit thermoregulation, graded as low-quality evidence, is broader than what short randomized heat-stress experiments establish for particular agents. Lack of a detectable temperature effect for a tested drug is not proof that its class cannot contribute to clinical illness. [@wms-heat-2024] [@doi-10-1016-j-eclinm-2024-102886]

## Knowledge Gaps

Human brain imaging associates regions with thermal responses but does not readily separate thermoregulatory processing from sensation, nor directly resolve how active cutaneous vasodilation is commanded. The relative contribution of central and peripheral sensing varies with context and cannot be reduced to an individually reliable field formula. [@doi-10-1152-physrev-00047-2021]

No universal field rate of core cooling follows from the qualitative water–air comparison. The respective contributions of cold shock, swimming failure, subsequent hypothermia, and circum-rescue collapse vary between incidents; beyond the review's attribution of circum-rescue collapse mainly to loss of hydrostatic pressure, the available immersion passages do not establish a general afterdrop mechanism. The extent to which cold habituation prevents injury, or a digit's vasodilatory response predicts protection, remains uncertain. [@doi-10-1080-23328940-2021-1903145] [@doi-10-1152-japplphysiol-00578-2026] [@web-ccb1e0bd14c4]

Diabetes and spinal cord injury show how disease can impair a specific heat-loss effector, but how much either changes an individual's heat tolerance in the field is not established by the reviewed sources. More generally, the separate contributions of age, disease, morphology, fitness, medications, and behavior to an individual clinical outcome remain incompletely established. [@doi-10-1152-japplphysiol-00202-2003] [@doi-10-1113-ep088458] [@doi-10-1016-j-eclinm-2024-102886]

## Field Mistakes to Avoid

- **Equating sweat with effective cooling.** Sweat removes heat only when it evaporates; when humidity, still air, or impermeable clothing limit evaporation, heat storage can continue despite sweating. [@doi-10-1152-physrev-00047-2021]
- **Treating a skin or convenient oral reading as core temperature.** Local perfusion and ambient conditions affect those measurements; WMS favors rectal temperature for field heat-illness assessment. [@doi-10-3390-ijerph182010606] [@wms-heat-2024]
- **Using an elevated temperature alone to diagnose heat illness—or a missing measurement to dismiss suspected heat stroke with altered sensorium.** The clinical context governs diagnosis and the WMS empiric-cooling recommendation. [@wms-heat-2024]
- **Calling an immersed person simply hypothermic.** Cold shock and swimming failure can precede substantial core cooling. [@doi-10-1152-japplphysiol-00578-2026]

## Board / Teaching Pearls

- Heat production is metabolic expenditure **minus external work**; a higher heat load requires greater actual heat loss, not merely more sweat secretion. [@doi-10-1152-physrev-00047-2021]
- Heat stress can be compensable at an elevated steady core temperature. Failure occurs when achievable evaporation cannot meet the required loss. [@doi-10-1113-ep092242]
- Skin blood flow serves heat exchange but draws on the same circulation supporting exercising muscle. Cold vasoconstriction conserves core heat while increasing the vulnerability of digits. [@doi-10-1016-j-autneu-2016-02-002] [@web-ccb1e0bd14c4]
- Acclimation changes responses; it does not abolish the environmental limits of heat exchange or make cold-water entry equivalent to therapeutic cooling. [@doi-10-1152-physrev-00047-2021] [@doi-10-1080-23328940-2021-1903145] [@wms-heat-2024]

## References

- `wms-heat-2024` — Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Treatment of Heat Illness: 2024 Update.
- `wms-hypothermia-2019-fulltext` — Wilderness Medical Society Clinical Practice Guidelines for the Out-of-Hospital Evaluation and Treatment of Accidental Hypothermia: 2019 Update.
- `doi-10-1152-physrev-00047-2021` — Human temperature regulation under heat stress in health, disease, and injury.
- `doi-10-1113-ep092242` — How hot is too hot for people? A review of empirical models of perceptual, physiological and functional limits of human heat tolerance.
- `doi-10-1016-j-autneu-2016-03-001` — Biophysical aspects of human thermoregulation during heat stress.
- `doi-10-1016-j-autneu-2016-02-002` — Cardiovascular adaptations supporting human exercise-heat acclimation.
- `doi-10-1152-physrev-00038-2020` — Exercise under heat stress: thermoregulation, hydration, performance implications, and mitigation strategies.
- `doi-10-3390-ijerph17217795` — Fundamental Concepts of Human Thermoregulation and Adaptation to Heat: A Review in the Context of Global Warming.
- `doi-10-1016-j-eclinm-2024-102886` — The effect of prescription and over-the-counter medications on core temperature in adults during heat stress: a systematic review and meta-analysis.
- `doi-10-1113-ep088458` — Individual risk factors associated with exertional heat illness: A systematic review.
- `doi-10-3390-ijerph182010606` — Core Temperature Measurement—Principles of Correct Measurement, Problems, and Complications.
- `doi-10-4085-1062-6050-44-2-124` — Validity and Reliability of Devices That Assess Body Temperature During Indoor Exercise in the Heat.
- `doi-10-1016-b978-0-444-63912-7-00001-1` — The thermoregulation system and how it works.
- `doi-10-1152-ajpregu-00109-2011` — Central circuitries for body temperature regulation and fever.
- `doi-10-1016-b978-0-444-63912-7-00023-0` — Thermoregulation and age.
- `doi-10-1152-japplphysiol-00202-2003` — Invited Review: Aging and human temperature regulation.
- `doi-10-1371-journal-pone-0345346` — Five days of heat acclimation improves cardiovascular and thermoregulatory responses without altering renal stress biomarkers in endurance athletes.
- `doi-10-1016-j-autneu-2016-02-009` — Human physiological responses to cold exposure: Acute responses and acclimatization to prolonged exposure.
- `doi-10-1080-23328940-2021-1903145` — Human cold habituation: Physiology, timeline, and modifiers.
- `doi-10-1080-23328940-2015-1135688` — Human whole body cold adaptation.
- `doi-10-1152-japplphysiol-00578-2026` — Beyond hypothermia: mechanisms of death, rescue, and prevention in cold water immersion.
- `doi-10-1113-ep087718` — Cold-induced cutaneous vasoconstriction in humans: Function, dysfunction and the distinctly counterproductive.
- `web-ccb1e0bd14c4` — Responses of the hands and feet to cold exposure.
- `web-1a1f33aef9d5` — Physiology of Cold Exposure.
- `web-ae0d9a9d102b` — Critical Environmental Limits for Human Thermoregulation in the Context of a Changing Climate.
- `pmid-3297725` — Biophysical and physiological integration of proper clothing for exercise.
- `doi-10-1055-s-2007-971985` — Time Course of Heat Acclimation and its Decay.
- `doi-10-1007-s40279-017-0808-x` — Heat Acclimation Decay and Re-Induction: A Systematic Review and Meta-Analysis.