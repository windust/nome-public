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

File reasons.nome:
```
  1| module Reasons
  2| 
  3| type Reason = InvalidSlot | Conflict(booking: BookingId) | TooLong(minutes: Int) | Closed | NoRoom | NoStaff(role: Role) | Duplicate(booking: BookingId) | PatientBlocked | Holiday(name: String) | TooSoon(hours: Int) | TooLate(days: Int) | Maintenance
  4| 
  5| fn describe(r: Reason): String {
  6|   return switch (r) {
  7|     case InvalidSlot -> "invalidslot";
  8|     case Conflict(x) -> "conflict" + " " + str(x);
  9|     case TooLong(x) -> "tooLong" + " " + str(x);
 10|     case Closed -> "closed";
 11|     case NoRoom -> "noroom";
 12|     case NoStaff(x) -> "noStaff" + " " + str(x);
 13|     case Duplicate(x) -> "duplicate" + " " + str(x);
 14|     case PatientBlocked -> "patientblocked";
 15|     case Holiday(x) -> "holiday" + " " + str(x);
 16|     case TooSoon(x) -> "tooSoon" + " " + str(x);
 17|     case TooLate(x) -> "tooLate" + " " + str(x);
 18|     case Maintenance -> "maintenance";
 19|   }
 20| }
```

Declarations (name, file, hash):
- Reason  reasons.nome  37329c
- describe  reasons.nome  b9ff6d
    statement 1: return switch (r) { ...

Task: make this change as one batch of edits.
1. Add the variant `OutsideHours(open: Time)` at the end of `type Reason`.
2. Add one arm to the switch in `describe`:
     case OutsideHours(open) -> "outside opening hours, opens at " + str(open);
   Do not add a default arm.
Change nothing else.

Reply with only the JSON array of edits for this change, in the format above.