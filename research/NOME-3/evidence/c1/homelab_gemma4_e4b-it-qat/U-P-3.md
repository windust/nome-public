module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, minutes: Int)
record Schedule(slot: Slot, room: String)
record Appointment(id: Int, client: Int, schedule: Schedule, status: Status, note: String)

fn moveToMatch(a: Appointment, b: Appointment): Appointment {
  let new_slot = a.schedule.slot.with(start = b.schedule.slot.start)
  return a.with(schedule = a.schedule.with(slot = new_slot), status = Rescheduled)
}
