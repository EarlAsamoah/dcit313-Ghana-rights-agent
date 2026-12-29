# Decision log

One row per team decision: what was decided, why, and who agreed. Items marked [confirm] were reconstructed afterwards and should be checked by the team.

| Date | Decision | Why | Decided by |
|---|---|---|---|
| 2026-11 | Original project: Public Service Agent (Ghana Card, Passport Office, GRA TIN) | Real Ghanaian problem with official documents | Team |
| 2026-11-15 | Shelve the Public Service Agent (possible final-year project) | GRA terms restrict reuse and extraction; other agencies give no reuse permission; permission letters would take too long | Adom [confirm team] |
| 2026-11-24 | Scope changed to a UG student handbook agent; roles swapped: Prince = research lead, Lawrence = data lead | [confirm reason] | Team |
| 2026-12-01 | Task split: Earl = vector database and integration; Adom = answer step (originally a summarisation model); Daniel = UI and testing; Prince = fine-tuning (now optional) and evaluation; Lawrence = data | Earl's plan, adjusted after review | Earl, Adom [confirm team] |
| 2026-12-01 | Answer step is extractive (quotes the law) instead of a summarisation model | A summariser can drop conditions and create unsupported answers, the main metric | Adom, Earl [confirm] |
| 2026-12-08 | Scope changed to a tenant and worker rights agent on Ghanaian law (Rent Act, Labour Act) | No permission letter needed: no copyright in enactments (Act 690, s. 8); GhaLII licenses its copies CC BY-NC 4.0 | Team |
| 2026-12-15 | Corpus = Rent Act (Parliament amended copy), Labour Act, Labour Regulations; Rent Control Law 1982 used only as test material | Parliament copy has the amendments applied; the 1982 law was a temporary measure | Adom, Lawrence |
| 2026-12-15 | Correct Labour Act s. 17(1)(b) from the GIPC copy | Laws.Africa text drops words | Adom; Lawrence briefed |
| 2026-12-15 | Test set frozen (60 questions, 45 test / 15 dev); 6 labelling disagreements resolved (Q031, Q035, Q059 changed; Q010, Q048, Q050 kept) | Fair evaluation: no edits after tuning starts | Adom, second labeller |
| 2026-12-15 | Repository follows the handbook's suggested structure (section 6.3) | Matches what the marker expects | Adom |
