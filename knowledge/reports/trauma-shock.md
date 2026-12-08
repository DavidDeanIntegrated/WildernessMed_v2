---
id: trauma-shock
title: Shock Recognition and Field Management
domain: trauma
family: clinical_management
created: '2026-09-18'
last_updated: '2026-10-01'
evidence_through: '2026-09-17'
status: published
sources:
- doi-10-1002-wjs-70321
- pmid-42018698
- doi-10-1111-trf-70146
- doi-10-1111-trf-70086
- doi-10-1016-j-wem-2017-02-002
- doi-10-1016-j-wem-2016-12-006
- doi-10-1186-s13049-020-00790-1
- doi-10-1016-j-wem-2016-12-007
- doi-10-1016-j-wem-2019-08-006
- doi-10-1017-s1049023x19004308
- doi-10-1016-j-wem-2017-04-001
- web-0080a4627d41
- doi-10-1097-shk-0000000000001389
- tintinalli-ch13-fullbook
- web-aa581a9fb28a
- spl-9d97790f-048b-494d-aa22-5689643a724b
related: []
verification:
  automated: true
  verdict: pass
  sha256: a3b47f0da8a68fa531f8e2812ef1a8f7fe1185f7d9be4cdcc3dba920ec14a5ed
  raw_verdict: pass
  raw_sha256: a3b47f0da8a68fa531f8e2812ef1a8f7fe1185f7d9be4cdcc3dba920ec14a5ed
  verified_on: '2026-10-01'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Suspected traumatic shock
    kind: syndrome
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Assess pulse, capillary refill, and skin temperature.
      claim_ids:
      - c4
      source_ids:
      - doi-10-1002-wjs-70321
      display_source_ids: []
      qualifier: These findings support recognition; the sources reviewed provide
        no validated field staging system.
    - text: Measure blood pressure; shock assessment needs a clock or watch with a
        second hand, a stethoscope and a blood pressure cuff.
      claim_ids:
      - c-bp
      source_ids:
      - doi-10-1002-wjs-70321
      display_source_ids: []
    immediate_actions: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E02
    label: Compressible external hemorrhage
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Control external hemorrhage with manual pressure and a pressure dressing.
      claim_ids:
      - c6
      source_ids:
      - doi-10-1002-wjs-70321
      display_source_ids: []
    - text: For severe extremity hemorrhage, apply an extremity tourniquet as soon
        as possible, ideally at the point of injury.
      claim_ids:
      - s-tq-early
      source_ids:
      - doi-10-1016-j-wem-2017-02-002
      display_source_ids: []
      qualifier: Tourniquets save lives, especially when applied before the onset
        of shock.
    - text: Use hemostatic gauze with direct pressure when an extremity tourniquet
        cannot be applied.
      claim_ids:
      - c26
      source_ids:
      - doi-10-1016-j-wem-2017-02-002
      display_source_ids: []
      qualifier: For external hemorrhage not amenable to tourniquet application.
    - text: Apply Combat Gauze with at least 3 minutes of direct pressure for bleeding
        not amenable to an extremity tourniquet.
      claim_ids:
      - c26
      - n14
      source_ids:
      - doi-10-1016-j-wem-2017-02-002
      display_source_ids: []
      qualifier: The timed instruction is specific to Combat Gauze.
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Do not periodically loosen a tourniquet merely to reperfuse the limb.
      claim_ids:
      - c28
      source_ids:
      - doi-10-1016-j-wem-2017-02-002
      display_source_ids: []
    - text: The 2020 ICAR MedCom mountain-trauma guideline recommends releasing a
        limb tourniquet only after arrival at definitive care and not releasing it
        to check bleeding.
      claim_ids:
      - c-icar-tq-release
      source_ids:
      - doi-10-1186-s13049-020-00790-1
      display_source_ids: []
      qualifier: Other guidance allows conditional field conversion during delayed
        evacuation; the sources conflict (see Management).
  - id: E05
    label: Suspected pelvic fracture
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Stabilize the pelvic ring with a sheet or pelvic binder at the level of
        the greater trochanters.
      claim_ids:
      - c-pelvic-binder
      source_ids:
      - web-aa581a9fb28a
      - doi-10-1002-wjs-70321
      display_source_ids: []
      qualifier: Binder placement for suspected pelvic fracture can minimize blood
        loss; a piece of cloth can be used.
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E03
    label: Significant uncontrolled traumatic bleeding
    kind: situation
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Administer tranexamic acid as early as possible when it is available.
      claim_ids:
      - c23
      source_ids:
      - doi-10-1016-j-wem-2017-02-002
      - doi-10-1016-j-wem-2016-12-006
      display_source_ids: []
      qualifier: For significant uncontrolled traumatic bleeding.
    medications:
    - drug: tranexamic acid
      role_claim_ids: []
      regimens:
      - numeric_claim_id: n-txa-icar-dose
        supporting_claim_ids:
        - n-txa-icar-load-duration
        - n-txa-icar-infusion
        indication: Traumatic haemorrhage, within 3 h after trauma
        population: Trauma patients with haemorrhage
        dose: 1 g
        route: intravenous
        frequency: IV over 10 min, then 1 g IV over 8 h (ICAR MedCom 2020)
        qualifier: ICAR MedCom 2020 mountain-trauma regimen; its timing recommendation
          for bleeding control is graded 1B. Off-label.
        source_ids:
        - doi-10-1186-s13049-020-00790-1
        display_source_ids: []
    evacuation_criteria: []
    treatment_targets:
    - text: Reported reduction in death due to bleeding was greatest when TXA was
        given less than 1 hour after injury.
      claim_ids:
      - n7
      source_ids:
      - doi-10-1016-j-wem-2016-12-006
      display_source_ids: []
      qualifier: CRASH-2 subgroup analysis in trauma patients with or at risk of hemorrhage.
    contraindications:
    - text: 'US label contraindications: subarachnoid hemorrhage, active intravascular
        clotting, or hypersensitivity to tranexamic acid or any of its ingredients.'
      claim_ids:
      - txa-lbl-ci
      source_ids:
      - spl-9d97790f-048b-494d-aa22-5689643a724b
      display_source_ids: []
      qualifier: Label statements; the label covers hemophilia dental use, not trauma.
    warnings:
    - text: The 2017 prehospital review recommends considering a single 1 g tranexamic
        acid bolus en route to definitive care in high-risk patients.
      claim_ids:
      - n6
      source_ids:
      - doi-10-1016-j-wem-2016-12-006
      display_source_ids: []
      qualifier: That review states no administration duration for the bolus; the
        sources do not compare it with the ICAR MedCom regimen.
    - text: The optimal repeat-dosing strategy for tranexamic acid is unresolved;
        the 2017 prehospital review authors recommend withholding repeat dosing until
        hyperfibrinolysis is confirmed.
      claim_ids:
      - c25
      source_ids:
      - doi-10-1016-j-wem-2016-12-006
      display_source_ids: []
      qualifier: ICAR MedCom instead gives a second dose by infusion; see Management.
    - text: Tranexamic acid injection is for intravenous use only; inadvertent injection
        into the neuraxial system may result in seizures.
      claim_ids:
      - txa-lbl-route
      source_ids:
      - spl-9d97790f-048b-494d-aa22-5689643a724b
      display_source_ids: []
      qualifier: US label route warning; the label's general seizure warning is listed
        separately below.
    - text: The US label advises infusing the 100 mg/mL injection no faster than 1
        mL/minute to avoid hypotension.
      claim_ids:
      - txa-lbl-rate
      source_ids:
      - spl-9d97790f-048b-494d-aa22-5689643a724b
      display_source_ids: []
      qualifier: Label statement for its hemophilia regimen; trauma use is off-label.
    - text: Do not mix tranexamic acid injection with blood or with solutions containing
        penicillin.
      claim_ids:
      - txa-lbl-noblood
      source_ids:
      - spl-9d97790f-048b-494d-aa22-5689643a724b
      display_source_ids: []
      qualifier: US label statement for the injection.
    - text: Stop tranexamic acid if seizures occur.
      claim_ids:
      - txa-lbl-seizure
      source_ids:
      - spl-9d97790f-048b-494d-aa22-5689643a724b
      display_source_ids: []
      qualifier: US label warning; seizures are reported most often in high-dose cardiovascular
        surgery and after inadvertent neuraxial injection.
    - text: Do not initiate tranexamic acid more than 3 hours after injury.
      claim_ids:
      - c24
      - n8
      source_ids:
      - doi-10-1016-j-wem-2017-02-002
      - doi-10-1016-j-wem-2016-12-006
      display_source_ids: []
      qualifier: For trauma patients with significant hemorrhage; the rationale is
        an exploratory post-hoc CRASH-2 finding.
  - id: E04
    label: Definitive care and transport
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Expedite transport toward definitive hemorrhage control.
      claim_ids:
      - c30
      source_ids:
      - doi-10-1111-trf-70086
      - doi-10-1016-j-wem-2017-02-002
      display_source_ids: []
      qualifier: For trauma patients at risk of hemorrhagic shock; bring field resuscitation
        capability forward when transport delays cannot be shortened.
    - text: Bring field resuscitation capability forward when transport delays cannot
        be shortened.
      claim_ids:
      - c30
      source_ids:
      - doi-10-1111-trf-70086
      - doi-10-1016-j-wem-2017-02-002
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Refer shock to the next higher level of care when treatment resources
        are unavailable.
      claim_ids:
      - c5
      source_ids:
      - doi-10-1002-wjs-70321
      display_source_ids: []
      qualifier: Shock usually constitutes grounds for referral in this setting.
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Avoid moving the patient in a vertical position, because this may cause
        hypotension, especially with significant haemorrhage.
      claim_ids:
      - c-icar-vertical
      source_ids:
      - doi-10-1186-s13049-020-00790-1
      display_source_ids: []
      qualifier: ICAR MedCom 2020 mountain-trauma recommendation (grade 1C).
published: '2026-10-01'
---

## 30-Second Field Summary

- **Suspected traumatic shock:** Assess pulse, capillary refill, skin temperature, and blood pressure. These findings support recognition, but the available evidence does not provide a validated field staging system [@tintinalli-ch13-fullbook].
- **Compressible external hemorrhage:** Apply manual pressure and a pressure dressing [@doi-10-1002-wjs-70321]. For severe extremity hemorrhage, apply an extremity tourniquet as soon as possible, ideally at the point of injury [@doi-10-1016-j-wem-2017-02-002]. For bleeding not amenable to an extremity tourniquet, use hemostatic gauze with direct pressure; Combat Gauze is applied with at least 3 minutes of pressure [@doi-10-1016-j-wem-2017-02-002]. The 2020 ICAR MedCom guideline recommends releasing a limb tourniquet only after arrival at definitive care and not releasing it to check bleeding [@doi-10-1186-s13049-020-00790-1]; the austere-care review instead allows conversion under strict conditions (see Management) [@doi-10-1016-j-wem-2017-02-002].
- **Suspected pelvic fracture:** Stabilize the pelvic ring with a sheet or pelvic binder at the level of the greater trochanters; binder placement for suspected pelvic fracture can minimize blood loss [@web-aa581a9fb28a], and a piece of cloth can be used [@doi-10-1002-wjs-70321].
- **Significant uncontrolled traumatic bleeding:** When available, give tranexamic acid as early as possible, and do not initiate it more than 3 hours after injury [@doi-10-1016-j-wem-2017-02-002]. *Trauma regimen:* the 2020 ICAR MedCom mountain-trauma guideline gives 1 g intravenously over 10 minutes, followed by 1 g over 8 hours [@doi-10-1186-s13049-020-00790-1]. Separately, the prehospital review recommends considering a single 1 g bolus en route for high-risk patients and states no administration duration for it [@doi-10-1016-j-wem-2016-12-006]; the sources do not compare the two, and repeat dosing is contested. In CRASH-2 trauma patients at risk for hemorrhage, an exploratory post-hoc analysis found that the reduction in exsanguination risk was greatest when treatment began within 1 hour after injury [@doi-10-1016-j-wem-2017-02-002]. *US product label (hemophilia dental use; trauma use is off-label):* the injection is for intravenous use only, because inadvertent neuraxial injection may cause seizures, and for its labeled regimen the label advises infusing the 100 mg/mL injection no faster than 1 mL/minute to avoid hypotension [@spl-9d97790f-048b-494d-aa22-5689643a724b].
- **Definitive care and transport:** Expedite transport toward definitive hemorrhage control. If delay cannot be shortened, bring field resuscitation capability forward [@doi-10-1111-trf-70086] [@doi-10-1016-j-wem-2017-02-002]. Avoid moving the patient in a vertical position, because this may cause hypotension, especially with significant haemorrhage [@doi-10-1186-s13049-020-00790-1].

## Why It Matters

Traumatic shock in the wilderness is a problem of both physiology and access. In wounded military warfighters with battlefield hemorrhage, diminished oxygen delivery to vital organs can culminate in multiorgan failure and death [@web-0080a4627d41]. That account, from a review of hemorrhage in military warfighters, explains the central clinical urgency; the compensatory physiology that precedes this failure is described under Pathophysiology.

Geography lengthens the interval during which hemorrhage remains incompletely controlled. National EMS data show progressively longer prehospital times from urban through wilderness settings among injured patients classified as being at risk of hemorrhagic shock [@doi-10-1111-trf-70086]. The study used physiologic risk rather than confirmed hemorrhage, so it demonstrates an access problem, not the natural history of proven hemorrhagic shock.

## Epidemiology and Risk Factors

The strongest wilderness-specific epidemiologic signal is delay. In national EMS data, injured patients in increasingly remote settings experienced progressively longer prehospital intervals [@doi-10-1111-trf-70086]. Voluntary participation, use of shock index as a surrogate for hemorrhage, and absence of outcome data limit causal interpretation.

The same study included trauma patients aged 16 years or older and defined hemodynamic instability as a shock index of at least 1, calculated as heart rate divided by systolic blood pressure [@doi-10-1111-trf-70086]. This was a study inclusion definition, not a diagnostic test for hemorrhage or a field staging system. A review of tranexamic acid described high-risk severe traumatic hemorrhage using systolic blood pressure below 90 mm Hg or heart rate above 110 beats/min [@doi-10-1016-j-wem-2016-12-006]. These values described the high-risk population in that review; the review does not present them as criteria for excluding hemorrhage.

## Pathophysiology

The essential demonstrated chain is short but clinically decisive: hemorrhage reduces oxygen delivery to vital organs, and sustained failure of delivery can progress to multiorgan failure and death. A review of the pathophysiology of hemorrhage in military warfighters describes this chain [@web-0080a4627d41].

Compensation explains the field picture. In traumatic hemorrhage, vasoconstriction, tachycardia and other compensatory responses temporarily preserve perfusion of vital organs and can mask blood loss; the patient may have cool, pale extremities, weak pulses and a narrowed pulse pressure, and hypotension can be a late sign. As blood loss worsens, cerebral hypoperfusion brings altered mental status [@tintinalli-ch13-fullbook] [@web-aa581a9fb28a]. Continued bleeding and hypoperfusion then overwhelm compensation: oxygen debt accumulates, endothelial and coagulation injury follow, and organ dysfunction or collapse can result [@tintinalli-ch13-fullbook] [@doi-10-1016-j-wem-2017-02-002] [@web-aa581a9fb28a].

Permissive hypotension and limited or delayed prehospital fluids are intended to support hemostasis by avoiding resuscitation that worsens bleeding, but they do not remove the need to restore oxygen delivery: prolonged hypoperfusion increases oxygen debt [@doi-10-1016-j-wem-2017-02-002] [@web-aa581a9fb28a]. Control of bleeding and restoration of effective circulation therefore proceed together. The austere-care review treats three questions as open: how low and for how long hypotension may be allowed to persist, how to monitor accumulated oxygen debt, and which prehospital resuscitation endpoints and goals to use [@doi-10-1016-j-wem-2017-02-002].

Hypothermia commonly complicates shock, and current trauma guidance calls for recognition and external rewarming [@doi-10-1002-wjs-70321]. How temperature, coagulation and decompensation interact in wilderness patients has not been established in the sources reviewed.

## Clinical Presentation

Field recognition is clinical. Recommended visual and manual assessment includes pulse, capillary refill time, and skin temperature [@doi-10-1002-wjs-70321]. Blood pressure is also part of the basic assessment: the guideline's minimum resources for assessing shock are a watch with a second hand, a stethoscope and a blood pressure cuff [@doi-10-1002-wjs-70321]. Because compensation can mask blood loss, normal blood pressure does not exclude significant hemorrhage; hypotension can be a late sign [@tintinalli-ch13-fullbook] [@web-aa581a9fb28a].

The available evidence does not support a complete symptom-based staging system for wilderness traumatic shock. Nor does it establish field findings that reliably quantify accumulated oxygen debt. Shock index, hypotension, and tachycardia can identify risk, but the national EMS study cautions indirectly against equating physiologic instability with confirmed hemorrhage because its case definition could not perfectly distinguish hemorrhage from other causes of abnormal vital signs [@doi-10-1111-trf-70086]. Tachycardia may also be absent. For example, elderly patients may not develop it because of underlying heart disease or medications such as beta-adrenergic blockers, and bradycardia or a lack of tachycardia may occur with intra-abdominal hemorrhage because of increased vagal tone [@tintinalli-ch13-fullbook].

## Field Assessment

Assess circulation using pulse, capillary refill, skin temperature, and blood pressure [@doi-10-1002-wjs-70321]. At hospital levels, response to resuscitation should be followed with clinical parameters, blood pressure, and urine output [@doi-10-1002-wjs-70321]. The latter recommendation is facility-based; its feasibility and validity during wilderness transport are not established.

A shock index of at least 1 identified the hemodynamically unstable cohort in the national EMS analysis [@doi-10-1111-trf-70086]. In that study it was a risk marker, not proof of hemorrhage or a stand-alone evacuation threshold.

The evidence does not provide a validated wilderness staging scheme, a field assay for oxygen debt, or a supported maneuver for provoking signs through exertion. Recognition therefore rests on the available circulation findings, the injury context, and repeated clinical reassessment; blood-pressure targets and their limits are discussed under Management.

## Differential Diagnosis

The essential-trauma guideline rates the ability to recognize cardiogenic, neurogenic and septic shock, as distinct from hemorrhagic shock, as core at all hospital levels [@doi-10-1002-wjs-70321]. This matters because a shared phenotype of circulatory failure does not establish a shared treatment.

The evidence supports the need to make this distinction but does not provide field-tested findings that reliably separate these causes in wilderness patients. It therefore cannot support a diagnostic rule based on skin findings, pulse pattern, injury level, fever, or any other discriminator not expressly evaluated here.

## Management

### Initial priorities and hemorrhage control

Massive external hemorrhage is controlled first: the 2020 ICAR MedCom mountain-trauma guideline gives control of massive external haemorrhage by compression, haemostatic agents or tourniquets priority over the other components of ABCDE because it leads to death most rapidly, while noting that patients in the mountains with multiple trauma very rarely sustain life-threatening limb haemorrhage [@doi-10-1186-s13049-020-00790-1]. Otherwise hemorrhage control proceeds together with the rest of the primary survey: the fixed-facility essential-trauma guideline makes the airway the first priority of its systematic approach [@doi-10-1002-wjs-70321], and for the hemorrhaging patient the prehospital priorities include adequate ventilation and oxygenation, including securing an airway if necessary, alongside control of external bleeding [@tintinalli-ch13-fullbook]. External hemorrhage should be controlled with manual pressure and a pressure dressing [@doi-10-1002-wjs-70321]. Hemostatic gauze with direct pressure is recommended when external bleeding is not amenable to extremity-tourniquet application; Combat Gauze should receive at least 3 minutes of direct pressure [@doi-10-1016-j-wem-2017-02-002]. Fractured extremities should be splinted to decrease internal hemorrhage [@doi-10-1002-wjs-70321]. Deep interfascial wound packing is rated an extended capability at clinics and a core capability at hospital levels [@doi-10-1002-wjs-70321]. For pelvic wrapping the guideline is internally inconsistent: its circulation section and Table 3A rate pelvic wrapping for haemorrhage control as extended at clinics and core at hospital levels, whereas its extremity-injury section and Table 8 rate wrapping of pelvic fractures as core at every level, including the clinic, because it can be done with a piece of cloth; both are facility-capability designations rather than validations of lay field use [@doi-10-1002-wjs-70321]. For suspected pelvic fracture, the chain-of-survival review lists prehospital pelvic binder placement among measures that can minimize blood loss and save lives, and describes initial hemorrhage control as stabilizing the pelvic ring with internal rotation of the lower limbs and a sheet or pelvic binder at the level of the greater trochanters [@web-aa581a9fb28a]; the essential-trauma guideline notes that wrapping can be performed with a piece of cloth and may save many lives by minimizing blood loss in unstable pelvic fractures [@doi-10-1002-wjs-70321].

For severe extremity hemorrhage, the austere-care review describes extremity tourniquets as a proven therapy that saves lives, especially when applied early, before the onset of shock, and places mechanical hemorrhage control with hemostatic gauze and/or an extremity tourniquet as soon as possible, ideally at the point of injury [@doi-10-1016-j-wem-2017-02-002]. The fixed-facility essential-trauma guideline frames arterial tourniquets as training for extreme situations, with attention to complications and removal under controlled circumstances within several hours [@doi-10-1002-wjs-70321]. During delayed care, quoted TCCC guidance recommends reassessing a limb tourniquet every 2 hours [@doi-10-1016-j-wem-2017-02-002]. Conversion to a hemostatic or compression dressing is appropriate only when the patient is not in shock, the limb is not amputated, and the wound can be closely monitored [@doi-10-1016-j-wem-2017-02-002]. Periodic loosening merely to reperfuse the limb should be avoided [@doi-10-1016-j-wem-2017-02-002]. If a tourniquet has been applied for at least 6 hours, removal should occur only where close monitoring and laboratory capability are available [@doi-10-1016-j-wem-2017-02-002].

The 2020 ICAR MedCom mountain-trauma guideline recommends a modern tourniquet with a windlass for uncontrolled extremity bleeding (grade 1B), and notes that some guidelines recommend checking for bleeding every two hours [@doi-10-1186-s13049-020-00790-1]. It states that tourniquets are usually left in place for 2-6 h and that tourniquet-related complications are rare for tourniquets applied less than 2 h [@doi-10-1186-s13049-020-00790-1]. It recommends releasing a limb tourniquet only after arrival at definitive care (grade 2B) and not releasing it to check bleeding (grade 2C) [@doi-10-1186-s13049-020-00790-1]. The sources therefore conflict on field conversion during delayed evacuation: the austere-care review, quoting TCCC guidance, allows conversion when its conditions are met, whereas ICAR MedCom advises release only at definitive care [@doi-10-1016-j-wem-2017-02-002] [@doi-10-1186-s13049-020-00790-1]. The sources do not compare these approaches, and none establishes when field conversion during prolonged evacuation is safer than leaving the tourniquet in place.

### Remote damage-control resuscitation

The austere-care review recommends combining rapid recognition of significant hemorrhage, mechanical hemorrhage control, early hemostatic resuscitation, and minimized crystalloid and artificial-colloid use [@doi-10-1016-j-wem-2017-02-002]. This is an expert, evidence-informed remote-care recommendation rather than a conclusion from strong comparative wilderness trials.

Peripheral intravenous access and crystalloid capability are core resources at hospital levels. At remote clinics, upgrading these capabilities from extended to core may be reasonable when seriously injured patients are encountered and evacuation to a higher level of care will entail a delay of several hours or more [@doi-10-1002-wjs-70321]. The crystalloid volumes given in Tintinalli and the chain-of-survival review concern hospital resuscitation [@tintinalli-ch13-fullbook] [@web-aa581a9fb28a], and the austere-care review lists prehospital resuscitation endpoints and goals among topics needing further investigation [@doi-10-1016-j-wem-2017-02-002]; this chapter therefore gives no crystalloid dose for field care. The historical practice of giving large crystalloid volumes as rapidly as possible was found not to be well supported by the evidence, and prehospital fluid strategies were then reevaluated in the TCCC program [@doi-10-1016-j-wem-2016-12-007]. The 2020 ICAR MedCom guideline recommends judicious rapid volume replacement to restore cardiac preload (grade 1A), while warning of detrimental effects of cold fluids such as dilution and hypothermia-induced coagulopathy [@doi-10-1186-s13049-020-00790-1].

Blood-transfusion capability is a core hospital resource and may be provided through a formal blood bank, immediate fresh-whole-blood donation, or rapid delivery from a centralized blood bank, according to local feasibility [@doi-10-1002-wjs-70321]. Any administered blood product requires screening for relevant blood-borne infections and capability to recognize and treat transfusion complications [@doi-10-1002-wjs-70321].

The remote review prefers whole blood, followed by balanced component therapy and then plasma with red blood cells [@doi-10-1016-j-wem-2017-02-002]. That hierarchy is not established by newer systematic-review evidence: mortality benefit from prehospital whole blood remains uncertain; packed red blood cells showed no mortality difference versus usual care or active interventions at the assessed timepoints; plasma showed no mortality difference versus usual care, while evidence versus active interventions was insufficient; and no prehospital blood or fluid strategy can yet be identified as best [@pmid-42018698].

### Tranexamic acid

For significant uncontrolled traumatic bleeding, austere-care reviews recommend tranexamic acid as early as possible when available [@doi-10-1016-j-wem-2017-02-002] [@doi-10-1016-j-wem-2016-12-006]. The prehospital review recommends considering a single 1 g bolus en route to definitive care in high-risk patients [@doi-10-1016-j-wem-2016-12-006]. The 2020 ICAR MedCom mountain-trauma guideline, which recommends tranexamic acid within 3 hours after trauma for bleeding control (grade 1B), gives the dose as 1 g intravenously over 10 minutes, followed by 1 g over 8 hours [@doi-10-1186-s13049-020-00790-1]. In CRASH-2 trauma patients at risk for hemorrhage, an exploratory post-hoc analysis found that the reduction in exsanguination risk was greatest when tranexamic acid was administered within 1 hour after injury [@doi-10-1016-j-wem-2017-02-002]. Treatment should not be initiated more than 3 hours after injury [@doi-10-1016-j-wem-2017-02-002]. In the same exploratory post-hoc analysis of CRASH-2, treatment after 3 hours was associated with increased risk of death due to bleeding [@doi-10-1016-j-wem-2017-02-002] [@doi-10-1016-j-wem-2016-12-006].

The US label inspected here (DailyMed set 9d97790f, version 3, effective 2026-08-27) indicates the injection only for short-term use in hemophilia around tooth extraction, so trauma use is off-label [@spl-9d97790f-048b-494d-aa22-5689643a724b]. The label contraindicates it in subarachnoid hemorrhage, in active intravascular clotting, or in hypersensitivity to tranexamic acid or any of its ingredients [@spl-9d97790f-048b-494d-aa22-5689643a724b]. It advises avoiding concomitant prothrombotic medical products, including factor IX complex concentrates, anti-inhibitor coagulant concentrates and hormonal contraceptives, because of thromboembolic risk, and states that the injection should not be mixed with blood or with solutions containing penicillin [@spl-9d97790f-048b-494d-aa22-5689643a724b]. It states that the injection is for intravenous use only because inadvertent neuraxial injection may cause seizures, and it warns more generally that tranexamic acid may cause focal or generalized seizures, most often reported during cardiovascular surgery at high doses and after inadvertent neuraxial injection; it advises stopping the drug if seizures occur [@spl-9d97790f-048b-494d-aa22-5689643a724b]. Visual or ocular adverse effects may occur, and the label advises discontinuation if visual or ocular symptoms occur [@spl-9d97790f-048b-494d-aa22-5689643a724b]. For its labeled hemophilia regimen, it advises infusing the injection, supplied as 100 mg/mL, no more than 1 mL/minute to avoid hypotension, and it reports hypotension when intravenous injection is too rapid [@spl-9d97790f-048b-494d-aa22-5689643a724b]. That rate belongs to the label's hemophilia regimen; apart from the ICAR MedCom duration above, the trauma sources cited here give no administration rate. For pregnancy, it states that published data have not clarified whether there is a drug-associated risk; pediatric data are limited and come from hemophilia; it directs dose reduction in renal impairment based on serum creatinine, with a dosing table for its labeled hemophilia regimen; and it advises care in dose selection in elderly patients because of decreased renal function [@spl-9d97790f-048b-494d-aa22-5689643a724b]. The label gives no trauma dose or trauma maximum. The trauma regimens above therefore come from trauma evidence rather than the label, and the sources reviewed give no trauma-specific dose modification for pregnancy, children or older adults.

The 2017 prehospital review states that tranexamic acid “is contraindicated in those with defective color vision and acute intravascular clotting such as disseminated intravascular coagulation” [@doi-10-1016-j-wem-2016-12-006]; defective color vision is not among the inspected label's contraindications, and the label contraindicates “active intravascular clotting” without naming disseminated intravascular coagulation [@spl-9d97790f-048b-494d-aa22-5689643a724b]. The same review notes that tranexamic acid increased postoperative seizures in surgical comparisons, that the seizure risk is dose dependent and has not been studied in trauma, and that care is needed when giving it, especially with traumatic brain injury [@doi-10-1016-j-wem-2016-12-006].

Repeat dosing is contested. In CRASH-2, the trial behind the timing findings, patients received a 1 g bolus followed by a 1 g infusion over 8 hours [@doi-10-1016-j-wem-2016-12-006]. CoTCCC guidance quoted in the review gives a second 1 g infusion to begin with other fluid treatment, without a stated duration [@doi-10-1016-j-wem-2016-12-006]. The NATO Blood Panel, also quoted in the review, gives the second 1 g as an infusion over 8 hours [@doi-10-1016-j-wem-2016-12-006], as does the 2020 ICAR MedCom guideline [@doi-10-1186-s13049-020-00790-1]. The review authors instead recommend withholding repeat dosing until thromboelastography demonstrates LY30 above 3% [@doi-10-1016-j-wem-2016-12-006]. Because field testing was unavailable in the austere review and the recommendations conflict, the evidence does not establish a single preferred repeat-dose strategy.

The clinical role of tranexamic acid is adjunctive to hemorrhage control and resuscitation; it does not provide definitive source control. Its mechanism of benefit in trauma has not been established by the mechanistic evidence reviewed here.

### Temperature and monitoring

Recognize hypothermia complicating shock and treat it with external rewarming [@doi-10-1002-wjs-70321]. At hospital levels, response to resuscitation should be monitored with clinical parameters, blood pressure, and urine output [@doi-10-1002-wjs-70321]. The austere-care review describes real-time prehospital monitoring as limited and a critical technological gap [@doi-10-1016-j-wem-2017-02-002].

### Permissive hypotension

Permissive (hypotensive) resuscitation limits early fluid resuscitation and avoids normalizing blood pressure until bleeding is controlled, because raising pressure can increase hemorrhage [@tintinalli-ch13-fullbook]. Tintinalli, describing initial resuscitation until surgical control, usually in the operating room, warns that it may be harmful in patients with head injury, hypertension, coronary artery disease or cerebrovascular disease, states that it should not be used in patients with myocardial disease, cerebral ischemia or traumatic brain injury, and notes that it cannot be tolerated indefinitely [@tintinalli-ch13-fullbook]. The austere-care review notes that the civilian trials behind the approach, which found improved outcome or no difference, were performed in urban settings with short prehospital transport [@doi-10-1016-j-wem-2017-02-002]. Its recommendations describe permissive hypotension as safe for patients without traumatic brain injury whose expected prehospital transport time is minimal and find the data insufficient for a recommendation with traumatic brain injury or expected transport delay; in remote and austere settings, the review adds, permissive hypotension will lead to some accumulation of oxygen debt [@doi-10-1016-j-wem-2017-02-002]. Neither the austere-care review nor Tintinalli establishes a blood-pressure target or a safe duration of hypotension for prolonged wilderness evacuation [@doi-10-1016-j-wem-2017-02-002] [@tintinalli-ch13-fullbook].

The 2020 ICAR MedCom mountain-trauma guideline recommends stopping haemorrhage (grade 1A) and, with uncontrolled haemorrhage, allowing permissive hypotension (grade 1B); it adds that rapid transport may be critical (grade 1B) [@doi-10-1186-s13049-020-00790-1]. It recommends maintaining oxygenation and perfusion with a mean arterial pressure of at least 65 mmHg in previously normotensive patients (grade 1C) [@doi-10-1186-s13049-020-00790-1]. For traumatic brain injury it recommends maintaining systolic blood pressure at or above 110 mmHg (grade 2C) [@doi-10-1186-s13049-020-00790-1], and it states that in multiple-trauma patients with traumatic brain injury the need to maintain cerebral perfusion pressure with increased systolic blood pressure conflicts with permissive hypotension, and that this conflict has not been studied in adults [@doi-10-1186-s13049-020-00790-1]. These are graded guideline targets; ICAR MedCom does not state a safe duration of hypotension for prolonged evacuation.

## Evacuation Decision

Trauma patients at risk of hemorrhagic shock should receive expedited transport toward definitive hemorrhage control. Where transport delay cannot be shortened, field resuscitation capability should be brought forward [@doi-10-1111-trf-70086] [@doi-10-1016-j-wem-2017-02-002].

When treatment resources are unavailable at the initial facility, shock usually constitutes grounds for referral to the next higher level of care [@doi-10-1002-wjs-70321]. “Usually” matters: the guideline does not state an absolute rule detached from resource availability.

During transport, continue the supported components of remote damage-control resuscitation: mechanical hemorrhage control, early hemostatic resuscitation when available, minimized crystalloid and artificial-colloid use, and external rewarming for hypothermia [@doi-10-1016-j-wem-2017-02-002] [@doi-10-1002-wjs-70321]. Field treatment is not a substitute for definitive hemorrhage control.

The 2020 ICAR MedCom guideline recommends avoiding moving a patient in a vertical position, because this may cause hypotension, especially with significant haemorrhage (grade 1C) [@doi-10-1186-s13049-020-00790-1]. It recommends helicopter transport for a patient with spinal injury or haemodynamic instability (grade 1C) and balancing the benefits of air rescue against its inherent risks (grade 1C) [@doi-10-1186-s13049-020-00790-1].

## Prevention

The sources reviewed do not evaluate a preinjury intervention for preventing traumatic shock. Risk reduction in this chapter is therefore principally system preparedness and prevention of progression after injury.

Every facility level should be capable of assessing an injured patient for shock and controlling external hemorrhage with compression [@doi-10-1002-wjs-70321]. Remote clinics that encounter seriously injured patients and face substantial evacuation delays may reasonably upgrade intravenous access and crystalloid capability [@doi-10-1002-wjs-70321]. Hospital systems should maintain blood-transfusion capability together with infection screening and the ability to recognize and treat transfusion complications [@doi-10-1002-wjs-70321].

A laboratory study found no significant tranexamic-acid degradation after repeated freeze/thaw or heating cycles [@doi-10-1017-s1049023x19004308]. This supports chemical stability under the tested conditions but does not by itself establish a storage protocol, shelf life, clinical efficacy, or safety after every wilderness exposure pattern.

## Evidence Summary

The 2026 essential-trauma guideline is expert-consensus resource guidance directed at fixed clinics and hospitals, not prehospital wilderness care [@doi-10-1002-wjs-70321]. It rates shock assessment and control of external hemorrhage by compression as core at every facility level, but direct field applicability is limited by scope.

Wilderness management recommendations come mainly from expert reviews translating damage-control resuscitation and tactical experience into austere environments [@doi-10-1016-j-wem-2017-02-002] [@doi-10-1016-j-wem-2016-12-006]. Comparative evidence was limited for several interventions.

The systematic review of prehospital blood and fluid interventions included studies that were mostly at moderate-to-high risk of bias. It found insufficient evidence to select the blood or fluid intervention providing the greatest benefit; harms were reported infrequently [@pmid-42018698].

National EMS evidence robustly demonstrates geographic variation in prehospital time, but it is observational. Hemorrhagic-shock risk was defined using shock index rather than confirmed bleeding, and physiologic response and transfusion outcomes were unavailable [@doi-10-1111-trf-70086].

## Controversies

Whole blood and balanced components occupy a preferred place in remote damage-control recommendations, yet systematic-review evidence does not establish that prehospital whole blood reduces mortality or that any blood or fluid intervention is best [@doi-10-1016-j-wem-2017-02-002] [@pmid-42018698].

Tranexamic-acid selection is disputed. The austere-care review reports that some advocate empiric use in all trauma patients within 3 hours of injury, whereas others argue that an antifibrinolytic should be reserved for patients with hyperfibrinolysis on coagulation testing, for which no prehospital assay was available [@doi-10-1016-j-wem-2017-02-002]. Both austere reviews nonetheless recommend early tranexamic acid for significant uncontrolled bleeding when it is available, which is the basis of the guidance under Management, and the prehospital review withholds repeat dosing until thromboelastography shows hyperfibrinolysis [@doi-10-1016-j-wem-2017-02-002] [@doi-10-1016-j-wem-2016-12-006].

Permissive hypotension may reduce resuscitation-driven rebleeding in selected patients, but its safety during prolonged transport is unresolved, and the sources differ on traumatic brain injury: the austere-care review finds the data insufficient for a recommendation, whereas Tintinalli advises against its use [@doi-10-1016-j-wem-2017-02-002] [@tintinalli-ch13-fullbook]. ICAR MedCom recommends maintaining systolic blood pressure at or above 110 mmHg in traumatic brain injury and states that this need conflicts with permissive hypotension and has not been studied in adults [@doi-10-1186-s13049-020-00790-1].

Field tourniquet conversion during delayed evacuation is disputed: the austere-care review, quoting TCCC guidance, allows conversion when the patient is not in shock, the limb is not amputated and the wound can be closely monitored, whereas ICAR MedCom recommends releasing a limb tourniquet only after arrival at definitive care [@doi-10-1016-j-wem-2017-02-002] [@doi-10-1186-s13049-020-00790-1].

Prehospital methods for noncompressible torso hemorrhage remain controversial because procedural demands, ischemic risk, patient-selection difficulty, and limited comparative human data prevent confident recommendations [@doi-10-1016-j-wem-2017-02-002]. The 2020 ICAR MedCom guideline nonetheless suggests considering expandable sponges and junctional tourniquets for axillary and inguinal areas (grade 2C), and describes expandable sponges as a novel method [@doi-10-1186-s13049-020-00790-1].

## Knowledge Gaps

None of the sources reviewed is a wilderness guideline that defines the entire recognition-to-evacuation pathway. The fixed-facility guideline supplies essential resource standards, while austere recommendations rely more heavily on expert synthesis and tactical experience [@doi-10-1002-wjs-70321] [@doi-10-1016-j-wem-2017-02-002].

The austere-care review lists improved monitoring of oxygen-debt accumulation, prehospital resuscitation endpoints and goals, and the role of permissive hypotension with prolonged prehospital time among topics needing further investigation [@doi-10-1016-j-wem-2017-02-002].

No prehospital blood or fluid intervention has been established as providing the greatest patient-centered benefit [@pmid-42018698]. Comparative effectiveness, implementation, and harms data for civilian wilderness whole-blood programs remain insufficient.

For tranexamic acid, the ideal population, selection method, repeat-dose strategy, mechanism of clinical benefit, maximum trauma dose, and trauma-specific thromboembolic and seizure risks remain incompletely resolved. The evidence also does not provide population-specific field regimens for children, pregnancy, or older adults.

Effective field control of noncompressible truncal hemorrhage remains a major unmet need [@doi-10-1016-j-wem-2017-02-002].

## Field Mistakes to Avoid

- Treating a shock index threshold as proof of hemorrhage rather than a risk marker used in an observational study [@doi-10-1111-trf-70086].
- Using periodic tourniquet loosening to reperfuse a limb [@doi-10-1016-j-wem-2017-02-002].
- Converting a tourniquet when the patient remains in shock, the limb is amputated, or the wound cannot be closely monitored [@doi-10-1016-j-wem-2017-02-002].
- Releasing a tourniquet to check bleeding [@doi-10-1186-s13049-020-00790-1].
- Initiating tranexamic acid more than 3 hours after injury [@doi-10-1016-j-wem-2017-02-002] [@doi-10-1016-j-wem-2016-12-006].
- Assuming permissive hypotension has established safety during prolonged transport or traumatic brain injury [@doi-10-1016-j-wem-2017-02-002].
- Presenting prehospital whole blood as proven superior despite insufficient comparative evidence [@pmid-42018698].

## Board / Teaching Pearls

- Shock recognition in the field begins with simple circulation findings: pulse, capillary refill, skin temperature, and blood pressure [@doi-10-1002-wjs-70321].
- A study threshold is not automatically a diagnostic standard. Shock index identified a research cohort at risk; it did not confirm hemorrhage [@doi-10-1111-trf-70086].
- Hemorrhage control and resuscitation are parallel tasks, but neither replaces definitive source control [@doi-10-1016-j-wem-2017-02-002].
- In the austere-care review, tourniquet conversion requires all stated conditions: no shock, no amputation, and the ability to monitor the wound closely [@doi-10-1016-j-wem-2017-02-002]. ICAR MedCom instead recommends releasing a limb tourniquet only after arrival at definitive care [@doi-10-1186-s13049-020-00790-1].
- Tranexamic acid is time-dependent adjunctive therapy. The 2020 ICAR MedCom guideline gives 1 g intravenously over 10 minutes, followed by 1 g over 8 hours [@doi-10-1186-s13049-020-00790-1]. Separately, the prehospital review recommends considering a single 1 g early bolus en route for high-risk uncontrolled bleeding and states no administration duration; repeat dosing remains disputed [@doi-10-1016-j-wem-2016-12-006].
- Prolonged wilderness transport is precisely where confidence in permissive hypotension is weakest [@doi-10-1016-j-wem-2017-02-002].

## References

- **doi-10-1002-wjs-70321** — *Guidelines for Essential Trauma Care: Second Edition (2026)*
- **doi-10-1016-j-wem-2017-02-002** — *Remote Damage Control Resuscitation in Austere Environments*
- **doi-10-1016-j-wem-2016-12-006** — *Tranexamic Acid Use in Prehospital Uncontrolled Hemorrhage*
- **doi-10-1186-s13049-020-00790-1** — *Multiple trauma management in mountain environments - a scoping review: Evidence based guidelines of the International Commission for Mountain Emergency Medicine (ICAR MedCom)*
- **doi-10-1111-trf-70086** — *Unequal access to timely care: Geographic variation in prehospital time among injured patients at risk of hemorrhagic shock*
- **web-0080a4627d41** — *Pathophysiology of Hemorrhage as It Relates to the ...*
- **doi-10-1016-j-wem-2016-12-007** — *Fluid Resuscitation in Tactical Combat Casualty Care: Yesterday and Today*
- **pmid-42018698** — *Prehospital Emergency Medical Services Blood ...*
- **doi-10-1017-s1049023x19004308** — *Effect of Fluctuating Extreme Temperatures on Tranexamic Acid*
- **tintinalli-ch13-fullbook** — *Approach to Traumatic Shock — Tintinalli's Emergency Medicine: A Comprehensive Study Guide, 9th ed., chapter 13*
- **web-aa581a9fb28a** — *Traumatic hemorrhage and chain of survival*
- **spl-9d97790f-048b-494d-aa22-5689643a724b** — *Tranexamic acid injection — US prescribing information (DailyMed)*
