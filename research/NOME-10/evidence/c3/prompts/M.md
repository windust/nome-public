You are editing code in Nome, a new statically typed JVM language with immutable records and sum types.
In this code style a sum-type value is consumed with `match r { Case(x) => expr, ... }`. The match must list every
case; there is no default arm, and the compiler rejects a match that misses a case.

Current file:

```
module Reasons

type Reason = InvalidSlot | Conflict(booking: BookingId)

fn describe(r: Reason): String {
  return match r {
    InvalidSlot => "slot end must be after its start",
    Conflict(b) => "conflicts with booking " + str(b),
  }
}

fn httpStatus(r: Reason): Int {
  return match r {
    InvalidSlot => 400,
    Conflict(b) => 409,
  }
}

fn auditLine(r: Reason): String {
  return match r {
    Conflict(b) => "REJECT_CONFLICT " + str(b),
    InvalidSlot => "REJECT_INVALID",
  }
}
```

Task: add a new case to Reason:

  OutsideHours(open: Time)     -- the clinic opens at `open`

and update the whole file so every function handles it:
  - describe: "outside opening hours, opens at " + str(r.open)
  - httpStatus: 422
  - auditLine: "REJECT_HOURS"
Existing cases must keep their current behavior. Reply with the complete updated file and nothing else.
