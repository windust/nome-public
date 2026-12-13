| Check | Variant | Pass | Failures |
|---|---|---|---|
| c1 | L | 4/10 | rejected: expect mismatch 5, regression 1 |
| c1 | S | 5/10 | rejected: malformed payload 5 |
| c1 | P | 2/10 | rejected: malformed payload 4, rejected: bad statement index None 2, rejected: bad statement index 3 1, rejected: stale or wrong hash 1 |
| c1 | T | 2/10 | rejected: malformed node 3, incomplete 2, rejected: malformed Path node 2, rejected: no JSON array in reply 1 |
| c2 | S-FRESH | 4/5 | rejected: stale or wrong hash 1 |
| c2 | S-BARE | 0/5 | regression 4, rejected: malformed payload 1 |
| c2 | P-BARE | 4/5 | rejected: no JSON array in reply 1 |
| c3 | S | 4/5 | rejected: malformed payload 1 |
| c3 | P | 4/5 | rejected: bad statement index None 1 |
