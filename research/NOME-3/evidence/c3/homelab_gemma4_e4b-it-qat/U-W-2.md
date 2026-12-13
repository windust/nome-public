module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, end: Int)
record Appointment(id: Int, client: Int, slot: Slot, status: Status, note: String)

fn moveTo(a: Appointment, t: Int): Appointment {
  let length: Int = a.slot.end - a.slot.start
  let newSlot: Slot = Slot(date = a.slot.date, start = t, end = t + length)
  return a.with(slot = newSlot, status = Rescheduled)
}
