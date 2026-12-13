```json
[
  {
    "op": "insert",
    "path": "Reason/variants",
    "hash": "3a4f34",
    "text": "OutsideHours(open: Time)"
  },
  {
    "op": "insert",
    "path": "book/params",
    "hash": "f7f5be",
    "text": "opensAt: Time"
  },
  {
    "op": "insert",
    "path": "book/body",
    "hash": "f7f5be",
    "after": 1,
    "text": "if (request.slot.start < opensAt) {\n  return Rejected(reason = OutsideHours(open = opensAt))\n}"
  },
  {
    "op": "insert",
    "path": "schedule/call:book/args",
    "hash": "bcd2a2",
    "text": "clinic.opensAt"
  },
  {
    "op": "insert",
    "path": "rebook/call:book/args",
    "hash": "7cfc5f",
    "text": "clinic.opensAt"
  },
  {
    "op": "insert",
    "path": "describe/arms",
    "hash": "53fe52",
    "text": "case OutsideHours(open) -> \"outside opening hours, opens at \" + str(open);"}
  },
  {
    "op": "insert",
    "path": "httpStatus/arms",
    "hash": "2b94c8",
    "text": "case OutsideHours(open) -> 422;"
  },
  {
    "op": "insert",
    "path": "auditLine/arms",
    "hash": "a3f17b",
    "text": "case OutsideHours(open) -> \"REJECT_HOURS\";"
  },
  {
    "op": "delete",
    "path": "legacyCheck",
    "hash": "2966d2"
  }
]
```
