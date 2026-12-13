"""Build the NOME-1 subject-check prompts and the true site sets.

Every variant of a check shows the same code and the same change request. Variants differ only
in how the requirement is linked to its code (none, comments, checked `enforces` links, a trace
report, or a type that holds the rule). Writes evidence/prompts/<check>/<variant>.md and
checks.json.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "evidence" / "prompts"

CHANGE = ("Change request: appointments now last at least 15 and at most 180 minutes. "
          "A too-short or too-long request is rejected as an invalid slot.")
TASK = ("List every declaration you must change to implement this change request, and no others. "
        "Answer with a line `TARGETS:` followed by one qualified name per line (Module.declaration). "
        "Write nothing else.")

HEADER = """module Booking

record Slot(start: Time, end: Time)
record Request(slot: Slot, patient: PatientId, note: String)
type BookResult = Booked(id: BookingId) | Rejected(reason: Reason)
"""

LEGACY = """fn legacyCheck(slot: Slot): Bool {
  let minutes: Int = minutesBetween(slot.start, slot.end)
  return slot.end > slot.start && minutes <= 240
}
"""

VALIDATE = """fn validate(request: Request): Bool {
  if (request.slot.end <= request.slot.start) {
    return false
  }
  let minutes: Int = minutesBetween(request.slot.start, request.slot.end)
  return minutes <= 240
}
"""

BOOK = """fn book(request: Request, existing: List<Booking>, id: BookingId): BookResult {
  if (!validate(request)) {
    return Rejected(reason = InvalidSlot)
  }
  for (b in existing) {
    if (overlaps(b.slot, request.slot)) {
      return Rejected(reason = Conflict(booking = b.id))
    }
  }
  log("booking " + str(id) + " for " + str(request.patient))
  return Booked(id = id)
}
"""

SCHEDULE = """fn schedule(clinic: Clinic, request: Request, existing: List<Booking>): BookResult {
  let id: BookingId = nextId(existing)
  return book(request, existing, id)
}
"""

REBOOK = """fn rebook(clinic: Clinic, old: Booking, slot: Slot, existing: List<Booking>): BookResult {
  let minutes: Int = minutesBetween(slot.start, slot.end)
  if (slot.end <= slot.start || minutes > 240) {
    return Rejected(reason = InvalidSlot)
  }
  let others: List<Booking> = without(existing, old.id)
  for (b in others) {
    if (overlaps(b.slot, slot)) {
      return Rejected(reason = Conflict(booking = b.id))
    }
  }
  log("rebooked " + str(old.id))
  return Booked(id = old.id)
}
"""


def reasons(invalid_text: str) -> str:
    return f"""module Reasons

type Reason = InvalidSlot | Conflict(booking: BookingId)

fn describe(r: Reason): String {{
  return switch (r) {{
    case InvalidSlot -> "{invalid_text}";
    case Conflict(b) -> "conflicts with booking " + str(b);
  }}
}}

fn httpStatus(r: Reason): Int {{
  return switch (r) {{
    case InvalidSlot -> 400;
    case Conflict(b) -> 409;
  }}
}}
"""


REQUIREMENT = 'requirement booking.duration = "Limits on how long an appointment lasts."\n'
REQUIREMENT_REPORTS = ('requirement booking.duration {\n'
                       '  text: "Limits on how long an appointment lasts."\n'
                       '  reports: Reasons.InvalidSlot\n'
                       '}\n')


def booking(prefix: str = "", tags: dict | None = None, legacy_tag: str = "") -> str:
    tags = tags or {}
    parts = [HEADER, prefix, legacy_tag + LEGACY, tags.get("validate", "") + VALIDATE, BOOK,
             SCHEDULE, tags.get("rebook", "") + REBOOK]
    return "\n".join(p for p in parts if p)


def program(booking_src: str, reasons_src: str) -> str:
    return f"File booking.nome:\n```\n{booking_src}```\n\nFile reasons.nome:\n```\n{reasons_src}```\n"


NOME = ("Nome is a small statically typed language. `fn` declares a function, `record` a record, "
        "`type A = B | C` a closed sum type, and `switch` must handle every case. "
        "A qualified name is Module.declaration, for example Booking.schedule.")

COMMENT = "// REQ booking.duration\n"
ENFORCES = "enforces booking.duration\n"
K_NOTE = ("A `requirement` declares a named rule. `enforces <requirement>` above a declaration links it to "
          "that rule; the compiler checks that the named requirement exists.")
K_REPORTS_NOTE = (K_NOTE + " `reports:` names the result variant the rule rejects with; the compiler "
                  "lists every declaration that builds or matches that variant.")
C_NOTE = "A `// REQ <name>` comment is a team convention that tags code with the rule it implements."
TRACE = """Trace report for test group booking.duration (requests of 239, 240 and 241 minutes through each
public entry point; executions diverge in):
  via Booking.schedule: Booking.validate
  via Booking.rebook:   Booking.rebook
"""
B_NOTE = ("The test runner records where executions of boundary-value tests diverge. Its report lists "
          "candidate declarations; it is generated from tests, not written by hand.")

T_BOOKING = HEADER + """record ValidSlot(slot: Slot)

""" + LEGACY + """
fn makeValidSlot(slot: Slot): Option<ValidSlot> {
  if (slot.end <= slot.start) {
    return None
  }
  let minutes: Int = minutesBetween(slot.start, slot.end)
  if (minutes > 240) {
    return None
  }
  return Some(ValidSlot(slot = slot))
}

fn validate(request: Request): Bool {
  return isSome(makeValidSlot(request.slot))
}

""" + BOOK + "\n" + SCHEDULE + """
fn rebook(clinic: Clinic, old: Booking, slot: Slot, existing: List<Booking>): BookResult {
  if (isNone(makeValidSlot(slot))) {
    return Rejected(reason = InvalidSlot)
  }
  let others: List<Booking> = without(existing, old.id)
  for (b in others) {
    if (overlaps(b.slot, slot)) {
      return Rejected(reason = Conflict(booking = b.id))
    }
  }
  log("rebooked " + str(old.id))
  return Booked(id = old.id)
}
"""
T_NOTE = "`ValidSlot` can only be built by `makeValidSlot`, which holds the slot rules."

KR_REPORT = """Compiler report for booking.duration (reports Reasons.InvalidSlot); declarations that build or match
InvalidSlot: Booking.book, Booking.rebook, Reasons.describe, Reasons.httpStatus
"""

NEUTRAL = "invalid slot"
HOURS = "an appointment must end after it starts and last at most 4 hours"
LIVE = ["Booking.validate", "Booking.rebook"]
DEAD = ["Booking.legacyCheck"]


def prompt(note: str, source: str, extra: str = "") -> str:
    parts = [NOME, note, source, extra, CHANGE, TASK]
    return "\n\n".join(p for p in parts if p) + "\n"


def build() -> dict:
    neutral = reasons(NEUTRAL)
    both = {"validate": None, "rebook": None}
    c1 = {
        "N": (prompt("", program(booking(), neutral)), LIVE),
        "C": (prompt(C_NOTE, program(booking(tags={k: COMMENT for k in both}), neutral)), LIVE),
        "K": (prompt(K_NOTE, program(booking(REQUIREMENT, {k: ENFORCES for k in both}), neutral)), LIVE),
        "Ki": (prompt(K_NOTE, program(booking(REQUIREMENT, {"validate": ENFORCES}), neutral)), LIVE),
        "B": (prompt(B_NOTE, program(booking(), neutral), TRACE), LIVE),
        "T": (prompt(T_NOTE, program(T_BOOKING, neutral)), ["Booking.makeValidSlot"]),
    }
    c2 = {
        "N": (prompt("", program(booking(), neutral)), LIVE),
        "Crot": (prompt(C_NOTE, program(booking(legacy_tag=COMMENT), neutral)), LIVE),
    }
    hours = reasons(HOURS)
    with_msg = LIVE + ["Reasons.describe"]
    c3 = {
        "N": (prompt("", program(booking(), hours)), with_msg),
        "K": (prompt(K_NOTE, program(booking(REQUIREMENT, {k: ENFORCES for k in both}), hours)), with_msg),
        "KR": (prompt(K_REPORTS_NOTE, program(booking(REQUIREMENT_REPORTS, {k: ENFORCES for k in both}), hours), KR_REPORT),
               with_msg),
    }
    checks = {}
    for cid, variants in {"c1": c1, "c2": c2, "c3": c3}.items():
        (OUT / cid).mkdir(parents=True, exist_ok=True)
        checks[cid] = {}
        for v, (text, true) in variants.items():
            (OUT / cid / f"{v}.md").write_text(text)
            checks[cid][v] = {"true": true, "dead": DEAD}
    (HERE / "checks.json").write_text(json.dumps(checks, indent=2))
    return checks


if __name__ == "__main__":
    for cid, vs in build().items():
        print(cid, {v: s["true"] for v, s in vs.items()})
