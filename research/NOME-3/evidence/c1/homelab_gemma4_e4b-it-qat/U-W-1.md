module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, minutes: Int)
record Schedule(slot: Slot, room: String)
record Appointment(id: Int, client: Int, schedule: Schedule, status: Status, note: String)

fn moveToMatch(a: Appointment, b: Appointment): Appointment {
  let newSlot: Slot = a.schedule.slot.with(start = b.schedule.slot.start)
  let newSchedule: Schedule = a.schedule.with(slot = newSlot)
  return a.with(schedule = newSchedule, status = Rescheduled)
}
