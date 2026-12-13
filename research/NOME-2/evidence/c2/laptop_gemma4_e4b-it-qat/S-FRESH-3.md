```json
[
  {
    "op": "replace",
    "symbol": "Reason",
    "hash": "3a4f34",
    "text": "type Reason = InvalidSlot | Conflict(booking: BookingId) | OutsideHours(open: Time)"
  },
  {
    "op": "replace",
    "symbol": "book",
    "hash": "f7f5be",
    "text": "fn book(request: Request, existing: List<Booking>, id: BookingId, opensAt: Time): BookResult {\n  if (request.slot.end <= request.slot.start) {\n    return Rejected(reason = InvalidSlot)\n  }\n  if (request.slot.start < opensAt) {\n    return Rejected(reason = OutsideHours(open = opensAt))\n  }\n  let minutes: Int = minutesBetween(request.slot.start, request.slot.end)\n  if (minutes > 240) {\n    return Rejected(reason = InvalidSlot)\n  }\n  for (b in existing) {\n    if (overlaps(b.slot, request.slot)) {\n      return Rejected(reason = Conflict(booking = b.id))\n    }\n  }\n  let note: String = trim(request.note)\n  audit(id, request.patient)\n  log(\"booking \" + str(id) + \" for \" + str(request.patient) + \": \" + note)\n  return Booked(id = id)\n}"
  },
  {
    "op": "replace",
    "symbol": "schedule",
    "hash": "bcd2a2",
    "text": "fn schedule(clinic: Clinic, request: Request, existing: List<Booking>): BookResult {\n  let id: BookingId = nextId(existing)\n  return book(request, existing, id, clinic.opensAt)\n}"
  },
  {
    "op": "replace",
    "symbol": "rebook",
    "hash": "7cfc5f",
    "text": "fn rebook(clinic: Clinic, old: Booking, slot: Slot, existing: List<Booking>): BookResult {\n  let request: Request = Request(slot = slot, patient = old.patient, note = \"rebooked\")\n  let others: List<Booking> = without(existing, old.id)\n  return book(request, others, old.id, clinic.opensAt)\n}"
  },
  {
    "op": "replace",
    "symbol": "describe",
    "hash": "53fe52",
    "text": "fn describe(r: Reason): String {\n  return switch (r) {\n    case InvalidSlot -> \"slot end must be after its start\";\n    case Conflict(b) -> \"conflicts with booking \" + str(b);\n    case OutsideHours(open) -> \"outside opening hours, opens at \" + str(open);\n  }\n}"
  },
  {
    "op": "replace",
    "symbol": "httpStatus",
    "hash": "2b94c8",
    "text": "fn httpStatus(r: Reason): Int {\n  return switch (r) {\n    case InvalidSlot -> 400;\n    case Conflict(b) -> 409;\n    case OutsideHours(open) -> 422;\n  }\n}"
  },
  {
    "op": "replace",
    "symbol": "auditLine",
    "hash": "a3f17b",
    "text": "fn auditLine(r: Reason): String {\n  return switch (r) {\n    case Conflict(b) -> \"REJECT_CONFLICT \" + str(b);\n    case InvalidSlot -> \"REJECT_INVALID\";\n    case OutsideHours(open) -> \"REJECT_HOURS\";\n  }\n}"
  },
  {
    "op": "delete",
    "symbol": "legacyCheck",
    "hash": "2966d2"
  }
]
```
