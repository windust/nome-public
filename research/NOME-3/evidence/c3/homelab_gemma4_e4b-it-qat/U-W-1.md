```nome
module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, end: Int)
record Appointment(id: Int, client: Int, slot: Slot, status: Status, note: String)

fn moveTo(a: Appointment, t: Int): Appointment {
  let length = a.slot.end - a.slot.start
  let newSlot = a.slot.with(start = t, end = t + length)
  return Appointment(id = a.id, client = a.client, slot = newSlot, status = Rescheduled, note = a.note)
}
```
