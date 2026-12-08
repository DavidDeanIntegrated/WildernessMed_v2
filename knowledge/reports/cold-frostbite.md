---
id: cold-frostbite
title: Frostbite
domain: cold
created: '2026-09-07'
last_updated: '2026-09-08'
evidence_through: '2026-09-07'
status: published
sources:
- wms-frostbite-2024
- doi-10-1177-10806032231222359
- doi-10-1093-jbcr-irad022
- doi-10-1161-cir-0000000000001281
- doi-10-1016-j-wem-2019-05-002
- web-300ca9b20e98
- doi-10-1016-j-wem-2014-09-001
- doi-10-1016-j-wem-2011-03-003
- doi-10-1002-14651858-cd012980-pub2
- doi-10-1186-s13049-023-01160-3
- doi-10-1093-bmb-ldw001
- doi-10-1093-jbcr-irz097
- doi-10-1177-1558944718800731
- doi-10-1093-jbcr-irz118
- doi-10-1186-2046-7648-3-7
- doi-10-1136-military-2023-002380
- doi-10-1136-military-2022-002171
- doi-10-4085-1062-6050-43-6-640
- pmid-19218914
- doi-10-1001-jamadermatol-2018-3465
- doi-10-1016-j-wem-2021-04-005
- doi-10-1007-s43678-022-00342-9
- spl-34036fc0-6832-d066-e063-6394a90a18a4
- web-8e31e0ff8f47
- doi-10-1093-jbcr-iraf073
- pmid-666681
- web-51d193044929
- spl-c8c4edd2-ee9e-4558-6b8c-b83adc242a0a
- web-03cd2ba13d21
- web-ed243f7c887d
- pmid-19801122
- web-0b9945dfceb8
- web-742e896135d5
- web-78276f556530
- web-f362efea1b58
- doi-10-1002-art-41536
- web-13fff20782b9
- web-60123ce85b79
- web-944145768e67
- pmid-37045447
- web-0ae3f115b95f
- web-b376d53a6f1a
- web-02f85b7aa3e3
- web-0495e150239a
- web-cfb2befd0ada
related:
- cold-hypothermia
- cold-nfci
verification:
  automated: true
  verdict: pass_with_revisions
  sha256: 8b7a09d8d7e0a461105e1de1abdf31cd1ce6f97e4f27b52c23015e15bdec78f5
  raw_verdict: pass_with_revisions
  raw_sha256: 8b7a09d8d7e0a461105e1de1abdf31cd1ce6f97e4f27b52c23015e15bdec78f5
  verified_on: '2026-09-08'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Threatened or frozen tissue
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Frostnip causes numbness and pallor that resolve quickly after warming,
        without tissue loss.
      claim_ids:
      - c04
      source_ids:
      - wms-frostbite-2024
      - doi-10-1136-military-2022-002171
      display_source_ids: []
      qualifier: Frostnip is a superficial nonfreezing injury without intratissue
        ice.
    immediate_actions:
    - text: Remove jewelry or other constricting material, protect the frozen part
        from trauma, and do not rub it or apply ice or snow.
      claim_ids:
      - c11
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Do not rub frozen tissue or apply ice or snow.
      claim_ids:
      - c11
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    - text: Do not actively thaw if the tissue may refreeze.
      claim_ids:
      - c12
      source_ids:
      - wms-frostbite-2024
      - doi-10-1093-bmb-ldw001
      display_source_ids: []
  - id: E02
    label: Controlled field rewarming
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Immerse in water at 37–39°C when care is more than 2 h away; continue
        until the tissue is red or purple, soft, and pliable.
      claim_ids:
      - c18
      - n09
      - n10
      - c78
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
      qualifier: only when resources are available and the tissue can remain thawed
        and warm
    - text: Provide NSAID or opioid analgesia during rewarming according to symptoms.
      claim_ids:
      - c20
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets:
    - text: Maintain rewarming water at 37–39°C.
      claim_ids:
      - n10
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    contraindications: []
    warnings:
    - text: Avoid a fire, space heater, oven, heated rock, or another direct or poorly
        controlled dry heat source.
      claim_ids:
      - c19
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
  - id: E03
    label: Post-thaw care
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Apply topical aloe vera before dressings.
      claim_ids:
      - c24
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
      qualifier: on thawed tissue
    - text: Use bulky dry gauze wrapped loosely enough to accommodate swelling.
      claim_ids:
      - c25
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    - text: Elevate the thawed extremity above heart level when possible.
      claim_ids:
      - c27
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Do not routinely debride blisters in the field.
      claim_ids:
      - c21
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    - text: Do not aspirate or debride hemorrhagic bullae in the field.
      claim_ids:
      - c23
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
  - id: E04
    label: Ibuprofen
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications:
    - drug: ibuprofen
      role: adjunct
      role_claim_ids:
      - c17
      regimens:
      - numeric_claim_id: n07
        supporting_claim_ids: []
        indication: Inhibition of harmful prostaglandins in frostbite
        population: Patients with frostbite
        dose: 12 mg/kg per day
        frequency: divided twice daily
        source_ids:
        - wms-frostbite-2024
        display_source_ids: []
      - numeric_claim_id: n08
        supporting_claim_ids: []
        indication: Frostbite treatment
        population: Patients with frostbite
        dose: maximum 2400 mg/d
        frequency: divided 4 times daily
        source_ids:
        - wms-frostbite-2024
        display_source_ids: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E05
    label: Deep frostbite
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: After rewarming but before imaging, deep frostbite is the field category
        with anticipated tissue loss.
      claim_ids:
      - c05
      source_ids:
      - wms-frostbite-2024
      - doi-10-1136-military-2022-002171
      display_source_ids: []
      qualifier: superficial frostbite has no or minimal anticipated tissue loss
    - text: Hemorrhagic blisters indicate deeper third-degree injury.
      claim_ids:
      - c06
      source_ids:
      - wms-frostbite-2024
      - doi-10-1136-military-2022-002171
      display_source_ids: []
    immediate_actions: []
    medications: []
    evacuation_criteria:
    - text: Consider transfer to a facility capable of tPA administration and intensive
        monitoring.
      claim_ids:
      - c34
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
      qualifier: for potentially salvageable severe frostbite when treatment can begin
        within the therapeutic window
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Significant field trauma is an absolute contraindication to field tPA.
      claim_ids:
      - c35
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
      qualifier: field thrombolysis should otherwise be used only with extreme caution
        because bleeding may be undetectable or untreatable
  - id: E06
    label: Hospital salvage therapy
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Consider IV or intra-arterial tPA for severe Cauchy Grade 3–4 frostbite
        within 24 h of injury.
      claim_ids:
      - c33
      - n20
      - n21
      source_ids:
      - wms-frostbite-2024
      - doi-10-1093-jbcr-irad022
      display_source_ids: []
      qualifier: ideally as soon as possible
    - text: Consider IV iloprost for eligible deep frostbite up to 72 h after rewarming.
      claim_ids:
      - n30
      - n31
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
      qualifier: deep injury extending to the distal interphalangeal joint or more
        proximally; ideally as soon as possible
    medications:
    - drug: tPA
      role_claim_ids: []
      regimens:
      - numeric_claim_id: n24
        supporting_claim_ids:
        - n25
        indication: Severe frostbite thrombolysis
        population: Patients receiving IV thrombolysis for severe frostbite
        dose: 0.15 mg/kg bolus, then 0.15 mg/kg/h
        route: IV
        frequency: continuous infusion for 6 h after the initial bolus
        qualifier: the WMS protocol adds adjunctive heparin; anticoagulant selection
          and monitoring are not standardized across protocols
        source_ids:
        - wms-frostbite-2024
        display_source_ids: []
      - numeric_claim_id: n27
        supporting_claim_ids:
        - n28
        indication: Severe frostbite thrombolysis
        population: Patients receiving intra-arterial thrombolysis for severe frostbite
        dose: 2–4 mg bolus, then 1 mg/h
        route: intra-arterial
        frequency: continuous infusion for 24–48 h after the initial bolus
        qualifier: the WMS protocol adds adjunctive heparin or LMWH; anticoagulant
          selection and monitoring are not standardized across protocols
        source_ids:
        - wms-frostbite-2024
        display_source_ids: []
    evacuation_criteria: []
    treatment_targets:
    - text: The typical WMS intravenous tPA protocol adds heparin for 3–5 d.
      claim_ids:
      - n26
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    - text: The typical WMS intra-arterial tPA regimen is given plus heparin or LMWH.
      claim_ids:
      - c86
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    contraindications:
    - text: tPA is contraindicated in trauma, recent surgery, recent stroke, and many
        other conditions that might pose a bleeding risk.
      claim_ids:
      - c80
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    - text: Evidence of significant trauma in the field setting is an absolute contraindication
        to tPA.
      claim_ids:
      - c79
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    warnings:
    - text: Heparin should not be used as frostbite monotherapy; its supported role
        is as an adjunct in tPA protocols.
      claim_ids:
      - c37
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
  - id: E07
    label: Protect life before tissue
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Treat moderate or severe hypothermia effectively before frostbite treatment.
      claim_ids:
      - c14
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
      qualifier: mild hypothermia may be treated concurrently
    - text: Mild hypothermia may be treated concurrently with frostbite treatment.
      claim_ids:
      - c14
      source_ids:
      - wms-frostbite-2024
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
published: '2026-09-08'
acceptance:
  status: accepted
  physician_reviewed: true
  publication_basis: adjudicated_final_acceptance
  candidate_sha256: da9f3401273d7cfceaa06f711d2b1088f502d2ccfa898b73cdd520d485bf299f
---

## 30-Second Field Summary

- **Threatened or frozen tissue:** Remove jewelry and constricting material, protect the part from trauma, and never rub it or apply ice or snow. Do not actively thaw if refreezing may occur.[@wms-frostbite-2024][@doi-10-1093-bmb-ldw001]
- **Controlled field rewarming:** If definitive care is more than 2 h away, resources are available, and the tissue can remain thawed, immerse it in circulating water maintained at 37–39°C. Continue until soft and pliable; provide analgesia.[@wms-frostbite-2024]
- **Post-thaw care:** Apply topical aloe vera, then bulky dry gauze wrapped loosely for swelling; elevate the extremity when possible. Avoid routine field blister debridement.[@wms-frostbite-2024]
- **Ibuprofen:** Start 12 mg/kg/day divided twice daily; maximum 2400 mg/day divided 4 times daily. This is a weak recommendation based on low-quality evidence.[@wms-frostbite-2024]
- **Deep frostbite:** Hemorrhagic blisters and anticipated tissue loss identify deep injury. Consider transfer for potentially salvageable severe frostbite if tPA can begin within its therapeutic window.[@wms-frostbite-2024]
- **Hospital salvage therapy:** WMS suggests IV or intra-arterial tPA for severe Cauchy Grade 3–4 frostbite within 24 h of injury, ideally as soon as possible; iloprost is suggested for eligible deep frostbite up to 72 h after rewarming.[@wms-frostbite-2024]
- **Protect life before tissue:** Treat moderate or severe hypothermia effectively before frostbite treatment; mild hypothermia may be treated concurrently.[@wms-frostbite-2024]

## Why It Matters

Frostbite is not simply frozen skin. The visible lesion is the product of an initial thermal injury followed by evolving vascular injury after thawing. Tissue that appears threatened may remain salvageable, making rewarming and access to time-sensitive therapy consequential. Conversely, premature field thawing followed by refreezing can worsen injury, and premature amputation may sacrifice tissue that would ultimately survive.[@wms-frostbite-2024]

The consequences extend beyond amputation. After severe frostbite, persistent cold hypersensitivity, hyperhidrosis, chronic pain, numbness, and sensory impairment are common and can impair military employability.[@doi-10-1136-military-2022-002171] The practical goal is therefore not merely survival of a digit, but preservation of useful tissue and long-term function.

The 2024 Wilderness Medical Society guideline is the current wilderness-specific authority and explicitly updates the 2019 edition. The 2011, 2014, and 2019 WMS editions are historical rather than parallel current standards.[@wms-frostbite-2024][@doi-10-1177-10806032231222359][@doi-10-1016-j-wem-2011-03-003][@doi-10-1016-j-wem-2014-09-001][@doi-10-1016-j-wem-2019-05-002]

## Epidemiology and Risk Factors

Frostbite occurs when local heat loss exceeds the heat delivered by tissue perfusion. Risk therefore rises when environmental cooling intensifies or when peripheral blood flow, insulation, judgment, hydration, or nutrition deteriorates. WMS describes some frostbite risk from 0 to −15°C and increasing frostbite risk below −15°C even at low wind speeds.[@wms-frostbite-2024]

Clinical and operational risk factors include peripheral vascular disease, Raynaud disease, diabetes, malnutrition, tobacco use, constrictive clothing or footwear, immobility, wet extremities, wind exposure, high altitude, hypoxia, exhaustion, and substances or medications that impair perfusion or judgment.[@wms-frostbite-2024] Military evidence adds inexperienced personnel, lower rank, prolonged inactivity, inappropriate boots, vibration exposure, and prolonged maneuvers, but these findings come largely from observational and often old cohorts.[@doi-10-1136-military-2022-002171]

The epidemiology depends strongly on setting. Military incidence has declined in many garrison populations, yet small arctic maneuvers have reported striking clusters. Urban populations may include substantial homelessness, substance use, mental illness, and comorbidity, whereas expedition reports often concern mountaineers or other cold-weather athletes. Treatment effects observed in one group may not generalize fully to the other.[@doi-10-1136-military-2022-002171][@doi-10-1007-s43678-022-00342-9]

## Pathophysiology

A useful clinical model divides injury into four overlapping phases. During the **prefreeze phase**, cooling drives vasoconstriction and local ischemia before intratissue ice forms. Neuronal cooling and ischemia produce paresthesia or hyperesthesia. If cooling stops at this stage, permanent injury need not follow.[@wms-frostbite-2024]

With continued cooling, the **freeze–thaw phase** begins. Rapid freezing is associated with intracellular ice, whereas slower freezing favors extracellular ice. Ice formation disrupts proteins and lipids, shifts electrolytes, dehydrates cells, damages membranes, and can cause immediate cell death. Thawing then introduces a second insult: ischemia, reperfusion injury, and inflammation.[@wms-frostbite-2024]

During **vascular stasis**, vessels fluctuate between constriction and dilation while plasma leaks and blood coagulates. The **late ischemic phase** then links inflammatory mediators, intermittent vasoconstriction, embolic obstruction, and larger-vessel thrombosis to progressive ischemia and infarction. Destruction of the microcirculation is the principal final pathway to tissue death in this model.[@wms-frostbite-2024] The relative contribution of each step in individual patients, however, has not been isolated in high-quality human mechanistic studies.

This sequence explains why thawing does not end the injury. It also provides the rationale for rapid rewarming, anti-inflammatory therapy, vasodilator treatment, and thrombolysis. Refreezing after thawing compounds the initial cellular injury and post-thaw vascular process; exactly which repeated freeze–thaw mechanisms dominate in humans remains unproven, but WMS strongly recommends, on moderate-quality evidence, that frozen tissue not be actively thawed if it may refreeze and that refreezing be avoided once field thawing has occurred.[@wms-frostbite-2024]

## Clinical Presentation

Still-frozen tissue is typically hard, pale, and anesthetic, making depth difficult to judge before rewarming. Findings after thawing are more informative.[@wms-frostbite-2024]

**Frostnip** is a superficial nonfreezing injury without intratissue ice or tissue loss. Numbness and pallor resolve quickly after warming, but the episode signals environmental conditions favorable for frostbite.[@wms-frostbite-2024][@doi-10-1136-military-2022-002171]

After rewarming, frostbite can be described by degree:

- **First degree:** numbness and erythema, often with a white or yellow firm plaque and mild edema.
- **Second degree:** clear or milky blisters with erythema and edema.
- **Third degree:** hemorrhagic blisters, indicating injury beneath the dermal vascular plexus.
- **Fourth degree:** injury extending through dermis into subcutaneous tissue, muscle, or bone.[@wms-frostbite-2024]

For field use after rewarming but before imaging, the more useful division is **superficial frostbite**, with no or minimal anticipated tissue loss, versus **deep frostbite**, in which tissue loss is anticipated.[@wms-frostbite-2024]

Pain may become severe during rewarming. After thawing, substantial edema is expected. Tense painful swelling with reduced movement or sensation raises concern for compartment syndrome; confirmed elevation of compartment pressures requires prompt surgical decompression.[@wms-frostbite-2024]

## Field Assessment

Establish whether the tissue is still frozen, partially thawed, or fully thawed. Record the exposure and rewarming chronology and any freeze–thaw–refreeze cycle, because condition-specific screening protocols require these details before thrombolysis is considered.[@wms-frostbite-2024][@web-03cd2ba13d21]

Assess for hypothermia and serious trauma before focusing on the extremity. Moderate or severe hypothermia should be treated effectively before frostbite treatment; mild hypothermia may be treated concurrently. No clinical study directly evaluates simultaneous hypothermia and frostbite treatment, so this sequencing recommendation is strong but based on low-quality evidence.[@wms-frostbite-2024]

Remove jewelry and other constricting material. After rewarming, classify the injury as superficial or deep and note the most proximal extent of injury, because more proximal injury implies greater functional risk.[@wms-frostbite-2024]

Determine whether the tissue can remain thawed and warm throughout evacuation and whether the necessary resources are available; rapid field rewarming should be performed only then. This is the decisive field question. If the answer is no, active thawing should not begin.[@wms-frostbite-2024][@doi-10-1093-bmb-ldw001]

## Differential Diagnosis

Frostnip differs from frostbite because no intratissue ice forms and symptoms resolve rapidly with warming without tissue loss.[@wms-frostbite-2024] Nonfreezing cold injury is covered in its own chapter.

The post-thaw differential must also account for traumatic injury, infection, and compartment syndrome. Cellulitis or sepsis changes antibiotic and surgical management, while confirmed compartment syndrome requires prompt decompression.[@wms-frostbite-2024]

## Management

### Immediate field priorities

Remove jewelry and constricting material, protect the frozen part from trauma, and do not rub it or apply ice or snow.[@wms-frostbite-2024] If active thawing is unsafe because refreezing may occur, keep the part protected until a thawed state can be maintained. If rapid rewarming cannot be achieved but refreezing can be prevented, allow spontaneous or slow thawing rather than purposefully prolonging the frozen state.[@wms-frostbite-2024]

For a frostbitten part intended to remain frozen, WMS states that no evidence supports applying a dressing; if a dressing is considered, it should only be done if practical and will not interfere with mobility, using bulky, clean, and dry gauze or sterile cotton dressings on the frozen part and between the toes and fingers (weak recommendation, very low-quality evidence).[@wms-frostbite-2024] If using a frozen extremity for locomotion or evacuation is unavoidable, the extremity should be padded, splinted, and kept as immobile as possible to minimize additional trauma (weak recommendation, low-quality evidence).[@wms-frostbite-2024]

### Hydration and hypothermia

Give oral fluids when the patient can swallow purposefully and is not vomiting. Otherwise, use warmed IV fluid to prevent clinical dehydration and maintain normal urine output. IV fluids should be warmed minimally to 37°C and preferably to 40–42°C using a method proven effective in the current environment; small, rapid boluses such as 250 mL limit cooling or freezing in the tubing.[@wms-frostbite-2024] These are strong recommendations based on low-quality evidence; frostbite-specific hydration trials are absent.

### Rapid rewarming

Rapid field rewarming should occur only when the tissue can remain thawed and warm and the necessary resources are available. When definitive care is more than 2 h away under those conditions, WMS states that warm-water field rewarming can and should be performed.[@wms-frostbite-2024]

Use circulating water maintained at 37–39°C (98.6–102.2°F).[@wms-frostbite-2024] If no thermometer is available, a caregiver should test the water with an uninjured hand for at least 30 s.[@wms-frostbite-2024] Maintain the temperature as the cold tissue cools the bath, and continue until the tissue is red or purple, soft, and pliable. This usually takes approximately 30 min, although depth and extent alter the duration.[@wms-frostbite-2024]

Avoid direct or poorly controlled dry heat sources such as a fire, space heater, oven, or heated rocks because insensate tissue may burn.[@wms-frostbite-2024] A rat model found effective rewarming only in baths within the 37–39°C range and found a substantially hotter bath harmful.[@pmid-666681] A pig-foot experiment showed that maintaining a stable 39°C bath warmed tissue more effectively than allowing an initially identical bath to cool.[@doi-10-1093-jbcr-iraf073] Neither experiment establishes that baths above 39°C improve human tissue salvage.[@pmid-666681][@doi-10-1093-jbcr-iraf073]

Provide NSAID or opioid analgesia during rewarming according to symptoms.[@wms-frostbite-2024] WMS also permits adding an antiseptic solution such as povidone-iodine or chlorhexidine to the rewarming water for its theoretical benefit of reducing skin bacteria; evidence for this practice does not exist for frostbite care, but it is unlikely to be harmful and might reduce the risk of cellulitis if severe edema is present (weak recommendation, very low-quality evidence).[@wms-frostbite-2024]

### Ibuprofen and local wound care

WMS advises starting ibuprofen in the field at 12 mg/kg/day divided twice daily, to a maximum of 2400 mg/day divided 4 times daily. In hospital it is continued until wound healing or surgery, typically for 4 to 6 wk. The recommendation is weak and based on low-quality evidence; no comparative human trial establishes that this regimen improves tissue salvage.[@wms-frostbite-2024]

The proposed disease connection is inhibition of harmful prostaglandin and thromboxane effects that may contribute to vasoconstriction and dermal ischemia. Which eicosanoids dominate in human frostbite, and whether ibuprofen produces a clinically favorable balance, remain uncertain. Aspirin has not been compared directly with ibuprofen in frostbite, and older aspirin regimens are not current WMS recommendations.[@wms-frostbite-2024]

Apply topical aloe vera to thawed tissue before dressings. At a hospital or high-level field clinic, reapply aloe vera cream or gel with each dressing change or every 6 h. This is a weak recommendation based on low-quality evidence, and adequate human comparative validation is lacking.[@wms-frostbite-2024]

Cover thawed tissue with bulky dry gauze wrapped loosely enough to accommodate swelling, and elevate a thawed extremity above heart level when possible.[@wms-frostbite-2024] Do not routinely debride blisters in the field. A tense clear blister at high risk of rupture during evacuation may be aspirated and covered with dry gauze; hemorrhagic bullae should not be aspirated or debrided in the field. These blister recommendations are weak and lack comparative trials.[@wms-frostbite-2024]

At a hospital or high-level field clinic, drain or aspirate clear, cloudy, or tense blisters while generally leaving hemorrhagic blisters intact. This is a weak recommendation based on low-quality evidence.[@wms-frostbite-2024]

A recently thawed frostbitten extremity should ideally not be used for walking or climbing and should be protected from trauma. Limited walking on affected toes may be reasonable when necessary for evacuation. This is a weak recommendation supported by little comparative evidence.[@wms-frostbite-2024]

### Oxygen, antibiotics, and adjuncts

Do not routinely give supplemental oxygen to a frostbite patient who is not hypoxic. WMS permits oxygen by face mask or nasal cannula when saturation is below 88% or at altitude above 4000 m; this is a weak recommendation based on low-quality evidence.[@wms-frostbite-2024]

Routine prophylactic systemic antibiotics are not supported for uncomplicated frostbite. Give systemic antibiotics when significant trauma, another infectious source, cellulitis, or sepsis is present, and administer tetanus prophylaxis according to standard guidelines.[@wms-frostbite-2024]

When systemic thrombolytic or iloprost therapy is unavailable or not being considered, warmed low-molecular-weight dextran should be administered if locally available. This is a weak recommendation based on low-quality evidence, with clinical effectiveness inadequately validated.[@wms-frostbite-2024] WMS recommends a test dose of low-molecular-weight dextran before administration because of the low risk of anaphylaxis, and states that this low risk of anaphylaxis should not deter its administration.[@wms-frostbite-2024]

WMS recommends hydrotherapy in the post-thaw period as a strong recommendation supported by low-quality evidence: no trials establish improved outcomes, but the practice has few negative consequences and has the potential to benefit recovery.[@wms-frostbite-2024] WMS records that daily or twice-daily hydrotherapy at 37–39°C has been recommended in the post-thaw period, but states that data are insufficient to recommend a specific temperature, timing, or duration of therapy.[@wms-frostbite-2024] WMS makes no recommendation for hyperbaric oxygen because data and protocols remain insufficient. Sympathectomy should not be considered for frostbite treatment.[@wms-frostbite-2024]

### Thrombolysis

WMS suggests IV or intra-arterial tPA for severe Cauchy Grade 3 or 4 frostbite within 24 h of injury, especially when iloprost is unavailable. WMS reports the best outcomes when treatment begins within 12 h and states that it should begin as soon as possible.[@wms-frostbite-2024] The ABA conditionally recommends thrombolytics for severe adult frostbite and defines early administration as no more than 12 h from rewarming.[@doi-10-1093-jbcr-irad022]

Typical current WMS regimens are:

- **IV tPA:** 0.15 mg/kg IV bolus, followed by 0.15 mg/kg/h for 6 h, with heparin for 3–5 d.[@wms-frostbite-2024]
- **Intra-arterial tPA:** 2–4 mg intra-arterial bolus, followed by 1 mg/h for 24–48 h, with heparin or low-molecular-weight heparin.[@wms-frostbite-2024]

These are representative protocol regimens, not evidence that one route is superior. ABA could form no recommendation comparing IV with intra-arterial delivery.[@doi-10-1093-jbcr-irad022]

The clinical target is post-thaw vascular obstruction. The general fibrinolytic rationale is clot lysis and restoration of perfusion to viable downstream tissue, but the lesion-level human physiology explaining which frostbite thrombi remain reversible has not been adequately demonstrated. Outcome evidence is heterogeneous and mainly observational. A systematic review concluded that low scientific quality prevented establishing tPA efficacy, while a small retrospective comparative study found no statistically significant amputation benefit.[@web-ed243f7c887d][@doi-10-1093-jbcr-irz118]

Before thrombolysis, the WMS risk–benefit assessment includes trauma, recent surgery, recent stroke, and other conditions that pose a substantial bleeding risk.[@wms-frostbite-2024] Field tPA requires extreme caution because hemorrhage may be impossible to detect or treat; significant field trauma is an absolute contraindication.[@wms-frostbite-2024] Condition-specific protocols assess post-rewarming deep injury with persistent perfusion compromise, hemodynamic stability, exposure chronology, rewarming chronology, and any refreezing cycle. Imaging requirements, anticoagulation, monitoring, and stopping rules vary by protocol.[@web-03cd2ba13d21]

Heparin should not be used as frostbite monotherapy; its supported role is adjunctive therapy in tPA protocols.[@wms-frostbite-2024] When full-dose heparin is used, its label requires serial coagulation testing and periodic platelet and hematocrit monitoring. The label's contraindications are known hypersensitivity to heparin or pork products (e.g., anaphylactoid reactions), uncontrolled active bleeding, severe thrombocytopenia, prior heparin-induced thrombocytopenia, and inability to perform suitable coagulation testing.[@spl-c8c4edd2-ee9e-4558-6b8c-b83adc242a0a] The label also warns that drugs that interfere with platelet-aggregation reactions, such as NSAIDs (including ibuprofen) and dextran, may induce bleeding and should be used with caution in patients receiving heparin sodium.[@spl-c8c4edd2-ee9e-4558-6b8c-b83adc242a0a]

### Iloprost

WMS suggests IV iloprost for deep frostbite extending to the distal interphalangeal joint or more proximally, described in its final recommendation as Grades 2–4, up to 72 h after rewarming and ideally as soon as possible. Elsewhere, WMS calls it first-line therapy for Grades 3 and 4 less than 48 h after thawing and possibly up to 72 h.[@wms-frostbite-2024]

The guideline recommendation is strong despite low-quality evidence. The ABA severe-adult-frostbite guideline could form no recommendation for iloprost, and Cochrane judged evidence from the single small open-label randomized trial to be very low quality.[@wms-frostbite-2024][@doi-10-1093-jbcr-irad022][@doi-10-1002-14651858-cd012980-pub2]

AURLUMYN is FDA-approved for severe frostbite in adults to reduce the risk of digit amputation. Effectiveness was established in young, healthy adults with high-altitude frostbite; this effectiveness-study population should not be silently generalized to children or all medically complex adults.[@spl-34036fc0-6832-d066-e063-6394a90a18a4]

The label specifies actual-body-weight dosing by continuous IV infusion. Start at 0.5 ng/kg/min and increase by 0.5 ng/kg/min every 30 min according to tolerability, to a maximum of 2 ng/kg/min.[@spl-34036fc0-6832-d066-e063-6394a90a18a4] Infuse for 6 h each day for up to 8 consecutive days. Repeat full titration on days 2 and 3; from day 4 onward, start at the highest dose tolerated on the preceding day and adjust according to tolerability.[@spl-34036fc0-6832-d066-e063-6394a90a18a4] The label directs avoiding inadvertent administration of a bolus of the drug, and not flushing the catheter without withdrawing residual drug from the catheter system.[@spl-34036fc0-6832-d066-e063-6394a90a18a4]

For intolerable dose-limiting reactions, the label specifies reduction by 0.5 ng/kg/min every 30 min until tolerated. A reaction at the starting dose triggers discontinuation, with re-initiation permitted after the event resolves or is treated; an infusion stopped later may restart at a previously tolerated rate.[@spl-34036fc0-6832-d066-e063-6394a90a18a4]

For Child-Pugh B or C hepatic impairment, the label starts at 0.25 ng/kg/min for 30 min and then increases by 0.5 ng/kg/min every 30 min as tolerated to 2 ng/kg/min.[@spl-34036fc0-6832-d066-e063-6394a90a18a4] For eGFR less than 30 mL/min, it retains the 0.5 ng/kg/min starting rate but permits reduction to 0.25 ng/kg/min if that rate is not tolerated.[@spl-34036fc0-6832-d066-e063-6394a90a18a4] For intermittent hemodialysis, the label states that iloprost may be administered after dialysis ends; alternatively, dialysis may start at least one hour after the iloprost infusion ends, while the effect of dialysis on iloprost clearance has not been evaluated.[@spl-34036fc0-6832-d066-e063-6394a90a18a4]

The label lists no formal contraindications. It requires correction of hypotension before administration and vital-sign monitoring before infusion, with every dose increase, and throughout administration. Common adverse events include headache, flushing, palpitations or tachycardia, nausea, vomiting, dizziness, and hypotension. Persistent hypotension may require temporary interruption of concomitant vasodilators or antihypertensives, fluid resuscitation, and iloprost down-titration or discontinuation.[@spl-34036fc0-6832-d066-e063-6394a90a18a4]

Human pregnancy data are unavailable; pediatric safety and efficacy are not established; breastfeeding is not advised during treatment; and available studies were insufficient to determine whether adults aged 65 years or older respond differently.[@spl-34036fc0-6832-d066-e063-6394a90a18a4]

WMS describes iloprost as a prostacyclin (PGI2) analogue and potent vasodilator that also reduces inflammation, inhibits platelet aggregation, down-regulates lymphocyte adhesion to endothelial cells, and may have fibrinolytic activity, but the relative contribution of these effects to tissue salvage in human frostbite remains unsettled.[@wms-frostbite-2024] It should not be described as interchangeable with tPA: one is used as prostacyclin therapy, whereas the other is protocolized thrombolysis with substantial bleeding risk.

### Imaging, disposition, and surgery

WMS recommends appropriate imaging, when available, to assess viability and guide amputation timing and extent, but this is a weak recommendation based on low-quality evidence. The ABA could form no recommendation that imaging improves amputation outcomes or timing.[@wms-frostbite-2024][@doi-10-1093-jbcr-irad022]

For delayed presentation 4–24 h after thawing, technetium pyrophosphate imaging or magnetic resonance angiography may be used early to predict viability. Which modality and interpretation threshold best change patient-centered outcomes remain uncertain.[@wms-frostbite-2024]

Deep frostbite should initially be managed as an inpatient. Superficial frostbite can usually be managed as an outpatient or with a brief inpatient stay.[@wms-frostbite-2024] Expedite amputation when sepsis is attributable to infected frostbitten tissue; otherwise delay amputation until definitive demarcation. Complete demarcation may take 1–3 months.[@wms-frostbite-2024][@doi-10-1093-bmb-ldw001]

## Evacuation Decision

Evacuation is part of definitive treatment, particularly when deep injury may qualify for time-sensitive salvage therapy. A remote patient with potentially salvageable severe frostbite should be considered for transfer to a facility capable of tPA administration and intensive monitoring when treatment can begin within the therapeutic window.[@wms-frostbite-2024]

The practical field criteria are:

- **Potentially salvageable severe frostbite:** deep injury after rewarming (anticipated tissue loss, hemorrhagic blisters, or proximal extent) for which tPA can begin within the therapeutic window.[@wms-frostbite-2024]
- **Time-sensitive salvage potential:** severe Cauchy Grade 3–4 injury for which tPA can begin within the WMS window.[@wms-frostbite-2024]
- **Need for monitored intervention:** transfer should be to a facility capable of tPA administration and intensive monitoring.[@wms-frostbite-2024]
- **Evacuation mobility:** a recently thawed extremity should ideally not be used for walking or climbing, although limited walking on affected toes may be reasonable when necessary for evacuation.[@wms-frostbite-2024]

The thrombolysis time anchor is not fully reconciled. WMS uses injury and thawing in different passages, whereas ABA defines early treatment as no more than 12 h from rewarming.[@wms-frostbite-2024][@doi-10-1093-jbcr-irad022]

## Prevention

Prevention aims to reduce tissue heat loss while preserving peripheral heat delivery. Maintain core temperature, hydration, nutrition, skin and scalp insulation, and peripheral perfusion. Avoid constrictive clothing or footwear and substances that impair perfusion or judgment. This is a strong recommendation based on low-quality evidence.[@wms-frostbite-2024]

Limit exposure; protect skin from moisture, wind, and cold; prevent wet extremities; increase insulation; check regularly for numbness or pain; and warm threatened tissue promptly. Do not rely on emollients, which do not protect against frostbite and may increase risk.[@wms-frostbite-2024]

Exercise can raise core and peripheral temperatures and may be protective, but exhaustion can subsequently produce profound systemic heat loss. WMS grades this as a strong recommendation supported by moderate-quality evidence.[@wms-frostbite-2024]

In severely hypoxic environments, WMS includes supplemental oxygen among preventive measures, giving altitude above 7500 m as an example.[@wms-frostbite-2024]

## Evidence Summary

Most routine field recommendations are strong despite low-quality evidence: prevention, hypothermia sequencing, hydration, loose dressings, and elevation.[@wms-frostbite-2024] The prohibition against thawing when refreezing may occur and the recommendation for controlled rapid rewarming have moderate-quality support.[@wms-frostbite-2024]

Ibuprofen, topical aloe vera, low-molecular-weight dextran, selective field blister aspiration, selective hospital blister drainage or aspiration, walking restrictions, oxygen criteria, and iloprost or tPA protocols rest largely on low-quality evidence; the blister recommendations are weak.[@wms-frostbite-2024] Cochrane found only one small open-label randomized trial and rated the relevant findings very low quality.[@doi-10-1002-14651858-cd012980-pub2]

The AURLUMYN label establishes regulatory facts—approved adult indication, dose, duration, monitoring, and safety—but does not establish its place in the treatment sequence. That hierarchy comes from WMS, and ABA remains unable to recommend for or against iloprost on its evidence review.[@spl-34036fc0-6832-d066-e063-6394a90a18a4][@wms-frostbite-2024][@doi-10-1093-jbcr-irad022]

## Controversies

The WMS rewarming range is 37–39°C, while ABA conditionally recommends 38–42°C for severe adult frostbite.[@wms-frostbite-2024][@doi-10-1093-jbcr-irad022] The ranges overlap, but their upper limits and populations differ. Comparative human evidence does not establish benefit from exceeding the WMS upper limit.[@pmid-666681][@doi-10-1093-jbcr-iraf073]

WMS strongly suggests iloprost for eligible deep frostbite, whereas ABA could form no recommendation. WMS also varies internally between Grades 3–4 as first-line candidates and Grades 2–4 in its final recommendation.[@wms-frostbite-2024][@doi-10-1093-jbcr-irad022]

WMS and ABA support thrombolysis for severe frostbite, yet systematic reviews describe heterogeneous, low-quality evidence. Neither guideline establishes superiority of IV over intra-arterial therapy.[@wms-frostbite-2024][@doi-10-1093-jbcr-irad022][@web-ed243f7c887d]

Selective blister drainage remains customary rather than trial-proven. Imaging may inform viability and surgical planning, but whether it improves amputation outcomes is unresolved. Hyperbaric oxygen remains without a WMS recommendation.[@wms-frostbite-2024][@doi-10-1093-jbcr-irad022]

## Knowledge Gaps

No high-quality randomized trials establish an optimal comprehensive frostbite pathway. Frostbite-specific evidence does not determine the best hydration strategy, field dressing, ambulation restriction, elevation practice, blister strategy, antiseptic additive, or hydrotherapy schedule.

The absolute efficacy, ideal candidate, dose, time anchor, duration, and preferred route of tPA remain uncertain. Institutional protocols disagree on contraindication classification, imaging prerequisites, anticoagulation, monitoring, and stopping rules.[@web-03cd2ba13d21][@web-ed243f7c887d]

The optimal iloprost duration and grade threshold remain unsettled, direct comparison with thrombolysis is inadequate, and benefit in Grade 2 injury is unclear. The regulatory regimen resolves how the approved adult product is administered, but not which frostbite phenotypes benefit most.[@wms-frostbite-2024][@spl-34036fc0-6832-d066-e063-6394a90a18a4]

The freeze–thaw microvascular cascade is biologically coherent but incompletely resolved in affected humans. The relative roles of intracellular and extracellular ice, reperfusion injury, inflammatory mediators, vasospasm, microvascular thrombosis, and larger-vessel thrombosis are not quantified sufficiently to predict individual response.

Treatments for chronic neuropathic pain, cold hypersensitivity, numbness, hyperhidrosis, functional impairment, and return to work or duty remain poorly studied.[@doi-10-1136-military-2022-002171]

## Field Mistakes to Avoid

- Thawing tissue that may refreeze.[@wms-frostbite-2024]
- Rubbing frozen tissue or applying ice or snow.[@wms-frostbite-2024]
- Using a fire, space heater, oven, heated rock, or another poorly controlled dry heat source.[@wms-frostbite-2024]
- Wrapping a thawed extremity tightly despite expected swelling.[@wms-frostbite-2024]
- Routinely debriding field blisters or aspirating hemorrhagic bullae.[@wms-frostbite-2024]
- Routinely administering oxygen to a nonhypoxic patient.[@wms-frostbite-2024]
- Giving routine prophylactic antibiotics for uncomplicated frostbite.[@wms-frostbite-2024]
- Using heparin as frostbite monotherapy.[@wms-frostbite-2024]
- Treating the superseded 2019 tPA or iloprost regimens as current WMS regimens.[@web-300ca9b20e98][@wms-frostbite-2024]
- Treating buflomedil as a current option; it has been withdrawn from practice.[@wms-frostbite-2024][@doi-10-1002-14651858-cd012980-pub2]
- Expediting amputation before demarcation in the absence of sepsis attributable to infected tissue.[@wms-frostbite-2024]

## Board / Teaching Pearls

- Frostnip is nonfreezing and resolves rapidly; frostbite involves intratissue freezing and may progress after thawing.[@wms-frostbite-2024]
- Before imaging, the field classification is deliberately simple: superficial predicts no or minimal tissue loss; deep predicts tissue loss.[@wms-frostbite-2024]
- Clear or milky blisters suggest second-degree injury; hemorrhagic blisters signify deeper injury beneath the dermal vascular plexus.[@wms-frostbite-2024]
- The pivotal wilderness decision is not merely whether warm water is available, but whether the tissue can remain thawed afterward.[@wms-frostbite-2024]
- Rewarming pain is expected and warrants symptom-directed NSAID or opioid analgesia.[@wms-frostbite-2024]
- tPA and iloprost are distinct salvage strategies with different windows, risks, evidentiary limits, and monitoring requirements.[@wms-frostbite-2024]
- The AURLUMYN label establishes an adult severe-frostbite regimen; it does not itself make iloprost first-line therapy.[@spl-34036fc0-6832-d066-e063-6394a90a18a4]
- Salvaged tissue may still leave chronic pain, sensory dysfunction, hyperhidrosis, and cold hypersensitivity.[@doi-10-1136-military-2022-002171]

## References

- **wms-frostbite-2024** — *Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Treatment of Frostbite: 2024 Update*.
- **doi-10-1177-10806032231222359** — *Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Treatment of Frostbite: 2024 Update*.
- **doi-10-1016-j-wem-2011-03-003** — *Wilderness Medical Society Practice Guidelines for the Prevention and Treatment of Frostbite*.
- **doi-10-1016-j-wem-2014-09-001** — *Wilderness Medical Society Practice Guidelines for the Prevention and Treatment of Frostbite: 2014 Update*.
- **doi-10-1016-j-wem-2019-05-002** — *Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Treatment of Frostbite: 2019 Update*.
- **web-300ca9b20e98** — *Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Treatment of Frostbite: 2019 Update—Student Resource*.
- **doi-10-1093-jbcr-irad022** — *American Burn Association Clinical Practice Guidelines on the Treatment of Severe Frostbite*.
- **doi-10-1002-14651858-cd012980-pub2** — *Interventions for Frostbite Injuries*.
- **doi-10-1093-bmb-ldw001** — *Freezing and Non-Freezing Cold Weather Injuries: A Systematic Review*.
- **doi-10-1136-military-2022-002171** — *Frostbite: A Systematic Review on Freezing Cold Injuries in a Military Environment*.
- **doi-10-1007-s43678-022-00342-9** — *Effectiveness of Intravenous Prostaglandin to Reduce Digital Amputations from Frostbite: An Observational Study*.
- **spl-34036fc0-6832-d066-e063-6394a90a18a4** — *AURLUMYN (Iloprost) Injection, Solution—Official Regulatory Label*.
- **web-03cd2ba13d21** — *Frostbite: A Practical Approach to Hospital Management*.
- **web-ed243f7c887d** — *The Use of tPA in the Treatment of Frostbite: A Systematic Review*.
- **doi-10-1093-jbcr-irz118** — *Using Intra-Arterial tPA for Severe Frostbite Cases: An Observational Comparative Retrospective Study*.
- **spl-c8c4edd2-ee9e-4558-6b8c-b83adc242a0a** — *Heparin Sodium Injection—Official Regulatory Label*.
- **pmid-666681** — *Effect of Rewarming at Various Water Bath Temperatures in Experimental Frostbite*.
- **doi-10-1093-jbcr-iraf073** — *A Proof-of-Concept for a Continuous-Temperature Circulating Water Bath in Frostbite Limb Rewarming*.
