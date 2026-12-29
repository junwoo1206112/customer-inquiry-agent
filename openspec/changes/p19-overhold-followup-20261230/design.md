# Design: separate diagnosis before candidate work

This change reads the two existing P19 `cases.jsonl` files and their audit only. It does not alter the proposal pipeline, approval gate, model prompt, corpus, or product defaults. The output is a cited failure matrix in `evidence/p19-overhold-followup-20261230.md`.

The observed stage for case 002 is a valid combined response with a model support status that conflicts with the owner-approved contract. The observed stage for case 003 is invalid composition after a category mismatch and failed bounded repair. Candidate A and B are separate future changes. Each requires fresh locked data, safety gates and a new OpenSpec before implementation or model execution. P19 and P14.1 runs remain unchanged.
