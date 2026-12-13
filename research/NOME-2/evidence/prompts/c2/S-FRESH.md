You are editing code in Nome, a statically typed JVM language with records and sum types.

Edit format:
Edits address whole top-level declarations by name. Operations:
- {"op": "replace", "symbol": NAME, "hash": H, "text": NEW}: replace the whole declaration NAME
  (from its first line to its closing brace) with NEW, which must be the complete new declaration.
- {"op": "delete", "symbol": NAME, "hash": H}: delete the declaration.
H is the declaration's hash from the table. Edit each declaration at most once.

Example file:
```
  1| module Clinic
  2| 
  3| type Day = Weekday | Weekend
  4| 
  5| fn label(d: Day): String {
  6|   return switch (d) {
  7|     case Weekday -> "weekday";
  8|     case Weekend -> "weekend";
  9|   }
 10| }
 11| 
 12| fn oldLabel(d: Day): String {
 13|   return "day"
 14| }
 15| 
 16| fn isOpen(clinic: Clinic, d: Day): Bool {
 17|   return clinic.open
 18| }
```
Declarations (name, file, hash):
- Day  clinic.nome  2d751f
- label  clinic.nome  5e2884
- oldLabel  clinic.nome  dd8b63
- isOpen  clinic.nome  59b36d

Example change: add the variant `Holiday` to `Day`; give `label` the arm
`case Holiday -> "holiday";`; delete `oldLabel`.
Example reply:
```json
[
 {
  "op": "replace",
  "symbol": "Day",
  "hash": "2d751f",
  "text": "type Day = Weekday | Weekend | Holiday"
 },
 {
  "op": "replace",
  "symbol": "label",
  "hash": "5e2884",
  "text": "fn label(d: Day): String {\n  return switch (d) {\n    case Weekday -> \"weekday\";\n    case Weekend -> \"weekend\";\n    case Holiday -> \"holiday\";\n  }\n}"
 },
 {
  "op": "delete",
  "symbol": "oldLabel",
  "hash": "dd8b63"
 }
]
```

Now the real files.

File booking.nome:
```
  1| module Booking
  2| 
  3| record Slot(start: Time, end: Time)
  4| record Request(slot: Slot, patient: PatientId, note: String)
  5| type BookResult = Booked(id: BookingId) | Rejected(reason: Reason)
  6| 
  7| fn legacyCheck(slot: Slot): Bool {
  8|   return slot.end > slot.start
  9| }
 10| 
 11| fn book(request: Request, existing: List<Booking>, id: BookingId): BookResult {
 12|   if (request.slot.end <= request.slot.start) {
 13|     return Rejected(reason = InvalidSlot)
 14|   }
 15|   let minutes: Int = minutesBetween(request.slot.start, request.slot.end)
 16|   if (minutes > 240) {
 17|     return Rejected(reason = InvalidSlot)
 18|   }
 19|   for (b in existing) {
 20|     if (overlaps(b.slot, request.slot)) {
 21|       return Rejected(reason = Conflict(booking = b.id))
 22|     }
 23|   }
 24|   let note: String = trim(request.note)
 25|   log("booking " + str(id) + " for " + str(request.patient) + ": " + note)
 26|   return Booked(id = id)
 27| }
 28| 
 29| fn schedule(clinic: Clinic, request: Request, existing: List<Booking>): BookResult {
 30|   let id: BookingId = nextId(existing)
 31|   return book(request, existing, id)
 32| }
 33| 
 34| fn rebook(clinic: Clinic, old: Booking, slot: Slot, existing: List<Booking>): BookResult {
 35|   let request: Request = Request(slot = slot, patient = old.patient, note = "rebooked")
 36|   let others: List<Booking> = without(existing, old.id)
 37|   return book(request, others, old.id)
 38| }
```

File reasons.nome:
```
  1| module Reasons
  2| 
  3| type Reason = InvalidSlot | Conflict(booking: BookingId)
  4| 
  5| fn describe(r: Reason): String {
  6|   return switch (r) {
  7|     case InvalidSlot -> "slot end must be after its start";
  8|     case Conflict(b) -> "conflicts with booking " + str(b);
  9|   }
 10| }
 11| 
 12| fn httpStatus(r: Reason): Int {
 13|   return switch (r) {
 14|     case InvalidSlot -> 400;
 15|     case Conflict(b) -> 409;
 16|   }
 17| }
 18| 
 19| fn auditLine(r: Reason): String {
 20|   return switch (r) {
 21|     case Conflict(b) -> "REJECT_CONFLICT " + str(b);
 22|     case InvalidSlot -> "REJECT_INVALID";
 23|   }
 24| }
```

Declarations (name, file, hash):
- Slot  booking.nome  5fb821
- Request  booking.nome  ef1c16
- BookResult  booking.nome  b08483
- legacyCheck  booking.nome  2966d2
- book  booking.nome  37b116
- schedule  booking.nome  bcd2a2
- rebook  booking.nome  7cfc5f
- Reason  reasons.nome  3a4f34
- describe  reasons.nome  53fe52
- httpStatus  reasons.nome  2b94c8
- auditLine  reasons.nome  a3f17b

Task: make this change as one batch of edits.
1. Add the variant `OutsideHours(open: Time)` at the end of `type Reason`.
2. `book` gets a new last parameter `opensAt: Time`. Immediately after its first `if` block (the
   InvalidSlot check, booking.nome lines 12-14), add this check:
     if (request.slot.start < opensAt) {
       return Rejected(reason = OutsideHours(open = opensAt))
     }
   The callers of `book` are `schedule` and `rebook`. Each passes `clinic.opensAt` as the new
   last argument.
3. The consumers of `Reason` are `describe`, `httpStatus` and `auditLine`. Add one arm to each switch:
     describe:   case OutsideHours(open) -> "outside opening hours, opens at " + str(open);
     httpStatus: case OutsideHours(open) -> 422;
     auditLine:  case OutsideHours(open) -> "REJECT_HOURS";
   Do not add a default arm.
4. Delete the unused function `legacyCheck`.
Change nothing else.

You sent this batch:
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
  "hash": "37b116",
  "text": "fn book(request: Request, existing: List<Booking>, id: BookingId, opensAt: Time): BookResult {\n  if (request.slot.end <= request.slot.start) {\n    return Rejected(reason = InvalidSlot)\n  }\n  if (request.slot.start < opensAt) {\n    return Rejected(reason = OutsideHours(open = opensAt))\n  }\n  let minutes: Int = minutesBetween(request.slot.start, request.slot.end)\n  if (minutes > 240) {\n    return Rejected(reason = InvalidSlot)\n  }\n  for (b in existing) {\n    if (overlaps(b.slot, request.slot)) {\n      return Rejected(reason = Conflict(booking = b.id))\n    }\n  }\n  let note: String = trim(request.note)\n  log(\"booking \" + str(id) + \" for \" + str(request.patient) + \": \" + note)\n  return Booked(id = id)\n}"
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
The tool replied:
REJECTED, nothing was written. STALE book: your hash 37b116 is out of date; another edit changed book after you read it. Current hash: f7f5be.
Current text of book:
```
fn book(request: Request, existing: List<Booking>, id: BookingId): BookResult {
  if (request.slot.end <= request.slot.start) {
    return Rejected(reason = InvalidSlot)
  }
  let minutes: Int = minutesBetween(request.slot.start, request.slot.end)
  if (minutes > 240) {
    return Rejected(reason = InvalidSlot)
  }
  for (b in existing) {
    if (overlaps(b.slot, request.slot)) {
      return Rejected(reason = Conflict(booking = b.id))
    }
  }
  let note: String = trim(request.note)
  audit(id, request.patient)
  log("booking " + str(id) + " for " + str(request.patient) + ": " + note)
  return Booked(id = id)
}
```

Reply with only the corrected JSON array of edits for the whole change.