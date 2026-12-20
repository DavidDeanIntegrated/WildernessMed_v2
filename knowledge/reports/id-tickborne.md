---
id: id-tickborne
title: Tick-Borne Illnesses
domain: infectious
created: '2026-12-10'
last_updated: '2026-12-15'
evidence_through: '2026-12-15'
status: draft
sources:
- wms-tick-2021-full
- idsa-aan-acr-lyme-clinician-summary
- idsa-aan-acr-lyme-full-web
- cdc-rmsf-care
- cdc-rmsf-diagnosis
- cdc-babesiosis-overview
- cdc-babesiosis-care
- cdc-ehrlichiosis-care
- cdc-anaplasmosis-care
- wms-tick-2021-figure6
- doxycycline-hyclate-capsules-us-label
- cdc-rickettsial-mmwr-2016
- cdc-lyme-carditis
- cdc-erythema-migrans
- idsa-babesiosis-2020-web
- cdc-yellow-book-tbe
- idsa-lyme-2020-full-pdf
- ticovac-us-label
- doxycycline-injection-us
- cdc-rmsf-pocket-card
clinical_summary:
  schema_version: 1
  entries:
  - id: E01
    label: Triage
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Shock, confusion, respiratory distress or rapid decline → activate rescue
        now. Support breathing and circulation. Start indicated treatment.
      claim_ids:
      - T19
      - T78
      - T18
      source_ids:
      - wms-tick-2021-full
      - cdc-rmsf-care
      - cdc-babesiosis-overview
      - cdc-rickettsial-mmwr-2016
      - wms-tick-2021-figure6
      display_source_ids: []
    - text: Companions summon help. Clinicians track vitals, perfusion and alertness.
        If radio or phone fails, keep evacuating and retry en route.
      claim_ids:
      - T127
      - T18
      - T78
      source_ids:
      - wms-tick-2021-full
      - cdc-rickettsial-mmwr-2016
      - idsa-aan-acr-lyme-full-web
      - wms-tick-2021-figure6
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Evacuate for fever, diffuse rash, joint pain, cranial palsy, dyspnea,
        chest pain, syncope or other high-risk signs of tick illness. Include isolated
        erythema migrans.
      claim_ids:
      - T18
      source_ids:
      - wms-tick-2021-full
      - wms-tick-2021-figure6
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E02
    label: Rocky Mountain spotted fever (RMSF)
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: After possible tick exposure, consider RMSF in unexplained fever or sepsis.
        Vomiting or abdominal pain may predominate, even without headache, rash or
        a remembered bite.
      claim_ids:
      - T05
      - T132
      - T04
      source_ids:
      - cdc-rmsf-diagnosis
      - cdc-rickettsial-mmwr-2016
      - cdc-rmsf-pocket-card
      - cdc-rmsf-care
      display_source_ids: []
    immediate_actions:
    - text: On clinical suspicion give doxycycline now at any age if suitable. Never
        await rash or tests. In pregnancy treat while counseling and consulting infectious
        diseases.
      claim_ids:
      - T04
      - T100
      - T202
      source_ids:
      - cdc-rmsf-care
      - cdc-rmsf-pocket-card
      - cdc-rmsf-diagnosis
      - cdc-rickettsial-mmwr-2016
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      - doxycycline-injection-us
      - doxycycline-hyclate-capsules-us-label
      display_source_ids: []
    - text: Possible meningococcemia (e.g., fever with purpura) → add empiric coverage
        now per protocol. Give available therapy and request help for gaps.
      claim_ids:
      - T150
      - T147
      source_ids:
      - cdc-rickettsial-mmwr-2016
      - cdc-rmsf-pocket-card
      - wms-tick-2021-full
      display_source_ids: []
    - text: Give adults doxycycline 100 mg every 12 hours for RMSF. Give children
        100 mg per dose at ≥45 kg or 2.2 mg/kg per dose at <45 kg (max 100 mg), twice
        daily.
      claim_ids:
      - T09
      - N06
      - N07
      - N08
      - N09
      - N106
      - T181
      source_ids:
      - cdc-rmsf-care
      - cdc-rmsf-pocket-card
      - cdc-rickettsial-mmwr-2016
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets:
    - text: RMSF minimum 5–7 days. Continue at least 3 days after fever resolves and
        until clinical improvement.
      claim_ids:
      - T23
      - N10
      - N25
      source_ids:
      - cdc-rmsf-care
      - cdc-rickettsial-mmwr-2016
      display_source_ids: []
    contraindications: []
    warnings:
    - text: Severe tetracycline allergy → emergency transfer and infectious diseases
        advice now. No field challenge. Avoid sulfonamides for RMSF.
      claim_ids:
      - T17
      - T95
      - T25
      source_ids:
      - cdc-rickettsial-mmwr-2016
      - cdc-rmsf-care
      - cdc-rmsf-pocket-card
      - wms-tick-2021-full
      display_source_ids: []
  - id: E03
    label: Ehrlichiosis or anaplasmosis
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Fever or headache after exposure suggests either, especially with cytopenias.
        Treat on suspicion at any age without awaiting tests. Apply RMSF allergy and
        meningococcal precautions.
      claim_ids:
      - T50
      - T147
      - T26
      - T141
      - T95
      source_ids:
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      - cdc-rickettsial-mmwr-2016
      - wms-tick-2021-full
      - cdc-rmsf-care
      display_source_ids: []
    - text: If RMSF is possible, give its first dose without delay. Meet each infection’s
        duration. Lyme may need longer or separate therapy.
      claim_ids:
      - T191
      - T09
      - T10
      - T11
      - T23
      - T133
      - T143
      source_ids:
      - cdc-rmsf-pocket-card
      - cdc-rickettsial-mmwr-2016
      - cdc-anaplasmosis-care
      - idsa-lyme-2020-full-pdf
      - cdc-rmsf-care
      - cdc-ehrlichiosis-care
      - wms-tick-2021-full
      display_source_ids: []
    - text: Give doxycycline twice daily, 100 mg in adults or 2.2 mg/kg in children
        <45 kg (max 100 mg/dose). For anaplasmosis give children >45 kg 100 mg every
        12 hours.
      claim_ids:
      - T35
      - N36
      - N37
      - N38
      - N39
      - N136
      - N137
      - T181
      source_ids:
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      - cdc-rickettsial-mmwr-2016
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets:
    - text: Ehrlichiosis minimum 5–7 days. Continue doxycycline at least 72 hours
        after fever resolves and until clinical improvement.
      claim_ids:
      - T10
      - N12
      - N13
      source_ids:
      - cdc-ehrlichiosis-care
      - cdc-rickettsial-mmwr-2016
      display_source_ids: []
    - text: Anaplasmosis → doxycycline for 10–14 days for possible Borrelia coinfection.
        Under 8 without suspected Lyme, see “When to stop doxycycline.”
      claim_ids:
      - T11
      - N14
      - T134
      - T133
      - N109
      source_ids:
      - cdc-anaplasmosis-care
      - cdc-rickettsial-mmwr-2016
      display_source_ids: []
    contraindications: []
    warnings:
    - text: For anaplasmosis, discuss alternatives with infectious diseases for severe
        intolerance, life-threatening allergy or mild illness in pregnancy. Rifampin
        misses RMSF and Lyme.
      claim_ids:
      - T121
      - T27
      source_ids:
      - cdc-anaplasmosis-care
      - cdc-rickettsial-mmwr-2016
      display_source_ids: []
  - id: E04
    label: Doxycycline route and response for all three infections
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Give orally if stable and tolerated. Severe illness or unreliable dosing
        → seek intravenous (IV) care now. Bridge orally only if swallowing and absorption
        are reliable.
      claim_ids:
      - T101
      - T141
      - T78
      - T196
      - T181
      - N176
      source_ids:
      - cdc-rickettsial-mmwr-2016
      - wms-tick-2021-full
      - doxycycline-injection-us
      display_source_ids: []
    - text: IV dosing in children ≥45 kg is inferred. Verify by pediatric protocol.
        Seek advice without delaying a safe dose or evacuation.
      claim_ids:
      - T168
      - T26
      - T35
      - T141
      - N211
      - T185
      - T188
      - T197
      source_ids:
      - cdc-rickettsial-mmwr-2016
      - doxycycline-injection-us
      - wms-tick-2021-full
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      - cdc-rmsf-pocket-card
      display_source_ids: []
    - text: Investigate coinfection or another cause if no response by 48 hours on
        early doxycycline or fever persists >48 hours on treatment, even with other
        improvement.
      claim_ids:
      - T123
      - N132
      - N144
      - T36
      source_ids:
      - cdc-rickettsial-mmwr-2016
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      - cdc-rmsf-care
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: No safe dose or route → support vital functions and expedite transfer
        for treatment.
      claim_ids:
      - T200
      - T18
      - T26
      source_ids:
      - wms-tick-2021-full
      - cdc-rickettsial-mmwr-2016
      - wms-tick-2021-figure6
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      display_source_ids: []
    - text: Reassess decline now. Severe cases may respond slowly. Maintain coverage.
        Admit for organ dysfunction, severe thrombocytopenia, mental changes or supportive
        care needs.
      claim_ids:
      - T151
      - T78
      - T36
      source_ids:
      - cdc-rickettsial-mmwr-2016
      - cdc-rmsf-care
      - wms-tick-2021-full
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E05
    label: Children with ehrlichiosis or anaplasmosis
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: For severe ehrlichiosis or anaplasmosis in children ≥45 kg awaiting IV
        care, we start oral doxycycline hyclate capsules 100 mg every 12 hours now
        if suitable and reliably swallowed and absorbed.
      claim_ids:
      - T114
      - T69
      - N84
      - N94
      - N153
      - T141
      - N208
      - N209
      - N212
      - T175
      - N171
      source_ids:
      - doxycycline-hyclate-capsules-us-label
      - cdc-rickettsial-mmwr-2016
      - wms-tick-2021-full
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      - cdc-rmsf-pocket-card
      display_source_ids: []
    - text: Milder ehrlichiosis or anaplasmosis at exactly 45 kg → we calculate oral
        doxycycline 99 mg twice daily from wilderness guidance. Give without delay
        if safe and measurable. Prescriber checks rounding.
      claim_ids:
      - T167
      - T26
      - T51
      - T81
      - N62
      - N95
      - N112
      - T141
      - N210
      - N213
      - T177
      source_ids:
      - wms-tick-2021-full
      - cdc-rickettsial-mmwr-2016
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      - doxycycline-hyclate-capsules-us-label
      display_source_ids: []
    - text: For milder ehrlichiosis in children >8 years and >45 kg we give oral doxycycline
        100 mg without delay if suitable. Verify further doses by protocol or with
        pharmacy.
      claim_ids:
      - T176
      - N170
      - N161
      - N167
      - T174
      - T141
      - N174
      - N175
      - T175
      - T177
      - T182
      source_ids:
      - doxycycline-hyclate-capsules-us-label
      - cdc-rickettsial-mmwr-2016
      - wms-tick-2021-full
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      - cdc-rmsf-pocket-card
      - doxycycline-injection-us
      display_source_ids: []
    - text: Milder ehrlichiosis above 45 kg at age eight or younger → obtain pediatric
        prescriber dosing now without delaying therapy. Avoid uncapped weight scaling.
      claim_ids:
      - T213
      - T176
      - T177
      - T26
      - T51
      - T81
      - T141
      source_ids:
      - doxycycline-hyclate-capsules-us-label
      - cdc-rickettsial-mmwr-2016
      - wms-tick-2021-full
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E06
    label: Prescribing precautions
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Prescribers check allergies, pregnancy, weight, formulation and renal
        dosing for amoxicillin or cefuroxime. Request help for care gaps.
      claim_ids:
      - T164
      - T18
      - T141
      - T192
      source_ids:
      - cdc-erythema-migrans
      - idsa-lyme-2020-full-pdf
      - wms-tick-2021-full
      - cdc-rickettsial-mmwr-2016
      - wms-tick-2021-figure6
      - doxycycline-hyclate-capsules-us-label
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: US capsule and IV labels contraindicate doxycycline in tetracycline hypersensitivity.
        Through age 8 they restrict use to severe or life-threatening illness when
        benefits outweigh risks.
      claim_ids:
      - T182
      - N177
      - T202
      - T95
      - T190
      source_ids:
      - doxycycline-hyclate-capsules-us-label
      - doxycycline-injection-us
      - cdc-rickettsial-mmwr-2016
      - cdc-rmsf-care
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      display_source_ids: []
    - text: For suspected rickettsial illness the US Centers for Disease Control and
        Prevention recommend immediate doxycycline at all ages, including under 8.
      claim_ids:
      - T202
      - N215
      - T95
      source_ids:
      - cdc-rickettsial-mmwr-2016
      - cdc-rmsf-care
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      - doxycycline-injection-us
      - doxycycline-hyclate-capsules-us-label
      display_source_ids: []
    - text: Check capsule strength (50 mg or 100 mg). Give with ample fluid.
      claim_ids:
      - T192
      - N186
      - N187
      - T174
      - T141
      source_ids:
      - doxycycline-hyclate-capsules-us-label
      - cdc-rickettsial-mmwr-2016
      display_source_ids: []
    - text: Use Fosun IV doxycycline only if oral therapy is inappropriate. Infuse,
        never push. Switch to oral as soon as possible. In pregnancy a physician must
        judge IV use essential.
      claim_ids:
      - T183
      - T141
      source_ids:
      - doxycycline-injection-us
      - cdc-rickettsial-mmwr-2016
      display_source_ids: []
    - text: Verify dilution and rate or request equipped help now. See “IV doxycycline
        during transport.”
      claim_ids:
      - T206
      - T181
      - T205
      - N201
      - N202
      - N203
      - N204
      source_ids:
      - doxycycline-injection-us
      - cdc-rickettsial-mmwr-2016
      display_source_ids: []
  - id: E07
    label: Suspected Lyme carditis
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Palpitations, exercise intolerance, chest pain, faintness, syncope or
        dyspnea → urgent electrocardiogram (ECG). Start antibiotics on suspicion without
        awaiting tests.
      claim_ids:
      - T59
      source_ids:
      - cdc-lyme-carditis
      - wms-tick-2021-full
      - idsa-aan-acr-lyme-full-web
      display_source_ids: []
    - text: Evacuate now. Monitor rhythm if possible. Request ECG and pacing capability.
        Seek physician help for drug or IV problems without delaying transfer.
      claim_ids:
      - T93
      - T60
      - T140
      source_ids:
      - cdc-lyme-carditis
      - wms-tick-2021-full
      - idsa-aan-acr-lyme-full-web
      display_source_ids: []
    - text: Severe carditis (symptoms, PR ≥300 ms or second- or third-degree block)
        → start IV ceftriaxone now if suitable. Adults 2 g once daily, children 50–75
        mg/kg once daily (max 2 g/day).
      claim_ids:
      - T61
      - N69
      - N70
      - N71
      - N139
      source_ids:
      - cdc-lyme-carditis
      - idsa-lyme-2020-full-pdf
      - idsa-aan-acr-lyme-full-web
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Symptoms even without a tracing, PR ≥300 ms, advanced block, other arrhythmia
        or myopericarditis → admit now for continuous ECG. Joint guidance favors initial
        IV ceftriaxone in hospital.
      claim_ids:
      - T60
      - N68
      - T102
      source_ids:
      - idsa-aan-acr-lyme-full-web
      - cdc-lyme-carditis
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E08
    label: Mild Lyme carditis only
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Isolated first-degree block (PR <300 ms), no symptoms → one option is
        oral amoxicillin for 14–21 days. Adults 500 mg three times daily, children
        50 mg/kg/day in three doses (max 500 mg/dose).
      claim_ids:
      - T84
      - N98
      - N99
      - N124
      - N125
      - N126
      - N138
      - N142
      - T118
      - T164
      - T193
      - T199
      source_ids:
      - cdc-lyme-carditis
      - idsa-lyme-2020-full-pdf
      - cdc-erythema-migrans
      - wms-tick-2021-full
      - cdc-rickettsial-mmwr-2016
      - idsa-aan-acr-lyme-full-web
      display_source_ids: []
    - text: Without severe features, oral alternatives include doxycycline or cefuroxime
        for 14–21 days. Check allergy, renal dosing and coinfection. Escalate now
        for symptoms or worsening block.
      claim_ids:
      - T193
      - T199
      - T60
      - N199
      source_ids:
      - cdc-lyme-carditis
      - idsa-aan-acr-lyme-full-web
      - idsa-lyme-2020-full-pdf
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E09
    label: Facial weakness
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Evacuate and seek a prescriber now. Confusion, neck stiffness or central
        deficits → emergency transfer and indicated empiric meningitis or encephalitis
        therapy per protocol.
      claim_ids:
      - T124
      - T18
      source_ids:
      - wms-tick-2021-figure6
      - idsa-aan-acr-lyme-full-web
      - wms-tick-2021-full
      display_source_ids: []
    - text: At age ≥16 with acute peripheral palsy and no other objective clinical
        or serologic Lyme evidence, give corticosteroids immediately within 72 hours
        of onset per facial palsy guidance.
      claim_ids:
      - T125
      - N113
      - N114
      - T104
      source_ids:
      - idsa-aan-acr-lyme-full-web
      display_source_ids: []
    - text: For isolated Lyme facial palsy, start oral doxycycline now if suitable.
        Adults 100 mg twice daily or 200 mg once daily. Children 4.4 mg/kg/day in
        two doses (max 200 mg/day). Treat for 14–21 days.
      claim_ids:
      - T119
      - N127
      - N128
      - N129
      - N130
      - N131
      - T178
      source_ids:
      - idsa-lyme-2020-full-pdf
      - idsa-aan-acr-lyme-full-web
      display_source_ids: []
    - text: If unsuitable, seek IV care. See “New facial weakness” for adult oral
        alternatives in isolated palsy. No recommendation on adjunct steroids for
        Lyme palsy.
      claim_ids:
      - T152
      - T119
      - T104
      - T153
      - T178
      - T172
      source_ids:
      - idsa-aan-acr-lyme-full-web
      - wms-tick-2021-full
      - wms-tick-2021-figure6
      - idsa-lyme-2020-full-pdf
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E10
    label: Expanding rash and Lyme coinfection
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Lyme with high fever, anemia, leukopenia, neutropenia, low platelets or
        high indirect bilirubin → assess now for anaplasmosis or babesiosis where
        each is endemic. Check both if both circulate.
      claim_ids:
      - T160
      - T28
      - T169
      source_ids:
      - idsa-aan-acr-lyme-full-web
      - idsa-aan-acr-lyme-clinician-summary
      display_source_ids: []
    - text: Even without local spread, consider prior travel or Babesia relapse. Ask
        about transfusion in the past 6 months.
      claim_ids:
      - T194
      - N115
      - N214
      - T105
      source_ids:
      - idsa-babesiosis-2020-web
      - cdc-babesiosis-overview
      display_source_ids: []
    immediate_actions:
    - text: Amoxicillin and cefuroxime miss both. Do not delay doxycycline for suspected
        anaplasmosis or ehrlichiosis if suitable. Seek manual smears or molecular
        testing for suspected babesiosis.
      claim_ids:
      - T161
      - T26
      - T62
      source_ids:
      - idsa-aan-acr-lyme-full-web
      - cdc-rickettsial-mmwr-2016
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      - idsa-babesiosis-2020-web
      - cdc-babesiosis-overview
      - wms-tick-2021-full
      display_source_ids: []
    - text: Treat typical expanding erythema migrans after plausible endemic exposure
        without awaiting tests. Evacuate and check for cardiac, neurologic or joint
        disease.
      claim_ids:
      - T06
      - T74
      - T59
      source_ids:
      - idsa-aan-acr-lyme-full-web
      - idsa-lyme-2020-full-pdf
      - cdc-erythema-migrans
      - cdc-lyme-carditis
      - wms-tick-2021-figure6
      - wms-tick-2021-full
      display_source_ids: []
    - text: Uncomplicated erythema migrans alone → one option is oral amoxicillin
        for 14 days. Adults 500 mg three times daily, children 50 mg/kg/day in three
        doses (max 500 mg/dose).
      claim_ids:
      - T111
      - N16
      - N46
      - N56
      - N72
      - T164
      - T12
      source_ids:
      - cdc-erythema-migrans
      - idsa-lyme-2020-full-pdf
      - idsa-aan-acr-lyme-clinician-summary
      - idsa-aan-acr-lyme-full-web
      - wms-tick-2021-full
      - cdc-rickettsial-mmwr-2016
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Investigate fever persisting >1 day on Lyme antibiotics for coinfection,
        especially babesiosis on doxycycline.
      claim_ids:
      - T156
      - T28
      - N21
      source_ids:
      - idsa-aan-acr-lyme-clinician-summary
      - idsa-aan-acr-lyme-full-web
      display_source_ids: []
  - id: E11
    label: Possible babesiosis
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues:
    - text: Anemia with jaundice or dark urine suggests babesiosis. Fever may be absent
        with immunosuppression. Confirm by manual smear or polymerase chain reaction
        (PCR).
      claim_ids:
      - T07
      source_ids:
      - cdc-babesiosis-overview
      - idsa-babesiosis-2020-web
      - wms-tick-2021-full
      display_source_ids: []
    immediate_actions:
    - text: Doxycycline misses Babesia. Symptomatic disease needs combination therapy.
        Transfer if tests or treatment are unavailable. Flag infancy, pregnancy, asplenia,
        immunosuppression or unusual species.
      claim_ids:
      - T122
      - T29
      - T130
      - T62
      - T87
      - T149
      - T211
      source_ids:
      - cdc-babesiosis-overview
      - cdc-babesiosis-care
      - idsa-aan-acr-lyme-full-web
      - idsa-babesiosis-2020-web
      - wms-tick-2021-full
      display_source_ids: []
    medications: []
    evacuation_criteria:
    - text: Severe hemolytic anemia, severe organ compromise or parasitemia >10% →
        emergency transfer for critical care, transfusion support and urgent exchange
        consultation.
      claim_ids:
      - T49
      - T18
      - T63
      - N23
      - N92
      source_ids:
      - wms-tick-2021-full
      - cdc-babesiosis-overview
      - cdc-babesiosis-care
      - idsa-babesiosis-2020-web
      - wms-tick-2021-figure6
      display_source_ids: []
    - text: Also seek urgent exchange consultation for moderate to high parasitemia
        with declining pulmonary, renal or hepatic function.
      claim_ids:
      - T214
      - T18
      source_ids:
      - wms-tick-2021-full
      - cdc-babesiosis-overview
      - cdc-babesiosis-care
      - idsa-babesiosis-2020-web
      - wms-tick-2021-figure6
      display_source_ids: []
    treatment_targets: []
    contraindications: []
    warnings: []
  - id: E12
    label: Tick attached, traveler well
    kind: principle
    urgency_claim_ids: []
    diagnostic_clues: []
    immediate_actions:
    - text: Remove promptly with clean fine-tipped tweezers or equivalent. Grasp at
        skin level and pull straight out steadily. Avoid heat, petroleum and chemicals.
      claim_ids:
      - T01
      source_ids:
      - idsa-aan-acr-lyme-clinician-summary
      - wms-tick-2021-full
      display_source_ids: []
    - text: Joint 2020 Lyme criteria require an identified Ixodes vector, highly endemic
        site and ≥36 hours attached. Observe uncertain or low-risk bites.
      claim_ids:
      - T02
      - N01
      source_ids:
      - idsa-aan-acr-lyme-clinician-summary
      - idsa-aan-acr-lyme-full-web
      - idsa-lyme-2020-full-pdf
      display_source_ids: []
    - text: If the joint criteria are met, give oral doxycycline once within 72 hours
        of removal if suitable. Adults 200 mg, children of any age 4.4 mg/kg (max
        200 mg).
      claim_ids:
      - T03
      - N02
      - N03
      - N04
      - N05
      source_ids:
      - idsa-aan-acr-lyme-clinician-summary
      - idsa-aan-acr-lyme-full-web
      - idsa-lyme-2020-full-pdf
      display_source_ids: []
    medications: []
    evacuation_criteria: []
    treatment_targets: []
    contraindications: []
    warnings:
    - text: Lyme prophylaxis is off-label for US doxycycline hyclate capsules. Avoid
        in tetracycline allergy. Through age 8 the label limits use to severe illness
        if benefit outweighs risk.
      claim_ids:
      - T71
      - T03
      - N67
      - T56
      source_ids:
      - doxycycline-hyclate-capsules-us-label
      - idsa-aan-acr-lyme-clinician-summary
      - idsa-aan-acr-lyme-full-web
      - idsa-lyme-2020-full-pdf
      display_source_ids: []
    - text: Wilderness Medical Society (WMS) Figure 6 considers prophylaxis for suspected
        Ixodes scapularis or I. pacificus attached >36 hours in a Lyme-endemic area.
        Otherwise observe.
      claim_ids:
      - T117
      - N64
      source_ids:
      - wms-tick-2021-figure6
      display_source_ids: []
    - text: At exactly 36 hours the figure says observe. Graded WMS text favors observation
        for unknown identity or duration. Discuss differences promptly with a prescriber.
      claim_ids:
      - T116
      - T02
      - T58
      - N01
      - N64
      - N02
      source_ids:
      - idsa-aan-acr-lyme-full-web
      - wms-tick-2021-figure6
      - wms-tick-2021-full
      - idsa-aan-acr-lyme-clinician-summary
      - idsa-lyme-2020-full-pdf
      display_source_ids: []
    - text: Tell parents the joint guideline found no direct study of doxycycline
        prophylaxis efficacy under age 12. Continue surveillance.
      claim_ids:
      - T31
      - N24
      - T03
      source_ids:
      - idsa-aan-acr-lyme-full-web
      - idsa-aan-acr-lyme-clinician-summary
      - idsa-lyme-2020-full-pdf
      display_source_ids: []
    - text: Discuss prophylaxis versus observation in pregnancy. Observe if late or
        unsafe. Monitor in place if well. Even after dosing seek prompt care for fever,
        expanding rash or unexplained illness.
      claim_ids:
      - T14
      - T74
      - T03
      - T40
      source_ids:
      - idsa-aan-acr-lyme-full-web
      - wms-tick-2021-figure6
      - idsa-aan-acr-lyme-clinician-summary
      - idsa-lyme-2020-full-pdf
      - cdc-rmsf-care
      - cdc-ehrlichiosis-care
      - cdc-anaplasmosis-care
      display_source_ids: []
---

## 30-Second Field Summary

**Triage.** Shock, confusion, respiratory distress or rapid decline → activate rescue now. Support breathing and circulation. Start indicated treatment. [@wms-tick-2021-full] [@cdc-rmsf-care] [@cdc-babesiosis-overview] [@cdc-rickettsial-mmwr-2016] Companions summon help. Clinicians track vitals, perfusion and alertness. If radio or phone fails, keep evacuating and retry en route. [@wms-tick-2021-full] [@cdc-rickettsial-mmwr-2016] [@idsa-aan-acr-lyme-full-web] Evacuate for fever, diffuse rash, joint pain, cranial palsy, dyspnea, chest pain, syncope or other high-risk signs of tick illness. Include isolated erythema migrans. [@wms-tick-2021-full] [@wms-tick-2021-figure6]

**Rocky Mountain spotted fever (RMSF).** After possible tick exposure, consider RMSF in unexplained fever or sepsis. Vomiting or abdominal pain may predominate, even without headache, rash or a remembered bite. [@cdc-rmsf-diagnosis] [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-pocket-card] On clinical suspicion give doxycycline now at any age if suitable. Never await rash or tests. In pregnancy treat while counseling and consulting infectious diseases. [@cdc-rmsf-care] [@cdc-rmsf-pocket-card] [@cdc-rmsf-diagnosis] [@cdc-rickettsial-mmwr-2016] Possible meningococcemia (e.g., fever with purpura) → add empiric coverage now per protocol. Give available therapy and request help for gaps. [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-pocket-card] [@wms-tick-2021-full] Give adults doxycycline 100 mg every 12 hours for RMSF. Give children 100 mg per dose at ≥45 kg or 2.2 mg/kg per dose at <45 kg (max 100 mg), twice daily. [@cdc-rmsf-care] [@cdc-rmsf-pocket-card] [@cdc-rickettsial-mmwr-2016] RMSF minimum 5–7 days. Continue at least 3 days after fever resolves and until clinical improvement. [@cdc-rmsf-care] [@cdc-rickettsial-mmwr-2016] Severe tetracycline allergy → emergency transfer and infectious diseases advice now. No field challenge. Avoid sulfonamides for RMSF. [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-care] [@cdc-rmsf-pocket-card] [@wms-tick-2021-full]

**Ehrlichiosis or anaplasmosis.** Fever or headache after exposure suggests either, especially with cytopenias. Treat on suspicion at any age without awaiting tests. Apply RMSF allergy and meningococcal precautions. [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@cdc-rickettsial-mmwr-2016] If RMSF is possible, give its first dose without delay. Meet each infection’s duration. Lyme may need longer or separate therapy. [@cdc-rmsf-pocket-card] [@cdc-rickettsial-mmwr-2016] [@cdc-anaplasmosis-care] [@idsa-lyme-2020-full-pdf] Give doxycycline twice daily, 100 mg in adults or 2.2 mg/kg in children <45 kg (max 100 mg/dose). For anaplasmosis give children >45 kg 100 mg every 12 hours. [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@cdc-rickettsial-mmwr-2016] Ehrlichiosis minimum 5–7 days. Continue doxycycline at least 72 hours after fever resolves and until clinical improvement. [@cdc-ehrlichiosis-care] [@cdc-rickettsial-mmwr-2016] Anaplasmosis → doxycycline for 10–14 days for possible Borrelia coinfection. Under 8 without suspected Lyme, see “When to stop doxycycline.” [@cdc-anaplasmosis-care] [@cdc-rickettsial-mmwr-2016] For anaplasmosis, discuss alternatives with infectious diseases for severe intolerance, life-threatening allergy or mild illness in pregnancy. Rifampin misses RMSF and Lyme. [@cdc-anaplasmosis-care] [@cdc-rickettsial-mmwr-2016]

**Doxycycline route and response for all three infections.** Give orally if stable and tolerated. Severe illness or unreliable dosing → seek intravenous (IV) care now. Bridge orally only if swallowing and absorption are reliable. [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full] IV dosing in children ≥45 kg is inferred. Verify by pediatric protocol. Seek advice without delaying a safe dose or evacuation. [@cdc-rickettsial-mmwr-2016] [@doxycycline-injection-us] [@wms-tick-2021-full] Investigate coinfection or another cause if no response by 48 hours on early doxycycline or fever persists >48 hours on treatment, even with other improvement. [@cdc-rickettsial-mmwr-2016] No safe dose or route → support vital functions and expedite transfer for treatment. [@wms-tick-2021-full] [@cdc-rickettsial-mmwr-2016] Reassess decline now. Severe cases may respond slowly. Maintain coverage. Admit for organ dysfunction, severe thrombocytopenia, mental changes or supportive care needs. [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-care] [@wms-tick-2021-full]

**Children with ehrlichiosis or anaplasmosis.** For severe ehrlichiosis or anaplasmosis in children ≥45 kg awaiting IV care, we start oral doxycycline hyclate capsules 100 mg every 12 hours now if suitable and reliably swallowed and absorbed. [@doxycycline-hyclate-capsules-us-label] [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full] Milder ehrlichiosis or anaplasmosis at exactly 45 kg → we calculate oral doxycycline 99 mg twice daily from wilderness guidance. Give without delay if safe and measurable. Prescriber checks rounding. [@wms-tick-2021-full] [@cdc-rickettsial-mmwr-2016] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@doxycycline-hyclate-capsules-us-label] For milder ehrlichiosis in children >8 years and >45 kg we give oral doxycycline 100 mg without delay if suitable. Verify further doses by protocol or with pharmacy. [@doxycycline-hyclate-capsules-us-label] [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full] [@cdc-ehrlichiosis-care] Milder ehrlichiosis above 45 kg at age eight or younger → obtain pediatric prescriber dosing now without delaying therapy. Avoid uncapped weight scaling. [@doxycycline-hyclate-capsules-us-label] [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full] [@cdc-ehrlichiosis-care]

**Prescribing precautions.** Prescribers check allergies, pregnancy, weight, formulation and renal dosing for amoxicillin or cefuroxime. Request help for care gaps. [@cdc-erythema-migrans] [@idsa-lyme-2020-full-pdf] [@wms-tick-2021-full] [@cdc-rickettsial-mmwr-2016] US capsule and IV labels contraindicate doxycycline in tetracycline hypersensitivity. Through age 8 they restrict use to severe or life-threatening illness when benefits outweigh risks. [@doxycycline-hyclate-capsules-us-label] [@doxycycline-injection-us] For suspected rickettsial illness the US Centers for Disease Control and Prevention recommend immediate doxycycline at all ages, including under 8. [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-care] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@doxycycline-injection-us] [@doxycycline-hyclate-capsules-us-label] Check capsule strength (50 mg or 100 mg). Give with ample fluid. [@doxycycline-hyclate-capsules-us-label] Use Fosun IV doxycycline only if oral therapy is inappropriate. Infuse, never push. Switch to oral as soon as possible. In pregnancy a physician must judge IV use essential. [@doxycycline-injection-us] Verify dilution and rate or request equipped help now. See “IV doxycycline during transport.” [@doxycycline-injection-us] [@cdc-rickettsial-mmwr-2016]

**Suspected Lyme carditis.** Palpitations, exercise intolerance, chest pain, faintness, syncope or dyspnea → urgent electrocardiogram (ECG). Start antibiotics on suspicion without awaiting tests. [@cdc-lyme-carditis] [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web] Evacuate now. Monitor rhythm if possible. Request ECG and pacing capability. Seek physician help for drug or IV problems without delaying transfer. [@cdc-lyme-carditis] [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web] Severe carditis (symptoms, PR ≥300 ms or second- or third-degree block) → start IV ceftriaxone now if suitable. Adults 2 g once daily, children 50–75 mg/kg once daily (max 2 g/day). [@cdc-lyme-carditis] [@idsa-lyme-2020-full-pdf] [@idsa-aan-acr-lyme-full-web] Symptoms even without a tracing, PR ≥300 ms, advanced block, other arrhythmia or myopericarditis → admit now for continuous ECG. Joint guidance favors initial IV ceftriaxone in hospital. [@idsa-aan-acr-lyme-full-web] [@cdc-lyme-carditis]

**Mild Lyme carditis only.** Isolated first-degree block (PR <300 ms), no symptoms → one option is oral amoxicillin for 14–21 days. Adults 500 mg three times daily, children 50 mg/kg/day in three doses (max 500 mg/dose). [@cdc-lyme-carditis] Without severe features, oral alternatives include doxycycline or cefuroxime for 14–21 days. Check allergy, renal dosing and coinfection. Escalate now for symptoms or worsening block. [@cdc-lyme-carditis] [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf]

**Facial weakness.** Evacuate and seek a prescriber now. Confusion, neck stiffness or central deficits → emergency transfer and indicated empiric meningitis or encephalitis therapy per protocol. [@wms-tick-2021-figure6] [@idsa-aan-acr-lyme-full-web] At age ≥16 with acute peripheral palsy and no other objective clinical or serologic Lyme evidence, give corticosteroids immediately within 72 hours of onset per facial palsy guidance. [@idsa-aan-acr-lyme-full-web] For isolated Lyme facial palsy, start oral doxycycline now if suitable. Adults 100 mg twice daily or 200 mg once daily. Children 4.4 mg/kg/day in two doses (max 200 mg/day). Treat for 14–21 days. [@idsa-lyme-2020-full-pdf] [@idsa-aan-acr-lyme-full-web] If unsuitable, seek IV care. See “New facial weakness” for adult oral alternatives in isolated palsy. No recommendation on adjunct steroids for Lyme palsy. [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-full] [@wms-tick-2021-figure6]

**Expanding rash and Lyme coinfection.** Lyme with high fever, anemia, leukopenia, neutropenia, low platelets or high indirect bilirubin → assess now for anaplasmosis or babesiosis where each is endemic. Check both if both circulate. [@idsa-aan-acr-lyme-full-web] [@idsa-aan-acr-lyme-clinician-summary] Even without local spread, consider prior travel or Babesia relapse. Ask about transfusion in the past 6 months. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-overview] Amoxicillin and cefuroxime miss both. Do not delay doxycycline for suspected anaplasmosis or ehrlichiosis if suitable. Seek manual smears or molecular testing for suspected babesiosis. [@idsa-aan-acr-lyme-full-web] [@cdc-rickettsial-mmwr-2016] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@idsa-babesiosis-2020-web] [@cdc-babesiosis-overview] Treat typical expanding erythema migrans after plausible endemic exposure without awaiting tests. Evacuate and check for cardiac, neurologic or joint disease. [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf] [@cdc-erythema-migrans] [@cdc-lyme-carditis] [@wms-tick-2021-figure6] Uncomplicated erythema migrans alone → one option is oral amoxicillin for 14 days. Adults 500 mg three times daily, children 50 mg/kg/day in three doses (max 500 mg/dose). [@cdc-erythema-migrans] [@idsa-lyme-2020-full-pdf] Investigate fever persisting >1 day on Lyme antibiotics for coinfection, especially babesiosis on doxycycline. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web]

**Possible babesiosis.** Anemia with jaundice or dark urine suggests babesiosis. Fever may be absent with immunosuppression. Confirm by manual smear or polymerase chain reaction (PCR). [@cdc-babesiosis-overview] [@idsa-babesiosis-2020-web] [@wms-tick-2021-full] Doxycycline misses Babesia. Symptomatic disease needs combination therapy. Transfer if tests or treatment are unavailable. Flag infancy, pregnancy, asplenia, immunosuppression or unusual species. [@cdc-babesiosis-overview] [@cdc-babesiosis-care] [@idsa-aan-acr-lyme-full-web] [@idsa-babesiosis-2020-web] [@wms-tick-2021-full] Severe hemolytic anemia, severe organ compromise or parasitemia >10% → emergency transfer for critical care, transfusion support and urgent exchange consultation. [@wms-tick-2021-full] [@cdc-babesiosis-overview] [@cdc-babesiosis-care] [@idsa-babesiosis-2020-web] Also seek urgent exchange consultation for moderate to high parasitemia with declining pulmonary, renal or hepatic function. [@wms-tick-2021-full] [@cdc-babesiosis-overview] [@cdc-babesiosis-care] [@idsa-babesiosis-2020-web]

**Tick attached, traveler well.** Remove promptly with clean fine-tipped tweezers or equivalent. Grasp at skin level and pull straight out steadily. Avoid heat, petroleum and chemicals. [@idsa-aan-acr-lyme-clinician-summary] [@wms-tick-2021-full] Joint 2020 Lyme criteria require an identified Ixodes vector, highly endemic site and ≥36 hours attached. Observe uncertain or low-risk bites. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf] If the joint criteria are met, give oral doxycycline once within 72 hours of removal if suitable. Adults 200 mg, children of any age 4.4 mg/kg (max 200 mg). [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf] Lyme prophylaxis is off-label for US doxycycline hyclate capsules. Avoid in tetracycline allergy. Through age 8 the label limits use to severe illness if benefit outweighs risk. [@doxycycline-hyclate-capsules-us-label] Wilderness Medical Society (WMS) Figure 6 considers prophylaxis for suspected Ixodes scapularis or I. pacificus attached >36 hours in a Lyme-endemic area. Otherwise observe. [@wms-tick-2021-figure6] At exactly 36 hours the figure says observe. Graded WMS text favors observation for unknown identity or duration. Discuss differences promptly with a prescriber. [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-figure6] [@wms-tick-2021-full] Tell parents the joint guideline found no direct study of doxycycline prophylaxis efficacy under age 12. Continue surveillance. [@idsa-aan-acr-lyme-full-web] Discuss prophylaxis versus observation in pregnancy. Observe if late or unsafe. Monitor in place if well. Even after dosing seek prompt care for fever, expanding rash or unexplained illness. [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-figure6]

## Reconstruct the exposure

First decide whether this is a well traveler with a bite or a patient who is already ill. Remove an attached tick promptly in either case. Fever or an expanding rash shifts the decision from prevention to treatment, even without a remembered bite. [@wms-tick-2021-figure6]

Ask where the patient walked, worked and slept before and during the trip. Record symptom onset, bite site, last tick-free check, tick appearance and removal time. Attachment duration helps estimate Lyme risk. Time since removal sets the deadline for prophylaxis. [@idsa-aan-acr-lyme-full-web] [@cdc-rmsf-diagnosis]

### Decide how to get the patient out

Shock, confusion, respiratory distress or rapid decline → activate rescue now. Support breathing and circulation. Start indicated treatment. [@wms-tick-2021-full] [@cdc-rmsf-care] [@cdc-babesiosis-overview] [@cdc-rickettsial-mmwr-2016]

Evacuate for fever, diffuse rash, joint pain, cranial palsy, dyspnea, chest pain, syncope or other high-risk signs of tick illness. Include isolated erythema migrans. [@wms-tick-2021-full] [@wms-tick-2021-figure6] The Wilderness Medical Society (WMS) grades evacuation for systemic or high-risk illness 1C. For a stable walker with erythema migrans (EM) alone, we would arrange an accompanied exit. Syncope with suspected carditis calls for emergency transport with monitoring. [@wms-tick-2021-full] [@cdc-lyme-carditis]

Companions summon help. Clinicians track vitals, perfusion and alertness. If radio or phone fails, keep evacuating and retry en route. [@wms-tick-2021-full] [@cdc-rickettsial-mmwr-2016] [@idsa-aan-acr-lyme-full-web] Repeat the examination whenever the patient changes. Prescribers check allergies, pregnancy, weight, formulation and renal dosing for amoxicillin or cefuroxime. Request help for care gaps. [@cdc-erythema-migrans] [@idsa-lyme-2020-full-pdf] [@wms-tick-2021-full] [@cdc-rickettsial-mmwr-2016]

The transport clinician uses service protocols and medical control when available to choose a stabilizing stop or direct specialty transfer. We stabilize during evacuation and alert the team to the level of care needed. [@wms-tick-2021-full] [@cdc-rickettsial-mmwr-2016] [@idsa-aan-acr-lyme-full-web] [@idsa-babesiosis-2020-web] Without routing guidance, weigh stability, time to care and available facilities as evacuation continues.

### Look beyond the last bite

With compatible symptoms and laboratory findings, consider babesiosis after transfusion in the previous 6 months even without endemic travel. Newborns can acquire it by tick bite, transfusion or transplacental spread. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-overview] In an anemic newborn, ask about maternal illness and exposure during pregnancy. When babesiosis is possible, request manual smear review and arrange prompt pediatric assessment. [@cdc-babesiosis-overview]

One tick can transmit several pathogens. In the US, small, easily missed nymphs account for much of the Lyme transmission risk in late spring and summer. Adult ticks can also be active in mild winter weather. [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-full] The following US exposure patterns draw on the 2021 WMS guideline.

| Exposure | What to look for |
| --- | --- |
| Blacklegged ticks in the Northeast, mid-Atlantic or upper Midwest | *Ixodes scapularis* transmits Lyme disease (usually *Borrelia burgdorferi*), anaplasmosis (*Anaplasma phagocytophilum*) and babesiosis (usually *Babesia microti*). A patient with an expanding rash and hemolysis may have two infections. On the Pacific Coast, *I. pacificus* also transmits Lyme disease and anaplasmosis. [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web] |
| Lone star ticks in the southeastern or south-central US | Fever, headache and cytopenias suggest ehrlichiosis, particularly *Ehrlichia chaffeensis* or *E. ewingii*. An expanding lesion after a lone star tick bite also raises southern tick-associated rash illness (STARI). [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web] |
| Dog ticks, wood ticks or exposure to tick-infested dogs | *Rickettsia rickettsii* causes Rocky Mountain spotted fever (RMSF) well beyond the Rocky Mountains. Ask specifically about dog exposure in Arizona and Mexico, where brown dog ticks are important vectors. [@wms-tick-2021-full] [@cdc-rmsf-diagnosis] [@cdc-rickettsial-mmwr-2016] |

Other exposures change the differential. Relapsing fever after nights in a rodent-infested western cabin suggests soft-tick relapsing fever. An ulcer with regional adenopathy suggests tularemia. Encephalitis after tick exposure in the Northeast or Great Lakes region raises Powassan virus. Include the itinerary when arranging definitive care. [@wms-tick-2021-full]

## Protection before and during the trip

Use an age-appropriate skin repellent such as N,N-diethyl-meta-toluamide (DEET) or picaridin, wear permethrin-treated clothing and check systematically for ticks after exposure. [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web] Stay near the center of trails. Long sleeves and trousers tucked into socks help keep ticks off skin. WMS grades trail positioning as expert opinion. Treated clothing and effective repellents have stronger support. [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web]

Avoid oil of lemon eucalyptus and p-menthane-3,8-diol (PMD) under age 3. Adults should supervise use on children. Follow the label. Treat clothing and gear with permethrin in advance and let them dry. Keep permethrin off skin. [@idsa-aan-acr-lyme-full-web] The joint Lyme guideline also lists the repellent IR3535. WMS favors DEET or picaridin for wilderness use because protection from some alternatives is less effective or shorter lived. [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web]

WMS endorses DEET for children older than 2 months and reports advice to use at most 10% through age 12. The joint Lyme guideline reports that the American Academy of Pediatrics and the US Centers for Disease Control and Prevention (CDC) recommend DEET from 2 months. [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web] At exactly two months, review that difference and the product label with the caregiver. For younger infants we rely on clothing and inspection.

Apply repellent to exposed skin or clothing as labeled, never under clothing. Check whether it needs reapplication after swimming or heavy sweating. For travelers using sunscreen, apply it before DEET and avoid combination products. [@idsa-aan-acr-lyme-full-web]

Inspect the scalp, axillae, waist, groin and backs of the knees. Help children check areas they cannot see. WMS suggests bathing within 2 hours of leaving tick habitat. It recommends washing clothes above 54°C (130°F) and drying on high heat for 10 minutes to kill ticks. [@wms-tick-2021-full] Vegetation management, area acaricide use and host control are community measures. WMS reported no available US human Lyme vaccine in 2021. CDC reports no vaccine for babesiosis. [@wms-tick-2021-full] [@cdc-babesiosis-overview]

### Tick-borne encephalitis (TBE) before international travel

In parts of Europe and northern and eastern Asia, a short stay spent hiking in forest can entail more exposure than a long urban stay. Use Table 4.18.1 of the 2026 CDC Yellow Book to identify risk areas, recognizing that transmission varies within countries and from year to year. Review the route, season, woodland activities and consumption of unpasteurized dairy. [@cdc-yellow-book-tbe]

For people traveling or moving to a TBE-endemic area, the US Advisory Committee on Immunization Practices recommends vaccination for extensive tick exposure. For other outdoor exposure in tick habitat, consider vaccination according to itinerary, risk of severe disease and traveler preferences. [@cdc-yellow-book-tbe] For example, we would count daily forest work on a short trip as potentially extensive exposure. All travelers at risk need bite precautions and should avoid unpasteurized dairy. [@cdc-yellow-book-tbe]

In the US, TICOVAC is licensed for ages ≥1 year, with separate pediatric and adult presentations. Safety and effectiveness below that age are unestablished. [@ticovac-us-label] [@cdc-yellow-book-tbe] The US label contraindicates TICOVAC after severe allergy to any component. The Yellow Book also contraindicates vaccination for severe egg or chicken protein hypersensitivity. Immunocompromise is a precaution because response may be reduced. [@cdc-yellow-book-tbe] [@ticovac-us-label] The Yellow Book reports no safety studies in pregnancy or lactation. The travel clinician and traveler should weigh exposure against this uncertainty.

Give TICOVAC where medical treatment and supervision for anaphylaxis are available. [@ticovac-us-label]

- Give TICOVAC intramuscularly. For ages 1–15 years, each dose is 0.25 mL, starting on day 0 with dose 2 at 1–3 months. For ages ≥16 years, each dose is 0.5 mL, starting on day 0 with dose 2 at 14 days to 3 months. [@cdc-yellow-book-tbe] [@ticovac-us-label]
- At either age, give dose 3 at 5–12 months after dose 2. A booster may be given ≥3 years after the primary series if ongoing exposure or re-exposure is expected. [@cdc-yellow-book-tbe] [@ticovac-us-label]
- The US TICOVAC label specifies 3 doses in the primary series. Complete it at least 1 week before potential exposure. [@ticovac-us-label]

Two weeks after the first dose, a 16-year-old can receive the second dose. A 15-year-old must wait until at least a month has elapsed. Neither has completed the series after two doses. If the traveler cannot complete TICOVAC in time, we review the dose history with the travel clinician, continue bite and food precautions and discuss reducing woodland exposure. [@cdc-yellow-book-tbe] [@ticovac-us-label] Protection at departure after a partial series is uncertain.

Consider TBE if a febrile illness progresses to neurologic disease within 4 weeks after arrival from an endemic area. Illness can be continuous or recur after a symptom-free interval. [@cdc-yellow-book-tbe] Arrange emergency hospital assessment for altered mentation, ataxia, weakness or meningeal signs. Support breathing and circulation. No specific antiviral treats TBE. Other causes of meningitis or encephalitis may require immediate empiric therapy as described below. [@cdc-yellow-book-tbe] [@idsa-aan-acr-lyme-full-web]

Virus-specific immunoglobulin M in serum or cerebrospinal fluid (CSF) is usually detectable during the neurologic phase, when the virus itself is usually undetectable. Reserve molecular testing for selected patients, particularly those with severe immunosuppression, in consultation with the laboratory. Give the laboratory the itinerary, vaccination history and onset date. Other flaviviruses can cause cross-reactive serology. Contact the health department for testing assistance. [@cdc-yellow-book-tbe]

## After a bite in a well traveler

Grasp the tick at the skin with fine-tipped tweezers or a comparable tool and pull straight out with steady pressure. Remove it as soon as found. Heat, petroleum and other chemicals can increase transmission risk. Leave detached mouthparts to fall out if they cannot easily be removed. [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-full] Avoid bare fingers if possible, but prioritize prompt removal. Never crush the tick with fingers. Clean the bite with soap and water, alcohol or iodine scrub. Wash hands thoroughly. [@cdc-rickettsial-mmwr-2016]

Submit the removed tick for species identification when possible. Avoid testing it for B. burgdorferi or ordering Lyme serology in an asymptomatic person after an Ixodes bite. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] A pathogen-positive tick poorly predicts infection in its host. If retaining the specimen is impractical, we photograph it for the assessing clinician. A short attachment lowers Lyme risk but cannot guarantee safety. Other pathogens can transmit sooner. [@idsa-aan-acr-lyme-full-web]

### Two ways to assess Lyme risk

**Joint 2020 guideline.** The Infectious Diseases Society of America, American Academy of Neurology and American College of Rheumatology (IDSA/AAN/ACR) strongly recommend prophylaxis only for a confidently high-risk bite. All three conditions must hold. The tick is an identified *Ixodes* vector, the site is highly endemic and attachment lasted at least 36 hours. If the joint criteria are met, give oral doxycycline once within 72 hours of removal if suitable. Adults 200 mg, children of any age 4.4 mg/kg (max 200 mg). [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf]

Joint Table 6 says to consider prophylaxis when these criteria and the time window are met. The formal recommendation in §IV favors treatment over observation. Check state health agency data for local risk. Ask for species and life stage. Nymphs and adult females transmit *B. burgdorferi*. Larvae and adult males do not. Engorgement helps estimate attachment time. Observe uncertain or low-risk bites and those outside the window. [@idsa-lyme-2020-full-pdf] [@idsa-aan-acr-lyme-full-web]

**Wilderness guidance.** WMS recommends 200 mg oral doxycycline once within 72 hours of removal for a high-risk bite. If tick identity or attachment time is unknown, it recommends watchful waiting. Both recommendations are grade 1B. [@wms-tick-2021-full]

The WMS discussion describes an identified vector in an endemic area, attachment for ≥36 hours and adults or children older than 8 years. It describes the same 200 mg dose within 72 hours of removal. [@wms-tick-2021-full] The joint 2020 recommendation itself covers all ages and specifies a *highly* endemic area. [@idsa-aan-acr-lyme-full-web]

The WMS prophylaxis discussion cites the joint 2020 guideline (reference 86). Its conclusion cites the 2006 IDSA guideline (reference 76). [@wms-tick-2021-full]

**The field algorithm.** In a Lyme-endemic region, WMS Figure 6 says to consider a single dose of doxycycline (200 mg or 4.4 mg/kg) for suspected I. scapularis or I. pacificus attached for >36 hours. Observe if any answer is negative or unknown. [@wms-tick-2021-figure6]

**Where these paths diverge.** Consider two ticks removed this morning.

- An identified vector attached for exactly 36 hours at a highly endemic site qualifies under the joint rule. The WMS figure directs observation. [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-figure6]
- A damaged tick still suspected to be a blacklegged tick after longer attachment in a Lyme-endemic area may qualify for consideration in the figure. Uncertain identification favors observation in both graded texts. Even an identified vector at an endemic site may fail the joint requirement for high endemicity. [@wms-tick-2021-figure6] [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web]

The figure gives no pediatric ceiling, age cutoff or deadline after removal. Check the dosing window in the graded text. When the paths differ, the prescriber and traveler should weigh local risk, uncertainty and drug safety before the window closes. Monitor after either decision. [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-full] [@wms-tick-2021-figure6]

### Check the actual product

The US doxycycline hyclate capsule label includes RMSF treatment and malaria prophylaxis. Single-dose Lyme prophylaxis is off-label for these capsules. [@doxycycline-hyclate-capsules-us-label] Tell parents the joint guideline found no direct study of doxycycline prophylaxis efficacy under age 12. Continue surveillance. [@idsa-aan-acr-lyme-full-web] For a well child, the prescriber and family should discuss the off-label choice and confirm that the available formulation can deliver the calculated dose.

The capsule label warns of permanent tooth discoloration during tooth development. Through age 8 it limits use to severe or life-threatening illness when benefit outweighs risk, particularly when alternatives are lacking. [@doxycycline-hyclate-capsules-us-label] The dental warning also applies during the last half of pregnancy. In pregnancy discuss doxycycline versus observation, including the uncertainty about fetal risk. During lactation the label calls for a decision about stopping nursing or stopping the drug, weighing its importance to the mother. Short-term use is not necessarily contraindicated. [@idsa-aan-acr-lyme-full-web] [@doxycycline-hyclate-capsules-us-label]

The capsule label contraindicates use in tetracycline hypersensitivity. Antacids containing aluminum, calcium or magnesium, iron preparations and bismuth subsalicylate impair absorption. [@doxycycline-hyclate-capsules-us-label] With tetracycline hypersensitivity, we observe the well traveler and give return precautions. The joint guideline identifies no established single-dose substitute. [@doxycycline-hyclate-capsules-us-label] [@idsa-aan-acr-lyme-full-web] If a prescriber or appropriate dose is unavailable within the window, observe with follow-up. [@idsa-aan-acr-lyme-full-web]

The capsule label advises avoiding concurrent isotretinoin because of intracranial hypertension risk. Visual changes during treatment warrant prompt ophthalmologic evaluation and monitoring until stable. [@doxycycline-hyclate-capsules-us-label]

The capsule label advises avoiding concurrent penicillin because of possible interference with its bactericidal action. Anticoagulant doses may need adjustment. Rifampin, carbamazepine, phenytoin and barbiturates shorten the half-life of doxycycline. [@doxycycline-hyclate-capsules-us-label] When treating more than one suspected infection, have the prescriber check the actual products and select compatible coverage. If meningococcemia and rickettsial illness are both possible, start both indicated treatments immediately under the emergency protocol. [@cdc-rickettsial-mmwr-2016]

### Follow-up after any bite

WMS recommends limiting post-bite prophylaxis to high-risk Lyme exposures. [@wms-tick-2021-full] CDC advises against antibiotics to prevent RMSF, ehrlichiosis or anaplasmosis after a bite. [@cdc-rmsf-care] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] A single prophylactic dose cannot treat established illness. [@idsa-aan-acr-lyme-full-web]

WMS Figure 6 directs evacuation if erythema migrans develops, even alone. A well traveler with none of the listed findings may remain in the field with surveillance. [@wms-tick-2021-figure6] Give everyone a contact plan for the trip and the return home. Seek care promptly for fever, expanding rash or unexplained illness, with or without prophylaxis. After a tick bite, the Lyme guideline emphasizes symptoms arising within 30 days. CDC advises seeking care for fever, rash or other symptoms that develop within 2 weeks in its rickettsial guidance. [@idsa-aan-acr-lyme-full-web] [@cdc-rmsf-care] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] These intervals are reminders for follow-up. Babesiosis can first appear weeks or months later. [@cdc-babesiosis-overview]

## An expanding skin lesion

WMS describes erythema migrans developing 3–30 days after exposure. The expanding lesion is often flat and blanchable, with or without central clearing. [@wms-tick-2021-full] Ask how the lesion has changed. A small spot first seen at removal deserves re-examination if it expands. Look for other lesions, including on skin where erythema is less conspicuous. With permission, we photograph the lesion with a scale and date. A typical expanding lesion after plausible endemic exposure warrants treatment even when early serology is negative. Examine for facial weakness, radicular pain and joint swelling, and ask about cardiac symptoms before choosing a cutaneous regimen. [@wms-tick-2021-full] [@cdc-erythema-migrans] [@idsa-aan-acr-lyme-full-web]

### When to test

For a lesion suggestive of but atypical for erythema migrans, the societies suggest acute serum antibody testing. If negative, collect convalescent serum at least 2–3 weeks after the acute sample when needed. [@idsa-aan-acr-lyme-full-web] [@idsa-aan-acr-lyme-clinician-summary] Paired specimens are particularly helpful when the clinician elects to observe without empiric treatment. A center with the necessary expertise can sometimes test a skin biopsy by polymerase chain reaction (PCR). [@idsa-aan-acr-lyme-full-web]

Use validated two-tier Lyme serology. Conventional testing starts with an enzyme immunoassay or indirect fluorescent antibody test, followed by immunoglobulin M (IgM) and immunoglobulin G (IgG) immunoblots. WMS specifies a blot after a positive or equivocal enzyme-linked immunosorbent assay. Modified testing uses two different enzyme immunoassays sequentially or concurrently. [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf] [@wms-tick-2021-full] Interpret the complete result against exposure, timing and examination. A reactive screen alone cannot establish Lyme disease. Antibodies can persist after infection, and early testing can miss a new infection. [@idsa-aan-acr-lyme-full-web]

Where Lyme disease and southern tick-associated rash illness (STARI) are both endemic, give Lyme-directed therapy when the two cannot be distinguished. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] A suspected lone star bite alone does not establish that the rash is STARI. For proven STARI the societies make no recommendation for or against antibiotics. [@idsa-aan-acr-lyme-full-web] [@idsa-aan-acr-lyme-clinician-summary]

Where Lyme disease is rare or nonendemic and lone star ticks are abundant, physician and patient may choose observation together. Explain the manifestations of Lyme disease and the need for prompt evaluation if any appear. [@idsa-aan-acr-lyme-full-web] Discuss expanding or additional lesions, fever, facial weakness, shooting pain, palpitations, fainting and joint swelling. Give the patient a way to reach care and explain when to activate rescue. Evacuate for suspected EM even if the antibiotic decision remains open. [@wms-tick-2021-figure6] [@idsa-aan-acr-lyme-full-web]

### Before choosing the first antibiotic

Where Lyme disease is transmitted, consider prompt evaluation for coinfection when the clinical picture fits and at least one coinfecting pathogen has been described locally. [@idsa-aan-acr-lyme-full-web]

In Lyme disease, high fever or characteristic blood abnormalities warrant immediate assessment for anaplasmosis, babesiosis or both according to local endemicity. Investigate fever persisting >1 day on Lyme antibiotics, especially for babesiosis on doxycycline. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web]

Look for thrombocytopenia, leukopenia, neutropenia, anemia or elevated indirect bilirubin. Lymphopenia and elevated liver enzymes alone can occur in early Lyme disease. Anemia with high indirect bilirubin and lactate dehydrogenase suggests hemolysis. Apply the same assessment to patients with carditis or facial palsy. [@idsa-aan-acr-lyme-full-web]

**Two hikers with EM.** In a region where both coinfections circulate, an otherwise well hiker with isolated EM can take amoxicillin if suitable. High fever in the second hiker calls for assessment of both infections now, even without headache or access to a blood count. Thrombocytopenia alone also warrants assessment. [@idsa-aan-acr-lyme-clinician-summary]

Where only anaplasmosis circulates, prioritize it. Earlier travel, transfusion within the past 6 months or recurrent symptoms after babesiosis could still justify testing the second hiker for *Babesia*. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-overview]

Amoxicillin and cefuroxime miss both. Do not delay doxycycline for suspected anaplasmosis or ehrlichiosis if suitable. Seek manual smears or molecular testing for suspected babesiosis. [@idsa-aan-acr-lyme-full-web] [@cdc-rickettsial-mmwr-2016] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@idsa-babesiosis-2020-web] [@cdc-babesiosis-overview]

In the US Midwest, also consider *Ehrlichia muris eauclairensis* after blacklegged tick exposure. Doxycycline covers this infection and anaplasmosis. For suspected rickettsial coinfection, use the twice-daily rickettsial regimen even if once-daily dosing would suffice for the skin lesion. Transfer for blood counts, smears and organ assessment if these are unavailable. [@idsa-aan-acr-lyme-full-web] [@cdc-rickettsial-mmwr-2016] [@idsa-babesiosis-2020-web]

### Oral treatment for uncomplicated EM

For uncomplicated erythema migrans, IDSA/AAN/ACR recommends oral doxycycline for 10 days or oral amoxicillin or cefuroxime axetil for 14 days. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] These choices apply to solitary or multiple lesions. Multiple lesions alone do not require intravenous (IV) therapy. Choose one oral drug for uncomplicated EM and arrange evacuation. [@idsa-lyme-2020-full-pdf] [@wms-tick-2021-figure6]

| Agent | Dose |
| --- | --- |
| Doxycycline | Give oral doxycycline 100 mg twice daily in adults or 4.4 mg/kg/day in two doses in children (maximum 100 mg per dose). [@cdc-erythema-migrans] The joint guideline also lists doxycycline 200 mg orally once daily in adults. [@idsa-lyme-2020-full-pdf] |
| Amoxicillin | For localized EM, give oral amoxicillin 500 mg three times daily in adults or 50 mg/kg/day in three doses in children (maximum 500 mg per dose). [@cdc-erythema-migrans] |
| Cefuroxime axetil | For localized EM, give oral cefuroxime axetil 500 mg twice daily in adults or 30 mg/kg/day in two doses in children (maximum 500 mg per dose). [@cdc-erythema-migrans] |

CDC gives a 10–14 day range for doxycycline in localized EM and prefers the shorter effective duration. [@cdc-erythema-migrans] For comparison, WMS Table 2 gives 4 mg/kg/day of doxycycline in two doses for pediatric localized Lyme disease and allows longer courses. [@wms-tick-2021-full] We use the joint course lengths and the CDC pediatric dose ceilings shown above.

The joint guideline allows doxycycline in young children after individual assessment. Check the product warning through age eight. Individualize treatment in pregnancy and lactation as well. [@idsa-aan-acr-lyme-full-web] [@doxycycline-hyclate-capsules-us-label]

Consider tolerance, sun exposure, renal function for beta-lactams and possible coinfection. The 2020 joint guideline reported that oral cefuroxime suspension was unavailable in the US. Verify a deliverable formulation before selecting it. CDC advises infectious diseases consultation for individual treatment decisions. Seek advice while arranging prompt treatment. [@idsa-lyme-2020-full-pdf] [@idsa-aan-acr-lyme-full-web] [@cdc-erythema-migrans]

**If first-line drugs cannot be used.** When doxycycline and both first-line beta-lactams are unsuitable, the societies favor oral azithromycin for erythema migrans for 5–10 days, preferably 7 days in the United States. [@idsa-lyme-2020-full-pdf] [@idsa-aan-acr-lyme-full-web] [@idsa-aan-acr-lyme-clinician-summary] CDC cautions that azithromycin is less effective. For the US-preferred 7-day second-line course, give oral azithromycin once daily, 500 mg in adults or 10 mg/kg in children (maximum 500 mg per dose). Follow closely for resolution. [@idsa-lyme-2020-full-pdf] [@idsa-aan-acr-lyme-full-web] [@cdc-erythema-migrans]

In the studies the societies reviewed, 5-day azithromycin courses typically included 6 doses, with 2 doses on the first day. [@idsa-aan-acr-lyme-full-web] A prescriber choosing a shorter course should verify its schedule before the first dose. Do not assume that five once-daily doses are equivalent or that every short course requires a loading dose. If a short schedule cannot be verified, use the US-preferred course above when appropriate. [@idsa-lyme-2020-full-pdf]

A minority of patients with early Lyme disease have a brief flare of symptoms, sometimes with fever, in the first 24 hours of treatment. [@idsa-aan-acr-lyme-full-web] Reassess worsening, new lesions or systemic findings for dissemination, coinfection, drug reaction or an incorrect diagnosis. Check that doses were taken and retained. Do not attribute later deterioration to an initial inflammatory response. [@idsa-aan-acr-lyme-full-web] [@cdc-erythema-migrans]

Recovery can continue after the antibiotic course. Objective signs of relapse warrant reassessment for further treatment. If no oral option is safe or deliverable, expedite transfer and seek immediate prescribing advice from the receiving clinician or infectious diseases. [@idsa-lyme-2020-full-pdf] [@cdc-erythema-migrans] [@wms-tick-2021-figure6]

## Lyme disease beyond the skin

### Lightheadedness, syncope or loss of exercise tolerance

Ask every patient with suspected Lyme disease about cardiac symptoms. Conversely, ask anyone with unexplained cardiac symptoms about tick exposure. Atrioventricular (AV) block can progress rapidly. The joint guideline suggests electrocardiogram (ECG) screening only with cardiac signs or symptoms such as lightheadedness, syncope, dyspnea, edema, chest pain or palpitations. WMS recommends an ECG as soon as possible in suspected carditis. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-full] With suspected severe carditis, hospitalize immediately for cardiac monitoring and IV antibiotics. Start appropriate antibiotics for any suspected carditis without waiting for test results. [@cdc-lyme-carditis]

**Read the ECG in context.** The joint guideline strongly recommends admission with continuous ECG for severe cardiac complications or risk of them. Its examples include PR >300 ms, other arrhythmias and clinical myopericarditis. The evidence quality is very low. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] The joint guideline’s supporting text treats exactly 300 ms as grounds for admission. CDC Table 2 classifies this as severe. Hospitalize immediately for monitoring and IV antibiotics. [@idsa-aan-acr-lyme-full-web] [@cdc-lyme-carditis]

For example, an asymptomatic patient with isolated first-degree block and a PR interval of 299 ms can start oral therapy. At 300 ms start IV therapy. Syncope at either value calls for the severe pathway. [@cdc-lyme-carditis] [@idsa-aan-acr-lyme-full-web] Second- or third-degree block is severe regardless of symptoms. Conduction can change rapidly. [@cdc-lyme-carditis]

**Symptoms with or without an ECG.** Symptoms warrant monitored admission and IV antibiotics now even with shorter PR or no ECG. [@cdc-lyme-carditis] [@idsa-aan-acr-lyme-full-web] Request equipped transport and alert the hospital to possible pacing needs. Follow vital signs, perfusion and rhythm as equipment permits. If communication fails, continue emergency transfer under the service’s destination protocol. Relay the risk of advanced block as soon as contact returns. [@cdc-lyme-carditis] [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web]

**Mild isolated block.** For isolated asymptomatic first-degree block (PR <300 ms) without other severe features, one option is oral amoxicillin for 14–21 days. Give adults 500 mg three times daily and children 50 mg/kg/day in three doses (max 500 mg/dose). [@cdc-lyme-carditis] [@idsa-lyme-2020-full-pdf] Check allergies, formulation, oral tolerance and renal dosing.

For mild carditis, CDC also lists oral doxycycline 100 mg twice daily for adults or 4.4 mg/kg/day in two doses for children (max 100 mg/dose), or oral cefuroxime 500 mg twice daily for adults or 30 mg/kg/day in two doses for children (max 500 mg/dose). Both courses last 14–21 days. [@cdc-lyme-carditis] Suspected anaplasmosis favors doxycycline. Arrange prompt cardiovascular evaluation and reassess symptoms and conduction during evacuation. New symptoms or progression to severe block require immediate monitored admission and IV therapy. [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-full] [@cdc-lyme-carditis]

**Initial IV treatment.** Severe carditis (symptoms, PR ≥300 ms or second- or third-degree block) → start IV ceftriaxone now if suitable. Adults 2 g once daily, children 50–75 mg/kg once daily (max 2 g/day). [@cdc-lyme-carditis] [@idsa-lyme-2020-full-pdf] [@idsa-aan-acr-lyme-full-web] An equipped clinician should give the first dose during evacuation.

**If IV therapy is unavailable**, request an advanced team immediately and continue transfer. If ceftriaxone is unsuitable or severity is unclear, ask the treating or receiving physician to select an appropriate agent and route immediately. Continue monitoring during transfer. CDC gives no oral substitute for initial IV therapy in severe disease. [@cdc-lyme-carditis] [@wms-tick-2021-full]

**Monitoring and oral completion.** Continue ECG monitoring until AV conduction substantially improves. In hospital the joint guideline suggests initial IV ceftriaxone and oral completion after clinical improvement, for 14–21 days total. It recommends temporary pacing for symptomatic bradycardia refractory to medical therapy. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] The societies suggest oral therapy for outpatients. Their recommendations on route and total duration are weak and based on very low-quality evidence. [@idsa-aan-acr-lyme-full-web]

CDC suggests considering oral transition after both symptoms and high-grade block resolve. The hospital physician should review the tracing and clinical response before switching. Count IV days toward the total. [@cdc-lyme-carditis] Joint Table 4, footnote e, describes oral completion for a total of 14 days, the short end of that range. [@idsa-lyme-2020-full-pdf] [@idsa-aan-acr-lyme-full-web]

Joint guideline §XIX also lists oral azithromycin for carditis. Its tables reserve macrolides for patients who cannot take the other classes and note limited evidence beyond erythema migrans. [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf]

### New facial weakness

Evacuate even if gait and vital signs are normal. Record the onset time, examine for EM and determine whether the palsy appears peripheral. Confusion, meningismus or focal central findings require emergency transfer. [@wms-tick-2021-figure6] [@idsa-aan-acr-lyme-full-web]

**Isolated peripheral palsy with uncertain Lyme disease.** For acute peripheral facial palsy at age 16 or older without other objective clinical or serologic evidence of Lyme disease, the joint guideline calls for corticosteroids immediately, within 72 hours of onset, under facial palsy prescribing guidance. [@idsa-aan-acr-lyme-full-web] The on-scene or remote prescriber assesses for Bell’s palsy, checks contraindications and directs the drug, dose, route and course. Pending serology or a reactive screen alone should not delay treatment. [@idsa-aan-acr-lyme-full-web]

Without communication or medication, expedite access to the prescriber and relay the onset time. Obtain prompt pediatric assessment for younger children. For later presentations the prescriber must decide whether steroids still have a role. The guideline supplies no late-start regimen. [@idsa-aan-acr-lyme-full-web]

**Peripheral palsy with definite EM.** For isolated Lyme facial palsy, start oral doxycycline now if suitable. Adults 100 mg twice daily or 200 mg once daily. Children 4.4 mg/kg/day in two doses (max 200 mg/day). Treat for 14–21 days. [@idsa-lyme-2020-full-pdf] [@idsa-aan-acr-lyme-full-web] For a young child, weigh oral tolerance, the capsule warning, adherence and competing diagnoses. The joint guideline allows oral doxycycline at any age when appropriate. [@doxycycline-hyclate-capsules-us-label] [@idsa-aan-acr-lyme-full-web]

In established Lyme facial palsy, the joint guideline makes no recommendation for or against adding corticosteroids to antibiotics. Starting steroids or stopping a course already begun is a decision for the clinician and patient. [@idsa-aan-acr-lyme-full-web]

**If oral doxycycline is unsuitable.** For Lyme cranial neuropathy, the joint guideline also recommends IV ceftriaxone, IV cefotaxime or IV penicillin G. The route can change during treatment. [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf] Arrange IV treatment for a patient who cannot retain oral medication. If meningitis or encephalitis is possible, proceed immediately as below.

**Isolated palsy with tetracycline allergy.** The joint guideline lists only doxycycline for oral treatment of Lyme cranial neuropathy and notes the lack of direct studies of other oral drugs. For palsy without meningitis, WMS Table 2 also lists two oral beta-lactams for 14–21 days. [@wms-tick-2021-full] [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf]

- **Adult who can swallow.** WMS gives adults with Lyme cranial palsy without meningitis oral amoxicillin 1500 mg/day in three doses or oral cefuroxime axetil 1000 mg/day in two doses for 14–21 days. [@wms-tick-2021-full] During a long evacuation without IV access, the treating prescriber may choose one of these alternatives after checking allergy, renal function and formulation, even if communications fail. Arrange reassessment and access to joint-guideline therapy. [@idsa-lyme-2020-full-pdf] [@wms-tick-2021-figure6]
- **Child who can swallow.** The WMS pediatric palsy rows print fixed daily amounts for both beta-lactams, unlike the weight-based entries for localized disease. We would avoid using those fixed amounts or inferring a missing weight denominator. [@wms-tick-2021-full] [@idsa-lyme-2020-full-pdf] Seek pediatric infectious diseases and pharmacy advice to verify any alternative drug, dose and formulation. Continue evacuation for IV care while seeking advice or if contact fails. [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-figure6]

### Meningitis, painful radiculoneuritis or central deficits

With neck stiffness, altered mentation or a new central deficit, arrange emergency transport. If bacterial meningitis or viral encephalitis is possible, start indicated empiric therapy under the emergency service’s protocol during transfer to hospital. If unequipped, request advanced care immediately, support breathing and circulation and expedite transport. A Lyme-specific regimen alone can miss these emergencies. [@idsa-aan-acr-lyme-full-web] [@wms-tick-2021-full]

For suspected neurologic Lyme disease, obtain two-tier serum antibody testing. If evaluating possible central nervous system involvement with cerebrospinal fluid, collect serum simultaneously for a validated fluid-to-serum antibody index. [@idsa-aan-acr-lyme-full-web] [@idsa-aan-acr-lyme-clinician-summary] Avoid isolated CSF Lyme serology and routine CSF or serum PCR for this purpose.

For Lyme meningitis, cranial neuropathy or radiculoneuropathy without parenchymal disease, the societies recommend oral doxycycline or IV ceftriaxone, IV cefotaxime or IV penicillin G, preferably for 14–21 days. Brain or spinal cord parenchymal infection requires IV therapy. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf] The hospital team selects the initial route according to severity, oral tolerance and the differential diagnosis. For nonparenchymal disease, once Lyme is established or other infections have been excluded, the team may switch to oral doxycycline if tolerated. The comparative trials were European. [@idsa-aan-acr-lyme-full-web]

### A swollen knee weeks or months later

Lyme arthritis can produce a large effusion with relatively little pain. Fever with a painful swollen joint → urgent assessment where aspiration and septic arthritis treatment are available. [@idsa-aan-acr-lyme-full-web] When Lyme and septic arthritis cannot be distinguished, the joint guideline advises obtaining joint fluid for bacterial culture. [@idsa-aan-acr-lyme-full-web]

On conventional testing, question Lyme arthritis with IgM alone or an IgG response to fewer than 5 bands out of the 10 bands scored on the standard immunoblot. [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf] Modified two-tier testing may not distinguish antibody classes and does not yield an immunoblot band count. Pain with even a small arc of motion or hip involvement raises concern for bacterial arthritis. A reactive Lyme screen should never delay aspiration when that diagnosis remains possible. [@idsa-aan-acr-lyme-full-web]

For suspected Lyme arthritis, obtain two-tier serum antibody testing. Established Lyme arthritis warrants an initial 28-day oral antibiotic course. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] Use doxycycline, amoxicillin or cefuroxime axetil at the oral doses in joint Table 3, also shown for EM above, with the arthritis duration. [@idsa-lyme-2020-full-pdf] If a seropositive patient’s diagnosis remains uncertain and the result would change treatment, the societies favor PCR of synovial fluid or tissue over Borrelia culture. [@idsa-aan-acr-lyme-full-web]

**Reassess the joint after oral treatment.** Review adherence, alternative diagnoses, duration of arthritis before treatment, patient preferences and cost. Swelling can take weeks to subside. For mild residual swelling after the first oral course, the societies make no recommendation between observation and retreatment. Another oral course of up to 1 month may be reasonable, especially with modest synovial proliferation relative to swelling or a preference to repeat oral therapy before trying IV treatment. [@idsa-aan-acr-lyme-full-web] [@idsa-aan-acr-lyme-clinician-summary] [@idsa-lyme-2020-full-pdf]

For moderate to severe swelling with little or no reduction in effusion after oral therapy, the societies weakly favor IV ceftriaxone for 2–4 weeks over a second oral course. They suggest starting with 2 weeks and considering extension to 4 weeks if resolution is incomplete. [@idsa-aan-acr-lyme-full-web] [@idsa-lyme-2020-full-pdf] [@idsa-aan-acr-lyme-clinician-summary] Table 4, footnote f, describes extension when inflammation is failing to resolve. If swelling is improving but still present, the treating clinician should weigh the trajectory against the risks of further IV therapy. [@idsa-lyme-2020-full-pdf]

For persistent synovitis after both an oral and an IV course, the societies suggest rheumatology or other specialist referral. When treatment included an IV course, antibiotics beyond 8 weeks are unlikely to add benefit. [@idsa-aan-acr-lyme-full-web] [@idsa-aan-acr-lyme-clinician-summary]

## Rocky Mountain spotted fever in the field

After possible tick exposure, consider RMSF in unexplained fever or sepsis. Vomiting or abdominal pain may predominate, even without headache, rash or a remembered bite. [@cdc-rmsf-diagnosis] [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-pocket-card]

**Two campers with fever and vomiting.** Both slept near tick-infested dogs in Arizona. Only one has a headache. Either could have RMSF. On clinical suspicion, start empiric doxycycline immediately during evacuation, even without access to a blood count. Ask about earlier travel and exposure to brush or leaf litter as well. [@cdc-rmsf-diagnosis] [@cdc-rickettsial-mmwr-2016]

RMSF usually begins 3–12 days after the bite. A rash often appears 2–4 days after fever begins and can be faint or absent. [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-pocket-card] Look for blanching spots on the wrists or ankles spreading to the trunk, palms and soles. Petechiae, altered mentation, respiratory distress or poor perfusion suggest advanced disease. CDC reports the greatest protection against severe RMSF when doxycycline starts within the first 5 days of illness. [@cdc-rmsf-care] [@cdc-rmsf-pocket-card] Later presentation still warrants immediate treatment. [@cdc-rickettsial-mmwr-2016]

### First dose and route

Give adults doxycycline 100 mg every 12 hours for RMSF. Give children 100 mg per dose at ≥45 kg or 2.2 mg/kg per dose at <45 kg (max 100 mg), twice daily. [@cdc-rmsf-care] [@cdc-rmsf-pocket-card] [@cdc-rickettsial-mmwr-2016] We use the CDC pocket card because it includes exactly 45 kg and the WMS pediatric RMSF entry lacks a weight denominator. [@wms-tick-2021-full]

**Fever with purpura or shock.** If meningococcemia is also plausible, immediately add empiric meningococcal antibiotics to doxycycline per emergency protocol. [@cdc-rickettsial-mmwr-2016] Consider both diagnoses even without neck stiffness. If only one treatment is available, give it immediately. Request advanced support for any gap and tell the receiving team which coverage is missing. [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full]

**Choose the route.** Oral treatment is appropriate for stable patients who can retain medication. Severe illness, particularly with vomiting or obtundation, may require IV therapy. [@cdc-rickettsial-mmwr-2016] A stable patient who vomited once but now retains medicine can still start orally. An obtunded patient needs airway support and an urgent parenteral dose.

For severe illness or unreliable oral dosing, arrange urgent IV access. If IV care is delayed, give a suitable oral dose now only if swallowing and absorption are reliable. [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full] [@doxycycline-injection-us]

Admit patients with suspected rickettsial disease and organ dysfunction, severe thrombocytopenia, altered mental status or a need for supportive therapy. [@cdc-rickettsial-mmwr-2016] Also weigh immune status, comorbidities, oral tolerance and reliable follow-up. In severe illness the hospital team should assess fluid and electrolyte balance. Hypotension or renal failure may require careful fluid management and vasopressors. [@cdc-rickettsial-mmwr-2016]

### IV doxycycline during transport

CDC lists oral or IV doxycycline for adults and children <45 kg. [@cdc-rickettsial-mmwr-2016] The 2016 table gives no pediatric dose at or above that weight. The RMSF pocket card supplies the higher weight band without specifying a route. [@cdc-rmsf-pocket-card] IV dosing in children ≥45 kg is inferred. Verify by pediatric protocol. Seek advice without delaying a safe dose or evacuation. [@cdc-rickettsial-mmwr-2016] [@doxycycline-injection-us] [@wms-tick-2021-full]

**What the product permits.** Fosun’s US doxycycline injection label names RMSF among the rickettsial indications. It names neither anaplasmosis nor ehrlichiosis and gives no specific course for either. [@doxycycline-injection-us] Use Fosun IV doxycycline only if oral therapy is inappropriate. Infuse, never push. Switch to oral as soon as possible. In pregnancy a physician must judge IV use essential. [@doxycycline-injection-us]

For severe or life-threatening infection, the injection label gives children <45 kg 2.2 mg/kg IV every 12 hours. At ≥45 kg it directs use of the adult dose. [@doxycycline-injection-us] The usual adult IV schedule is 200 mg on day one, then 100–200 mg/day according to severity. The label permits one or two infusions for a daily total of 200 mg. [@doxycycline-injection-us]

Below 45 kg the injection label and CDC table agree for severe pediatric illness. At or above 45 kg the label directs adult dosing but does not choose the disease-specific interval. [@doxycycline-injection-us] [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-pocket-card]

**A child who cannot retain an oral dose.** For example, in severe RMSF at 45 kg we would use 100 mg by IV infusion twice daily if oral therapy is inappropriate and the service can verify and deliver the regimen. [@cdc-rmsf-pocket-card] [@cdc-rickettsial-mmwr-2016] [@doxycycline-injection-us] If the service lacks a verified regimen or infusion capability, summon equipped transport immediately, support vital functions and continue evacuation. [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full]

**Infusion precautions.** For Fosun IV doxycycline the final concentration should be 0.1–1 mg/mL. Infuse 100 mg at 0.5 mg/mL over at least 1 hour. [@doxycycline-injection-us] Infusions usually take 1–4 hours. The specific minimum applies to the dose and concentration above. [@doxycycline-injection-us]

Trained staff should verify the compatible fluid, dilution, expiry and rate in **Dosage and Administration**, **Preparation of Solution** and **Stability**. If this cannot be done, expedite access to equipped care. [@doxycycline-injection-us]

The reconstituted concentrate requires further dilution. Inspect for particles and discoloration, protect the infusion as directed for the diluent and avoid leakage into soft tissue. Never give intramuscularly or subcutaneously. Prolonged IV therapy can cause thrombophlebitis. Review interacting drugs, including the reported fatal renal toxicity with concurrent tetracycline and methoxyflurane. [@doxycycline-injection-us]

For this product the label gives a general minimum of 24–48 hours after symptoms and fever subside. That instruction does not establish the course for a particular rickettsial disease. [@doxycycline-injection-us] Apply the infection-specific duration and recovery criteria below. If recovery is incomplete, the treating physician should reassess before stopping. [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-care] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care]

### Pregnancy and tetracycline reactions

CDC Clinical Care recommends presumptive doxycycline whenever possible for suspected RMSF at any age, including pregnancy, with risk–benefit counseling. The CDC pocket card calls for infectious-disease consultation in pregnancy or life-threatening tetracycline allergy. [@cdc-rmsf-care] [@cdc-rmsf-pocket-card] If doxycycline is suitable, explain the fetal uncertainty and danger of untreated disease. Give the first dose while seeking specialist advice. In severe ehrlichiosis, risks to mother and fetus also weigh heavily in favor of prompt treatment. [@cdc-rickettsial-mmwr-2016]

For short rickettsial courses during lactation, CDC’s 2016 report considers doxycycline probably safe, while the capsule label calls for an individualized nursing decision. [@cdc-rickettsial-mmwr-2016] [@doxycycline-hyclate-capsules-us-label]

Clarify the timing and nature of any past tetracycline reaction. With a history of anaphylaxis, start emergency transfer, support vital functions and involve the receiving hospital and infectious diseases immediately.

For a non-life-threatening tetracycline reaction, the CDC rickettsial guideline allows observed dosing after individualized risk assessment. For prior immediate hypersensitivity, specialists may consider desensitization in an inpatient intensive-care setting. [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-care] Involve allergy and immunology in any desensitization decision. Evidence for rapid desensitization is limited to case reports. [@cdc-rickettsial-mmwr-2016]

A severe delayed reaction such as Stevens–Johnson syndrome requires emergency transfer and immediate specialist selection of treatment. Do not attempt a field challenge. [@cdc-rickettsial-mmwr-2016]

US capsule and IV labels contraindicate doxycycline in tetracycline hypersensitivity. Through age 8 they restrict use to severe or life-threatening illness when benefits outweigh risks. [@doxycycline-hyclate-capsules-us-label] [@doxycycline-injection-us] The CDC observed-dose option requires individual medical assessment of the reported reaction and a setting equipped to manage it. [@cdc-rickettsial-mmwr-2016]

Avoid sulfa drugs in suspected RMSF. They can worsen illness and increase mortality. Chloramphenicol, the only alternative described by CDC, is associated with higher mortality than tetracyclines. [@cdc-rmsf-care] [@cdc-rmsf-pocket-card] Oral chloramphenicol is unavailable in the US. Its use requires blood count monitoring because of hematologic toxicity, including aplastic anemia. It leaves ehrlichiosis and anaplasmosis uncovered. Use late in the third trimester carries a theoretical risk of gray baby syndrome. [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-care]

### Children and capsule safety

For suspected rickettsial illness the US Centers for Disease Control and Prevention recommend immediate doxycycline at all ages, including under 8. [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-care] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@doxycycline-injection-us] [@doxycycline-hyclate-capsules-us-label] The injection label generally discourages use under 8. Its exception through age 8 includes RMSF. Both labels emphasize lack of alternatives. [@doxycycline-injection-us] [@doxycycline-hyclate-capsules-us-label] CDC cites a pediatric study in which short courses for suspected rickettsial disease caused no observed permanent tooth staining or enamel hypoplasia. [@cdc-rmsf-care] For a child with suspected RMSF, give the first appropriate dose now. [@cdc-rmsf-pocket-card]

For severe or life-threatening infection, the US doxycycline hyclate capsule label specifies 2.2 mg/kg orally every 12 hours for children below 45 kg. At 45 kg or more, children receive the severe adult dose of 100 mg every 12 hours. [@doxycycline-hyclate-capsules-us-label] Check capsule strength (50 mg or 100 mg). Give with ample fluid. [@doxycycline-hyclate-capsules-us-label] A 100 mg dose takes two 50 mg capsules or one 100 mg capsule. Verify the child can safely take the formulation. Continue the disease-specific twice-daily dose after fever resolves. The usual capsule dose reduction after day one does not apply to RMSF. [@cdc-rmsf-pocket-card] [@cdc-rickettsial-mmwr-2016] [@doxycycline-hyclate-capsules-us-label]

The capsule label advises avoiding excessive sunlight. Both labels advise stopping at the first sign of erythema in their photosensitivity warnings. For severe skin reactions, stop immediately and institute appropriate treatment. [@doxycycline-hyclate-capsules-us-label] [@doxycycline-injection-us] A new rash can also signal advancing RMSF. Obtain immediate assessment and arrange effective coverage without a treatment gap. Severe reactions require emergency transfer and urgent specialist selection of an alternative. [@doxycycline-injection-us] [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-care]

### Specimens and response

If possible, draw blood for molecular testing before doxycycline reduces sensitivity. Never delay therapy to obtain a specimen or stop treatment solely because an acute test is negative. [@cdc-rickettsial-mmwr-2016] [@cdc-rmsf-diagnosis] For RMSF, collect paired sera for immunoglobulin G by indirect fluorescent antibody testing. CDC specifies samples 2–10 weeks apart to detect a fourfold rise. Its pocket card uses the first week of illness and 2–4 weeks later. [@cdc-rmsf-diagnosis] [@cdc-rmsf-pocket-card]

Acute serology can be negative, and a single positive titer can reflect another spotted fever group infection or prior exposure. A negative blood PCR cannot exclude RMSF because the organism infects vascular endothelium and may be scarce in blood. [@cdc-rmsf-diagnosis]

Give the laboratory the onset and specimen dates. At transfer, establish who will arrange convalescent testing and report suspected spotted fever rickettsiosis to public health under local requirements. [@cdc-rmsf-diagnosis]

For RMSF, CDC gives a minimum course of 5–7 days. Continue for at least 3 days after fever subsides and until clinical improvement. Severe or complicated illness may need longer. [@cdc-rmsf-care] [@cdc-rickettsial-mmwr-2016] For example, if fever resolves on day 5, stopping on day 7 would leave less than 3 days after defervescence. Extend treatment and check for clinical improvement. [@cdc-rmsf-care] [@cdc-rickettsial-mmwr-2016] Worsening organ function despite sustained defervescence requires immediate hospital reassessment and continued treatment. Persistent fever also matters, even if the patient feels better. See **Reassess all three rickettsial illnesses** below. [@cdc-rickettsial-mmwr-2016]

## Ehrlichiosis, anaplasmosis and persistent fever

Fever and headache 5–14 days after exposure fit both ehrlichiosis and anaplasmosis. Leukopenia, thrombocytopenia and elevated aminotransferases support either diagnosis. [@wms-tick-2021-full] [@cdc-rickettsial-mmwr-2016] Rash is uncommon in anaplasmosis. Vomiting and diarrhea can accompany either disease. [@wms-tick-2021-full] [@cdc-rickettsial-mmwr-2016]

Give empiric doxycycline immediately for suspected ehrlichiosis or anaplasmosis at any age. Do not wait for laboratory results. [@wms-tick-2021-full] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@cdc-rickettsial-mmwr-2016] Give doxycycline twice daily, 100 mg in adults or 2.2 mg/kg in children <45 kg (max 100 mg/dose). For anaplasmosis give children >45 kg 100 mg every 12 hours. [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@cdc-rickettsial-mmwr-2016]

Check blood counts and liver tests where possible. Never defer treatment for specimens or because early results are normal. Use the same oral versus IV assessment as for RMSF. If available, obtain whole-blood PCR during acute illness to help diagnose ehrlichiosis or anaplasmosis. [@cdc-rickettsial-mmwr-2016]

After evacuation and assessment, stable patients who tolerate oral therapy may be candidates for outpatient care with reliable observation and close clinical follow-up. [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full]

### A child on the weight boundary

In the field, we treat immediately if a prescriber can establish and deliver a safe dose. Use service guidance and seek pharmacy or medical advice in parallel. If the dose or route is uncertain, request equipped transport and expedite hospital care. [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full] If RMSF is possible, give its first dose without delay. Meet each infection’s duration. Lyme may need longer or separate therapy. [@cdc-rmsf-pocket-card] [@cdc-rickettsial-mmwr-2016] [@cdc-anaplasmosis-care] [@idsa-lyme-2020-full-pdf]

For example, a child improving after 5 full days of treatment and afebrile for the last 3 may meet the minimum RMSF criteria. With possible anaplasmosis and Lyme coinfection, the same response still calls for a longer course or separate Lyme coverage. [@cdc-rmsf-care] [@cdc-rmsf-pocket-card] [@cdc-rickettsial-mmwr-2016] [@cdc-anaplasmosis-care]

**Where the guidance ends.** CDC omits children at exactly 45 kg for ehrlichiosis and anaplasmosis. Above 45 kg only its anaplasmosis page gives a pediatric dose. [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@cdc-rmsf-pocket-card] That entry gives no route. Neither product’s instructions for less severe illness specify a dose at exactly 45 kg. Both use that boundary inclusively for the adult dose in severe disease. [@doxycycline-hyclate-capsules-us-label] [@doxycycline-injection-us]

**Severe illness.** Request emergency transfer with IV capability now. For severe ehrlichiosis or anaplasmosis in children ≥45 kg awaiting IV care, we start oral doxycycline hyclate capsules 100 mg every 12 hours now if suitable and reliably swallowed and absorbed. [@doxycycline-hyclate-capsules-us-label] [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full] This is the capsule label’s severe dose at exactly 45 kg as well as above it. If the child cannot take it safely, support vital functions and expedite parenteral care. [@cdc-rickettsial-mmwr-2016]

In severe ehrlichiosis or anaplasmosis in a child ≥45 kg, we would start 100 mg by IV infusion twice daily if oral therapy is inappropriate and the pediatric protocol supports it. [@doxycycline-injection-us] [@cdc-rickettsial-mmwr-2016] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] Here the prescriber combines the label’s severe pediatric weight band with the CDC adult interval. Neither source gives that disease-specific pediatric IV regimen. [@doxycycline-injection-us] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care]

**Milder illness at exactly 45 kg.** WMS Table 2 gives children 2.2 mg/kg of doxycycline per dose twice daily for ehrlichiosis and anaplasmosis, with no upper weight band specified. [@wms-tick-2021-full] At exactly 45 kg, for example, that calculation gives 99 mg per dose twice daily before rounding. [@wms-tick-2021-full] If the prescriber can safely deliver that oral dose, give it now.

Neither capsule strength on this label supplies exactly 99 mg. The prescriber checks the age warning and decides whether a different formulation or a rounded dose is appropriate, using service or pharmacy guidance as available. If no safe dose can be established, escalate transport for treatment while seeking advice. [@doxycycline-hyclate-capsules-us-label] [@cdc-rickettsial-mmwr-2016]

For milder ehrlichiosis in children >8 years and >45 kg we give oral doxycycline 100 mg without delay if suitable. Verify further doses by protocol or with pharmacy. [@doxycycline-hyclate-capsules-us-label] [@cdc-rickettsial-mmwr-2016] [@wms-tick-2021-full] [@cdc-ehrlichiosis-care] This applies the usual first dose on the capsule label.

For milder ehrlichiosis in a child aged eight or younger in this band, the prescriber determines the first dose now under pediatric guidance, weighing the label warning against the risk of delaying treatment. Do not scale an uncapped weight formula indefinitely. [@cdc-ehrlichiosis-care] [@wms-tick-2021-full]

**Check the next dose.** The capsule label reduces the daily amount after day one in less severe illness for children >8 years and <45 kg. Children >45 kg follow the usual adult schedule. [@doxycycline-hyclate-capsules-us-label]

The US package with National Drug Code 70518-4658 supplies 100 mg per capsule. The usual adult oral schedule for less severe infection starts with 100 mg every 12 hours on day one, then 100 mg/day. [@doxycycline-hyclate-capsules-us-label] The usual reduction after day one is inappropriate for these rickettsial regimens. Continue the infection-specific dose. [@cdc-rickettsial-mmwr-2016] [@cdc-anaplasmosis-care] [@cdc-ehrlichiosis-care]

### When to stop doxycycline

Ehrlichiosis minimum 5–7 days. Continue doxycycline at least 72 hours after fever resolves and until clinical improvement. [@cdc-ehrlichiosis-care] [@cdc-rickettsial-mmwr-2016] Complicated illness may need a longer course. [@cdc-rickettsial-mmwr-2016]

For anaplasmosis CDC recommends 10–14 days of doxycycline to cover possible Borrelia coinfection. WMS Table 2 gives the same duration. [@cdc-anaplasmosis-care] [@wms-tick-2021-full] The CDC’s 2016 Morbidity and Mortality Weekly Report (MMWR) describes a 10-day course of doxycycline for anaplasmosis to cover possible concurrent Lyme disease. [@cdc-rickettsial-mmwr-2016]

For a child under 8 with anaplasmosis and no suspected Lyme coinfection, that report permits an RMSF-length course with the same minimum duration, fever and recovery criteria. [@cdc-rickettsial-mmwr-2016] An expanding Lyme lesion changes that plan. With suspected Lyme coinfection, MMWR Table 3 footnote † allows extending doxycycline to 10 days or including a separate antibiotic active against Borrelia burgdorferi. [@cdc-rickettsial-mmwr-2016]

We start with the disease-specific CDC duration. Continue treatment while the prescriber assesses Lyme risk and any shorter course. [@cdc-anaplasmosis-care] [@cdc-rickettsial-mmwr-2016] Match Lyme treatment to the manifestation. A child with Lyme facial palsy needs a neurologic regimen even if the fever resolves early. [@cdc-anaplasmosis-care] [@idsa-lyme-2020-full-pdf]

### Alternatives for suspected anaplasmosis

For suspected anaplasmosis with life-threatening doxycycline allergy, severe intolerance or apparently mild disease in pregnancy, consider an alternative with an infectious-disease specialist. [@cdc-anaplasmosis-care] When RMSF remains possible, give presumptive RMSF treatment if suitable while consulting and evacuating. With severe tetracycline allergy, arrange emergency transfer for specialist treatment now.

The 2016 report describes rifampin as an alternative for mild anaplasmosis in pregnancy or documented tetracycline allergy once RMSF has been excluded. Experience in pregnant patients and children is limited. It lacks activity against RMSF and does not adequately treat possible concurrent Lyme disease. [@cdc-rickettsial-mmwr-2016] [@cdc-anaplasmosis-care] [@cdc-rmsf-care]

### Reassess all three rickettsial illnesses

Fever usually subsides within 24–48 hours when doxycycline starts early in RMSF, ehrlichiosis or anaplasmosis. Severe illness with organ injury can respond more slowly. [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@cdc-rmsf-care] [@cdc-rickettsial-mmwr-2016] Reassess deterioration immediately. Investigate coinfection or another cause if no response by 48 hours on early doxycycline or fever persists >48 hours on treatment, even with other improvement. [@cdc-rickettsial-mmwr-2016] For example, a patient whose headache has eased but who remains febrile past that point still needs reassessment. [@cdc-rickettsial-mmwr-2016]

Check the drug, dose, retention, perfusion and organ function. Continue effective coverage during evaluation. Reassess the need for admission, especially if observation or follow-up is unreliable. The CDC clinical care pages cited here report no documented doxycycline resistance or relapse after recommended therapy for these infections. [@cdc-rmsf-care] [@cdc-ehrlichiosis-care] [@cdc-anaplasmosis-care] [@cdc-rickettsial-mmwr-2016]

**Fever during Lyme treatment.** Investigate fever persisting >1 day on Lyme antibiotics for coinfection, especially babesiosis on doxycycline. [@idsa-aan-acr-lyme-clinician-summary] [@idsa-aan-acr-lyme-full-web] Even if the rash is fading, recheck blood counts and markers of hemolysis. For suspected babesiosis obtain manual blood smears or PCR. If microscopy is negative and suspicion persists, obtain PCR. [@cdc-babesiosis-overview] [@idsa-babesiosis-2020-web]

## Babesiosis and hemolysis

Ask about sweats, weakness, jaundice and dark urine. Review earlier episodes of babesiosis, transfusion within the previous 6 months and, for newborns, maternal exposures. IDSA advises against routine testing without residence or travel in an endemic area in the preceding month. Assess transfusion separately. CDC describes delayed onset or relapse months later, especially in immunosuppression. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-overview]

*Babesia* infects red blood cells. An asplenic traveler with rigors and a patient on rituximab with anemia but no fever can both have severe infection. Neonates, older adults and patients with impaired immunity or serious heart, kidney or liver disease are particularly vulnerable. [@cdc-babesiosis-overview] [@idsa-babesiosis-2020-web]

### Confirm infection and assess severity

Seek a facility that can measure hemoglobin, platelets, parasitemia and organ function. Request manual review of thick and thin blood smears by an experienced microscopist. Several smears may be needed. Confirm acute babesiosis by blood smear or PCR. A positive antibody test alone can reflect cleared infection. If the smear is negative and suspicion persists, obtain PCR. [@idsa-babesiosis-2020-web] If microscopy is unavailable, use PCR for diagnosis while arranging access to parasite counts. [@cdc-babesiosis-overview] [@idsa-babesiosis-2020-web]

Give the laboratory the itinerary. Ring forms of *Babesia* can resemble *Plasmodium falciparum*. If a *B. microti*-specific PCR is negative and suspicion persists, obtain a blood smear or PCR that detects multiple *Babesia* species (pan-*Babesia* PCR). Use experienced local microscopy or a validated local assay if available. Seek reference testing when the local laboratory lacks the capability or the identification needs confirmation. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-overview]

### Who needs treatment?

Most asymptomatic patients need no treatment. Individualize care for those at risk of severe or relapsing infection. [@cdc-babesiosis-care] [@cdc-babesiosis-overview] In asymptomatic B. microti infection, IDSA makes an exception when parasites remain visible on thin smear for more than 1 month. [@idsa-babesiosis-2020-web] At exactly a month, arrange repeat assessment with the treating clinician. If parasites remain visible beyond that point, arrange treatment. A positive antibody test alone does not justify therapy. [@idsa-babesiosis-2020-web]

IDSA strongly recommends combination therapy for symptomatic babesiosis. For typical B. microti infection, it favors atovaquone plus azithromycin over the alternative, clindamycin plus quinine. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-care] Doxycycline for coinfection leaves babesiosis untreated. The CDC adult tables print “or” between the alternative drugs. The text above the tables and the IDSA recommendation specify **both clindamycin and quinine**.

For symptomatic B. microti infection in immunocompetent patients the usual course is 7–10 days. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-care] Immunocompromise can lengthen treatment even if the initial illness seems mild. See **Response and relapse** below.

For symptomatic babesiosis in pregnancy, CDC generally favors clindamycin plus quinine unless unavailable or poorly tolerated. [@cdc-babesiosis-care] If the preferred pair cannot be used in pregnancy, we arrange transfer and seek immediate advice from obstetrics and infectious diseases on alternatives. [@cdc-babesiosis-care] [@idsa-babesiosis-2020-web]

### Outpatient treatment after assessment

**When species matters.** Consider two otherwise healthy, nonpregnant adults with confirmed mild babesiosis. After typical New England exposure, we would start the oral *B. microti* regimen below if suitable. West Coast exposure with findings suggesting *B. duncani* changes that decision. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-overview]

In the West Coast cases of B. duncani summarized by IDSA, most patients received IV clindamycin plus oral quinine. IDSA reports no evaluation of atovaquone plus azithromycin for this species. [@idsa-babesiosis-2020-web] These reports do not establish a required substitute.

When we suspect another species, we seek immediate infectious diseases advice on the combination and route. If contact fails and suitable therapy is uncertain, transfer promptly while arranging species identification. [@cdc-babesiosis-overview] [@idsa-babesiosis-2020-web] [@wms-tick-2021-full] Start emergency transfer for severe findings without waiting for advice or species confirmation.

Systemic illness in the backcountry warrants evacuation. Arrange prompt transfer if you cannot assess severity, the patient cannot retain oral medication or no suitable combination is available. [@wms-tick-2021-full] [@cdc-babesiosis-care]

- **Preferred.** For mild to moderate B. microti infection in an immunocompetent, nonpregnant adult outpatient, give oral atovaquone 750 mg twice daily with food, preferably a fatty meal, plus oral azithromycin 500 mg on day 1 and 250 mg daily thereafter. Treat for 7–10 days. [@cdc-babesiosis-care] [@idsa-babesiosis-2020-web]
- **Alternative.** If adverse effects, availability or cost preclude the preferred pair, an immunocompetent, nonpregnant adult outpatient with mild to moderate B. microti infection can take oral clindamycin 600 mg plus oral quinine 650 mg, each three times daily for 7–10 days. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-care]

### Children and lactation

WMS Table 2 prints fixed amounts for children without weight bands for babesiosis. We would not apply these to an infant. CDC’s dosing tables are for adults. [@wms-tick-2021-full] [@cdc-babesiosis-care]

Use atovaquone cautiously during lactation when the nursing infant weighs less than 5 kg. CDC reports pediatric treatment experience above 5 kg. [@cdc-babesiosis-care] Neither observation establishes a dose at exactly 5 kg. CDC also advises caution with azithromycin during breastfeeding. [@cdc-babesiosis-care]

For suspected symptomatic babesiosis in children, we involve pediatric infectious diseases and pharmacy promptly to select the combination, verify doses and check formulations. Do not scale the adult doses to a child. [@cdc-babesiosis-care] [@idsa-babesiosis-2020-web] For infants we begin hospital transfer while seeking advice. In premature infants, alert pharmacy to the risk of fatal gasping syndrome from benzyl alcohol in injectable clindamycin and verify the formulation. [@cdc-babesiosis-care] [@cdc-babesiosis-overview]

### Severe disease and the returning traveler

For suspected severe babesiosis we start emergency transfer, monitor breathing and perfusion and alert the hospital to possible needs for critical care, transfusion and red-cell exchange. [@wms-tick-2021-full] [@cdc-babesiosis-care] [@idsa-babesiosis-2020-web] Do not wait for the smear or parasite count. Tell the transport clinician which resources are missing locally so the service can plan the destination and any onward transfer. Patients may need transfusion, ventilatory support or dialysis. [@cdc-babesiosis-care]

**The itinerary can change treatment.** An asplenic traveler critically ill after woodland exposure in Europe may have *B. divergens*. In a similar patient exposed in New England, *B. microti* is more likely. [@cdc-babesiosis-overview] [@idsa-babesiosis-2020-web]

Reported B. divergens infections have usually been severe and occurred in asplenic patients. The usual treatment in these reports was IV clindamycin plus oral quinine. IDSA describes early exchange transfusion in Europe. [@idsa-babesiosis-2020-web] When *B. divergens* is plausible, we involve infectious diseases and transfusion medicine as transfer begins. Discuss species-directed treatment and early exchange before species confirmation or failure of a *B. microti* regimen. [@idsa-babesiosis-2020-web]

**Hospital antibiotic selection.** For hospitalized nonpregnant adults with severe B. microti infection, the preferred pair is atovaquone 750 mg orally twice daily with food plus azithromycin 500 mg IV daily. When symptoms subside on either combination, CDC advises the oral outpatient doses to complete 7–10 days total in immunocompetent patients. [@cdc-babesiosis-care] [@idsa-babesiosis-2020-web]

CDC lists IV clindamycin plus oral quinine as an alternative for hospitalized adults with acute severe babesiosis, without requiring a trial of the preferred pair. [@cdc-babesiosis-care] For severe B. microti infection, IDSA reserves IV clindamycin plus oral quinine for nonresponse to azithromycin plus atovaquone because quinine often causes adverse effects. IDSA allows oral completion once symptoms and parasitemia have abated or at discharge. [@idsa-babesiosis-2020-web]

With residual parasitemia despite clinical improvement, the hospital team should review the trajectory and oral tolerance before switching. Both hospital regimens have an oral component. If oral delivery fails or a drug is unavailable, support circulation and organ function while the hospital physician and infectious diseases select feasible combination therapy immediately. For adult alternative doses see CDC’s “Hospitalized patients with acute severe disease” table. [@cdc-babesiosis-care]

Reassess immediately for exchange and a change in therapy if symptoms worsen or parasitemia rises. If disease progresses despite both pairs in sequence, seek an alternative regimen urgently with infectious diseases. [@cdc-babesiosis-care] [@idsa-babesiosis-2020-web]

Higher azithromycin doses have been used in severe illness or immunocompromise. The hospital prescriber individualizes that decision. [@cdc-babesiosis-care] [@idsa-babesiosis-2020-web]

### When to discuss exchange

CDC describes exchange transfusion as an option with parasitemia >10%, or moderate to high parasitemia plus severe hemolytic anemia or declining pulmonary, renal or hepatic function. [@cdc-babesiosis-care] IDSA suggests red-cell exchange for selected severe cases. Consider it with parasitemia >10%, severe hemolytic anemia or severe pulmonary, renal or hepatic compromise. Involve transfusion medicine or hematology together with infectious diseases. [@idsa-babesiosis-2020-web] For example, exactly 10% does not exceed the numerical threshold, but severe renal compromise at that count still justifies consultation under IDSA guidance. Conversely, a higher count warrants discussion even with preserved organ function. The specialists weigh the trajectory, organ injury and procedural risks. Evidence for exchange is limited, and no parasite count alone mandates it. [@idsa-babesiosis-2020-web]

### Response and relapse

Monitor smears during acute treatment in immunocompetent patients and stop routine parasitemia testing after symptoms resolve. In immunocompromise, IDSA suggests following smears until negative and considering PCR if symptoms persist despite negative smears. [@idsa-babesiosis-2020-web] After recovery in an immunocompetent patient, fatigue or persistent PCR positivity alone seldom warrants more treatment. [@idsa-babesiosis-2020-web]

**Immunocompromise.** In severely ill immunocompromised patients, IDSA advises blood smears at least daily until parasitemia falls below 4%, then at least weekly until smears are negative. CDC advises daily smears to the same threshold, then at least weekly, for immunocompromised patients more broadly. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-care] At exactly 4%, keep checking at least daily. CDC advises continuing treatment in immunocompromised patients until smears have been negative for 2 consecutive weeks. [@cdc-babesiosis-care] Early clearance alone cannot determine total duration in a host at high risk of relapse.

**High relapse risk.** IDSA advises at least 6 weeks of therapy for severe B. microti infection with profound immunosuppression, especially impaired antibody production. CDC says highly immunocompromised patients may need at least 6 consecutive weeks regardless of initial severity. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-care]

Ask about current or past rituximab for lymphoma or autoimmune disease, immunosuppressive treatment for transplantation or malignancy, malignancy with asplenia, and advanced human immunodeficiency virus infection with low CD4 T-cell counts. In the retrospective study cited by IDSA, cure in this subgroup typically required at least 6 consecutive weeks of treatment, including 2 final consecutive weeks with negative peripheral blood smears. [@idsa-babesiosis-2020-web]

For example, we plan prolonged therapy with infectious diseases for a profoundly immunosuppressed patient on rituximab even if the initial illness was mild and smears cleared in the first week. [@idsa-babesiosis-2020-web] [@cdc-babesiosis-care] Conversely, if smears clear late, extend therapy to allow the final smear-negative interval. [@idsa-babesiosis-2020-web]

**Recurrent symptoms after improvement.** If compatible symptoms recur in an immunocompromised patient, obtain blood smears, Babesia PCR or both. [@idsa-babesiosis-2020-web] If PCR is available first, send it without waiting for microscopy. Arrange smear monitoring for active disease and expedite hospital care for severe findings. [@cdc-babesiosis-care] [@wms-tick-2021-full]

Resistance to atovaquone, azithromycin or both has emerged during prolonged combination therapy in highly immunocompromised patients. [@idsa-babesiosis-2020-web] Ask infectious diseases to reassess the regimen and discuss whether the prescribing team can safely reduce immunosuppression. For highly immunocompromised patients, the infectious diseases specialist decides case by case whether PCR would help determine when to stop therapy. [@idsa-babesiosis-2020-web]

### Handoff

Give the exposure and onset dates, immune status, vital-sign trend, drugs, doses and response. Flag suspected coinfections, unfilled treatment needs and the next dose due. Identify who will review the next smear or convalescent specimen and how that clinician will reach the patient after the expedition. [@idsa-babesiosis-2020-web] [@cdc-rmsf-diagnosis]

## References

- **wms-tick-2021-full** — Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Management of Tick-Borne Illness in the United States
- **idsa-aan-acr-lyme-clinician-summary** — AAN/ACR/IDSA 2020 Lyme disease guideline, issuing societies’ summary of recommendations for clinicians (accessed 2026-12-10)
- **idsa-aan-acr-lyme-full-web** — AAN/ACR/IDSA 2020 Guidelines for the Prevention, Diagnosis and Treatment of Lyme Disease (accessed 2026-12-10)
- **cdc-rmsf-care** — Clinical Care of Rocky Mountain Spotted Fever (accessed 2026-12-10)
- **cdc-rmsf-diagnosis** — Clinical and Laboratory Diagnosis for Rocky Mountain Spotted Fever (accessed 2026-12-10)
- **cdc-babesiosis-overview** — Clinical Overview of Babesiosis (accessed 2026-12-10)
- **cdc-babesiosis-care** — Clinical Care of Babesiosis (accessed 2026-12-10)
- **cdc-ehrlichiosis-care** — Clinical Care of Ehrlichiosis (accessed 2026-12-10)
- **cdc-anaplasmosis-care** — Clinical Care of Anaplasmosis (accessed 2026-12-10)
- **wms-tick-2021-figure6** — Wilderness Medical Society Clinical Practice Guidelines for the Prevention and Management of Tick-Borne Illness in the United States — selected figure labels, paths and footnotes (accessed 2026-12-12)
- **doxycycline-hyclate-capsules-us-label** — Doxycycline hyclate oral capsules, US prescribing information, DailyMed (accessed 2026-12-12)
- **cdc-rickettsial-mmwr-2016** — CDC MMWR, Diagnosis and Management of Tickborne Rickettsial Diseases, 2016 (accessed 2026-12-12)
- **cdc-lyme-carditis** — Clinical Care and Treatment of Lyme Carditis | Lyme Disease | CDC (accessed 2026-12-12)
- **cdc-erythema-migrans** — Clinical Treatment of Erythema Migrans Rash | Lyme Disease | CDC (accessed 2026-12-12)
- **idsa-babesiosis-2020-web** — IDSA 2020 Guideline on Diagnosis and Management of Babesiosis (accessed 2026-12-12)
- **cdc-yellow-book-tbe** — Tick-Borne Encephalitis | CDC Yellow Book™ (accessed 2026-12-12)
- **idsa-lyme-2020-full-pdf** — 2020 IDSA/AAN/ACR Guidelines for the Prevention, Diagnosis and Treatment of Lyme Disease (accessed 2026-12-12)
- **ticovac-us-label** — ticovac us label, DailyMed US prescribing information (accessed 2026-12-12)
- **doxycycline-injection-us** — Doxycycline for Injection USP, US prescribing information, intravenous infusion only (accessed 2026-12-15)
- **cdc-rmsf-pocket-card** — CDC clinical pocket card for Rocky Mountain spotted fever (accessed 2026-12-10)
