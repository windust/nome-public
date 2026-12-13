```nome
module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, minutes: Int)
record Schedule(slot: Slot, room: String)
record Appointment(id: Int, client: Int, schedule: Schedule, status: Status, note: String)

fn moveToMatch(a: Appointment, b: Appointment): Appointment {
  return a.with(schedule = a.schedule.with(slot = a.schedule.slot.with(start = b.schedule.slot.start)), status = Rescheduled)
}
```
