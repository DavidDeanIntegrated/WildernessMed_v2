---
id: marine-seafood-tox
title: Seafood Toxidromes — Ciguatera, Scombroid, and Shellfish Poisoning
domain: marine
created: '2026-12-10'
last_updated: '2026-12-12'
evidence_through: '2026-12-10'
status: draft
sources:
- cdc-yellow-book-marine-toxins
- cdc-marine-clinical-testing
- fda-seafood-reporting
- wms-anaphylaxis-2022-full
- pmid-11914401-abstract
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Meal history
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Record the seafood, source, co-diners and symptom sequence. Rapid flushing
        after shared fish suggests scombroid.
      claim_ids:
      - M01
      source_ids:
      - cdc-yellow-book-marine-toxins
      - fda-seafood-reporting
      display_source_ids: []
    immediate_actions: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E02
    label: Suspected anaphylaxis
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: After a known or highly probable allergen, acute hives with persistent
        vomiting can signal anaphylaxis. Acute hypotension or respiratory compromise
        may be the sole finding.
      claim_ids:
      - M17
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    immediate_actions:
    - text: Give intramuscular (IM) epinephrine immediately for suspected anaphylaxis.
        Antihistamines must never delay it.
      claim_ids:
      - M03
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    - text: Use 1 mg/mL epinephrine IM, preferably in the anterolateral thigh. US
        adults receive 0.3–0.5 mg, children 0.01 mg/kg up to the adult dose. Repeat
        IM every 5–15 minutes for inadequate response.
      claim_ids:
      - M18
      - N08
      - N09
      - N10
      - N11
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: WMS generally advises evacuation after treated anaphylaxis, even after
        recovery. Individualize transport. Ideally observe where recurrence and cardiorespiratory
        deterioration can be treated.
      claim_ids:
      - M19
      source_ids:
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E03
    label: Stable scombroid
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: An H1 antihistamine usually relieves symptoms in stable scombroid.
      claim_ids:
      - M04
      source_ids:
      - cdc-yellow-book-marine-toxins
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Respiratory compromise, hypotension or malignant arrhythmia can require
        hospitalization even if flushing improves.
      claim_ids:
      - M41
      - M04
      source_ids:
      - cdc-yellow-book-marine-toxins
      display_source_ids: []
  - id: E04
    label: Reef fish and sensory symptoms
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Gastroenteritis with paresthesia after reef fish suggests ciguatera. Cold
        allodynia or temperature reversal may be absent.
      claim_ids:
      - M05
      source_ids:
      - cdc-yellow-book-marine-toxins
      display_source_ids: []
    immediate_actions:
    - text: Replace substantial gastrointestinal losses with IV fluid and electrolytes
        in ciguatera. Symptomatic bradycardia may require atropine.
      claim_ids:
      - M06
      source_ids:
      - cdc-yellow-book-marine-toxins
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E05
    label: Field triage after seafood
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions: []
    medications: []
    evacuation_criteria:
    - text: Evacuate urgently for dysphagia, progressive weakness, respiratory distress,
        hypotension, dangerous arrhythmia, seizure or declining consciousness. Assist
        ventilation if breathing is inadequate.
      claim_ids:
      - M02
      - M34
      - M20
      - M33
      - M37
      source_ids:
      - cdc-yellow-book-marine-toxins
      - fda-seafood-reporting
      - wms-anaphylaxis-2022-full
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E06
    label: Shellfish and pufferfish disposition
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: After shellfish, tingling can precede paralysis. Recheck swallowing, strength
        and breathing. Favor early transfer if monitoring or ventilation is unreliable.
        Seek advice en route if reachable.
      claim_ids:
      - M32
      - M34
      source_ids:
      - cdc-yellow-book-marine-toxins
      - fda-seafood-reporting
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Suspect pufferfish poisoning even with oral tingling alone after fugu.
        Admit all suspected cases for hospital observation and moderate or severe
        cases to intensive care.
      claim_ids:
      - M20
      source_ids:
      - cdc-yellow-book-marine-toxins
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
---

## 30-Second Field Summary

**Meal history.** Record the seafood, source, co-diners and symptom sequence. Rapid flushing after shared fish suggests scombroid. [@cdc-yellow-book-marine-toxins] [@fda-seafood-reporting]

**Suspected anaphylaxis.** After a known or highly probable allergen, acute hives with persistent vomiting can signal anaphylaxis. Acute hypotension or respiratory compromise may be the sole finding. [@wms-anaphylaxis-2022-full] Give intramuscular (IM) epinephrine immediately for suspected anaphylaxis. Antihistamines must never delay it. [@wms-anaphylaxis-2022-full] Use 1 mg/mL epinephrine IM, preferably in the anterolateral thigh. US adults receive 0.3–0.5 mg, children 0.01 mg/kg up to the adult dose. Repeat IM every 5–15 minutes for inadequate response. [@wms-anaphylaxis-2022-full] WMS generally advises evacuation after treated anaphylaxis, even after recovery. Individualize transport. Ideally observe where recurrence and cardiorespiratory deterioration can be treated. [@wms-anaphylaxis-2022-full]

**Stable scombroid.** An H1 antihistamine usually relieves symptoms in stable scombroid. [@cdc-yellow-book-marine-toxins] Respiratory compromise, hypotension or malignant arrhythmia can require hospitalization even if flushing improves. [@cdc-yellow-book-marine-toxins]

**Reef fish and sensory symptoms.** Gastroenteritis with paresthesia after reef fish suggests ciguatera. Cold allodynia or temperature reversal may be absent. [@cdc-yellow-book-marine-toxins] Replace substantial gastrointestinal losses with IV fluid and electrolytes in ciguatera. Symptomatic bradycardia may require atropine. [@cdc-yellow-book-marine-toxins]

**Field triage after seafood.** Evacuate urgently for dysphagia, progressive weakness, respiratory distress, hypotension, dangerous arrhythmia, seizure or declining consciousness. Assist ventilation if breathing is inadequate. [@cdc-yellow-book-marine-toxins] [@fda-seafood-reporting] [@wms-anaphylaxis-2022-full]

**Shellfish and pufferfish disposition.** After shellfish, tingling can precede paralysis. Recheck swallowing, strength and breathing. Favor early transfer if monitoring or ventilation is unreliable. Seek advice en route if reachable. [@cdc-yellow-book-marine-toxins] [@fda-seafood-reporting] Suspect pufferfish poisoning even with oral tingling alone after fugu. Admit all suspected cases for hospital observation and moderate or severe cases to intensive care. [@cdc-yellow-book-marine-toxins]

## The patient and the meal

Consider two patients at a boat supper. After eating tuna, both diners flush. One has itching and a headache. The other has a known fish allergy, develops generalized hives and keeps vomiting. They may have shared an exposure and still need different treatment. Examine each patient as soon as symptoms are reported. Assess the airway, respiratory effort and circulation while someone else records the species or menu description, harvest or purchase site, storage history, meal time, first symptom and which diners ate each dish. Ask which symptoms came next and whether the patient has food allergy, asthma or cardiovascular disease. [@cdc-yellow-book-marine-toxins] [@wms-anaphylaxis-2022-full] [@fda-seafood-reporting]

Listen to the patient speak. A hoarse voice with laryngeal swelling after a likely allergen raises concern for anaphylaxis. A voice that weakens as lip tingling spreads after clams can herald loss of bulbar and respiratory muscle function. Either patient may need help breathing. Give IM epinephrine when anaphylaxis is suspected. Prepare to assist ventilation when weakness advances. When the picture is still evolving, these preparations can proceed together. [@wms-anaphylaxis-2022-full] [@cdc-yellow-book-marine-toxins]

The authors’ field triage approach is to activate rescue while stabilizing patients with bulbar, respiratory, circulatory or severe neurologic signs. Ask who can assist ventilation during the journey, how long that assistance can be sustained and where definitive respiratory support is available. Compare the time to effective care by each safe route. If the crew can sustain ventilation and a direct trip to the receiving hospital is fastest, go directly. A rendezvous or a stop at a nearer facility for stabilization and onward transfer can help when it brings needed support sooner. Recheck voice, swallowing, limb strength, alertness, breathing, pulse and blood pressure during transport. Report the trend and the time of ingestion at handoff. [@cdc-yellow-book-marine-toxins] [@wms-anaphylaxis-2022-full]

## Scombroid and the immediate allergy decision

Tuna, mackerel and mahi-mahi have histidine-rich flesh. Bacteria can convert it to histamine and other scombrotoxins before inadequately chilled fish reach the galley. The fish usually look, smell and taste normal, although an affected portion sometimes tastes sharp or peppery. Sunburn-like flushing, itching, headache, palpitations, cramps and diarrhea soon after the meal fit scombroid, especially in a cluster. Scombroid usually begins 10–60 minutes after ingestion. The first symptoms of ciguatera usually appear in 3–6 hours but can be delayed up to 30 hours. [@cdc-yellow-book-marine-toxins] One unaffected companion cannot exclude poisoning, and a second patient with flushing cannot exclude anaphylaxis in the first. [@cdc-yellow-book-marine-toxins] [@wms-anaphylaxis-2022-full]

**Recognizing anaphylaxis.** The Wilderness Medical Society (WMS) describes the World Allergy Organization criteria in the setting of a known or highly probable allergen. Sudden skin or mucosal involvement accompanied by respiratory compromise, hypotension or persistent gastrointestinal symptoms fits the syndrome. Acute respiratory compromise, including severe bronchospasm or laryngeal involvement, or acute hypotension can also identify anaphylaxis without skin findings. In the boat example, give the diner with hives and persistent vomiting IM epinephrine now even if blood pressure and breathing are normal. A diner already wheezing from anaphylaxis at first examination also needs immediate treatment. Do not induce vomiting to remove a food allergen. If cooking is still putting the food allergen into the air, stop cooking that food and move the patient away when feasible. [@wms-anaphylaxis-2022-full] If someone is steaming shellfish, a second rescuer can shut off the heat while the first gives IM epinephrine. [@wms-anaphylaxis-2022-full]

**Delivering epinephrine.** Use 1 mg/mL epinephrine IM, preferably in the anterolateral thigh. US adults receive 0.3–0.5 mg, children 0.01 mg/kg up to the adult dose. Repeat IM every 5–15 minutes for inadequate response. [@wms-anaphylaxis-2022-full] The deltoid is an acceptable IM site if the thigh is inaccessible. Use an appropriate autoinjector or, with the training and supplies to measure the dose accurately, a syringe. Stabilize a young child's leg during injection. Check the strength on the ampule before drawing up an IM dose. WMS accepts a 0.15 mg epinephrine autoinjector for children weighing 7.5–25 kg. It describes no cumulative IM maximum for children or adults treated for anaphylaxis. [@wms-anaphylaxis-2022-full] For a child outside the 7.5–25 kg range, use the appropriate device instructions or a trained provider’s measured weight-based IM dose. A poor response calls for additional rescue resources as IM dosing continues.

Older patients with cardiac disease and young children with narrow airways may tolerate the reaction poorly. There is no absolute contraindication to epinephrine for anaphylaxis. IV administration adds risk and generally requires advanced expertise and monitoring. [@wms-anaphylaxis-2022-full]

**After the first dose.** Reassess breathing, blood pressure, pulse, alertness and response to epinephrine. For refractory anaphylaxis, give oxygen for hypoxia when available. For hypotension after epinephrine, IV crystalloid may be given with additional IM epinephrine. Persistent shock or hypoxia requires critical care. [@wms-anaphylaxis-2022-full] WMS allows an inhaled beta agonist for wheezing, especially with asthma. For patients with asthma and anaphylaxis affecting breathing, WMS recommends corticosteroids as an adjunct. [@wms-anaphylaxis-2022-full] Use the applicable anaphylaxis or asthma protocol after the first IM dose. Steroid benefit in anaphylaxis overall is uncertain and onset takes hours. Neither adjunct should delay repeat IM epinephrine for an inadequate response, respiratory support or evacuation. Prepare litter transport for ongoing cardiovascular or respiratory symptoms. Recumbency may help with hypotension, while a breathless patient may need a more upright position to tolerate transport. When shock persists despite repeated IM treatment and fluids, the critical-care team can consider IV epinephrine or another vasopressor with hemodynamic monitoring. If anaphylaxis recurs hours after initial recovery, WMS supports giving IM epinephrine again. Antihistamines can relieve hives and itching but cannot reverse upper-airway edema or shock. [@wms-anaphylaxis-2022-full]

For the companion with typical flushing, itching and headache, an H1 antihistamine usually helps if the working diagnosis is scombroid. For a child, select an age-appropriate H1 agent and use a pediatric reference for the selected H1 product and formulation, or ask the receiving clinician or pharmacist to select the dose. H2 antihistamines may also provide some relief in scombroid poisoning. [@cdc-yellow-book-marine-toxins] Untreated scombroid symptoms usually resolve within 12 hours but can last up to 48 hours. [@cdc-yellow-book-marine-toxins] Recheck breathing, pressure and rhythm. The patient whose rash fades but whose wheeze or hypotension persists needs urgent transport. For mild, improving illness the field clinician can weigh continued observation against access to reassessment and transport. Neither the duration of flushing nor its response to treatment establishes a camp discharge time. [@cdc-yellow-book-marine-toxins]

## Ciguatera after reef fish

Ciguatoxins and maitotoxin can accumulate along reef food chains. Large predatory fish pose particular risk, but herbivorous and omnivorous reef fish can also carry toxin. [@cdc-yellow-book-marine-toxins] A history of grouper or snapper caught near a tropical reef can be relevant even if the patient presents far inland after travel or eats imported fish. Ask about painful or apparently loose teeth, burning or itching skin and what happens on touching cold water. A patient who says cold water burns or feels hot may have cold allodynia or temperature reversal. Either complaint links the sensory illness to the meal, but both can be absent. CDC’s table gives 1–6 hours for gastrointestinal symptoms of ciguatera and a possible delay of up to 96 hours for neurologic symptoms. [@cdc-yellow-book-marine-toxins] A patient can therefore develop neurologic symptoms well after the initial diarrhea has stopped. Bradycardia, heart block and hypotension can accompany the neurologic illness. Neurologic symptoms often last days to weeks and occasionally months or years. [@cdc-yellow-book-marine-toxins]

**Treat the losses and assess perfusion.** A traveler with repeated vomiting and diarrhea, postural faintness and a falling pressure needs IV volume and electrolyte replacement and transfer to care that can monitor blood pressure and rhythm. In ciguatera with orthostatic hypotension, CDC describes a response to IV fluid and alpha-adrenergic agonists. A slow pulse associated with presyncope or hypotension may warrant atropine. The same pulse in a well-perfused, asymptomatic patient calls for reassessment of rhythm and symptoms. CDC allows consideration of activated charcoal when the patient is not vomiting. In field practice, withhold oral charcoal from a patient who cannot swallow safely or protect the airway and prioritize airway support. [@cdc-yellow-book-marine-toxins]

If the patient is well perfused, has mild sensory symptoms and can drink, follow gastrointestinal losses, fluid intake, pulse and pressure. As a field decision, persistent vomiting, new weakness, presyncope or an unreliable route back to care favors transfer. With no IV capability and falling pressure, start emergency transport. Request a resuscitation-capable intercept if it can bring help sooner without delaying care. [@cdc-yellow-book-marine-toxins]

**Mannitol and neurologic symptoms.** There is no specific antidote to ciguatoxin or maitotoxin. Uncontrolled studies reported less severe and shorter-lived neurologic symptoms with IV mannitol, particularly when given within 48 hours of symptom onset. [@cdc-yellow-book-marine-toxins] In the Rarotonga randomized trial, single-dose IV mannitol showed no advantage over normal saline at 24 hours and caused more pain or discomfort along the infusion vein. [@pmid-11914401-abstract] The trial patients chiefly had a sensory neuropathy. Both groups improved, and the investigators concluded that the result did not support single-dose mannitol as standard treatment. The saline arm does not establish a specific neurologic benefit from saline. If IV mannitol is considered for ciguatera, CDC restricts its use to hemodynamically stable, well-hydrated patients. [@cdc-yellow-book-marine-toxins] A patient with ongoing losses and hypotension needs resuscitation even if seen early. For a stable, well-hydrated patient seen just as early, any added neurologic benefit remains uncertain. Continue symptomatic care. The treating clinician, with medical toxicology input when available, can weigh mannitol in that individual without treating the reported interval as a deadline. [@pmid-11914401-abstract] [@cdc-yellow-book-marine-toxins]

## Shellfish and rapidly evolving weakness

**Paralytic shellfish poisoning.** Saxitoxins in clams or mussels can cause paralytic shellfish poisoning. Tingling around the mouth or in the limbs can precede ataxia, dysphagia, flaccid paralysis and respiratory failure. [@cdc-yellow-book-marine-toxins] In paralytic shellfish poisoning, tingling typically starts 30–60 minutes after ingestion. CDC’s table gives a broader typical onset of 30 minutes to 4 hours. [@cdc-yellow-book-marine-toxins] Vomiting and diarrhea may accompany the sensory symptoms. Severe paralytic shellfish poisoning may require mechanical ventilation. [@cdc-yellow-book-marine-toxins] CDC notes that mortality can be particularly high in children. A child who is having difficulty speaking or swallowing after clams needs a team prepared to support ventilation now, even with normal blood pressure. During a prolonged carry, assign the best-trained available team member to watch breathing, secretion handling, chest movement and alertness. A companion can watch and report changes even if no clinician is present. Make the handoff explicit when carriers rotate. If breathing becomes inadequate, assist with the equipment and trained personnel available, including bag-mask ventilation while arranging definitive respiratory support. Oxygen alone cannot move air for a paralyzed patient. [@cdc-yellow-book-marine-toxins] [@fda-seafood-reporting]

Isolated lip tingling early after mussels poses a harder decision. Stay with the patient, reassess for spread and arrange access to ventilatory support. Ask medical control or a poison center for advice if reachable. The field clinician, if present, assesses whether reliable observation with rapid rescue is feasible. Without that capability, the team should favor early transfer. If the radio fails, act on the patient’s condition and the rescue options at hand. Do not wait for contact to start transfer. Long transit, lack of a trained observer or no means to ventilate favors early transfer. If the voice weakens, swallowing becomes difficult or weakness progresses, begin emergency transfer and mobilize ventilatory support immediately. Assist inadequate breathing within training while arranging the fastest safe access to additional help. No validated observation time for isolated paresthesia is given in the CDC guidance. [@cdc-yellow-book-marine-toxins] [@fda-seafood-reporting]

**Azaspiracid shellfish poisoning.** Severe abdominal pain, nausea, vomiting and diarrhea can begin within hours of eating contaminated bivalves and last for days. FDA describes a self-limited illness. [@fda-seafood-reporting] Ask where the shellfish were harvested. CDC advises considering testing in a patient with compatible gastrointestinal or generalized symptoms after bivalves from Europe or Japan. A laboratory can look for toxin in the implicated shellfish. [@cdc-marine-clinical-testing]

**Amnesic shellfish poisoning.** Domoic acid can cause amnesic shellfish poisoning. Gastrointestinal illness usually begins within 24 hours of the meal. Confusion and short-term memory loss can follow within 48 hours of ingestion. [@cdc-yellow-book-marine-toxins] [@fda-seafood-reporting] A patient who is no longer vomiting but repeatedly asks where the boat is going may be showing an inability to form new memories. Some survivors have lasting memory deficits. Severe illness can cause hypotension, arrhythmias, coma and death. In suspected amnesic shellfish poisoning, promptly assess new memory loss. A seizure or declining consciousness warrants emergency transport with airway support available, even if blood pressure and breathing are preserved. [@cdc-yellow-book-marine-toxins] [@fda-seafood-reporting]

**Diarrhetic and neurotoxic illness.** Diarrhetic shellfish poisoning from okadaic acid usually causes cramping, vomiting or diarrhea within 2 hours of ingestion and resolves in 2–3 days. [@cdc-yellow-book-marine-toxins] Assess hydration and the ability to replace losses. In field practice, encourage oral fluids in an alert patient who can swallow and retain them. When losses outstrip intake or perfusion worsens, arrange parenteral fluid support and transport. Severe dehydration is a particular risk for patients with limited reserves. Viral and bacterial gastroenteritis can look similar. New bulbar weakness or confusion changes the differential and the urgency. [@cdc-yellow-book-marine-toxins] [@fda-seafood-reporting]

Brevetoxins can cause neurotoxic shellfish poisoning with gastroenteritis and neurologic symptoms 30 minutes to 3 hours after ingestion. [@cdc-yellow-book-marine-toxins] Ask about lip or tongue numbness, dizziness and muscle aches. A shore worker with bronchospasm during a red tide may have inhaled brevetoxins in sea spray without eating shellfish. People with asthma can have more severe and prolonged respiratory effects. A diner can have both ingestion and inhalation exposures. Assess respiratory distress promptly under either history. [@cdc-yellow-book-marine-toxins] [@fda-seafood-reporting]

**Pufferfish poisoning.** Tetrodotoxin in pufferfish can cause lip or tongue numbness followed by ascending paralysis, arrhythmia, respiratory failure or circulatory collapse. [@cdc-yellow-book-marine-toxins] Pufferfish symptoms may begin within 10 minutes or be delayed beyond 4 hours after ingestion. [@cdc-yellow-book-marine-toxins] FDA also describes pufferfish that accumulate saxitoxins in some waters. Confirmation of the species or toxin is unnecessary for the admission decision. Suspect pufferfish poisoning even with oral tingling alone after fugu. Admit all suspected cases for hospital observation and moderate or severe cases to intensive care. [@cdc-yellow-book-marine-toxins] A diner who can still speak clearly after fugu can deteriorate en route. If strength and ventilatory effort decline, assist breathing and alert the receiving ICU. IV fluids, vasopressors, intubation and respiratory support may be necessary, and bradycardia may respond to atropine. There is no specific antidote. CDC lists activated charcoal and gastric lavage as possibilities to limit absorption. With evolving paralysis, support the airway and ventilation first and leave the decontamination decision to a clinician able to protect the airway. Seek toxicology input when available. [@cdc-yellow-book-marine-toxins] [@fda-seafood-reporting]

## Diagnosis, disposition and public health

**Observation after anaphylaxis.** A diner who looks well after epinephrine still needs a plan for recurrence. WMS generally recommends evacuation after treatment of anaphylaxis. Severity, response, comorbidities, available epinephrine, responder skills, terrain, weather and distance influence whether, when and how to evacuate. Arrange observation ideally where staff can give more epinephrine and manage respiratory or circulatory deterioration. If weather delays retrieval, observe with the most capable team available, request resupply or an intercept as needed, and reassess the evacuation plan with medical control if reachable. Biphasic illness can recur without another exposure. [@wms-anaphylaxis-2022-full]

After successful treatment of anaphylaxis, 1 hour of medical-center observation may suffice for a nonsevere reaction with a prompt response and low risk of a biphasic reaction. [@wms-anaphylaxis-2022-full] More severe reactions, significant comorbidity or a need for repeated epinephrine may warrant at least 6 hours of observation. For cardiovascular compromise with hypotension, 12–24 hours may be beneficial. [@wms-anaphylaxis-2022-full] These are conditional options for monitored care. The clinician responsible for observation also considers delayed initial epinephrine, a history of anaphylaxis and other recurrence risks. An hour of waiting for the boat does not establish readiness for discharge. Before discharge from a medical center after anaphylaxis, WMS advises an epinephrine prescription and follow-up for allergy testing and consideration of immunotherapy. [@wms-anaphylaxis-2022-full]

**Testing.** Ciguatera is a clinical diagnosis based on the illness and fish exposure. A fish assay can support the exposure history. Routine patient blood tests may show fluid loss or muscle injury. [@cdc-marine-clinical-testing] [@cdc-yellow-book-marine-toxins] In a patient with compatible symptoms after tropical reef fish, there is no readily available confirmatory patient test. Specialized laboratories can test for some shellfish toxins when the exposure and syndrome fit. After temperate-water bivalves, urine can be tested for domoic acid in amnesic illness or for brevetoxin *metabolites* in neurotoxic illness. For diarrhetic illness after bivalves, assays are available for shellfish, with no corresponding human-sample test. [@cdc-marine-clinical-testing]

**Suspected paralytic shellfish poisoning.** Ask where the seafood was harvested, even for an inland meal. If it came from a temperate area and gastrointestinal, cardiovascular, neurologic or respiratory findings fit paralytic shellfish poisoning, consider testing for saxitoxins or tetrodotoxin. For saxitoxins the laboratory can use urine or whole blood. For tetrodotoxin it can use urine or blood. Coordinate specimen choice with public health and the testing laboratory. Do not wait for either assay to treat or transport the patient. [@cdc-marine-clinical-testing] [@cdc-yellow-book-marine-toxins]

**US reporting and meal remnants.** In the US, report suspected harmful algal bloom illness to the local or state health department. Report seafood natural-toxin and scombrotoxin illnesses through the applicable FDA route even when no food remains. [@fda-seafood-reporting] [@cdc-marine-clinical-testing] Report raw bivalve molluscan shellfish incidents under the National Shellfish Sanitation Program (NSSP) to ShellfishEpi@fda.hhs.gov or through FDA Human Foods Program assistance. This includes raw bivalves shucked or in shell, frozen or unfrozen, including those that have undergone validated post-harvest processing. Scallops in any form are covered except a final product consisting only of the adductor muscle, attached or unattached to the shell. For other natural-toxin or scombrotoxin seafood illnesses, including shellfish processed beyond NSSP activities, report to FDA’s Division of Seafood Safety at Seafood.Illness@fda.hhs.gov. Include species if known, where illness occurred, number ill, how the seafood was obtained, purchase site and address if applicable, and whether any remnant exists and in what condition. A cluster after tuna still merits a report when the entire meal was eaten. [@fda-seafood-reporting]

If implicated seafood remains after suspected harmful algal bloom illness, contact FDA about toxin testing. The clinician or health department coordinates submission of eligible meal remnants with FDA. [@cdc-marine-clinical-testing] [@fda-seafood-reporting] For FDA’s fish-remnant program, prevent further consumption and freeze the edible leftover from the exact fish involved immediately, raw or cooked. Keep it frozen until retrieval. [@fda-seafood-reporting] If a freezer is unavailable, secure the remnant, describe its actual condition and ask the receiving authority promptly about collection. For a raw-oyster incident, stop further consumption and seek handling instructions through the shellfish program. [@fda-seafood-reporting]

## Prevention and recovery

CDC advises travelers to avoid reef fish, particularly those over 5 pounds. Avoid the head, intestines, liver and roe, and never eat high-risk species such as barracuda or moray eel. [@cdc-yellow-book-marine-toxins] For an expedition cook, a small snapper or a reef fish outside the named examples still falls under the reef-fish advice. Ciguatera toxins do not alter the taste or smell, and cooking and freezing do not destroy them. As soon as histamine-prone fish are caught, ice or refrigerate them below 3.3°C or freeze them. Cooking or freezing cannot remove histamine that has already formed. [@cdc-yellow-book-marine-toxins] Avoid potentially contaminated shellfish, particularly during and shortly after algal blooms. Cooking, freezing and smoking do not destroy marine shellfish toxins. [@cdc-yellow-book-marine-toxins] Respect harvest closures even when the shellfish look normal. CDC advises travelers to avoid potentially toxic pufferfish even in licensed restaurants with trained chefs. [@cdc-yellow-book-marine-toxins]

After recovery from ciguatera, CDC advises avoiding alcohol, caffeine, fish and nuts for at least six months because symptoms can recur. [@cdc-yellow-book-marine-toxins] Ask which residual symptoms matter to the traveler. For example, ask a diver with cold allodynia whether grasping equipment in cold water is painful. Whether symptoms limit a particular task and when to reassess it are decisions for the patient and treating clinician. CDC describes symptomatic options such as gabapentin or pregabalin for neuropathic symptoms and antihistamines for itch. CDC gives no fixed interval for return to cold-water work. New weakness, breathlessness, syncope or an abnormal rhythm deserves a fresh acute assessment even in someone familiar with recurrent sensory symptoms. [@cdc-yellow-book-marine-toxins]

## References

- **cdc-yellow-book-marine-toxins** — Food Poisoning from Marine Toxins (accessed 2026-12-10)
- **cdc-marine-clinical-testing** — Clinical Testing Guidance for Illnesses Caused by Saltwater Harmful Algal Blooms (accessed 2026-12-10)
- **fda-seafood-reporting** — How to Report Seafood-Related Toxin and Scombrotoxin Fish Poisoning Illnesses (accessed 2026-12-10)
- **wms-anaphylaxis-2022-full** — Wilderness Medical Society Clinical Practice Guidelines on Anaphylaxis
- **pmid-11914401-abstract** — Ciguatera fish poisoning: a double-blind randomized trial of mannitol therapy. (accessed 2026-12-10)
