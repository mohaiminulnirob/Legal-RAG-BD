# Candidate-specific release addendum

The separate freeze.py adapter binds a new wrapped release to the candidate A.json or B.json and Phase 18C native execution archive. It reuses the Phase 17D schema and validates the actual candidate universe. No release exists. Keep outputs and original signed submissions private. An organizational custodian must authenticate roles, identity, masking, eligibility and digest chain externally. File creation is exclusive.

Run these operations from a private coordinator directory with absolute paths to the Python interpreter, adapter and inputs. The first three CSVs are two independent A sheets and adjudicator A. The last three in B follow the same order for evidence. Obtain the digest from a trusted external register. The scope decisions remain available in the A mapping. Only equivalent links score, and B corrections cannot silently enter the score.

```
python freeze.py A lockedA.json 1.0.0 leftA.csv rightA.csv finalA.csv
python freeze.py B lockedB.json lockedA.json DIGEST leftA.csv rightA.csv finalA.csv 1.0.0 leftB.csv rightB.csv finalB.csv
python freeze.py score candidateScores.json lockedA.json DIGEST leftA.csv rightA.csv finalA.csv
```

Wait for both locks before exposing any performance feedback. The score is a mapping sensitivity analysis under the original evidence and outcome annotations. Any new evidence set needs separately reviewed, versioned scoring. The wrapped output is deliberately incompatible with the original Phase 16 adapter.
