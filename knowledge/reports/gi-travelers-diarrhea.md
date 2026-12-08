---
id: gi-travelers-diarrhea
title: Travelers' Diarrhea and Field Gastroenteritis
domain: gi
created: '2026-09-11'
last_updated: '2026-09-17'
evidence_through: '2026-09-16'
status: published
sources:
- web-a273db5064c8
- istm-travelers-diarrhea-2017-fulltext
- idsa-infectious-diarrhea-2017-recommendations
- wms-water-2023-fulltext
- web-abfbbcc5a51a
- web-b0a60fd07ad4
- web-d074dedf67c6
- web-fe31ba174a61
- web-00e3cae4df6a
- who-treatment-of-diarrhoea-manual-sections
- doi-10-15585-mmwr-mm7138a2
- pmid-14769284
- pmid-10737847
- pmid-17205438
- pmid-18781873
- doi-10-3389-fphar-2024-1361501
- web-5992310c325a
- web-513f1f1d4941
- pmid-10086438
- pmid-15187057
- web-13366ddf9b6d
- web-24dbeeab3681
- wms-heat-2024
- wms-altitude-2024-fulltext
- web-65f58660ffe8
- web-a78216a111f2
- web-f24953d48cab
- web-e71fd13530f7
- web-12b76edb329e
- web-48fb7f963529
related:
- water-treatment
- gi-abdominal-pain
- heat-illness
- altitude-ams
- evac-decision
verification:
  automated: true
  verdict: pass
  sha256: ed87d2c26c3898f0a57137b111a455c58ee204e55cca3868b3925d8cc13e5923
  raw_verdict: pass
  raw_sha256: ed87d2c26c3898f0a57137b111a455c58ee204e55cca3868b3925d8cc13e5923
  verified_on: '2026-09-17'
  human_reviewed: true
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Hydration first
    kind: principle
    immediate_actions:
    - text: Replace fluid and electrolytes; oral rehydration solution is preferred
        for substantial losses when oral intake is possible.
      claim_ids:
      - c08
      source_ids:
      - web-a273db5064c8
      - idsa-infectious-diarrhea-2017-recommendations
    - text: Add 1 packet of packaged oral rehydration salts to the indicated volume
        of boiled or treated water.
      claim_ids:
      - c46
      - n19
      source_ids:
      - web-a273db5064c8
      qualifier: Use the volume stated on the package, generally 1 L.
    - text: Once rehydrated, give maintenance fluids and replace ongoing stool losses
        with oral rehydration solution until diarrhea and vomiting resolve.
      claim_ids:
      - c124
      source_ids:
      - idsa-infectious-diarrhea-2017-recommendations
      qualifier: Infants, children, and adults; IDSA strong recommendation, low-quality
        evidence.
    treatment_targets:
    - text: Nasogastric oral rehydration solution may be considered for moderate dehydration
        when oral intake cannot be tolerated.
      claim_ids:
      - c116
      source_ids:
      - idsa-infectious-diarrhea-2017-recommendations
      qualifier: In infants, children, and adults with moderate dehydration, or children
        with normal mental status who are too weak or refuse to drink adequately;
        IDSA weak recommendation, low-quality evidence.
    - text: Use isotonic intravenous fluid for severe dehydration, shock, ileus, or
        altered mental status with failed oral rehydration.
      claim_ids:
      - c09
      source_ids:
      - idsa-infectious-diarrhea-2017-recommendations
  - id: E02
    label: Treat by functional severity
    kind: principle
    diagnostic_clues:
    - text: All dysentery is severe.
      claim_ids:
      - c03
      qualifier: 'Within the functional classification: mild is tolerable without
        activity interference; moderate is distressing or interfering; severe is incapacitating
        or activity-preventing.'
      source_ids:
      - web-a273db5064c8
      - istm-travelers-diarrhea-2017-fulltext
    warnings:
    - text: Do not use antibiotics for mild travelers’ diarrhea.
      claim_ids:
      - c10
      qualifier: Use supportive fluids and consider loperamide or bismuth subsalicylate
        instead.
      source_ids:
      - web-a273db5064c8
      - istm-travelers-diarrhea-2017-fulltext
    immediate_actions:
    - text: Antibiotics may be used for moderate travelers’ diarrhea after balancing
        faster recovery against treatment harms.
      claim_ids:
      - c11
      source_ids:
      - web-a273db5064c8
      - istm-travelers-diarrhea-2017-fulltext
    - text: Use antibiotics for severe travelers’ diarrhea; azithromycin is preferred,
        particularly with dysentery or fever.
      claim_ids:
      - c12
      source_ids:
      - web-a273db5064c8
      - istm-travelers-diarrhea-2017-fulltext
    medications:
    - drug: azithromycin
      role: first_line
      role_claim_ids:
      - c12
      regimens:
      - numeric_claim_id: n22
        indication: Acute travelers’ diarrhea
        population: Adults with antibiotic-treated acute travelers’ diarrhea
        dose: 1,000 mg
        route: oral
        frequency: single or divided dose on the same day
        qualifier: Adult dosing. Children are dosed by weight; see the pediatric entry.
        source_ids:
        - web-a273db5064c8
      - numeric_claim_id: n23
        indication: Acute travelers’ diarrhea
        population: Adults with antibiotic-treated acute travelers’ diarrhea
        dose: 500 mg
        route: oral
        frequency: once daily for 3 days
        qualifier: Adult dosing. Children are dosed by weight; see the pediatric entry.
        source_ids:
        - web-a273db5064c8
    - drug: loperamide
      role: adjunct
      role_claim_ids:
      - c14
      regimens:
      - numeric_claim_id: n20
        indication: Symptomatic treatment of travelers’ diarrhea
        population: Adult travelers eligible for antimotility therapy
        dose: 4 mg initially, then 2 mg after each loose stool; maximum 16 mg in a
          24-hour period
        route: oral
        frequency: after each loose stool
        source_ids:
        - web-a273db5064c8
        - istm-travelers-diarrhea-2017-fulltext
  - id: E03
    label: Do not mask invasive disease
    kind: situation
    warnings:
    - text: Do not use antimotility therapy alone with bloody diarrhea or fever.
      claim_ids:
      - c15
      source_ids:
      - web-a273db5064c8
      - idsa-infectious-diarrhea-2017-recommendations
    - text: Avoid antimicrobial therapy when STEC/EHEC is confirmed or suspected because
        of hemolytic uremic syndrome risk.
      claim_ids:
      - c17
      source_ids:
      - idsa-infectious-diarrhea-2017-recommendations
      - web-d074dedf67c6
    - text: Avoid antimotility agents in suspected or confirmed STEC because they
        may increase the risk of hemolytic uremic syndrome.
      claim_ids:
      - c111
      source_ids:
      - web-65f58660ffe8
      qualifier: Tennessee Department of Health provider guidance, attributing the
        advice to CDC.
    - text: Do not use rifaximin or rifamycin SV when invasive diarrhea is suspected.
      claim_ids:
      - c16
      source_ids:
      - web-a273db5064c8
  - id: E04
    label: Pediatric red flags
    kind: situation
    evacuation_criteria:
    - text: Obtain medical attention for moderate or severe dehydration, bloody diarrhea,
        significant fever, or persistent vomiting that prevents oral hydration.
      claim_ids:
      - c37
      qualifier: In an infant or child.
      source_ids:
      - web-fe31ba174a61
    - text: Severe dehydration is a medical emergency.
      claim_ids:
      - c37
      qualifier: In an infant or child; the other listed findings are triggers for
        medical attention.
      source_ids:
      - web-fe31ba174a61
    warnings:
    - text: IDSA recommends against pediatric antimotility drugs; CDC permits cautious
        selected use but acknowledges limited evidence.
      claim_ids:
      - c21
      qualifier: Authoritative pediatric guidance conflicts, and CDC identifies contraindication
        in the youngest children.
      source_ids:
      - idsa-infectious-diarrhea-2017-recommendations
      - web-a273db5064c8
      - web-fe31ba174a61
    medications:
    - drug: azithromycin
      role: first_line
      role_claim_ids:
      - c20
      regimens:
      - numeric_claim_id: n31
        indication: Pediatric travelers’ diarrhea
        population: Children with moderate to severe travelers’ diarrhea when an antibiotic
          is indicated
        dose: 10 mg/kg
        route: oral
        frequency: single daily dose for 3 days
        source_ids:
        - web-fe31ba174a61
  - id: E05
    label: Outbreak control
    kind: situation
    immediate_actions:
    - text: Report cases rapidly, separate ill people, disinfect water, clean and
        disinfect surfaces and toilet areas soiled by vomit or feces, and minimize
        contact between groups.
      claim_ids:
      - c35
      - c52
      qualifier: For suspected backcountry norovirus outbreaks.
      source_ids:
      - doi-10-15585-mmwr-mm7138a2
      - web-00e3cae4df6a
    - text: Wash hands with soap and water; alcohol-based sanitizer can be used between
        washes but is not a substitute for norovirus.
      claim_ids:
      - c28
      source_ids:
      - web-00e3cae4df6a
      - web-b0a60fd07ad4
    - text: People sick with norovirus should not make, serve, or touch food for others,
        and should avoid preparing food for others for at least 2 days (48 hours)
        after symptoms end.
      claim_ids:
      - c118
      - n91
      source_ids:
      - web-a78216a111f2
  - id: E06
    label: Look beyond the gut
    kind: situation
    diagnostic_clues:
    - text: Fever and influenza-like symptoms such as chills, headache, myalgias,
        and malaise suggest malaria.
      claim_ids:
      - c99
      source_ids:
      - web-13366ddf9b6d
      qualifier: After travel to a malaria-endemic area.
    - text: Fever, malaise, anorexia, nausea, and abdominal discomfort followed within
        days by dark urine and jaundice suggest hepatitis A.
      claim_ids:
      - c101
      source_ids:
      - web-24dbeeab3681
    - text: Heat stress can cause gastrointestinal symptoms such as cramping, nausea,
        and diarrhea.
      claim_ids:
      - c97
      source_ids:
      - wms-heat-2024
    - text: Acute mountain sickness is headache plus other symptoms such as nausea
        or vomiting, fatigue, lassitude, or dizziness.
      claim_ids:
      - c98
      source_ids:
      - wms-altitude-2024-fulltext
      qualifier: Consider after recent ascent; nausea or vomiting without headache
        does not meet this classification.
    - text: Antimicrobial use during the first days of diarrhea might alter intestinal
        flora and lead to diarrhea symptoms.
      claim_ids:
      - c103
      source_ids:
      - web-d074dedf67c6
    - text: Clostridioides difficile-associated diarrhea can occur during or after
        antibiotic use, including malaria chemoprophylaxis.
      claim_ids:
      - c102
      source_ids:
      - web-d074dedf67c6
    evacuation_criteria:
    - text: Suspected or confirmed malaria is a medical emergency requiring urgent
        intervention; seek the best available medical services as soon as possible,
        even if still traveling.
      claim_ids:
      - c93
      source_ids:
      - web-13366ddf9b6d
      qualifier: Consider it with fever after travel to a malaria-endemic area.
  - id: E07
    label: Higher-risk travelers
    kind: situation
    evacuation_criteria:
    - text: Older travellers, young children, infants, and others in whom dehydration
        may be more serious must seek early medical advice if not tolerating fluids
        or showing signs of dehydration.
      claim_ids:
      - c125
      source_ids:
      - web-12b76edb329e
      qualifier: UK national travel-health guidance; signs include great thirst, sunken
        eyes, or dry skin with reduced elasticity.
    - text: Older adults, pregnant women, and adults with a weakened immune system
        or another health condition should see a doctor right away if they have any
        symptoms of viral gastroenteritis.
      claim_ids:
      - c126
      source_ids:
      - web-48fb7f963529
      qualifier: U.S. patient guidance on viral gastroenteritis, not specific to travel;
        no time or distance threshold.
published: '2026-09-17'
---

## 30-Second Field Summary

- **Hydration first:** Replace fluid and electrolytes. Use packaged oral rehydration salts mixed with the indicated volume of boiled or treated water when losses are substantial and oral intake is possible.[@web-a273db5064c8] Severe dehydration, shock, ileus, or altered mental status with failed oral rehydration requires isotonic intravenous fluid.[@idsa-infectious-diarrhea-2017-recommendations]
- **Treat by functional severity:** Mild travelers’ diarrhea is tolerable and does not interfere with activities; moderate illness is distressing or interferes; severe illness is incapacitating or prevents activities, and all dysentery is severe.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext] Do not use antibiotics for mild illness; they may be used for moderate illness and should be used for severe illness, with azithromycin preferred.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]
- **Do not mask invasive disease:** Do not use antimotility therapy alone when diarrhea is bloody or accompanied by fever.[@web-a273db5064c8][@idsa-infectious-diarrhea-2017-recommendations] Avoid antibiotics when STEC/EHEC is suspected because of hemolytic uremic syndrome risk.[@idsa-infectious-diarrhea-2017-recommendations][@web-d074dedf67c6] Avoid antimotility agents too when STEC is suspected or confirmed: Tennessee Department of Health provider guidance attributes that advice to CDC,[@web-65f58660ffe8] and CDC clinician guidance states that in STEC infection they may increase the risk of toxic megacolon, hemolytic uremic syndrome, and neurologic complications.[@web-5992310c325a]
- **Pediatric red flags:** An infant or child with moderate or severe dehydration, bloody diarrhea, significant fever, or persistent vomiting that prevents oral hydration should receive medical attention; severe dehydration is a medical emergency.[@web-fe31ba174a61]
- **Look beyond the gut:** Fever and influenza-like symptoms after travel to a malaria-endemic area should raise concern for malaria, and suspected malaria is a medical emergency.[@web-13366ddf9b6d] Hepatitis A (nausea and abdominal discomfort before dark urine and jaundice), heat stress, nausea or vomiting with headache after recent ascent (acute mountain sickness requires headache), and recent antimicrobial use, including malaria chemoprophylaxis, can each explain gastrointestinal symptoms.[@web-24dbeeab3681][@wms-heat-2024][@wms-altitude-2024-fulltext][@web-d074dedf67c6]
- **Higher-risk travelers:** UK travel-health guidance says older travellers, young children, infants, and others in whom dehydration may be more serious must seek early medical advice if they are not tolerating fluids or are showing signs of dehydration.[@web-12b76edb329e] U.S. patient guidance on viral gastroenteritis, not specific to travel, advises older adults, pregnant women, and adults with a weakened immune system or another health condition to see a doctor right away if they have any symptoms.[@web-48fb7f963529]
- **Outbreak control:** In a suspected backcountry norovirus outbreak, separate ill travelers promptly, use soap-and-water hand hygiene, disinfect shared water and contaminated surfaces, report cases rapidly, and minimize contact between groups.[@doi-10-15585-mmwr-mm7138a2] People sick with norovirus should not make, serve, or touch food for others, and should avoid preparing food for others for at least **2 days (48 hours)** after symptoms end.[@web-a78216a111f2]

## Why It Matters

Travelers’ diarrhea is a clinical syndrome caused by diverse intestinal pathogens and remains the most predictable travel-related illness.[@web-a273db5064c8] Field gastroenteritis is broader: it includes diarrheal or vomiting illness arising within a backpacking group, river trip, hut, camp, or expedition. The syndromes overlap in hydration and severity-based management, but they are not interchangeable. Classic travelers’ diarrhea is managed primarily according to functional impact; a field outbreak also demands control of person-to-person, food, water, vomit, and surface transmission.

The wilderness consequence is not simply stool output. Diarrhea and vomiting can disable safe travel, exhaust limited treated-water supplies, contaminate shared equipment, and turn one patient into a group-level incident. Close quarters and constrained hygiene particularly amplify norovirus transmission.[@web-00e3cae4df6a][@doi-10-15585-mmwr-mm7138a2]

## Epidemiology and Risk Factors

Travelers’ diarrhea follows exposure to contaminated food, water, or hands in settings where sanitation, refrigeration, food handling, or water treatment is inadequate. Restaurant hygiene and sanitation infrastructure often remain outside the traveler’s control, which is why careful behavior reduces but cannot eliminate risk.[@web-a273db5064c8] Bacteria are thought to account for **≥75%–90%** of travelers’ diarrhea cases and viruses for at least **10%–25%**, which is why severity-based antibiotic decisions have a rationale even though viral and protozoal illness also occur.[@web-a273db5064c8] Viral travelers’ diarrhea can be caused by several pathogens, most notably norovirus, but also astrovirus, sapovirus, and rotavirus.[@web-a273db5064c8]

Backcountry risk is similarly distributed across several pathways. Surface water may be contaminated by agricultural use, animals, or upstream human activity, and its microbiologic safety cannot be judged by appearance, smell, or taste.[@wms-water-2023-fulltext] Among Appalachian Trail backpackers, consistent water treatment and better hand and cookware hygiene were associated with less diarrhea, although the observational design cannot establish causation.[@pmid-14769284]

Norovirus illustrates the group-risk problem. It spreads through direct contact, contaminated food or water, fomites, and aerosols of vomitus; camps and other close-quarter environments facilitate secondary transmission.[@web-00e3cae4df6a] A backcountry outbreak investigation demonstrated how illness could propagate among rafters and backpackers, although norovirus was inferred from clinical features and pooled portable-toilet specimens rather than individual patient specimens.[@doi-10-15585-mmwr-mm7138a2]

## Pathophysiology

The most clinically useful causal chain is straightforward. Enteric infection or ingested toxin produces diarrhea, vomiting, or both. Water and electrolytes are then lost in stool and vomitus; if intake does not replace those losses, an intravascular and total-body deficit develops. Progressive dehydration can culminate in diminished consciousness, poor perfusion, reduced urine output, and hypovolemic shock.[@who-treatment-of-diarrhoea-manual-sections]

Oral rehydration works despite ongoing diarrhea because glucose absorption promotes small-intestinal sodium and water absorption. Reduced-osmolarity oral rehydration solution also replaces potassium and provides citrate for base deficit.[@who-treatment-of-diarrhoea-manual-sections] This is supportive physiology: oral rehydration does not identify or eradicate the pathogen, but it interrupts the pathway from gastrointestinal loss to circulatory failure.

Illness phenotype depends on the agent and host. Toxin-mediated foodborne illness can produce abrupt vomiting and diarrhea without requiring mucosal invasion. Invasive or inflammatory syndromes are more likely to produce blood, fever, severe cramping, tenderness, or systemic illness.[@web-a273db5064c8][@idsa-infectious-diarrhea-2017-recommendations] Protozoal disease tends to emerge later and persist, so an illness beginning immediately after drinking stream water is temporally inconsistent with the usual incubation of protozoal travelers’ diarrhea.[@web-a273db5064c8]

The model has limits. Functional severity does not reveal the pathogen, and field findings cannot reliably distinguish every antibiotic-responsive invasive infection from STEC/EHEC, in which antibiotics may increase harm. That uncertainty is why blood or fever changes testing and treatment.[@idsa-infectious-diarrhea-2017-recommendations]

## Clinical Presentation

WHO defines diarrhea as the passage of unusually loose or watery stools, usually at least **three** in a **24-hour** period; stool consistency is more important than the number of stools, and frequent formed stools are not diarrhea.[@who-treatment-of-diarrhoea-manual-sections] For treatment decisions in travelers’ diarrhea, functional impact is more useful than a stool-count threshold:

- **Mild:** tolerable, not distressing, and does not interfere with planned activities.
- **Moderate:** distressing or interferes with planned activities.
- **Severe:** incapacitating or completely prevents planned activities; all dysentery is severe.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]

Dysentery means the passage of stools that contain gross blood admixed with stool in the commode, often with more severe constitutional symptoms including fever.[@istm-travelers-diarrhea-2017-fulltext] Normal-appearing stools with streaks of blood on the toilet paper may represent bleeding haemorrhoids rather than dysentery.[@istm-travelers-diarrhea-2017-fulltext]

In wilderness terms, ask whether the patient can continue the itinerary, participate in group travel, hydrate, and move safely. These questions translate the source definition rather than replace it.

Timing can refine—but not prove—the differential. Toxin-mediated illness generally begins within hours and usually resolves spontaneously within **12–24 hours**.[@web-a273db5064c8] Bacterial and viral travelers’ diarrhea generally incubates for **6–96 hours**, whereas protozoal illness generally incubates for **1–2 weeks**.[@web-a273db5064c8] Persistent travelers’ diarrhea is diarrhea lasting **≥2 weeks**, or **14 days** or longer.[@istm-travelers-diarrhea-2017-fulltext][@idsa-infectious-diarrhea-2017-recommendations]

## Field Assessment

Field assessment rests on functional severity (mild, moderate, or severe by effect on planned activity) and on hydration, not on a guess at the organism. People of all ages with acute diarrhea should be evaluated for dehydration, which increases the risk of life-threatening illness and death, especially among the young and older adults.[@idsa-infectious-diarrhea-2017-recommendations] Fluid and electrolyte replacement matters most in young children, older adults, and adults with chronic medical illness,[@web-a273db5064c8] and pregnant travelers with diarrhea might be more vulnerable to dehydration than non-pregnant travelers.[@web-513f1f1d4941] Note also gross blood, fever, severe cramping or tenderness, and signs of sepsis.[@idsa-infectious-diarrhea-2017-recommendations]

The evidence for bedside findings differs by age, so each finding below is given with the population in which it was studied:

- **Adults:** a systematic review of adult bedside findings (held in this evidence base only as its abstract) reports that in patients with vomiting, diarrhea, or decreased oral intake, a dry axilla supports hypovolemia, whereas moist mucous membranes and a tongue without furrows argue against it, and that capillary refill time and poor skin turgor have no proven diagnostic value in adults.[@pmid-10086438] In these patients few physical findings have proven utility, and the review advises measuring serum electrolytes, blood urea nitrogen, and creatinine when diagnostic certainty is required. The postural pulse and postural dizziness findings it reports were established for suspected blood loss, including phlebotomy of healthy volunteers, not for vomiting or diarrhea.[@pmid-10086438]
- **Children:** WHO’s assessment chart grades dehydration by general condition, eyes, thirst and ability to drink, and skin pinch.[@who-treatment-of-diarrhoea-manual-sections] Two or more signs in the severe column indicate severe dehydration; if not, two or more signs from the some-dehydration and severe columns indicate some dehydration; otherwise the child has no signs of dehydration.[@who-treatment-of-diarrhoea-manual-sections] WHO relates these grades in children to estimated fluid deficits of **<5%** of body weight (**<50 ml/kg**) for no signs of dehydration, **5–10%** (**50–100 ml/kg**) for some dehydration, and **>10%** (**>100 ml/kg**) for severe dehydration.[@who-treatment-of-diarrhoea-manual-sections] These grades and deficits come from WHO’s chart for children; the admitted evidence does not apply them to adults. In young children, the initial assessment should focus on capillary refill time, skin turgor, and respiratory pattern, and combinations of examination signs perform markedly better than any individual sign; the imprecision of available tests limits estimation of the exact degree of dehydration.[@pmid-15187057] An infant or child with signs of moderate to severe dehydration—irritability or lethargy, markedly decreased urine output, dry mucous membranes, reduced skin turgor, delayed capillary refill, or cool extremities—needs medical attention.[@web-fe31ba174a61]

A detailed clinical and exposure history should be obtained from people with diarrhea under any circumstances, including when there is a history of similar illness in others.[@idsa-infectious-diarrhea-2017-recommendations] In a wilderness group that history covers companions, shared meals, untreated water and contact with vomit or diarrhea.

Most uncomplicated travelers’ diarrhea does not require diagnostic testing. Microbiologic evaluation is warranted after return for severe or persistent symptoms or failure of empiric therapy.[@istm-travelers-diarrhea-2017-fulltext][@idsa-infectious-diarrhea-2017-recommendations] Fever, bloody or mucoid stool, severe cramping or tenderness, or signs of sepsis warrant stool testing for clinically consequential enteropathogens.[@idsa-infectious-diarrhea-2017-recommendations]

## Differential Diagnosis

**Toxin-mediated foodborne illness** generally causes symptoms within a few hours of exposure; vomiting and diarrhea can both be present, and symptoms usually resolve spontaneously within **12–24 hours**.[@web-a273db5064c8]

**Acute bacterial or viral gastroenteritis** has an incubation period of **6–96 hours**. Blood, fever, severe pain, or sepsis raises concern for invasive or inflammatory disease; illness spreading within a group in close quarters is consistent with norovirus but does not establish it.[@web-a273db5064c8][@web-00e3cae4df6a]

**STEC/EHEC** must be considered when bloody diarrhea occurs, particularly when the epidemiologic history is compatible. Because definitive distinction generally requires testing, the field implication is caution: avoid antimicrobial therapy for suspected STEC/EHEC because of hemolytic uremic syndrome risk,[@idsa-infectious-diarrhea-2017-recommendations][@web-d074dedf67c6] and avoid antimotility agents in suspected or confirmed STEC, as Tennessee Department of Health provider guidance attributes to CDC.[@web-65f58660ffe8]

**Protozoal disease**, especially giardiasis, becomes more likely as illness persists. Giardia may produce fatty stools, flatulence, or upper gastrointestinal symptoms. In the absence of diagnostics, given how often Giardia causes persistent travelers’ diarrhea, CDC regards empiric antigiardial therapy as a reasonable option in the appropriate clinical setting; named options include metronidazole, nitazoxanide, and tinidazole, but this evidence packet does not provide a Giardia regimen.[@web-d074dedf67c6][@web-a273db5064c8]

**Other protozoa** are identified by stool testing rather than by field findings. *Entamoeba histolytica* causes intestinal illness ranging from mild diarrhea to dysentery; stool PCR, microscopy, or enzyme immunoassay can diagnose it, but microscopy cannot distinguish it from some non-pathogenic *Entamoeba* species, and treatment is metronidazole followed by an intraluminal agent such as paromomycin or iodoquinol.[@web-d074dedf67c6] Most *Cryptosporidium* infections are asymptomatic or self-limited, and symptoms may include watery diarrhea, nausea, or abdominal cramping; most immunocompetent people recover with oral rehydration alone, and nitazoxanide may be used for persistent symptoms.[@web-d074dedf67c6] *Cyclospora* is generally acquired from contaminated food, is an increasingly recognized cause of persistent diarrhea in returning travelers, has chlorine-resistant oocysts, is diagnosed by stool PCR or microscopy, and is treated with trimethoprim-sulfamethoxazole.[@web-d074dedf67c6] The evidence packet names these agents but provides no doses.

**Post-infectious or unmasked gastrointestinal disease** enters the differential when symptoms persist. Ongoing infection, previously unrecognized gastrointestinal disease, and post-infectious phenomena are the principal categories.[@web-d074dedf67c6] Idiopathic inflammatory bowel disease, including Crohn’s disease, microscopic colitis, and ulcerative colitis, can occur after acute travelers’ diarrhea.[@web-d074dedf67c6]

**Noninfectious and systemic mimics** can present with diarrhea, vomiting, or abdominal symptoms and change disposition:

- **Heat illness:** during heat stress, splanchnic perfusion falls as blood is shunted to the periphery, which can cause cramping, nausea, and diarrhea.[@wms-heat-2024]
- **Altitude illness:** acute mountain sickness is classified by headache plus other symptoms such as nausea or vomiting, fatigue, lassitude, or dizziness, so vomiting after recent ascent should prompt that assessment.[@wms-altitude-2024-fulltext]
- **Malaria:** malaria is characterized by fever and influenza-like symptoms, and suspected or confirmed malaria—especially *P. falciparum*—is a medical emergency requiring urgent intervention.[@web-13366ddf9b6d] In a child with diarrhoea, fever may be caused by severe dehydration or by a non-intestinal infection such as malaria or pneumonia.[@who-treatment-of-diarrhoea-manual-sections]
- **Hepatitis A:** abrupt fever, malaise, anorexia, nausea, and abdominal discomfort are followed within a few days by dark urine and jaundice.[@web-24dbeeab3681]
- **Medication effect:** antimicrobial use during the first days of diarrhea might alter intestinal flora and lead to diarrhea symptoms, and *Clostridioides difficile*-associated diarrhea can occur during or after antibiotic use, including malaria chemoprophylaxis.[@web-d074dedf67c6] Atovaquone-proguanil is well tolerated and its side effects are rare; the most common adverse effects reported are abdominal pain, nausea, vomiting, and headache.[@web-13366ddf9b6d]
- **Surgical abdomen and systemic infection:** *Yersinia* infection can cause persistent abdominal pain, including right lower quadrant pain in school-aged children that mimics appendicitis;[@idsa-infectious-diarrhea-2017-recommendations] signs of septicemia or systemic infection warrant blood cultures.[@idsa-infectious-diarrhea-2017-recommendations] The admitted evidence provides no field features that reliably separate infectious gastroenteritis from appendicitis or another surgical abdomen, but unstable vital signs, signs of peritonitis, or a suspected life-threatening abdominal condition such as bowel obstruction or perforation require urgent or surgical evaluation.[@web-f24953d48cab]

## Management

### Rehydration

Fluid and electrolyte replacement is foundational. Reduced-osmolarity oral rehydration solution is first-line treatment for mild to moderate dehydration when oral intake is possible.[@web-a273db5064c8][@idsa-infectious-diarrhea-2017-recommendations] Mix **1 packet** of packaged oral rehydration salts into the volume stated on the package, generally **1 L**, using boiled or otherwise treated water.[@web-a273db5064c8]

When packaged oral rehydration salts are unavailable, mild illness can be managed with any preferred liquid, including sports drinks, although overly sweet drinks such as sodas can cause osmotic diarrhea if consumed in quantity.[@web-a273db5064c8] WHO’s pediatric home-therapy guidance favors fluids that normally contain salt—salted rice water, a salted yoghurt drink, or vegetable or chicken soup with salt—and advises avoiding drinks sweetened with sugar, such as commercial carbonated beverages, commercial fruit juices, and sweetened tea, which can cause osmotic diarrhoea and hypernatraemia, as well as coffee and other drinks with stimulant, diuretic, or purgative effects.[@who-treatment-of-diarrhoea-manual-sections] In children, food high in simple sugars, such as undiluted apple juice, gelatins, and soft drinks, should be limited.[@web-fe31ba174a61]

Vomiting often occurs early in oral rehydration, especially when children drink the solution too quickly, but rarely prevents success because most of the fluid is absorbed; older children and adults may take frequent sips from a cup.[@who-treatment-of-diarrhoea-manual-sections] If a child vomits, wait **5–10 minutes** and then resume oral rehydration solution more slowly.[@who-treatment-of-diarrhoea-manual-sections] An infant or child with persistent vomiting that prevents oral hydration should receive medical attention.[@web-fe31ba174a61]

When oral rehydration is not enough, IDSA gives an intermediate option before intravenous therapy: nasogastric administration of oral rehydration solution may be considered in infants, children, and adults with moderate dehydration who cannot tolerate oral intake, or in children with normal mental status who are too weak or refuse to drink adequately. This is a weak recommendation based on low-quality evidence.[@idsa-infectious-diarrhea-2017-recommendations]

Once the patient is rehydrated, IDSA recommends maintenance fluids and replacement of ongoing stool losses with oral rehydration solution in infants, children, and adults until diarrhea and vomiting resolve, a strong recommendation based on low-quality evidence.[@idsa-infectious-diarrhea-2017-recommendations]

For some dehydration, the WHO manual estimates an initial oral rehydration requirement of **75 ml/kg over the first 4 hours**. During initial rehydration, adults may consume up to **750 ml/hour** and children up to **20 ml/kg/hour** if necessary.[@who-treatment-of-diarrhoea-manual-sections] These quantities come from a low-resource diarrhea manual that is pediatric-focused and not specific to travelers’ diarrhea.

Severe dehydration, shock, ileus, or altered mental status with failure of oral rehydration requires isotonic intravenous fluid.[@idsa-infectious-diarrhea-2017-recommendations] The WHO Plan C regimen specifies **Ringer’s Lactate Solution 100 ml/kg intravenously**, divided into **30 ml/kg** followed by **70 ml/kg**: for infants under 12 months the first portion runs over **1 hour** and the remainder over **5 hours**; for patients aged 12 months or older, over **30 minutes** and **2½ hours**.[@who-treatment-of-diarrhoea-manual-sections] Reassess every **15–30 minutes** until a strong radial pulse is present, then at least **every hour** to confirm that hydration is improving; if it is not, give the IV drip more rapidly.[@who-treatment-of-diarrhoea-manual-sections] This is staged resuscitation guidance, not an evacuation substitute.

Children should begin oral rehydration early and continue breastfeeding or their usual age-appropriate diet.[@web-fe31ba174a61][@who-treatment-of-diarrhoea-manual-sections] WHO Plan A advises **50–100 ml** after each loose stool for children under **2 years**, and **100–200 ml** after each loose stool for children aged **2 up to 10 years**, when there are no signs of dehydration.[@who-treatment-of-diarrhoea-manual-sections] The WHO manual also recommends oral zinc **10–20 mg/day for 10 to 14 days** for children with diarrhea.[@who-treatment-of-diarrhoea-manual-sections]

### Antibiotics by functional severity

Not every case of travelers’ diarrhea needs an antibiotic; the decision follows functional severity.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]

- **Mild:** antibiotics are not recommended. Fluids, loperamide, or bismuth subsalicylate may be considered.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]
- **Moderate:** an antibiotic may be used after weighing faster recovery against adverse effects, microbiome disruption, and acquisition of antimicrobial-resistant organisms. The ISTM recommendation is weak with moderate-quality evidence.[@istm-travelers-diarrhea-2017-fulltext]
- **Severe:** antibiotics should be used; this is a strong ISTM recommendation supported by high-quality evidence. Azithromycin is preferred, particularly for dysentery or febrile diarrhea.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]

When tolerated, single-dose antibiotic regimens may be used for moderate or severe travelers’ diarrhea and are considered equivalent to multidose regimens.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext] CDC-listed oral regimens for adults are:

- **Azithromycin:** **1,000 mg** as a single or divided dose on the same day, or **500 mg once daily for 3 days**.[@web-a273db5064c8]
- **Ciprofloxacin:** **750 mg** as a single dose, or **500 mg twice daily for 3 days**.[@web-a273db5064c8]
- **Levofloxacin:** **500 mg once daily for 1–3 days**.[@web-a273db5064c8]
- **Rifamycin SV:** **388 mg twice daily for 3 days** in adults with noninvasive acute travelers’ diarrhea.[@web-a273db5064c8]
- **Rifaximin:** **200 mg three times daily for 3 days** for noninvasive acute travelers’ diarrhea.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]

Those are adult doses. In children, CDC pediatric travel guidance describes azithromycin **10 mg/kg** as a single daily dose for **3 days** when an antibiotic is used for moderate to severe diarrhea.[@web-fe31ba174a61] Fluoroquinolones, including ciprofloxacin and levofloxacin, are not FDA-approved for this purpose in children aged **<18 years**, and CDC generally does not recommend them as empiric pediatric treatment.[@web-fe31ba174a61] Rifaximin is approved only from age **≥12 years**, and only for noninvasive strains of *Escherichia coli*; rifamycin SV is approved only for adults aged **≥18 years**.[@web-a273db5064c8][@web-fe31ba174a61]

If symptoms have not resolved **24 hours** after a nominal single-dose regimen, daily dosing may be continued for up to **3 days** using the listed multidose-course dose.[@web-a273db5064c8]

Azithromycin is the preferred severe-disease agent and is favored where fluoroquinolone-resistant organisms are likely.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext] Its clinical role is pathogen-directed shortening of susceptible bacterial illness rather than rehydration or immediate symptom suppression. The cited guidance does not establish its molecular mechanism specifically in travelers’ diarrhea. Nausea and QT-related risk remain part of selection.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]

Fluoroquinolones remain options for selected nondysenteric illness, but resistance—particularly involving Campylobacter in South and Southeast Asia—and adverse effects substantially narrow their empiric role. The class carries concerns including tendinopathy, QT prolongation, microbiome disruption, resistant-organism acquisition, and C. difficile infection.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext] A Thailand field-clinic trial favored azithromycin over levofloxacin in a setting with prevalent Campylobacter and fluoroquinolone resistance, but generalizability beyond that population and resistance environment is limited.[@pmid-17205438]

Rifaximin and rifamycin SV are both nonabsorbable antibiotics; rifamycin SV has an enteric coating that targets delivery to the distal small bowel and colon, and is approved for travelers’ diarrhea caused by noninvasive strains of *E. coli* in adults.[@web-a273db5064c8] The ISTM panel describes rifaximin, as a nonabsorbable antibiotic, as having an extremely favorable safety profile;[@istm-travelers-diarrhea-2017-fulltext] the admitted evidence makes no equivalent safety statement for rifamycin SV. As a clinical restriction rather than a demonstrated mechanism, neither should be used when Campylobacter, Salmonella, Shigella, or another invasive cause is suspected.[@web-a273db5064c8] A patient in the field often cannot establish that distinction.

### Loperamide

Loperamide treats symptoms; it does not eradicate the pathogen or correct dehydration. Its adult oral regimen is **4 mg initially**, then **2 mg after each loose stool**, with a maximum of **16 mg in a 24-hour period**.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext] Therapeutic effect takes approximately **1 to 2 hours**, so repeat dosing should be spaced accordingly.[@istm-travelers-diarrhea-2017-fulltext]

Loperamide may be used alone for appropriate mild or moderate watery travelers’ diarrhea and as an adjunct to antibiotics for moderate or severe disease.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext] Adjunctive use improves early clinical cure compared with antibiotics alone.[@pmid-18781873] Do not use antimotility therapy alone when diarrhea is bloody or accompanied by fever,[@web-a273db5064c8][@idsa-infectious-diarrhea-2017-recommendations] and avoid it entirely when STEC is suspected or confirmed, as Tennessee Department of Health provider guidance attributes to CDC.[@web-65f58660ffe8]

Pediatric guidance conflicts. IDSA recommends against antimotility drugs in children, whereas CDC travel guidance permits cautious use in selected children while acknowledging sparse evidence; loperamide is contraindicated for children aged **<2 years** because of the risks for respiratory depression and serious cardiac events.[@idsa-infectious-diarrhea-2017-recommendations][@web-fe31ba174a61] If pediatric antimotility treatment is considered under CDC travel guidance, it is limited to **24–48 hours**.[@web-fe31ba174a61]

### Pediatric antibiotics

When antibiotic treatment is required for moderate to severe travelers’ diarrhea in younger children, azithromycin is the usual empiric first-line agent, but the evidence is limited and largely extrapolated from adults.[@web-a273db5064c8][@web-fe31ba174a61] CDC pediatric travel guidance describes oral azithromycin **10 mg/kg once daily for 3 days**.[@web-fe31ba174a61]

### Pregnancy and higher-risk travelers

For pregnant travelers, the treatment of choice for travelers’ diarrhea is prompt and vigorous oral hydration; azithromycin or a third-generation cephalosporin may be given if clinically indicated.[@web-513f1f1d4941] Avoid bismuth subsalicylate because of the potential impact of salicylates on the fetus.[@web-513f1f1d4941][@web-a273db5064c8] Fluoroquinolones are generally avoided in pregnancy because of potential toxicity to developing cartilage, although therapeutic doses during pregnancy are unlikely to pose a substantial teratogenic risk.[@web-513f1f1d4941] Pregnant travelers should not drink water purified with iodine-containing compounds because of potential fetal thyroid effects.[@web-513f1f1d4941] The admitted pregnancy guidance does not address loperamide, so this chapter makes no pregnancy-specific antimotility recommendation.

People with primary or secondary immune deficiencies, pregnant women, young children, and older adults have increased risk of complications from diarrheal disease.[@idsa-infectious-diarrhea-2017-recommendations] Cryptosporidiosis, for example, may be more severe and prolonged in immunocompromised people.[@web-d074dedf67c6] Guidance on seeking medical advice earlier for these groups, with its conditions and scope, is under **Host risk** in the Evacuation Decision section.

### Suspected STEC/EHEC and bloody diarrhea

Antimicrobial therapy should be avoided when STEC/EHEC is confirmed or suspected because of hemolytic uremic syndrome risk.[@idsa-infectious-diarrhea-2017-recommendations][@web-d074dedf67c6] More generally, IDSA does not recommend empiric antibiotics for bloody diarrhea in immunocompetent patients while investigations are pending, except in specified clinical groups. One exception is recent international travel with temperature **at least 38.5°C** and/or signs of sepsis; when empiric adult therapy is given, IDSA lists azithromycin or a fluoroquinolone according to travel history and susceptibility patterns.[@idsa-infectious-diarrhea-2017-recommendations]

CDC clinician guidance adds that antimicrobial agents may increase hemolytic uremic syndrome risk when the clinical syndrome suggests STEC infection, and that antimotility agents should not be given to patients with STEC infection because they may increase the risk of complications, including toxic megacolon, hemolytic uremic syndrome, and neurologic complications.[@web-5992310c325a] For suspected as well as confirmed STEC, Tennessee Department of Health provider guidance states that CDC advises avoiding both antibiotics and antimotility agents because they may increase the risk of hemolytic uremic syndrome, and that patients with signs of dehydration or evolving hemolytic uremic syndrome need urgent evaluation.[@web-65f58660ffe8] A field clinician generally cannot confirm or exclude STEC without testing.

### Norovirus and group illness

Norovirus treatment is supportive rehydration; antibiotics are not useful.[@web-00e3cae4df6a] Promptly separate ill people when feasible, keep transmission pathways in mind, disinfect contaminated surfaces and shared sanitation areas, reinforce soap-and-water hand hygiene, and monitor handwashing adherence.[@web-00e3cae4df6a][@doi-10-15585-mmwr-mm7138a2]

CDC’s guidance for camping and hiking groups makes the food rule explicit: people sick with norovirus can easily spread illness to others in the group, so they should not make, serve, or touch food for others, and they should avoid preparing food for others for at least **2 days (48 hours)** after symptoms end. The same guidance says people who are sick should not use the same toilets or sleeping areas as those who are healthy.[@web-a78216a111f2]

Norovirus, *Cryptosporidium*, *Giardia*, *Shigella*, and STEC spread by low inocula and cause secondary transmission,[@idsa-infectious-diarrhea-2017-recommendations] which is why one case in a camp, hut, or raft trip can quickly become several. The Grand Canyon backcountry response added enhanced environmental cleaning and strict precautions for food storage and preparation to the separation of ill people, and many outfitter staff did not know that alcohol-based hand sanitizer is ineffective in mitigating norovirus transmission.[@doi-10-15585-mmwr-mm7138a2]

## Evacuation Decision

The admitted guidance gives indications for medical evaluation and treatment. It does not give travelers’ diarrhea-specific wilderness criteria for continuing the trip, self-evacuating, or arranging assisted, litter, or air evacuation. This section therefore keeps two questions apart: the sources address when care beyond field self-treatment is due, but not how to reach that care.

### Indications for medical evaluation and treatment

- **Urgent care.** Severe dehydration, shock, or altered mental status with failure of oral rehydration, or ileus, requires isotonic intravenous fluid.[@idsa-infectious-diarrhea-2017-recommendations] In an infant or child, severe dehydration is a medical emergency.[@web-fe31ba174a61] Suspected or confirmed malaria is a medical emergency, and travelers with its symptoms should seek the best available medical services as soon as possible, even if still traveling.[@web-13366ddf9b6d] In STEC infection, patients with signs of dehydration or evolving hemolytic uremic syndrome need urgent evaluation.[@web-65f58660ffe8]
- **Medical attention for a child.** An infant or child with moderate to severe dehydration, bloody diarrhea, significant fever, or persistent vomiting that prevents oral hydration should receive medical attention;[@web-fe31ba174a61] CDC’s threshold for fever in a child with diarrhea is a temperature of **38.5°C (>101.3°F)**.[@web-fe31ba174a61]
- **Findings that need testing the field cannot provide.** Fever, bloody or mucoid stool, severe abdominal cramping or tenderness, or signs of sepsis warrant stool testing for invasive or clinically consequential enteropathogens,[@idsa-infectious-diarrhea-2017-recommendations] and signs of septicemia or systemic infection warrant blood cultures.[@idsa-infectious-diarrhea-2017-recommendations]
- **Self-treatment that is not working.** Travelers should be counseled that if symptoms do not begin to improve within **24–36 hours** despite self-treatment, it may be necessary to seek medical attention.[@istm-travelers-diarrhea-2017-fulltext]
- **Possible surgical abdomen.** Abdominal pain with unstable vital signs, signs of peritonitis, or a suspected life-threatening condition such as bowel obstruction or perforation requires urgent or surgical evaluation.[@web-f24953d48cab] For children presenting with acute abdominal pain, a family-medicine review lists pain that is severe, localized, and increasing in intensity, pain that begins before vomiting, bilious vomiting, hematochezia, guarding, and rigidity as signs that indicate referral for surgery, and advises urgent surgical consultation for children with red-flag or high-risk symptoms; this review addresses abdominal pain, not bloody diarrhea, which is covered above.[@web-e71fd13530f7]
- **Host risk.** Immune deficiency, pregnancy, young age, and older age increase the risk of complications from diarrheal disease.[@idsa-infectious-diarrhea-2017-recommendations] UK national travel-health guidance says that young children, infants, older travellers, and other groups in whom dehydration may have more serious consequences must seek early medical advice if they are not tolerating fluids or are showing signs of dehydration, such as great thirst, sunken eyes, or dry skin with reduced elasticity.[@web-12b76edb329e] U.S. patient guidance on viral gastroenteritis, which is not specific to travel, advises older adults, pregnant women, and adults with a weakened immune system or another health condition to see a doctor right away if they have any symptoms of viral gastroenteritis.[@web-48fb7f963529] Neither source sets a time or distance threshold or defines evacuation criteria for these groups.

Functional severity, by itself, guides self-treatment rather than disposition in these sources: antibiotics are not recommended for mild illness, may be used for moderate illness, and should be used for severe illness, where all dysentery counts as severe.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext] Nothing in these sources makes stopping travel or leaving the field automatic for every moderate or severe episode.

### Choosing how to reach care

No admitted source defines criteria for self-evacuation or for assisted, litter, or air evacuation in diarrheal illness, and none gives a wilderness time or distance cutoff. What follows is practical judgment, not a source-defined rule. Once an indication above is present, the means and speed of reaching care depend on whether the patient can walk and keep up safely, keep fluids down, and be supervised en route; how much treated water the party has; terrain, weather, and daylight; the time and distance to care; communications; and what rescue is available. The group matters as much as the patient. For a suspected backcountry norovirus outbreak, CDC’s outbreak response called for separating ill people, disinfecting water and contaminated surfaces, soap-and-water hand hygiene, and rapid reporting;[@doi-10-15585-mmwr-mm7138a2] whether a party with several ill members can still care for them and travel safely is part of the same judgment.

## Prevention

Careful food and beverage selection and soap-and-water handwashing reduce exposure, although they cannot eliminate risk created by local sanitation and food handling.[@web-a273db5064c8][@web-b0a60fd07ad4] In areas with inadequate or uncertain sanitation, avoid raw or undercooked meat, fish, shellfish, eggs, unpasteurized dairy products, salads, uncooked vegetables, and raw unpeeled fruit. Prefer fully cooked foods and fruit rinsed with safe water and peeled by the person eating it.[@web-b0a60fd07ad4]

For norovirus, wash hands with soap and water for at least **20 seconds**. Alcohol-based sanitizer can be used between washes but is not a substitute.[@web-00e3cae4df6a] Hand sanitizer is not as effective as handwashing for removing some pathogens, such as *Cryptosporidium* or norovirus, and does not work well when hands are visibly dirty or greasy.[@web-b0a60fd07ad4] When soap and water are unavailable, general travelers’ diarrhea guidance advises sanitizer containing at least **60% alcohol**.[@web-a273db5064c8][@web-b0a60fd07ad4]

Treat water in low- and middle-income settings, after disruption of water systems, and in wilderness watersheds with agricultural, animal, or upstream human activity.[@wms-water-2023-fulltext][@web-abfbbcc5a51a] WMS also suggests treating wilderness water even when contamination is not evident, although this is a weak recommendation based on low-quality evidence.[@wms-water-2023-fulltext]

Boiling, ultraviolet treatment of clear water, or a correctly selected filtration-disinfection strategy can be effective.[@wms-water-2023-fulltext][@web-abfbbcc5a51a] CDC recommends bringing water to a boil for **1 minute**.[@wms-water-2023-fulltext][@web-abfbbcc5a51a] Common microfilters remove bacteria and protozoa but do not reliably remove viruses; where viral contamination is a concern, use ultrafiltration or combine a microfilter with an effective disinfectant.[@wms-water-2023-fulltext][@web-abfbbcc5a51a] A standard commercially available microfilter with a pore size of **0.2 μm** removes protozoa and bacteria but is not sufficient for complete virus removal, whereas ultrafiltration with a pore size of less than **0.01 μm** is needed for complete removal of pathogenic viruses.[@wms-water-2023-fulltext] Chlorine and iodine at usual field concentrations can address bacteria, viruses, and Giardia with adequate contact time, but are unreliable against Cryptosporidium and Cyclospora.[@wms-water-2023-fulltext][@web-abfbbcc5a51a] Clarification helps subsequent treatment but does not make water microbiologically safe by itself.[@wms-water-2023-fulltext]

Cloudy water neutralizes chemical disinfectants and needs a higher concentration or longer contact time, so clarify it before adding the disinfectant;[@web-abfbbcc5a51a] cold water also slows chemical disinfection, which is offset by increasing the concentration or extending the contact time.[@wms-water-2023-fulltext] Chlorine dioxide, unlike chlorine and iodine at practical concentrations, kills *Cryptosporidium* oocysts at practical doses and contact times.[@web-abfbbcc5a51a] Ultraviolet treatment works only in clear water: particles shield organisms, and ultraviolet light leaves no residual disinfecting power.[@wms-water-2023-fulltext][@web-abfbbcc5a51a] Solar disinfection is an austere alternative: after clarifying highly turbid water, lay transparent plastic bottles on their side in sunlight for a minimum of **6 hours** with intermittent agitation, or for **2 consecutive days** under cloudy conditions.[@web-abfbbcc5a51a]

Combined methods cover each method’s gaps. Clarification removes most but not all microbes and must be followed by filtration, chemical disinfection, or ultraviolet treatment, and water passed through a microfilter can be treated with chlorine to address viruses.[@web-abfbbcc5a51a] Pregnant travelers should not drink water purified with iodine-containing compounds.[@web-513f1f1d4941]

Routine antimicrobial prophylaxis is not recommended for most travelers because adverse effects, C. difficile infection, and resistance acquisition usually outweigh benefit.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext] It may be considered rarely for short-term travelers at high risk of serious health-related complications from travelers’ diarrhea.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]

When antibiotic prophylaxis is indicated, the ISTM panel states there is strong evidence to opt for rifaximin.[@istm-travelers-diarrhea-2017-fulltext] Trials studied **200 to 1100 mg per day divided into one to three doses**.[@istm-travelers-diarrhea-2017-fulltext] The optimal dose, duration, destination-specific effectiveness, and effect on resistant-organism acquisition remain uncertain. Fluoroquinolones are discouraged for prophylaxis.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]

Bismuth subsalicylate may be considered for eligible travelers, and in studies from Mexico it reduced travelers’ diarrhea incidence by approximately **50%**, but contraindications, adverse effects, pill burden — the number of tablets required and the inconvenient dosing — and uncertain safety with prolonged use limit its practicality.[@web-a273db5064c8] Studied prophylaxis regimens were **2.1 g/day or 4.2 g/day in 4 divided doses with meals and at bedtime**.[@istm-travelers-diarrhea-2017-fulltext] Travelers with aspirin allergy, gout, or renal insufficiency and those taking anticoagulants, methotrexate, or probenecid should not take bismuth subsalicylate, and it is not recommended for children aged **<3 years** or pregnant women; concomitant aspirin or other salicylates raise the risk of salicylate toxicity.[@web-a273db5064c8] CDC does not generally recommend bismuth subsalicylate for children aged **<12 years**, and cautions against giving it to children aged **≤18 years** with viral infections such as influenza or varicella because of the risk for Reye's syndrome.[@web-a273db5064c8] Safety beyond **3 weeks** has not been established.[@web-a273db5064c8] Commercial probiotics and prebiotics cannot currently be recommended specifically for travelers’ diarrhea prevention or treatment because preparations, doses, and results are inconsistent.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]

## Evidence Summary

CDC Yellow Book guidance is the current travel-specific authority represented here and incorporates the ISTM functional-severity framework.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext] ISTM gives strong, high-quality support to antibiotics for severe travelers’ diarrhea and to single-dose regimens; antibiotic use for moderate illness is a weak recommendation with moderate-quality evidence. The ISTM panel grades the avoidance of antibiotics in mild disease as a strong recommendation with moderate-quality evidence.[@istm-travelers-diarrhea-2017-fulltext]

IDSA provides broader infectious-diarrhea guidance. Its recommendations for oral rehydration, invasive-disease testing, avoidance of antimotility monotherapy with blood or fever, and avoidance of antibiotics in STEC are generally strong, although evidence quality varies from low to high.[@idsa-infectious-diarrhea-2017-recommendations]

WMS water-treatment recommendations are often strong and rated high quality, but much of the evidence comes from laboratory, household, or population research extrapolated to wilderness use rather than direct wilderness clinical trials.[@wms-water-2023-fulltext] Backcountry outbreak and surveillance studies add operational realism but remain observational and cannot establish all transmission pathways.[@doi-10-15585-mmwr-mm7138a2][@pmid-14769284]

## Controversies

Pediatric loperamide guidance remains inconsistent: IDSA recommends against antimotility drugs in children, while CDC travel guidance permits cautious selected use and acknowledges limited evidence.[@idsa-infectious-diarrhea-2017-recommendations][@web-fe31ba174a61]

Rifaximin prophylaxis has efficacy signals, including a network meta-analysis finding reduced travelers’ diarrhea relative to placebo, but efficacy does not override guidance against routine antibiotic prophylaxis.[@doi-10-3389-fphar-2024-1361501][@web-a273db5064c8] Individual benefit must be weighed against uncertain effects on microbiota and antimicrobial-resistance acquisition.

Fluoroquinolones remain listed treatment options for selected nondysenteric illness, yet resistance and serious adverse effects substantially limit empiric usefulness.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]

Travelers’ diarrhea-specific guidance finds insufficient evidence for commercial probiotics or prebiotics, whereas broader infectious-diarrhea guidance permits probiotics in some immunocompetent patients. These recommendations address different populations and indications.[@istm-travelers-diarrhea-2017-fulltext][@idsa-infectious-diarrhea-2017-recommendations]

## Knowledge Gaps

The corpus contains no validated wilderness-specific rule for when a diarrheal illness needs self-evacuation, assisted transport, or rescue; it gives indications for medical evaluation and treatment, not transport criteria. Pediatric and wilderness validation of functional severity is also lacking.

No validated field dehydration score exists in the admitted evidence. The adult and pediatric bedside-accuracy reviews are held only as abstracts; the adult findings used here come from patients with vomiting, diarrhea, or decreased oral intake, and the pediatric data come from young children.[@pmid-10086438][@pmid-15187057] The admitted evidence also provides no field features that reliably separate infectious gastroenteritis from appendicitis or another surgical abdomen, and no pregnancy-specific guidance on antimotility agents.

The optimal rifaximin prophylaxis regimen and its effect on acquisition of multidrug-resistant organisms remain uncertain. The individual and population consequences of transient travel-associated resistant-organism colonization are incompletely quantified.[@istm-travelers-diarrhea-2017-fulltext]

Pediatric evidence for standby antibiotics, antimotility agents, antiemetics, and family-administered field treatment is sparse and largely extrapolated from adults.[@web-fe31ba174a61]

It is unknown whether early antibiotic treatment prevents or promotes post-infectious irritable bowel syndrome or other long-term sequelae.[@istm-travelers-diarrhea-2017-fulltext][@web-d074dedf67c6]

Multiplex molecular panels can detect colonization rather than causative infection and may not provide susceptibility information. Their effect on patient outcomes and cost-effectiveness remains unproven.[@istm-travelers-diarrhea-2017-fulltext]

## Field Mistakes to Avoid

- Treating every backcountry diarrheal illness as classic travelers’ diarrhea when it may be a transmissible group outbreak.[@web-00e3cae4df6a][@doi-10-15585-mmwr-mm7138a2]
- Counting stools while ignoring function, blood, fever, hydration, and ability to travel safely.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]
- Using antibiotics for mild travelers’ diarrhea.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]
- Giving loperamide alone for bloody diarrhea or diarrhea with fever.[@web-a273db5064c8][@idsa-infectious-diarrhea-2017-recommendations]
- Giving any antimotility agent when STEC is suspected or confirmed.[@web-65f58660ffe8][@web-5992310c325a]
- Letting a group member who is sick with norovirus prepare, serve, or touch food for others.[@web-a78216a111f2]
- Attributing fever or jaundice to travelers’ diarrhea without considering malaria or hepatitis A.[@web-13366ddf9b6d][@web-24dbeeab3681]
- Using rifaximin or rifamycin SV when invasive diarrhea is suspected.[@web-a273db5064c8]
- Assuming diarrhea immediately after drinking stream water is giardiasis; protozoal travelers’ diarrhea generally incubates for **1–2 weeks**.[@web-a273db5064c8]
- Mixing oral rehydration salts into an assumed volume rather than the package-specified volume.[@web-a273db5064c8]
- Assuming clear water is safe, or that clarification alone disinfects it.[@wms-water-2023-fulltext]
- Relying on alcohol-based sanitizer as a substitute for soap-and-water handwashing during suspected norovirus transmission.[@web-00e3cae4df6a]

## Board / Teaching Pearls

- Travelers’ diarrhea severity is functional, not frequency-based. Dysentery is severe regardless of stool count.[@istm-travelers-diarrhea-2017-fulltext]
- Hydration supports the patient while the illness resolves or pathogen-directed therapy acts; it does not depend on knowing the organism.[@idsa-infectious-diarrhea-2017-recommendations]
- Antibiotic intensity follows severity: none for mild illness, optional for moderate illness, and advised for severe illness.[@web-a273db5064c8]
- Azithromycin is preferred for severe, febrile, or dysenteric travelers’ diarrhea.[@web-a273db5064c8][@istm-travelers-diarrhea-2017-fulltext]
- Rifaximin and rifamycin SV are noninvasive-diarrhea drugs, not dysentery drugs.[@web-a273db5064c8]
- Persistent diarrhea broadens the problem from acute self-treatment to ongoing infection, unmasked gastrointestinal disease, and post-infectious syndromes.[@web-d074dedf67c6]
- In a moving wilderness group, a vomiting illness is both a patient-care problem and an infection-control problem.[@doi-10-15585-mmwr-mm7138a2]

## References

- **web-a273db5064c8** — CDC Yellow Book 2026: Travelers’ Diarrhea.
- **istm-travelers-diarrhea-2017-fulltext** — Guidelines for the Prevention and Treatment of Travelers’ Diarrhea: A Graded Expert Panel Report.
- **idsa-infectious-diarrhea-2017-recommendations** — IDSA Clinical Practice Guidelines for the Diagnosis and Management of Infectious Diarrhea.
- **who-treatment-of-diarrhoea-manual-sections** — The Treatment of Diarrhoea: A Manual for Physicians and Other Senior Health Workers.
- **wms-water-2023-fulltext** — Wilderness Medical Society Clinical Practice Guidelines on Water Treatment: 2024 Update.
- **web-abfbbcc5a51a** — CDC Yellow Book 2026: Water Disinfection for Travelers.
- **web-b0a60fd07ad4** — CDC Yellow Book 2026: Food and Water Precautions for Travelers.
- **web-d074dedf67c6** — CDC Yellow Book 2026: Post-Travel Diarrhea.
- **web-fe31ba174a61** — CDC Yellow Book 2026: Traveling Safely with Infants and Children.
- **web-00e3cae4df6a** — CDC Yellow Book 2026: Norovirus.
- **doi-10-15585-mmwr-mm7138a2** — Outbreak of Acute Gastroenteritis Among Rafters and Backpackers in the Grand Canyon Backcountry.
- **pmid-14769284** — Influence of Hygiene on Gastrointestinal Illness Among Wilderness Backpackers.
- **pmid-17205438** — Travelers’ Diarrhea in Thailand: Trial of Azithromycin and Levofloxacin Regimens.
- **pmid-18781873** — Adjunctive Loperamide with Antibiotics in Travelers’ Diarrhea: Systematic Review and Meta-Analysis.
- **doi-10-3389-fphar-2024-1361501** — Bismuth Subsalicylate, Probiotics, Rifaximin and Vaccines for Prevention of Travelers’ Diarrhea: Network Meta-Analysis.
- **web-5992310c325a** — CDC: E. coli Infection — Information for Clinicians.
- **web-513f1f1d4941** — CDC Yellow Book 2026: Pregnant Travelers.
- **pmid-10086438** — The Rational Clinical Examination: Is This Patient Hypovolemic?
- **pmid-15187057** — Is This Child Dehydrated?
- **web-13366ddf9b6d** — CDC Yellow Book 2026: Malaria.
- **web-24dbeeab3681** — CDC Yellow Book 2026: Hepatitis A.
- **wms-heat-2024** — Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Treatment of Heat Illness: 2024 Update.
- **web-65f58660ffe8** — Tennessee Department of Health: Shiga Toxin-Producing *Escherichia coli* (STEC).
- **web-a78216a111f2** — CDC: Preventing Norovirus When Camping, Hiking, or Outdoors.
- **web-f24953d48cab** — StatPearls: Acute Abdomen.
- **web-e71fd13530f7** — American Family Physician: Acute Abdominal Pain in Children: Evaluation and Management.
- **web-12b76edb329e** — NaTHNaC TravelHealthPro: Travellers' diarrhoea (factsheet, updated 2024).
- **web-48fb7f963529** — NIDDK (NIH): Symptoms & Causes of Viral Gastroenteritis ("Stomach Flu") (last reviewed 2018).
- **wms-altitude-2024-fulltext** — Wilderness Medical Society Clinical Practice Guidelines for the Prevention, Diagnosis, and Treatment of Acute Altitude Illness: 2024 Update.