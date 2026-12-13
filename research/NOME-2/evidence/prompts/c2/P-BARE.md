You are editing code in Nome, a statically typed JVM language with records and sum types.

Edit format:
Edits insert Nome source at a node path. Paths:
- "<Type>/variants": append a variant to a sum type.
- "<fn>/params": append a parameter to a function.
- "<fn>/body" with "after": K: insert statements after top-level statement K of the body
  (0 = at the start of the body). The statements of each body are numbered in the table below.
- "<fn>/call:<callee>/args": append an argument to the call of <callee> inside <fn>.
- "<fn>/arms": add an arm to the switch inside <fn>.
Operations:
- {"op": "insert", "path": P, "hash": H, "text": NOME_SOURCE} (plus "after" for a body path).
- {"op": "delete", "path": NAME, "hash": H}: delete the declaration NAME.
H is the hash of the declaration named first in the path.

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
    statement 1: return switch (d) { ...
- oldLabel  clinic.nome  dd8b63
    statement 1: return "day"
- isOpen  clinic.nome  59b36d
    statement 1: return clinic.open

Example change: add the variant `Holiday` to `Day`; give `label` the arm
`case Holiday -> "holiday";`; delete `oldLabel`.
Example reply:
```json
[
 {
  "op": "insert",
  "path": "Day/variants",
  "hash": "2d751f",
  "text": "Holiday"
 },
 {
  "op": "insert",
  "path": "label/arms",
  "hash": "5e2884",
  "text": "case Holiday -> \"holiday\";"
 },
 {
  "op": "delete",
  "path": "oldLabel",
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
    statement 1: return slot.end > slot.start
- book  booking.nome  37b116
    statement 1: if (request.slot.end <= request.slot.start) { ...
    statement 2: let minutes: Int = minutesBetween(request.slot.start, request.slot.end)
    statement 3: if (minutes > 240) { ...
    statement 4: for (b in existing) { ...
    statement 5: let note: String = trim(request.note)
    statement 6: log("booking " + str(id) + " for " + str(request.patient) + ": " + note)
    statement 7: return Booked(id = id)
- schedule  booking.nome  bcd2a2
    statement 1: let id: BookingId = nextId(existing)
    statement 2: return book(request, existing, id)
- rebook  booking.nome  7cfc5f
    statement 1: let request: Request = Request(slot = slot, patient = old.patient, note = "rebooked")
    statement 2: let others: List<Booking> = without(existing, old.id)
    statement 3: return book(request, others, old.id)
- Reason  reasons.nome  3a4f34
- describe  reasons.nome  53fe52
    statement 1: return switch (r) { ...
- httpStatus  reasons.nome  2b94c8
    statement 1: return switch (r) { ...
- auditLine  reasons.nome  a3f17b
    statement 1: return switch (r) { ...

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
  "op": "insert",
  "path": "Reason/variants",
  "hash": "3a4f34",
  "text": "OutsideHours(open: Time)"
 },
 {
  "op": "insert",
  "path": "book/params",
  "hash": "37b116",
  "text": "opensAt: Time"
 },
 {
  "op": "insert",
  "path": "book/body",
  "hash": "37b116",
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
  "text": "case OutsideHours(open) -> \"outside opening hours, opens at \" + str(open);"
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
The tool replied:
REJECTED, nothing was written. STALE book: your hash 37b116 is out of date; another edit changed book after you read it. Current hash: f7f5be.

Reply with only the corrected JSON array of edits for the whole change.