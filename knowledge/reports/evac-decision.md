---
id: evac-decision
title: Evacuation Decision-Making and Criteria
domain: sar
created: '2026-09-22'
last_updated: '2026-09-29'
evidence_through: '2026-09-17'
status: published
sources:
- pmid-38710506
- doi-10-1177-10806032231223008
- doi-10-1016-j-wem-2021-09-001
- doi-10-1016-j-wem-2014-08-009
- web-f8bdcc4cadb6
- web-2acd401b8949
- web-6fe4bc2d1f15
- web-1f2feb648890
- doi-10-1080-10903127-2021-1967534
- doi-10-1186-s13049-020-00790-1
- doi-10-1002-14651858-cd009228-pub3
- faa-2015-ac-135-14b-chapters-6-and-8-occ-and-safety
- faa-2015-ac-135-14b-flat-light-whiteout-brownout
- doi-10-1177-10806032241249126
- ecfr-14-cfr-135-619-operations-control-centers
- ecfr-14-cfr-135-293-pilot-testing
related: []
verification:
  automated: true
  verdict: pass
  sha256: d5ad82a15ccf9aee771094e046fe654e4a3080e5c8beeb0319b5946f66c34eb8
  raw_verdict: pass
  raw_sha256: d5ad82a15ccf9aee771094e046fe654e4a3080e5c8beeb0319b5946f66c34eb8
  verified_on: '2026-09-29'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Air versus ground transport
    kind: principle
    immediate_actions:
    - text: Prefer ground EMS when it can provide the necessary level of care and
        timely transport to definitive care.
      claim_ids:
      - A2
      source_ids:
      - doi-10-1080-10903127-2021-1967534
      qualifier: Joint US air-medical position statement; for mountain multiple trauma
        see E02.
    evacuation_criteria:
    - text: Use air services for unavailable advanced care, faster time-sensitive
        definitive care, or extraction where access limits timely care.
      claim_ids:
      - A1
      source_ids:
      - doi-10-1080-10903127-2021-1967534
    warnings:
    - text: Do not routinely use air services solely to keep ground EMS in its primary
        service area.
      claim_ids:
      - A6
      source_ids:
      - doi-10-1080-10903127-2021-1967534
  - id: E02
    label: Mountain multiple trauma
    kind: syndrome
    immediate_actions:
    - text: Keep on-site treatment as short as possible while balancing it against
        rapid transfer to a trauma centre.
      claim_ids:
      - A9
      source_ids:
      - doi-10-1186-s13049-020-00790-1
    - text: Ground-based mountain rescue remains necessary in conditions that prevent
        helicopter flight, such as bad weather, darkness without night-vision goggles,
        and high altitude.
      claim_ids:
      - A10
      source_ids:
      - doi-10-1186-s13049-020-00790-1
    - text: During transport, continue monitoring and treatment without interruption
        and use a lightweight, stable stretcher.
      claim_ids:
      - A33
      - A34
      source_ids:
      - doi-10-1186-s13049-020-00790-1
    evacuation_criteria:
    - text: Transport a mountain patient with multiple trauma as rapidly as possible
        to a high-level trauma centre.
      claim_ids:
      - A8
      source_ids:
      - doi-10-1186-s13049-020-00790-1
    - text: Use helicopter transport for spinal injury or haemodynamic instability;
        transport traumatic brain injury by air if this saves time to definitive treatment.
      claim_ids:
      - A45
      source_ids:
      - doi-10-1186-s13049-020-00790-1
      qualifier: ICAR MedCom grades 1C and 1B respectively.
    warnings:
    - text: Balance the benefits of air rescue against its inherent risks.
      claim_ids:
      - A36
      source_ids:
      - doi-10-1186-s13049-020-00790-1
      qualifier: ICAR MedCom grade 1C; its narrative adds especially when flight conditions
        may be hazardous.
    - text: Consider critical pneumothorax expansion if helicopter evacuation requires
        substantial elevation gain.
      claim_ids:
      - A11
      source_ids:
      - doi-10-1186-s13049-020-00790-1
    - text: 'Be cautious with advanced airway management before hoist extrication:
        the airway may be dislodged or the patient hypoventilated.'
      claim_ids:
      - A30
      source_ids:
      - doi-10-1186-s13049-020-00790-1
    - text: Avoid moving the patient in a vertical position; it may cause hypotension,
        especially with significant haemorrhage.
      claim_ids:
      - A32
      source_ids:
      - doi-10-1186-s13049-020-00790-1
  - id: E04
    label: Air-transport safety
    kind: principle
    immediate_actions:
    - text: Balance identified risk and patient and crew safety against the anticipated
        patient medical benefit.
      claim_ids:
      - A3
      source_ids:
      - doi-10-1080-10903127-2021-1967534
    warnings:
    - text: Helicopter shopping and reverse helicopter shopping create significant
        safety risks and are discouraged.
      claim_ids:
      - A7
      source_ids:
      - doi-10-1080-10903127-2021-1967534
published: '2026-09-29'
---

## 30-Second Field Summary

- **Air versus ground transport:** Use air medical services when they accomplish at least one patient-centred goal: advanced or specialty care unavailable locally, expedited delivery to definitive care for a time-sensitive intervention, or extraction from a location that limits timely access to necessary care. Prefer ground EMS when it can provide the necessary level of care and timely transport to definitive care; for mountain multiple trauma, see the next item. [@doi-10-1080-10903127-2021-1967534]
- **Mountain multiple trauma:** Transport rapidly to a high-level trauma centre. Balance on-site treatment time against the need for rapid transfer, and keep it as short as possible. Use helicopter transport for spinal injury or haemodynamic instability (grade 1C), and air transport for traumatic brain injury if this saves time to definitive treatment (grade 1B), weighing the benefits of air rescue against its inherent risks (grade 1C). When conditions prevent helicopter flight, ground-based mountain rescue remains necessary. During transport, continue monitoring and treatment without interruption, be cautious with advanced airway management before hoist extrication, and avoid moving the patient in a vertical position. [@doi-10-1186-s13049-020-00790-1]
- **Air-transport safety:** Balance anticipated patient benefit against risk to both patient and crew. Helicopter shopping and reverse helicopter shopping create significant safety risks and are discouraged. [@doi-10-1080-10903127-2021-1967534]

## Why It Matters

An evacuation decision is not simply a judgment that a patient is sick enough to leave. It is a systems decision linking clinical need, access, transport capability, destination, operational risk, and the care that can be sustained during movement.

The central comparison is therefore not “helicopter versus no helicopter.” It is the expected patient benefit of each feasible pathway. Air medical services should achieve at least one patient-centred goal: bring unavailable advanced or specialty care to the patient, expedite access to a time-sensitive intervention, or extract the patient from a location that otherwise prevents timely access to necessary care. When ground EMS can provide the necessary level of care and timely transport to definitive care, ground transport is preferred. [@doi-10-1080-10903127-2021-1967534]

This distinction matters because the comparative outcome evidence does not justify treating helicopter transport as intrinsically superior. In adults with major trauma, the added benefit of helicopter EMS over ground EMS remains unclear; the evidence is heterogeneous, observational, and of very low certainty. [@doi-10-1002-14651858-cd009228-pub3]

## Epidemiology and Risk Factors

Evacuation demand arises at the intersection of illness or injury and impaired access to care. Mountain trauma illustrates the interaction: difficult terrain, adverse weather, poor visibility, limited personnel, and restricted transport options can delay both medical response and definitive care. These conditions may also limit what can safely be done on scene. [@doi-10-1186-s13049-020-00790-1]

Search and rescue systems are heterogeneous. In the United States, teams may operate through sheriff’s offices, fire departments, county agencies, regional governmental units, or nonprofit organisations working under delegated governmental authority. Their legal authority, clinical scope, relationship to EMS, and available transport assets consequently vary by jurisdiction. [@doi-10-1177-10806032241249126]

The same guideline found no consensus definition of a SAR organisation, but characterises one as an organised group with a jurisdictional authority agreement whose role is to locate people in need of assistance and then access, stabilise and evacuate them to a place of safety. That responsibility typically ends with delivery of the subject to a transporting agency, and most SAR organisations have a duty to respond established through a memorandum of understanding or other agreement with the authority having jurisdiction for SAR in their region. [@doi-10-1177-10806032241249126] The guideline also recommends that SAR medical protocols use those of the agencies receiving and transporting SAR patients to definitive care, with SAR-specific exceptions, because similar protocols and medication and equipment choices simplify handoffs and communication. [@doi-10-1177-10806032241249126]

Austere endurance events provide another example of access modifying risk: exercise-associated hyponatraemia may occur where medical care is unavailable and evacuation to definitive care is substantially delayed. Severe disease requires rapid recognition and appropriate treatment, but the available guideline abstract does not provide a current evacuation threshold. [@doi-10-1016-j-wem-2014-08-009]

## Pathophysiology

There is no single biological pathophysiology of evacuation. The useful causal model is operational.

A remote location delays access to definitive care. Delay increases the period during which the patient depends on limited personnel, equipment, monitoring, and treatment capability. Attempting to shorten that interval by air introduces hazards of its own. Those the cited guidance names include flight conditions that can prevent or endanger helicopter flight, the inherent risks of air rescue that must be balanced against its benefits, and risk to the crew as well as the patient; in mountain trauma they also include the transport-care hazards taught under Management (dislodgement of an artificial airway or hypoventilation during hoist extrication, and hypotension when the patient is moved in a vertical position) and the altitude effect described below. [@doi-10-1186-s13049-020-00790-1] [@doi-10-1080-10903127-2021-1967534] The clinician’s task is to compare these pathways rather than assume that the fastest apparent vehicle produces the fastest or safest definitive care.

The model has important limits. A helicopter can shorten transport, bring specialty capability, or cross inaccessible terrain, but the Cochrane review of helicopter EMS for adults with major trauma could not determine an accurate composite estimate of benefit, and its authors concluded that more research is required to determine what elements of helicopter transport improve survival. Whether faster transport, the training and composition of the crew, or procedures performed en route (some of which ground crews can also provide) accounts for any observed benefit therefore remains unresolved. [@doi-10-1002-14651858-cd009228-pub3]

Altitude change can also alter patient physiology during flight. In mountain trauma, a pneumothorax may expand critically when helicopter evacuation requires substantial elevation gain; the ICAR recommendation to consider this hazard is graded as strong with moderate-quality evidence. [@doi-10-1186-s13049-020-00790-1]

## Clinical Presentation

This chapter does not supply a universal symptom-based evacuation rule. The condition-specific recommendations presented here concern mountain multiple trauma.

For mountain patients with multiple trauma, rapid transport to a high-level trauma centre is recommended. [@doi-10-1186-s13049-020-00790-1]

Wilderness ophthalmology guidance is explicitly intended to help clinicians decide whether to treat or evacuate, but the 2024 guideline's abstract does not state complaint-specific criteria for immediate rather than delayed evacuation. [@doi-10-1177-10806032231223008] Likewise, the exercise-associated hyponatraemia guideline abstract available for this chapter does not provide a current evacuation threshold for use with or without field sodium measurement. [@doi-10-1016-j-wem-2014-08-009]

## Field Assessment

This chapter organises the operational assessment around four questions: whether to activate transport, which mode is appropriate, how urgently the patient must reach definitive care, and which destination can provide the necessary care. It does not prescribe a universal acceptable delay. One of the patient-centred goals for air medical services is expedited delivery to definitive care for a time-sensitive intervention, [@doi-10-1080-10903127-2021-1967534] and for mountain multiple trauma the recommendation is rapid transport, with on-site treatment balanced against transfer. [@doi-10-1186-s13049-020-00790-1] Timing for specific conditions is left to condition-specific guidance; a time-based evacuation scheme found among the sources is described under Knowledge Gaps.

**Activation.** Air medical activation should be linked to at least one patient-centred goal: unavailable advanced or specialty care, expedited delivery for a time-sensitive intervention, or extraction from a location that limits timely access to necessary care. Requests should be routed through central coordinating centres supported by EMS physicians and guided by locally defined indications and limitations. [@doi-10-1080-10903127-2021-1967534]

**Mode.** Ground EMS is preferred when it can provide the necessary level of care and timely transport to definitive care. Ground clinicians should be encouraged to cancel an air response that does not meet a patient-centred goal, and air clinicians should be empowered to redirect transport to ground EMS. [@doi-10-1080-10903127-2021-1967534]

**Timing.** In mountain multiple trauma, on-scene treatment must be balanced against rapid transfer and kept as short as possible. [@doi-10-1186-s13049-020-00790-1]

**Destination.** Mountain patients with multiple trauma should be transported rapidly to a high-level trauma centre. The same guideline supports helicopter transport to a distant high-level trauma centre while bypassing smaller local hospitals when that pathway is appropriate. [@doi-10-1186-s13049-020-00790-1]

Objective activation tools are system-specific rather than universal. An Indian Armed Forces aeromedical system used a modified early-warning physiologic score to support activation of a critical-care air-transport team, but that study does not establish a wilderness decision rule or a generally applicable transport threshold. [@web-6fe4bc2d1f15]

## Differential Diagnosis

The principal diagnostic problem is not distinguishing “needs evacuation” from “does not need evacuation” in the abstract. It is distinguishing among operationally different situations:

- a patient who needs locally unavailable clinical capability;
- a patient whose outcome may depend on faster access to a time-sensitive intervention;
- a patient who requires extraction because terrain or access prevents timely care;
- a patient for whom ground EMS can provide the necessary level of care and timely transport to definitive care;
- and a patient for whom the risks of air transport outweigh the expected medical benefit.

These categories derive from air-medical utilisation guidance, not from a validated universal score. [@doi-10-1080-10903127-2021-1967534]

Clinical diagnoses still govern disease-specific treatment and evacuation. This operational framework does not replace condition-specific guidance for trauma, environmental illness, ophthalmologic disease, tick-borne illness, or other wilderness syndromes.

## Management

Search and rescue organisations should have physician medical direction. The medical director should be trained in out-of-hospital medicine, licensed in the jurisdiction where the team operates, maintain operational-medicine knowledge, and be actively engaged in field operations and training directly or through qualified assistants. These are strong recommendations based on low-quality evidence. [@doi-10-1177-10806032241249126]

Medical directors should define minimum member training according to local law and the team’s environmental and operational setting, oversee ongoing SAR-specific medical training, and facilitate practice to the level permitted by each member’s education, certification, licensure, and credentialing. These recommendations are also strong but supported by low-quality evidence. [@doi-10-1177-10806032241249126]

Wilderness clinicians should work within defined scopes of practice, with operationally specific protocols approved by the local medical director and the appropriate EMS regulatory authority. Medical directors should build those protocols from local receiving and transporting EMS protocols, adding SAR- and environment-specific exceptions and exclusions. [@doi-10-1177-10806032241249126]

Teams should have clear mechanisms for real-time, two-way online medical control. They should also maintain documentation standards, clinical performance indicators, routine and special case review, and notification of the medical director after critical incidents. These are strong recommendations based on low-quality evidence. [@doi-10-1177-10806032241249126]

What care can continue during transport depends on the platform, crew, equipment, scope of practice, and environment. The transport-care recommendations this chapter presents concern multiple trauma in the mountains. For that population, ICAR MedCom states that continuous monitoring and uninterrupted treatment should be continued during transport, and recommends a lightweight, stable stretcher (grade 1C). [@doi-10-1186-s13049-020-00790-1]

Two cautions concern the interface between care and extrication. Be cautious with advanced airway management prior to extrication by hoist, because the artificial airway may be dislodged or the patient may be hypoventilated (grade 1C); the guideline’s narrative describes the same risk for extrication by hoist or long line, but that broader statement is ungraded. The caution qualifies timing and preparation rather than the decision to secure the airway: the guideline’s indications for advanced airway management (apnoea, agonal respirations, severe thoracic trauma and traumatic brain injury with seriously impaired gas exchange) stand, and it recommends considering advanced airway management if gas exchange is seriously impaired (grade 2B). Avoid moving the patient in a vertical position, as this may cause hypotension, especially with significant haemorrhage (grade 1C). [@doi-10-1186-s13049-020-00790-1] The applicability of these transport-care recommendations to other rescue and transport platforms is addressed under Knowledge Gaps.

## Evacuation Decision

### Activation

Activate air medical services when they are expected to accomplish at least one of the following:

- initiate or continue advanced or specialty care unavailable locally;
- expedite delivery to definitive care for a time-sensitive intervention; or
- extract the patient from a physically remote or inaccessible location that limits timely access to necessary care. [@doi-10-1080-10903127-2021-1967534]

Air medical services should not routinely be used solely to keep ground EMS units in their primary service area. [@doi-10-1080-10903127-2021-1967534]

### Mode

The joint air-medical position statement prefers ground EMS when it can provide the necessary level of care and timely transport to definitive care. [@doi-10-1080-10903127-2021-1967534] For mountain multiple trauma, ICAR MedCom recommends helicopter transport for a patient with spinal injury or haemodynamic instability (grade 1C) and air transport for a patient with traumatic brain injury if this saves time to definitive treatment (grade 1B); ground capability remains necessary when bad weather, darkness without night-vision capability, high altitude, or other conditions prevent helicopter flight. [@doi-10-1186-s13049-020-00790-1]

One Indonesian air-medical-evacuation process shows how the medical assessment for air transport can be organised. The doctor in charge and an aviation specialist doctor jointly assess the patient’s clinical condition and the risks and benefits of evacuation by air; the aviation specialist doctor then approves the patient as “fit to fly”, and when the patient’s condition still makes flying unsafe, provides stabilisation until the patient is declared fit to fly. Administrative staff use that approval to request permits from the Airport Health Office and explain flight options and costs, after which the patient and family choose a commercial flight, charter flight or air ambulance. [@web-f8bdcc4cadb6] This is an ungraded description of one national process. It concerns the patient’s medical fitness for air transport; it does not describe who holds operational authority over a flight, and it is not presented as a model for other systems.

### Timing

For mountain multiple trauma, transport should proceed as rapidly as possible, while on-site treatment is kept as short as possible and balanced against the need for transfer. [@doi-10-1186-s13049-020-00790-1]

Hazard may change the sequence. ICAR MedCom states that on-site safety of rescuers takes precedence over all other considerations (grade 1C) and, in a hazardous environment, recommends considering a ‘grab and go’ strategy rather than ‘stabilise on site’ (grade 1C). [@doi-10-1186-s13049-020-00790-1]

### Destination

A mountain patient with multiple trauma should be transported to a high-level trauma centre. ICAR MedCom recommends using a helicopter to reach a distant high-level trauma centre, bypassing smaller local hospitals (grade 1B), and balancing the benefits of air rescue against its inherent risks (grade 1C), especially when flight conditions may be hazardous; with short distances, helicopter transport may not save time compared with ground ambulance transport and may not improve outcomes. [@doi-10-1186-s13049-020-00790-1]

The sources reviewed for this chapter do not establish a validated combined rule covering clinical severity, environmental hazard, responder capability, transport risk and expected time to definitive care. Requests for air medical services should therefore be routed through centralised coordinating centres supported by EMS physicians, using locally identified indications for and limitations to utilisation, [@doi-10-1080-10903127-2021-1967534] while SAR medical directors build SAR- and environment-specific exceptions into their protocols using WMS clinical practice guidelines and other resources to build protocols that are evidence based and effective for the needs of their team. [@doi-10-1177-10806032241249126]

## Prevention

Risk identification and the safety of both patient and crew must be balanced against anticipated patient benefit before air transport is used. Helicopter shopping and reverse helicopter shopping create significant safety risks and are discouraged. [@doi-10-1080-10903127-2021-1967534]

In the United States, 14 CFR 135.619(a) requires a certificate holder authorised to conduct helicopter air ambulance operations with 10 or more helicopter air ambulances assigned to its operations specifications to have an operations control centre; the FAA advisory circular describes the centre as required for those operators and recommended for other operators. [@ecfr-14-cfr-135-619-operations-control-centers] [@faa-2015-ac-135-14b-chapters-6-and-8-occ-and-safety] The regulation requires the centre to be staffed by operations control specialists who, at a minimum, provide two-way communications with pilots, provide weather briefings for the planned route of flight, monitor the progress of the flight and participate in the preflight risk analysis. [@ecfr-14-cfr-135-619-operations-control-centers] The advisory circular adds that qualified operations control specialists on the ground provide additional support and risk-monitoring redundancy for pilots in high-workload situations. [@faa-2015-ac-135-14b-chapters-6-and-8-occ-and-safety] These provisions apply to Part 135 helicopter air ambulance certificate holders in the United States; this chapter makes no claim about other jurisdictions or other aircraft operations.

Flat light over snow or ice can remove depth perception and vertical orientation. Rotor downwash over snow or dust can produce whiteout or brownout with complete loss of visual cues. [@faa-2015-ac-135-14b-flat-light-whiteout-brownout] Under 14 CFR 135.293, a Part 135 certificate holder may use a pilot only if the pilot has passed a written or oral knowledge test since the beginning of the 12th calendar month before that service; for rotorcraft pilots, a knowledge test taken after April 22, 2015 must include aircraft handling in flat-light, whiteout and brownout conditions and methods for recognising and avoiding them. [@ecfr-14-cfr-135-293-pilot-testing] [@faa-2015-ac-135-14b-flat-light-whiteout-brownout]

## Evidence Summary

The strongest operational guidance comes from expert guidelines and position statements rather than comparative trials.

The Wilderness Medical Society recommendations for SAR medical direction are strong recommendations based on low-quality evidence. The panel explicitly relied on collective clinical experience and judgment where published evidence was absent. [@doi-10-1177-10806032241249126]

The joint air-medical position statement provides current patient-centred utilisation criteria, supports central coordination, prefers ground transport when it can provide the necessary level of care and timely transport to definitive care, and requires balancing medical benefit against patient and crew risk. Its abstract does not provide formal recommendation grades. [@doi-10-1080-10903127-2021-1967534]

The mountain multiple-trauma guideline is wilderness-specific and provides explicit recommendations on rapid transport, destination, scene time, helicopter indications, flight limitations, transport care (monitoring, stretcher, positioning and airway management before hoist extrication), and transport-related pneumothorax risk. Much of the mountain-specific evidence remains limited and partly extrapolated from other prehospital settings. [@doi-10-1186-s13049-020-00790-1]

Comparative outcome evidence for helicopter versus ground EMS in adults with major trauma is very low certainty. Results vary among observational studies, heterogeneity prevents a reliable pooled estimate, and which elements of helicopter transport account for any benefit has not been determined. [@doi-10-1002-14651858-cd009228-pub3]

## Controversies

The major controversy is not whether helicopters can be useful, but which patients benefit enough to justify their risks and resource use. In the Cochrane review, results of the studies that used multivariate regression to adjust for confounding varied: some found a benefit of HEMS and others did not. Lack of a statistically demonstrable benefit in some studies is not evidence of equivalence; the studies are heterogeneous and vulnerable to selection bias and confounding. [@doi-10-1002-14651858-cd009228-pub3]

A second controversy is whether transport mode or the surrounding system produces benefit. In the Cochrane review, helicopter crews ranged from specialised physicians to paramedics and nurses, and patients received varying procedures during transport, some of which ground ambulances can also provide. A favourable outcome could therefore reflect differences in crew or care rather than the aircraft itself. [@doi-10-1002-14651858-cd009228-pub3]

Finally, central coordination is itself expected to work from locally identified indications for and limitations to utilisation, [@doi-10-1080-10903127-2021-1967534] and SAR medical protocols are built on those of the local receiving and transporting EMS agencies with SAR-specific exceptions. [@doi-10-1177-10806032241249126] SAR authority, medical scope, aviation regulation, terrain, weather, and receiving-system capability differ substantially by jurisdiction. A rule developed for one military, national, or offshore system cannot be assumed to transfer intact to another.

## Knowledge Gaps

The sources reviewed for this chapter do not establish a validated combined rule covering clinical severity, environmental hazard, responder capability, transport risk and expected time to definitive care.

Patient-level urgency categories and acceptable delay intervals are not stated by the SAR medical-direction guideline. [@doi-10-1177-10806032241249126] A 2012 handout from the Center for Wilderness Safety, which cites no supporting evidence, sorts patients into four evacuation levels: immediate evacuation, evacuation within hours, evacuation within the golden day (24 hours), and no evacuation required; [@web-1f2feb648890] this chapter describes those levels but does not adopt them as thresholds. The 2024 WMS eye-guideline abstract does not state which findings call for immediate rather than delayed evacuation, and the exercise-associated hyponatraemia guideline abstract available for this chapter does not give a current evacuation threshold; the full texts of those two guidelines were not reviewed. [@doi-10-1177-10806032231223008] [@doi-10-1016-j-wem-2014-08-009]

The effect of air transport on major-trauma outcomes remains uncertain. The Cochrane review concluded that more research is required to determine what elements of helicopter transport improve survival, and data regarding safety were not available in any of its included studies. [@doi-10-1002-14651858-cd009228-pub3]

The transport-care recommendations presented here concern mountain multiple-trauma evacuation. Their applicability to other rescue and transport platforms has not been assessed in this chapter. Likewise, the Indonesian fit-to-fly workflow and the Indian Armed Forces activation score are each described for one system, and this chapter has not assessed whether either transfers to other systems.

## Field Mistakes to Avoid

- **Treating a helicopter as the default.** Ground EMS is preferred when it can provide the necessary level of care and timely transport to definitive care. [@doi-10-1080-10903127-2021-1967534]
- **Launching without a patient-centred goal.** Air medical services should accomplish at least one of three patient-centred goals: locally unavailable advanced or specialty care, expedited delivery to definitive care for a time-sensitive intervention, or extraction from a remote or inaccessible location that limits timely access to necessary care. [@doi-10-1080-10903127-2021-1967534]
- **Using air transport merely to preserve ground coverage.** This use is discouraged. [@doi-10-1080-10903127-2021-1967534]
- **Helicopter shopping or reverse shopping.** Both create significant safety risks. [@doi-10-1080-10903127-2021-1967534]
- **Allowing field procedures to consume avoidable scene time in mountain multiple trauma.** On-scene treatment should be as short as possible while being balanced against the need for rapid transfer to a trauma centre. [@doi-10-1186-s13049-020-00790-1]
- **Assuming the aircraft can fly because the patient needs it.** Bad weather, darkness without night-vision goggles, and high altitude can prevent helicopter flight, leaving ground-based rescue necessary. [@doi-10-1186-s13049-020-00790-1]
- **Ignoring altitude change in thoracic injury.** A pneumothorax may expand critically when substantial elevation gain is required. [@doi-10-1186-s13049-020-00790-1]
- **Letting clinical urgency erase crew risk.** Patient benefit must be balanced against risk to patient and crew. [@doi-10-1080-10903127-2021-1967534]
- **Allowing wilderness clinicians to work outside defined authority.** Scope should follow education, certification, licensure, credentialing, local medical direction, and regulatory approval. [@doi-10-1177-10806032241249126]

## Board / Teaching Pearls

- Air medical transport is justified by a patient-centred function, not by the presence of an aircraft. [@doi-10-1080-10903127-2021-1967534]
- Activation, mode, timing, and destination are separate decisions; a correct activation can still be followed by the wrong mode or destination.
- Ground transport is preferred when it can provide the necessary level of care and timely transport to definitive care. [@doi-10-1080-10903127-2021-1967534]
- Mountain multiple trauma requires rapid transport to a high-level trauma centre, with on-site treatment time balanced against rapid transfer and kept as short as possible. [@doi-10-1186-s13049-020-00790-1]
- A clinical need for helicopter evacuation does not make flight operationally possible.
- Air-versus-ground outcome evidence is very low certainty and does not identify which component of helicopter systems produces benefit. [@doi-10-1002-14651858-cd009228-pub3]
- Medical direction, defined scopes of practice, operational protocols, online control, and quality review are the clinical infrastructure of SAR—not administrative extras. These are strong recommendations supported by low-quality evidence. [@doi-10-1177-10806032241249126]

## References

- `doi-10-1177-10806032241249126` — *Wilderness Medical Society Clinical Practice Guidelines for Medical Direction of Search and Rescue Teams*
- `doi-10-1080-10903127-2021-1967534` — *Appropriate Air Medical Services Utilization and Recommendations for Integration of Air Medical Services Resources into the EMS System of Care*
- `doi-10-1186-s13049-020-00790-1` — *Multiple Trauma Management in Mountain Environments: Evidence-Based Guidelines of ICAR MedCom*
- `doi-10-1002-14651858-cd009228-pub3` — *Helicopter Emergency Medical Services for Adults with Major Trauma*
- `doi-10-1016-j-wem-2014-08-009` — *Wilderness Medical Society Practice Guidelines for Treatment of Exercise-Associated Hyponatremia: 2014 Update*
- `doi-10-1177-10806032231223008` — *Wilderness Medical Society Clinical Practice Guidelines for Treatment of Eye Injuries and Illnesses in the Wilderness: 2024 Update*
- `faa-2015-ac-135-14b-chapters-6-and-8-occ-and-safety` — *FAA Advisory Circular AC 135-14B: Helicopter Air Ambulance Operations—Operations Control Center and Safety*
- `faa-2015-ac-135-14b-flat-light-whiteout-brownout` — *FAA Advisory Circular AC 135-14B: Flat Light, Whiteout and Brownout*
- `ecfr-14-cfr-135-619-operations-control-centers` — *14 CFR 135.619 Operations Control Centers*
- `ecfr-14-cfr-135-293-pilot-testing` — *14 CFR 135.293 Initial and Recurrent Pilot Testing Requirements*
- `web-f8bdcc4cadb6` — *Indonesian Air Medical Evacuation: Analysing Readiness and Proposing an Integrated Standard Procedure*
- `web-1f2feb648890` — *Evacuation Considerations (Center for Wilderness Safety, 2012)*
- `web-6fe4bc2d1f15` — *Scoring System for Activation of Critical Care Air Transport Team for Aeromedical Evacuation*