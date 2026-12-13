You are editing code in Nome, a new statically typed JVM language with immutable records and sum types.
In this code style a sum-type value is tested with `if (r is Case) { ... }`; inside that branch r's fields are readable.
Chains end in a final `else`.

Current file:

```
module Reasons

type Reason = InvalidSlot | Conflict(booking: BookingId)

fn describe(r: Reason): String {
  if (r is InvalidSlot) { return "slot end must be after its start" }
  else { return "conflicts with booking " + str(r.booking) }
}

fn httpStatus(r: Reason): Int {
  if (r is InvalidSlot) { return 400 }
  else { return 409 }
}

fn auditLine(r: Reason): String {
  if (r is Conflict) { return "REJECT_CONFLICT " + str(r.booking) }
  else { return "REJECT_INVALID" }
}
```

Task: add a new case to Reason:

  OutsideHours(open: Time)     -- the clinic opens at `open`

and update the whole file so every function handles it:
  - describe: "outside opening hours, opens at " + str(r.open)
  - httpStatus: 422
  - auditLine: "REJECT_HOURS"
Existing cases must keep their current behavior. Reply with the complete updated file and nothing else.
