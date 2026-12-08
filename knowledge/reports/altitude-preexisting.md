---
id: altitude-preexisting
title: Preexisting Medical Conditions and High-Altitude Travel
domain: altitude
created: '2026-12-07'
last_updated: '2026-12-07'
evidence_through: '2026-12-07'
status: draft
sources:
- web-fe0e783292de
- doi-10-1161-jaha-121-023225
- doi-10-1001-jamanetworkopen-2020-7940
- aha-heart-attack-warning-signs
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Before departure
    kind: principle
    immediate_actions:
    - text: Optimize treatment and establish clinical stability before departure. Make a plan for a flare at altitude.
      claim_ids:
      - P01
      source_ids:
      - web-fe0e783292de
    - text: Even if controlled, coronary or chronic lung disease, baseline hypoxemia, obstructive sleep apnea and sickle cell trait each warrant consultation with an altitude-experienced physician.
      claim_ids:
      - P02
      source_ids:
      - web-fe0e783292de
    - text: Defer high-altitude travel for unstable angina, decompensated heart failure, severe COPD, unstable or poorly controlled asthma, or sickle cell anemia.
      claim_ids:
      - P03
      source_ids:
      - web-fe0e783292de
    - text: CDC lists myocardial infarction or stroke less than 90 days before ascent as a contraindication. Reaching that interval does not establish fitness for a particular trek.
      claim_ids:
      - P04
      - N01
      source_ids:
      - web-fe0e783292de
    - text: After acute coronary syndrome, the AHA advises delaying altitude travel at least 4 weeks after an uncomplicated event and 3 months after a complicated event.
      claim_ids:
      - P26
      - N05
      - N06
      - P04
      - N01
      source_ids:
      - doi-10-1161-jaha-121-023225
      - web-fe0e783292de
      qualifier: CDC separately lists myocardial infarction or stroke less than 90 days before ascent as a contraindication. The two issuers do not set a common minimum interval.
    - text: For stable coronary disease, use gradual ascent. CDC advises only mild exercise during the first 48 hours at altitude.
      claim_ids:
      - P27
      - N07
      - P39
      source_ids:
      - doi-10-1161-jaha-121-023225
      - web-fe0e783292de
      qualifier: The AHA advises a few acclimatization days with reduced or no exercise, especially for unfamiliar activities. Increase workload gradually as the traveler acclimatizes.
    - text: For severe obstructive sleep apnea, advise against high-altitude travel unless the traveler will receive supplemental oxygen in addition to using CPAP.
      claim_ids:
      - P06
      - P16
      source_ids:
      - web-fe0e783292de
      qualifier: With mild to moderate disease and no hypoxemia at home, some travelers may do well without CPAP at altitude.
    - text: CDC advises acetazolamide for travelers with sleep-disordered breathing planning altitude travel. The AHA advises considering acetazolamide for obstructive sleep apnea at altitude.
      claim_ids:
      - P28
      - P35
      source_ids:
      - web-fe0e783292de
      - doi-10-1161-jaha-121-023225
      qualifier: Use caution after anaphylaxis to any medication or with multiple drug allergies. In heart failure with reduced ejection fraction, concurrent diuretics raise the risks of hypokalemia and overdiuresis.
    - text: Agree on the workload, sleeping locations, route to medical care and triggers for descent before leaving.
      claim_ids:
      - P08
      source_ids:
      - doi-10-1161-jaha-121-023225
      - web-fe0e783292de
    - text: When power is unavailable, CDC describes oral appliances as useful adjuncts. Severe sleep apnea still requires supplemental oxygen with CPAP for high-altitude travel.
      claim_ids:
      - P34
      - P06
      - P38
      source_ids:
      - web-fe0e783292de
      qualifier: For each overnight stop, confirm the power and oxygen supply that the individual plan requires.
  - id: E02
    label: Change in condition on the route
    kind: situation
    evacuation_criteria:
    - text: With symptoms of altitude illness, do not ascend to sleep higher. Descend if symptoms worsen despite rest or treatment at the same elevation.
      claim_ids:
      - P09
      source_ids:
      - web-fe0e783292de
    - text: For suspected heart attack, activate emergency medical services immediately. In remote terrain, use the planned rescue contact.
      claim_ids:
      - P10
      - P33
      source_ids:
      - aha-heart-attack-warning-signs
      - doi-10-1161-jaha-121-023225
      qualifier: New or worsening anginal symptoms can trigger the agreed descent and evacuation plan.
    - text: If high-altitude pulmonary edema is suspected on a remote trek, start urgent descent with minimal exertion and give oxygen if available.
      qualifier: If immediate descent is impossible, use oxygen or a portable hyperbaric chamber if available while arranging descent.
      claim_ids:
      - P20
      source_ids:
      - web-fe0e783292de
    - text: On a remote trek, suspect high-altitude cerebral edema with new ataxia or confusion after ascent. Start urgent assisted descent with dexamethasone and supplemental oxygen if available.
      qualifier: If descent is infeasible, give dexamethasone with oxygen or a portable hyperbaric chamber if available.
      claim_ids:
      - P21
      source_ids:
      - web-fe0e783292de
    diagnostic_clues:
    - text: After recent ascent, new headache with nausea, dizziness or fatigue suggests acute mountain sickness (AMS). Headache is occasionally absent.
      claim_ids:
      - P31
      - N08
      source_ids:
      - web-fe0e783292de
      qualifier: If symptoms first appear after 3 days at altitude without further ascent, do not attribute them to AMS.
    - text: After ascent, disproportionate exertional breathlessness, new cough or reduced exercise performance can signal high-altitude pulmonary edema before breathlessness at rest.
      qualifier: Consider cardiac and lung disease as well.
      claim_ids:
      - P32
      source_ids:
      - web-fe0e783292de
      - doi-10-1161-jaha-121-023225
---

# Preexisting Medical Conditions and High-Altitude Travel

A traveler may feel well at sea level yet have little reserve for a long climb or an unplanned night higher on the route. In an adult pretravel visit, the useful question is whether this person can tolerate the intended sleeping altitude and workload, with the medications, equipment and help actually available. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225]

## 30-Second Field Summary

**Departure.** Optimize treatment and establish clinical stability before departure. Make a plan for a flare at altitude. [@web-fe0e783292de] Agree on the workload, sleeping locations, route to medical care and triggers for descent before leaving. [@doi-10-1161-jaha-121-023225] [@web-fe0e783292de] Defer high-altitude travel for unstable angina, decompensated heart failure, severe COPD, unstable or poorly controlled asthma, or sickle cell anemia. [@web-fe0e783292de]

**Recent cardiac event.** CDC lists myocardial infarction or stroke less than 90 days before ascent as a contraindication. Reaching that interval does not establish fitness for a particular trek. [@web-fe0e783292de] After acute coronary syndrome, the AHA advises delaying altitude travel at least 4 weeks after an uncomplicated event and 3 months after a complicated event. [@doi-10-1161-jaha-121-023225] For uncomplicated myocardial infarction the CDC and AHA intervals overlap and can differ. The two issuers do not set a common minimum interval. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225]

**Sleep equipment.** For severe obstructive sleep apnea, advise against high-altitude travel unless the traveler will receive supplemental oxygen in addition to using CPAP. [@web-fe0e783292de] When power is unavailable, CDC describes oral appliances as useful adjuncts. Severe sleep apnea still requires supplemental oxygen with CPAP for high-altitude travel. [@web-fe0e783292de] For each overnight stop, confirm the power and oxygen supply that the individual plan requires. [@web-fe0e783292de]

**Change on the route.** After recent ascent, new headache with nausea, dizziness or fatigue suggests acute mountain sickness (AMS). Headache is occasionally absent. If symptoms first appear after 3 days at altitude without further ascent, do not attribute them to AMS. [@web-fe0e783292de] With symptoms of altitude illness, do not ascend to sleep higher. Descend if symptoms worsen despite rest or treatment at the same elevation. [@web-fe0e783292de] New or worsening anginal symptoms can trigger the agreed descent and evacuation plan. For suspected heart attack, activate emergency medical services immediately. [@doi-10-1161-jaha-121-023225] [@aha-heart-attack-warning-signs] 

**Suspected edema on a remote trek.** After ascent, disproportionate exertional breathlessness, new cough or reduced exercise performance can signal high-altitude pulmonary edema before breathlessness at rest. Consider cardiac and lung disease as well. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225] If high-altitude pulmonary edema is suspected on a remote trek, start urgent descent with minimal exertion and give oxygen if available. If immediate descent is impossible, use oxygen or a portable hyperbaric chamber if available while arranging descent. On a remote trek, suspect high-altitude cerebral edema with new ataxia or confusion after ascent. Start urgent assisted descent with dexamethasone and supplemental oxygen if available. If descent is infeasible, give dexamethasone with oxygen or a portable hyperbaric chamber if available. [@web-fe0e783292de]

## Prevention

**Start with current function.** A long climb with a pack may exceed the reserve of someone who manages daily activities at home. Matching exertion to baseline function and planning evacuation are part of shared decision-making. Agree on the workload, sleeping locations, route to medical care and triggers for descent before leaving. A lower first camp or a less demanding route can change the exposure. Neither corrects an unstable underlying condition. [@doi-10-1161-jaha-121-023225] [@web-fe0e783292de] Ask what happens on stairs or inclines at home, what has changed since the last clinical assessment, and how far the most isolated camp lies from care. A short visit to a mountain town and a loaded traverse can pose different problems at the same elevation. [@doi-10-1161-jaha-121-023225] [@web-fe0e783292de]

**Read the conditions in their original columns.** Well-controlled asthma, mild COPD, controlled hypertension and diabetes are examples in the likely-no-extra-risk column. This designation does not replace pretravel review of the person and itinerary. Stable angina, compensated heart failure and moderate COPD warrant caution and an individualized plan. Defer high-altitude travel for unstable angina, decompensated heart failure, severe COPD, unstable or poorly controlled asthma, or sickle cell anemia. CDC lists myocardial infarction or stroke less than 90 days before ascent as a contraindication. Reaching that interval does not establish fitness for a particular trek. [@web-fe0e783292de] After acute coronary syndrome, the AHA advises delaying altitude travel at least 4 weeks after an uncomplicated event and 3 months after a complicated event. [@doi-10-1161-jaha-121-023225] For uncomplicated myocardial infarction the CDC and AHA intervals overlap and can differ. The two issuers do not set a common minimum interval. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225] The AHA recommends shared decision-making with the traveler during pretravel cardiovascular assessment and planning. [@doi-10-1161-jaha-121-023225] For stable coronary disease, use gradual ascent and increase workload gradually as the traveler acclimatizes. [@doi-10-1161-jaha-121-023225] CDC advises only mild exercise during the first 48 hours at altitude. [@web-fe0e783292de] The AHA advises a few acclimatization days with reduced or no exercise, especially for unfamiliar activities. Increase workload gradually as the traveler acclimatizes. [@doi-10-1161-jaha-121-023225] [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225] CDC distinguishes stable coronary disease after revascularization from unstable angina and a recent infarction. Revascularization alone cannot clear someone with active symptoms. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225] Someone with heart failure who has returned to their usual stable level and someone who is increasingly breathless with routine activity need different departure decisions. The latter needs evaluation for decompensation before an itinerary is endorsed. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225]

CDC lists mild pulmonary hypertension under caution and pulmonary artery systolic pressure above 60 mm Hg under contraindications. Other values require individualized assessment. Sickle cell trait calls for an altitude-experienced consultation and a management plan. CDC lists sickle cell anemia as a contraindication. [@web-fe0e783292de] Confirm maternal health and a low-risk pregnancy before altitude travel. CDC lists high-risk pregnancy as a contraindication. Discuss the difficulty of reaching obstetric care from a remote camp. CDC suggests a prudent upper sleeping elevation of 3,050 m during pregnancy. This is precautionary advice; the source describes limited evidence for brief exposure. [@web-fe0e783292de] An unreported pressure or an uncertain diagnosis cannot be used to assign a traveler to the lower-risk column. [@web-fe0e783292de]

## Clinical Presentation

**Change in condition on the route.** After recent ascent, new headache with nausea, dizziness or fatigue suggests acute mountain sickness (AMS). Headache is occasionally absent. If symptoms first appear after 3 days at altitude without further ascent, do not attribute them to AMS. [@web-fe0e783292de] After ascent, disproportionate exertional breathlessness, new cough or reduced exercise performance can signal high-altitude pulmonary edema before breathlessness at rest. Consider cardiac and lung disease as well. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225] Establish the traveler’s usual symptoms before the trip so the group can recognize a change at altitude. A new loss of exercise capacity, cough or breathlessness at rest following ascent warrants assessment for high-altitude pulmonary edema as well as cardiac or pulmonary disease. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225] The history of COPD or heart failure does not explain every new cough after ascent. Conversely, a new symptom on a mountain can still be an exacerbation of chronic disease or an acute coronary event. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225]

Altitude illness may precipitate diabetic ketoacidosis. Acetazolamide can complicate treatment of ketoacidosis. [@web-fe0e783292de] Nausea and fatigue in a traveler with diabetes deserve a glucose assessment in the context of their illness plan. A device reading outside its specified operating conditions deserves particular caution. [@web-fe0e783292de]

## Management

**Make the individual plan usable in camp.** Optimize treatment and establish clinical stability before departure. Make a plan for a flare at altitude. With diabetes, monitor blood glucose closely. Before strenuous activity at altitude, confirm the traveler is accustomed to exercise. Check the meter’s operating altitude. [@web-fe0e783292de] For a traveler with diabetes, discuss where reliable measurements can be made along the route and how the traveler ordinarily responds to illness. [@web-fe0e783292de]

**Overnight equipment.** CPAP means continuous positive airway pressure. With mild to moderate obstructive sleep apnea and no hypoxemia at home, some travelers may do well without CPAP at altitude. Individualize the sleep plan, including equipment power and oxygen supply. For severe obstructive sleep apnea, advise against high-altitude travel unless the traveler will receive supplemental oxygen in addition to using CPAP. [@web-fe0e783292de] When power is unavailable, CDC describes oral appliances as useful adjuncts. Severe sleep apnea still requires supplemental oxygen with CPAP for high-altitude travel. [@web-fe0e783292de] For each overnight stop, confirm the power and oxygen supply that the individual plan requires. [@web-fe0e783292de] A traveler with severe obstructive sleep apnea who brings a charged CPAP device but cannot obtain the planned oxygen still lacks a required part of the CDC travel plan. CDC advises acetazolamide for travelers with sleep-disordered breathing planning altitude travel. [@web-fe0e783292de] The AHA advises considering acetazolamide for obstructive sleep apnea at altitude. [@doi-10-1161-jaha-121-023225] The CDC advises caution with prior anaphylaxis to any medication or multiple drug allergies. [@web-fe0e783292de] The AHA advises caution when adding acetazolamide for a patient with reduced-ejection-fraction heart failure who already takes diuretics, given the risks of hypokalemia and excessive diuresis. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225] For patients who do not routinely use CPAP, the AHA reports that acetazolamide alone can improve sleep-related breathing and oxygenation compared with no treatment. CDC still advises oxygen with CPAP for high-altitude travel in severe obstructive sleep apnea. [@doi-10-1161-jaha-121-023225] [@web-fe0e783292de] The prescriber reviews contraindications and selects any regimen before departure. The sleep-apnea passages give no indication-specific dosing schedule, start time or regulatory indication. The CDC acute mountain sickness dosing table addresses a different indication. This medication does not replace oxygen plus CPAP in severe disease. [@doi-10-1161-jaha-121-023225] [@web-fe0e783292de]

**Make the route match the plan.** If an essential part of the agreed plan is unavailable, reassess the route with the clinician. For severe sleep apnea, an oral appliance cannot replace CPAP plus oxygen. A group leader can check that arrangements exist. The clinician and traveler make the fitness decision. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225]

## Evacuation Decision

Agree on the workload, sleeping locations, route to medical care and triggers for descent before leaving. For suspected heart attack, activate emergency medical services immediately. In remote terrain, use the planned rescue contact. [@doi-10-1161-jaha-121-023225] [@web-fe0e783292de] [@aha-heart-attack-warning-signs] New or worsening anginal symptoms can trigger the agreed descent and evacuation plan. For suspected heart attack, activate emergency medical services immediately. [@doi-10-1161-jaha-121-023225] [@aha-heart-attack-warning-signs] At a remote site, one group member needs to know how to reach rescue and which facility can receive the traveler. A fall in symptoms while arranging help does not by itself settle a suspected cardiac emergency. [@doi-10-1161-jaha-121-023225] [@aha-heart-attack-warning-signs]

With symptoms of altitude illness, do not ascend to sleep higher. Descend if symptoms worsen despite rest or treatment at the same elevation. If high-altitude pulmonary edema is suspected on a remote trek, start urgent descent with minimal exertion and give oxygen if available. If immediate descent is impossible, use oxygen or a portable hyperbaric chamber if available while arranging descent. On a remote trek, suspect high-altitude cerebral edema with new ataxia or confusion after ascent. Start urgent assisted descent with dexamethasone and supplemental oxygen if available. If descent is infeasible, give dexamethasone with oxygen or a portable hyperbaric chamber if available. [@web-fe0e783292de] Severe neurologic or pulmonary illness calls for action as soon as it is suspected. The observation rule for mild altitude symptoms belongs to a different patient. [@web-fe0e783292de]

For detailed treatment, see the companion chapters on [acute mountain sickness and cerebral edema](https://wilderness-med-os.vercel.app/topics/altitude-ams/) and [high-altitude pulmonary edema](https://wilderness-med-os.vercel.app/topics/altitude-hape/).

## Evidence Summary

Nocturnal oxygen improved overnight oxygenation and sleep-disordered breathing in selected lowland adults with COPD during short mountain-hotel stays. [@doi-10-1001-jamanetworkopen-2020-7940] The crossover study compared overnight oxygen with sham room air in lowlanders with COPD who were not receiving home oxygen and had no known sleep apnea. The COPD crossover trial studied two short stays at 2048 m in a mountain hotel. Participants were monitored by the study team. The trial supports a physiological benefit in that setting. It cannot establish that someone with severe COPD can safely attempt a remote trek. [@doi-10-1001-jamanetworkopen-2020-7940] [@web-fe0e783292de]

The American Heart Association describes selected patients with stable coronary disease who exercised at altitude without new ischemia. Stability, functional capacity and the workload tested matter when applying those observations. A successful study visit does not reproduce a medical emergency several hours from help. [@doi-10-1161-jaha-121-023225]

## Knowledge Gaps

The CDC table gives named categories, not a personal probability of harm. It does not supply a clearance rule for every severity of pulmonary hypertension or every combination of illnesses. For a borderline itinerary, document the assumption on which the decision rests, such as dependable overnight oxygen or an accessible evacuation point. Revisit the decision if that assumption changes. [@web-fe0e783292de] [@doi-10-1161-jaha-121-023225]

## References

- **web-fe0e783292de** — CDC Yellow Book, High-Altitude Travel and Altitude Illness. Preexisting medical conditions, Table 3.5.3, disease-specific advice and field treatment.
- **doi-10-1161-jaha-121-023225** — Cornwell and colleagues. Clinical Implications for Exercise at Altitude Among Individuals With Cardiovascular Disease. American Heart Association scientific statement, 2021.
- **doi-10-1001-jamanetworkopen-2020-7940** — Tan and colleagues. Effect of Nocturnal Oxygen Therapy on Nocturnal Hypoxemia and Sleep Apnea Among Patients With Chronic Obstructive Pulmonary Disease Traveling to 2048 Meters. JAMA Network Open, 2020.
- **aha-heart-attack-warning-signs** — American Heart Association. Warning Signs of a Heart Attack, Quick Facts.
