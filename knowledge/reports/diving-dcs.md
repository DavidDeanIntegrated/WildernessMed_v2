---
id: diving-dcs
title: Decompression Sickness and Arterial Gas Embolism
domain: diving
family: clinical_management
created: '2026-09-18'
last_updated: '2026-09-30'
evidence_through: '2026-09-17'
status: published
sources:
- doi-10-3205-000315
- pmid-30028914
- pmid-40249721
- pmid-31683367
- doi-10-1177-1941738116631524
- doi-10-28920-dhm47-2-97-109
- doi-10-22462-03-04-2021-3
- doi-10-3357-amhp-5135-2018
- doi-10-1177-10806032251320081
- tintinalli-ch214-fullbook
- web-e8c171eec612
related: []
verification:
  automated: true
  verdict: pass
  sha256: 7fae0c843be94332b2c7f1f18cdb8068c9eec2f10e284a704ce806472141fa8d
  raw_verdict: pass
  raw_sha256: 7fae0c843be94332b2c7f1f18cdb8068c9eec2f10e284a704ce806472141fa8d
  verified_on: '2026-09-30'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Suspected diving accident
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Any new symptom after a dive is a possible diving accident unless another
        mechanism is apparent.
      claim_ids:
      - c-diagnosis-suspect
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    - text: 'Diagnosis is clinical: integrate symptoms, the dive profile, and pre-existing
        conditions.'
      claim_ids:
      - c-diagnosis-clinical
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    - text: A neurological examination as soon as possible, without impeding care,
        documents deficits.
      claim_ids:
      - c-diagnosis-neuro
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    immediate_actions:
    - text: Immediately give 100% oxygen or the breathing gas with the highest available
        oxygen content.
      claim_ids:
      - c-firstaid-o2
      source_ids:
      - doi-10-3205-000315
      - pmid-31683367
      - pmid-40249721
      display_source_ids: []
    - text: Obtain prompt diving-medicine consultation.
      claim_ids:
      - c-specialist
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    medications:
    - drug: Oxygen
      role_claim_ids: []
      regimens:
      - numeric_claim_id: n-o2-percent
        supporting_claim_ids: []
        indication: Diving-accident first aid
        population: Diving-accident victims
        dose: 100%
        route: inhaled
        frequency: immediate and continuous until the HBOT chamber is reached
        qualifier: when available; otherwise use the breathing gas with the highest
          available oxygen content
        source_ids:
        - doi-10-3205-000315
        display_source_ids: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E02
    label: Mild diving accident
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Only unusual tiredness or itching without visible skin change qualifies
        as mild.
      claim_ids:
      - c-mild-class
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    immediate_actions:
    - text: Give 0.5–1 l fluids/h orally.
      claim_ids:
      - c-fluid-oral
      - n-oral-fluid
      - c-peds-dosing
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
      qualifier: adults who can drink unaided; isotonic, non-carbonated, non-alcoholic
        fluids. Children and adolescents need age- and weight-adjusted volumes.
    - text: Continue oxygen until a diving-medicine specialist is consulted, even
        if symptoms resolve within 30 min.
      claim_ids:
      - c-firstaid-o2
      - n-o2-mild-30
      source_ids:
      - doi-10-3205-000315
      - pmid-31683367
      - pmid-40249721
      display_source_ids: []
      qualifier: for mild symptoms
    - text: Manage as severe if symptoms persist unchanged after 30 min of oxygen
        or recur.
      claim_ids:
      - n-mild-escalation
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
      qualifier: for divers initially classified as having mild symptoms
    - text: Arrange HBOT if mild symptoms do not resolve after 30 min of 100% oxygen
        or recur.
      claim_ids:
      - c-hbot-mild
      - n-hbot-mild-threshold
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
      qualifier: after initial normobaric oxygen treatment
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E03
    label: Severe diving accident or arterial gas embolism
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Manifestations other than unusual tiredness or itching without visible
        skin change enter the severe pathway.
      claim_ids:
      - c-mild-class
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    immediate_actions:
    - text: Immobilize and avoid unnecessary movement.
      claim_ids:
      - c-firstaid-position
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
      qualifier: for a severely affected casualty
    - text: Place a casualty with impaired consciousness in the lateral recumbent
        position.
      claim_ids:
      - d-lateral
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    - text: Give 0.5–1 l intravenous fluids/h, preferably a full electrolyte solution.
      claim_ids:
      - c-fluid-iv
      - n-iv-fluid
      - c-peds-dosing
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
      qualifier: adults with severe symptoms; given by medical personnel. Children
        and adolescents need age- and weight-adjusted volumes.
    - text: Initiate HBOT as rapidly as possible.
      claim_ids:
      - c-hbot-severe
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
      qualifier: for severe diving-accident symptoms; delayed initiation remains indicated
        in most cases
    - text: Treat AGE with first-aid oxygen followed by hyperbaric oxygen.
      claim_ids:
      - c-hbot-age
      source_ids:
      - pmid-31683367
      - pmid-40249721
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications:
    - text: Do not give hyperbaric therapy with an untreated pneumothorax; image a
        suspected pneumothorax first.
      claim_ids:
      - d-ptx-hbot
      - d-ptx-imaging
      source_ids:
      - tintinalli-ch214-fullbook
      - doi-10-3205-000315
      display_source_ids: []
    warnings:
    - text: Do not use head-down positioning.
      claim_ids:
      - c-no-headdown
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    - text: Do not actively rewarm a hypothermic diving-accident casualty.
      claim_ids:
      - c-no-active-rewarm
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
  - id: E04
    label: Evacuation and transport
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Symptoms can change rapidly; monitor closely and regularly repeat clinical
        and orienting neurological examinations during transport.
      claim_ids:
      - c-diagnosis-monitor
      - c-transport-neuro-repeat
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    immediate_actions:
    - text: Use the fastest and gentlest available transport while minimizing unnecessary
        ambient-pressure reduction.
      claim_ids:
      - c-transport
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    - text: Transport to the nearest suitable accessible emergency department, preferably
        near a qualifying chamber.
      claim_ids:
      - c-transport-destination
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
    - text: Continue oxygen during transfer to the HBOT chamber.
      claim_ids:
      - c-firstaid-o2
      - n-o2-percent
      source_ids:
      - doi-10-3205-000315
      - pmid-31683367
      - pmid-40249721
      display_source_ids: []
      qualifier: use the highest available oxygen concentration
    medications: []
    evacuation_criteria:
    - text: For severe symptoms, transport rapidly for HBOT while avoiding unnecessary
        reductions in ambient pressure.
      claim_ids:
      - c-hbot-severe
      - c-transport
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
      qualifier: use the fastest and gentlest available transport method
    - text: For persistent or recurrent mild symptoms, transport for HBOT while avoiding
        unnecessary ambient-pressure reduction.
      claim_ids:
      - c-hbot-mild
      - c-transport
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
      qualifier: after initial breathing of pure oxygen; use the fastest and gentlest
        available transport method
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Do not perform routine in-water recompression.
      claim_ids:
      - c-iwr
      - c-iwr-exception
      source_ids:
      - doi-10-3205-000315
      display_source_ids: []
      qualifier: except for a trained and equipped professional team when a chamber
        cannot be reached within hours during a life-threatening accident
published: '2026-09-30'
---

## 30-Second Field Summary

- **Suspected diving accident:** Treat every new symptom after a dive as a possible diving accident unless another mechanism is apparent. Give immediate 100% oxygen—or the breathing gas with the highest available oxygen content—and obtain prompt diving-medicine consultation. Perform and repeat a neurological examination without delaying care. [@doi-10-3205-000315]
- **Mild diving accident:** Only unusual tiredness and itching without visible skin change qualify as mild. Continue oxygen pending specialist consultation even if symptoms resolve within 30 min. If an adult diver can drink unaided, give 0.5–1 l fluids/h, preferably isotonic, non-carbonated, and non-alcoholic; in children and adolescents, fluid volumes are age- and weight-adjusted. If symptoms persist unchanged after 30 min of oxygen or recur, enter the severe pathway. [@doi-10-3205-000315]
- **Severe diving accident or arterial gas embolism:** All other listed manifestations are severe. Immobilize, avoid unnecessary movement, place a casualty with impaired consciousness in the lateral recumbent position, give adults 0.5–1 l intravenous fluids/h—preferably a full electrolyte solution; age- and weight-adjusted in children and adolescents—and arrange HBOT as rapidly as possible. AGE receives the same sequence: first-aid oxygen followed by HBOT. [@doi-10-3205-000315] [@pmid-40249721] Before recompression, image a suspected pneumothorax; an untreated pneumothorax is an absolute contraindication to hyperbaric therapy. [@doi-10-3205-000315] [@tintinalli-ch214-fullbook]
- **Evacuation and transport:** Use the fastest, gentlest available transport to the nearest suitable accessible emergency department, preferably near a qualifying chamber. Minimize further reduction in ambient pressure and continue oxygen and serial clinical and neurological assessment during transport. [@doi-10-3205-000315]
- **Critical prohibitions:** Do not use head-down positioning, active rewarming of a hypothermic diving-accident casualty, or routine in-water recompression. The latter is reserved for appropriately trained and equipped professional teams when a chamber cannot be reached within a matter of hours during a life-threatening accident. [@doi-10-3205-000315]

## Why It Matters

Decompression sickness (DCS) and diving-related arterial gas embolism (AGE) arise by different routes, but both place gas where it can disrupt tissue or vascular function. Their manifestations overlap, may change rapidly, and may resemble unrelated diving emergencies. Because complementary testing is not required to diagnose decompression illness, a reassuring image cannot safely replace the clinical history and examination. In particular, failure to visualize vascular gas does not exclude AGE. [@doi-10-3205-000315] [@pmid-31683367] [@pmid-40249721]

The practical consequence is a deliberately sensitive field rule: all new symptoms after a dive are considered a possible diving accident unless another mechanism of onset is apparent. [@doi-10-3205-000315] Treatment begins before diagnostic certainty. Immediate oxygen, careful supportive care, diving-medicine consultation, pressure-conscious transport, and timely HBOT form a single rescue chain rather than separate options. [@doi-10-3205-000315]

## Epidemiology and Risk Factors

A Level 5 clinical review reported a DCS risk of about 4 in 10,000 dives in warm water and 59 per 10,000 dives in cold water. These estimates are descriptive, context-dependent figures rather than universal probabilities. [@doi-10-1177-1941738116631524] A 2022 review gives a lower incidence for recreational scuba diving, 0.4 to 1 case per 10,000 dives, with higher risk for deeper, longer dives and for dives in which decompression requirements are violated. [@web-e8c171eec612]

The same review identifies factors that can increase inert-gas loading or slow elimination, including repeated dives, low water temperature, poor physical fitness, physical activity during the dive, obesity, elevated arterial carbon dioxide tension, advanced age, and female sex. These associations come from a low-level clinical review and have not been validated as an individual risk score. [@doi-10-1177-1941738116631524]

A patent foramen ovale or another right-to-left shunt provides a route by which venous bubbles can enter the arterial circulation. Such shunts are associated particularly with decompression sickness affecting the brain, spinal cord, inner ear, or skin. [@doi-10-3205-000315] [@pmid-31683367] [@pmid-40249721]

## Pathophysiology

### Decompression sickness

During compressed-gas exposure, inert gas dissolves in tissues and blood. As ambient pressure falls during ascent, dissolved-gas partial pressure may exceed ambient pressure. Gas then leaves solution and forms bubbles in tissues or the circulation. This supersaturation-to-bubble transition is the primary model of DCS. [@doi-10-3205-000315] [@doi-10-1177-1941738116631524]

The downstream injury depends on where those bubbles travel. Venous bubbles are ordinarily filtered by pulmonary capillaries, but that protection can fail when the pulmonary filter is overwhelmed or when bubbles cross an intrapulmonary or intracardiac right-to-left shunt. A patent foramen ovale therefore links venous bubble formation to arterial exposure of the brain, spinal cord, inner ear, and skin. [@doi-10-3205-000315] [@pmid-31683367] [@pmid-40249721]

Once intravascular, gas can obstruct flow or damage endothelium, with secondary vasospasm and capillary leak. A large venous burden can injure the pulmonary circulation, whereas arterialized bubbles can produce focal ischemic injury. [@pmid-31683367] [@pmid-40249721] The model is useful but incomplete: many post-dive venous bubbles are asymptomatic, so bubble presence alone does not determine clinical disease. [@doi-10-3205-000315]

### Arterial gas embolism

Diving-related AGE begins with trapped compressed gas in the lung. During ascent that gas expands; if it cannot escape adequately, it can disrupt the alveolar-capillary membrane and enter the pulmonary vasculature. [@doi-10-3205-000315] [@pmid-31683367] [@pmid-40249721] A pressure change during ascent from only 1 m can cause AGE in a diver with trapped pulmonary gas. [@doi-10-3205-000315]

After arterial entry, bubbles may obstruct arteries and injure endothelium, producing stroke-like manifestations through ischemia, vasospasm, and capillary leak. [@pmid-31683367] [@pmid-40249721] Clinically, however, the distinction from neurologic DCS may remain uncertain. [@web-e8c171eec612] That uncertainty does not alter the initial treatment sequence: both receive first-aid oxygen followed by HBOT. [@pmid-40249721]

## Clinical Presentation

The S2k guideline uses a deliberately narrow definition of mild disease. Only the following are mild:

- unusual tiredness;
- itching without visible skin changes. [@doi-10-3205-000315]

The guideline classifies the following as severe manifestations:

- visible spots or other skin changes;
- tingling, numbness, or subcutaneous swelling;
- limb pain or pain around the midriff;
- paralysis, bladder dysfunction, physical weakness, or impaired coordination and gait;
- impaired vision, hearing, or speech;
- dizziness or nausea;
- impaired consciousness;
- difficulty breathing;
- chest tightness, shock, or other cardiovascular problems. [@doi-10-3205-000315]

AGE usually produces stroke-like findings, including impaired consciousness, confusion, seizures, and focal neurological deficits. [@pmid-31683367] [@pmid-40249721] Traditional terminology, still widely used, divides DCS into type I and type II. A Level 5 review describes type I symptoms as typically developing within 1 hour after ascent. It also reports that type I symptoms may become progressively more severe during the following 24 to 36 hours. The same review describes type II symptoms as occurring 10 to 30 minutes after ascent. These timings are descriptive patterns, not exclusion criteria; the current guideline instead emphasizes any new post-dive symptom and its clinical severity. [@doi-10-1177-1941738116631524] [@doi-10-3205-000315]

## Field Assessment

Diagnosis is clinical. Base it on the symptoms, dive profile, and pre-existing conditions rather than waiting for laboratory or imaging confirmation. [@doi-10-3205-000315]

For medical personnel, the initial sequence is an ABCDE assessment, resuscitation when required under current international guidelines, and assessment for and treatment of tension pneumothorax. [@doi-10-3205-000315] Before initial HBOT, imaging is not routinely required but shall be performed if pneumothorax is suspected [@doi-10-3205-000315]; in the emergency department, any chest pain or shortness of breath is a reason for a chest radiograph to look for pneumothorax, pneumomediastinum, or another cause. [@tintinalli-ch214-fullbook]

- consider every new post-dive symptom a possible diving accident unless another mechanism is apparent;
- assess consciousness, movement, perception, and neurological function as soon as possible, provided the examination does not impede care;
- monitor closely and repeat clinical and neurological examinations because manifestations can change rapidly;
- retain the dive-computer data and document the dive, symptom course, examinations, and treatment already given. [@doi-10-3205-000315]

Complementary investigations are not required to establish decompression illness, although they may be needed to evaluate competing diagnoses. [@doi-10-3205-000315] Radiographic absence of vascular gas does not exclude AGE. [@pmid-31683367] [@pmid-40249721]

## Differential Diagnosis

The temporal link to a dive is not itself proof of DCS or AGE. Important diving-related mimics include sinus or ear barotrauma, barotrauma of other air-filled spaces, pneumothorax, pneumomediastinum, submersion pulmonary edema, alternobaric vertigo, drowning, and hypothermia. [@doi-10-3205-000315]

Otologic presentations deserve particular care because hearing loss, vertigo, nausea, and imbalance can occur with inner-ear DCS, inner-ear barotrauma, or alternobaric vertigo. [@doi-10-1177-1941738116631524] [@web-e8c171eec612] Timing helps. Inner-ear DCS tends to begin during ascent or soon after surfacing, with sustained vertigo and less prominent cochlear symptoms. Inner-ear barotrauma follows ear pain or difficulty clearing during descent and brings hearing loss, roaring tinnitus, and profound or persistent vertigo; although it usually accompanies middle-ear barotrauma, it can occur without it, so the absence of ear pain or clearing difficulty does not exclude it. Alternobaric vertigo arises from unequal middle-ear pressures during ascent or descent. The sources differ on its duration: a 2022 review's differential table describes it as always transient, lasting less than 1 minute; the textbook as usually transient and resolving shortly after surfacing; and an otologic review as possibly persisting for 1 to 2 hours after ascent before disappearing without therapy. Duration alone is therefore not a reliable way to exclude it, although prolonged vertigo should prompt a search for another cause. [@doi-10-1177-1941738116631524] [@tintinalli-ch214-fullbook] [@web-e8c171eec612] These are field clues from reviews and a textbook, not a validated rule.

Pulmonary barotrauma usually follows a rapid or uncontrolled ascent and presents with dyspnea, chest pain, or subcutaneous air. A textbook advises that any neurologic symptom or sign in a diver with ascent-associated barotrauma should be considered to be secondary to arterial gas embolism, which can accompany the pulmonary air leak, so chest findings do not exclude embolism. Immersion pulmonary edema instead produces dyspnea, chest discomfort, and pink frothy secretions at depth, and chest symptoms that begin at depth are unlikely to be arterial gas embolism. [@tintinalli-ch214-fullbook] A 2022 review's differential-diagnosis table lists cardiopulmonary DCS as beginning within 30 minutes after surfacing, after provocative dives such as those deeper than 25 m, with rapid ascent, or with omitted decompression, whereas immersion pulmonary edema often begins before ascent and may occur on dives that would not cause DCS. [@web-e8c171eec612] These are clues, not an exclusion rule, and pulmonary barotrauma can coexist with arterial gas embolism.

Drowning can both mimic and accompany a diving accident. A 2022 review's differential table points to a history of panic or water aspiration during the dive or at the surface [@web-e8c171eec612]; the guideline notes that diving accidents can result in drowning accidents, which then need their own treatment [@doi-10-3205-000315]; and a textbook warns that true diving accidents can be misattributed to drowning, a common final pathway of submersion [@tintinalli-ch214-fullbook]. A drowning presentation therefore does not exclude DCS or AGE. Hypothermia is also listed among the mimics, but the sources reviewed here describe no findings that distinguish it from DCS or AGE. [@doi-10-3205-000315]

## Management

### Immediate field care

The ABCDE, resuscitation, and tension-pneumothorax priorities described under Field Assessment precede the disease-specific measures below. [@doi-10-3205-000315]

Immediate oxygen is the defining disease-specific intervention. A suspected casualty shall breathe 100% oxygen, or the breathing gas with the highest available oxygen content, regardless of the gas used during the dive. Oxygen-resource conservation is secondary to delivering the highest available concentration. [@doi-10-3205-000315]

For a spontaneously breathing casualty, use a system that delivers the highest available inspired oxygen concentration. If no better system is available, a non-rebreathing reservoir mask should receive constant flow at 15–25 l/min. If independent breathing is inadequate and no better system is available, assisted or controlled ventilation with a reservoir-equipped bag-valve mask should receive at least 15 l/min. Continue 100% oxygen without pause until the HBOT chamber is reached; if supply is limited, give the highest available concentration even if transport must ultimately be completed breathing air. [@doi-10-3205-000315]

Oxygen acts here as disease-directed therapy, not merely correction of measured hypoxemia. The clinical role—immediate normobaric treatment followed, when indicated, by hyperbaric oxygen—is strongly endorsed by consensus. [@doi-10-3205-000315] [@pmid-40249721] The relative contributions of altered bubble behavior, inert-gas elimination, and tissue oxygenation have not been isolated in affected human divers by the evidence reviewed here.

For severe disease, immobilize the casualty and avoid unnecessary movement. A casualty with impaired consciousness is placed in the lateral recumbent position (strong consensus). Head-down positioning shall not be used. Protect the patient from cooling and overheating; active rewarming of a hypothermic diving-accident victim should not be performed because it can exacerbate symptoms. [@doi-10-3205-000315]

### Fluids and other drugs

A mildly symptomatic diver who can drink unaided should be encouraged to take 0.5–1 l fluids/h, preferably isotonic, non-carbonated beverages without alcohol. [@doi-10-3205-000315] Severe symptoms should receive 0.5–1 l intravenous fluids/h from medical personnel, preferably as a full electrolyte solution. [@doi-10-3205-000315]

These rates are adult rates; in children and adolescents, fluid dosage is age- and weight-adjusted. [@doi-10-3205-000315] The guideline attaches no duration, total volume or stopping criterion to these hourly rates; it specifies oral fluids for divers able to drink unaided, intravenous fluids from medical personnel for severe symptoms, and fluid balancing during HBOT and secondary transport. Nor does it name circumstances in which these fluids are unsafe; that silence is not evidence that there are none. [@doi-10-3205-000315] A 2022 review gives, for less severe cases, prompt infusion of 1 liter followed by maintenance hydration sufficient to result in normotension and a urine output exceeding 0.5 to 1 ml/kg/h, and prefers isotonic, non-glucose-containing crystalloids in severe cases with hemoconcentration and shock. [@web-e8c171eec612] The fluids are supportive replacement rather than recompression: in severe DCS, hemodynamic changes lead to hemoconcentration, which is why intravenous hydration matters. [@doi-10-1177-1941738116631524]

Apart from oxygen, no drug has clear scientific evidence of efficacy for treating diving accidents. Drugs used during advanced life support shall be given only for their usual indications. [@doi-10-3205-000315] An older Level 5 review proposed high-dose steroids and mannitol for neurologic edema; their efficacy in diving accidents has not been established, and the current guideline names no drug other than oxygen with clear evidence of efficacy. [@doi-10-1177-1941738116631524] [@doi-10-3205-000315] Animal studies likewise have not demonstrated benefit from induced hypocapnia in cerebral AGE. [@pmid-31683367] [@pmid-40249721]

### Specialist consultation and hyperbaric oxygen

Consult a physician trained in diving medicine promptly to decide whether HBOT is required and how urgently. [@doi-10-3205-000315] An untreated pneumothorax is an absolute contraindication to hyperbaric therapy, so a suspected pneumothorax is imaged and treated before recompression. [@tintinalli-ch214-fullbook] [@doi-10-3205-000315]

HBOT is always indicated for severe symptoms, and the initial treatment shall take place as soon as possible. It remains indicated in most cases despite delayed initiation. Delayed recompression, especially when the delay is longer than 6 h, increases the risk of irreversible damage. [@doi-10-3205-000315] Mild symptoms require HBOT if they do not resolve after 30 min breathing 100% oxygen or if they recur after initially resolving. [@doi-10-3205-000315]

The standard initial regimen is US Navy Treatment Table 6, or a modification of it, beginning at 280 kPa, irrespective of the breathing gas used during the accident. [@doi-10-3205-000315]

For chamber teams, the guideline specifies the following treatment-table decisions:

- Isolated marked tiredness, skin changes, local swelling, joint and limb pain, or mild subjective peripheral sensory disturbances without identifiable findings may be treated with a shortened table if they resolve completely within the first 10 min of hyperbaric oxygenation at 280 kPa and no additional symptoms are or were present. [@doi-10-3205-000315]
- If the patient is not almost symptom-free after 60 min, written as 3x 20 min, of oxygen breathing at 280 kPa, perform a first extension consisting of 20 min oxygen breathing followed by 5 min air breathing. [@doi-10-3205-000315]
- If the patient is not almost symptom-free after 80 min, written as 4x 20 min, of oxygen breathing at 280 kPa, perform a second extension consisting of 20 min oxygen breathing followed by 5 min air breathing before decompression to 190 kPa. [@doi-10-3205-000315]
- At 280 kPa, no more than two extensions of 25 min each are performed. [@doi-10-3205-000315]
- At 190 kPa, assess the response after 60 min, written as 3x 20 min, of oxygen breathing. [@doi-10-3205-000315]
- At 190 kPa, no more than two 75-min extensions are performed; each contains 3x 20 min oxygen breathing and 3x 5 min air breathing. [@doi-10-3205-000315]
- After a total of 240 min oxygen breathing at 190 kPa in the maximally prolonged initial treatment, decompress to ambient pressure according to US Navy Treatment Table 6. [@doi-10-3205-000315]

After initial HBOT, all patients should remain under observation for at least 24 h. If symptoms remain, a follow-up HBOT session should occur within 24 h. Follow-up HBOT is given at least 1x daily. The interval between HBOT treatments should be no more than 24 h. No more than two HBOT sessions should be given within 24 h. [@doi-10-3205-000315] After initial improvement, HBOT should be discontinued if several treatments yield no further symptom improvement over 3–5 days. [@doi-10-3205-000315]

Between HBOT sessions, supplemental oxygen is used for hypoxemia rather than to target elevated oxygen levels. [@doi-10-3205-000315]

### Mild-symptom pathway

Even if mild symptoms resolve within 30 min, continue 100% oxygen until a diving-medicine specialist can be consulted. If symptoms persist unchanged after 30 min of oxygen or recur, manage the casualty through the severe-symptom pathway. After mild symptoms resolve, observe the diver for 24 h. [@doi-10-3205-000315]

### In-water recompression

In-water recompression should not be performed as routine first aid. It is reserved for appropriately trained, experienced, staffed, and equipped professional teams when a chamber cannot be reached within a matter of hours during a life-threatening diving accident. [@doi-10-3205-000315]

### Children and adolescents

Treatment does not differ in principle from adult care: high-concentration oxygen and timely HBOT remain central. Fluid and drug dosage are age- and weight-adjusted, and care is planned in collaboration between a physician experienced in pediatric (intensive) care and the HBOT center (strong consensus). [@doi-10-3205-000315] The guideline gives no numeric pediatric fluid rate, so the adult rates of 0.5–1 l fluids/h are not a pediatric regimen.

## Evacuation Decision

Consult a physician trained in diving medicine promptly to determine whether HBOT is required and how urgently. [@doi-10-3205-000315] Severe symptoms require HBOT as rapidly as possible, and HBOT remains indicated in most cases even when initiation is delayed. [@doi-10-3205-000315] Mild symptoms that fail to resolve after 30 min of 100% oxygen or that recur also meet the indication for HBOT. [@doi-10-3205-000315]

Use the fastest and gentlest available transport, considering total transport time rather than preferring one vehicle categorically. Minimize unnecessary reduction in ambient pressure: helicopters should use the lowest safe flying altitude, and ground routes over mountain passes introduce an additional pressure drop. [@doi-10-3205-000315]

The destination should be the nearest suitable accessible emergency department, preferably near a qualifying hyperbaric chamber. [@doi-10-3205-000315]

After initial HBOT, normal aircraft cabin pressure is not an absolute contraindication to secondary transport. The decision is individualized according to the prior disease course and severity of residual symptoms, because no uniform international interval, treatment-count, or cabin-pressure rule exists. [@doi-10-3205-000315]

## Prevention

Divers should obtain dive-appropriate training, use conservative dive planning, maintain rescue skills, and maintain general physical fitness. Before each dive, the diver should assess whether current health factors compromise safety. [@doi-10-3205-000315]

Controlled ascent rates with planned decompression stops reduce risk, although severe disease can occur despite adherence to decompression tables. This conclusion comes from a Level 5 clinical review rather than comparative trial evidence. [@doi-10-1177-1941738116631524]

Post-dive heavy exertion and short intervals before flying can increase bubble release and circulation and should be considered in risk reduction. [@doi-10-3205-000315]

Multiday hyperbaric exposure probably produces an acclimatizing effect that protects against clinical DCS, but the magnitude, mechanism, and optimal procedure remain uncertain. A systematic review found inconsistent effects on venous gas embolism and insufficient evidence to support scheduling a preventive day off after a specified number of consecutive diving days. These observations do not establish a preventive acclimatization regimen. [@doi-10-22462-03-04-2021-3]

## Evidence Summary

The principal management recommendations come from the current AWMF S2k consensus guideline for diving accidents. Its major diagnostic, oxygen, positioning, and HBOT recommendations achieved strong consensus, but S2k development is consensus-based rather than a substitute for randomized comparative trials. [@doi-10-3205-000315]

Evidence-based reviews support treating diving-related AGE with first-aid oxygen followed by HBOT and emphasize that imaging may fail to reveal vascular gas. Their available abstracts do not provide detailed comparative treatment estimates. [@pmid-31683367] [@pmid-40249721]

The abstract of the prehospital consensus guideline identifies remote expert triage, evacuation, delayed recompression, and in-water recompression as topics addressed, but it does not reproduce the guideline’s individual statements. [@pmid-30028914]

Descriptive epidemiology, traditional type I/type II timing, and some mechanistic details come from a clinical review that identifies itself as Level 5. [@doi-10-1177-1941738116631524] The evidence for multiday acclimatization comes from a systematic review, but its findings are heterogeneous and do not define a usable protocol. [@doi-10-22462-03-04-2021-3]

## Controversies

The S2k mild-versus-severe classification differs from many international systems. It labels only unusual tiredness and itching without visible skin change as mild; manifestations sometimes described elsewhere as minor, including pain or visible skin change, enter its severe pathway. [@doi-10-3205-000315] A 2022 review, by contrast, counts musculoskeletal pain and cutaneous and constitutional symptoms as mild and describes a consensus that some mild cases can be treated with surface oxygen and fluids without recompression, particularly if evacuation for recompression is impractical or dangerous; it strongly recommends a neurologic examination before designating a case as mild and says such decisions should always involve a physician who specializes in diving medicine. [@web-e8c171eec612]

In-water recompression illustrates the tension between remote access and procedural risk. Routine use is recommended against, while a narrow exception remains for a professional team with appropriate training, experience, personnel, and equipment when chamber access is delayed by hours during a life-threatening event. [@doi-10-3205-000315]

Post-HBOT flying remains individualized because there is no uniform international recommendation for the interval, number of preceding treatments, or cabin pressure. [@doi-10-3205-000315]

Adjunctive pharmacotherapy is also unsettled. An older Level 5 review proposed steroids and mannitol, whereas the S2k guideline concludes that no drug apart from oxygen has clear scientific evidence of efficacy for the diving accident itself. [@doi-10-1177-1941738116631524] [@doi-10-3205-000315] A 2022 review cites a randomized trial in which adjunctive tenoxicam, an NSAID, reduced the number of recompressions needed in mainly mild DCS, and states that lidocaine may be considered in arterial gas embolism but is not a standard of care; a textbook notes that NSAIDs may also be helpful. [@web-e8c171eec612] [@tintinalli-ch214-fullbook]

## Knowledge Gaps

No randomized evidence establishes a treatment equivalent to HBOT for DCS or AGE. The clinical treatment pathway is strongly supported by expert consensus, but comparative evidence for alternatives is absent.

Why oxygen and recompression produce their full clinical effect remains incompletely partitioned in affected human divers. Bubble behavior, inert-gas elimination, restoration of tissue oxygenation, and limitation of secondary vascular injury form a coherent physiological model, but their individual contributions have not been isolated clinically.

There are no validated laboratory or imaging thresholds that independently confirm or exclude DCS or AGE. Ultrasound bubble grading correlates with postmortem bubble load in a rabbit DCS model, but it has not been validated for diagnosis, triage, treatment selection, or prognosis in human divers. [@doi-10-1177-10806032251320081]

The optimal multiday acclimatization procedure, magnitude of protection, and underlying mechanism remain insufficiently investigated. Evidence also does not establish benefit from a scheduled day off after a defined sequence of consecutive diving days. [@doi-10-22462-03-04-2021-3]

No diving-accident-specific rehabilitation program has been established. Rehabilitation is selected according to the type and extent of functional impairment and extrapolated from comparable impairments of other causes. [@doi-10-3205-000315]

The otologic distinctions above are field clues from narrative reviews and a textbook; the otology systematic review's individual recommendations and evidence grades were not available, so validated criteria separating inner-ear DCS from its otologic mimics are not established here. [@doi-10-28920-dhm47-2-97-109]

The evidence does not establish specific pregnancy or older-adult treatment modifications. Pediatric care follows the same principles, with age- and weight-adjusted fluid and drug dosing. [@doi-10-3205-000315]

## Field Mistakes to Avoid

- **Waiting for a definitive test.** Diagnosis is clinical, and complementary testing is not required to establish decompression illness. [@doi-10-3205-000315]
- **Using a negative image to exclude AGE.** Vascular gas is frequently not radiographically visible. [@pmid-31683367] [@pmid-40249721]
- **Calling pain, visible skin change, or neurological symptoms “mild.”** Under the current S2k pathway, only unusual tiredness and itching without visible skin change are mild. [@doi-10-3205-000315]
- **Stopping oxygen when symptoms improve.** Continue 100% oxygen pending specialist consultation in mild disease and without pause until the chamber is reached when HBOT transport is underway. [@doi-10-3205-000315]
- **Prioritizing oxygen conservation over concentration.** The highest available oxygen concentration takes priority, even when supply is limited. [@doi-10-3205-000315]
- **Using head-down positioning or unnecessary movement.** Head-down positioning is recommended against, and severely affected casualties should be immobilized. [@doi-10-3205-000315]
- **Actively rewarming a hypothermic diving-accident casualty.** Protect against cooling and overheating, but active rewarming can exacerbate diving-accident symptoms. [@doi-10-3205-000315]
- **Attempting routine in-water recompression.** Its exception requires a life-threatening event, delayed chamber access, and a properly trained and equipped professional team. [@doi-10-3205-000315]
- **Abandoning recompression because of delay.** Delayed treatment may still improve symptoms and remains indicated in most severe cases. [@doi-10-3205-000315]

## Board / Teaching Pearls

- DCS is gas coming out of solution; diving-related AGE is gas entering the arterial circulation after pulmonary overexpansion injury. Their pathways differ, but their initial treatment sequence converges. [@doi-10-3205-000315] [@pmid-40249721]
- A right-to-left shunt converts a venous-bubble problem into potential arterial embolization and is associated with neurologic, inner-ear, and cutaneous DCS. [@doi-10-3205-000315]
- The S2k definition of mild disease is intentionally narrow: unusual tiredness or itching without visible skin change—and nothing else. [@doi-10-3205-000315]
- Normal imaging does not rule out AGE. [@pmid-31683367] [@pmid-40249721]
- Oxygen begins immediately; HBOT follows rapidly for severe symptoms and for mild symptoms that persist after 30 min of 100% oxygen or recur. [@doi-10-3205-000315]
- Delayed recompression, especially when the delay is longer than 6 h, increases the risk of irreversible damage, but delayed initiation remains indicated in most severe cases. [@doi-10-3205-000315]
- Transport decisions must optimize both time and pressure: fastest and gentlest, with unnecessary ambient-pressure reduction minimized. [@doi-10-3205-000315]

## References

- **doi-10-3205-000315** — *S2k guideline for diving accidents*
- **pmid-40249721** — *Hyperbaric Treatment of Air or Gas Embolism: Current Recommendations*
- **pmid-31683367** — *Hyperbaric treatment of air or gas embolism: current recommendations*
- **doi-10-1177-1941738116631524** — *Otologic Hazards Related to Scuba Diving*
- **doi-10-28920-dhm47-2-97-109** — *Scuba diving and otology: a systematic review with recommendations on diagnosis, treatment and post-operative care*
- **doi-10-22462-03-04-2021-3** — *Acclimatization to diving: a systematic review*
- **pmid-30028914** — *Consensus guideline: Pre-hospital management of decompression illness: expert review of key principles and controversies*
- **doi-10-1177-10806032251320081** — *Establishment of Ultrasound Evaluation of Bubble Load in Rabbit Model with Decompression Sickness*
- **tintinalli-ch214-fullbook** — *Diving Disorders — Tintinalli's Emergency Medicine: A Comprehensive Study Guide, 9th ed., chapter 214*
- **web-e8c171eec612** — *Decompression Sickness and Arterial Gas Embolism*
