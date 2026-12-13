module Clients

record Client(id: Int, firstName: String, email: Option<String>)

fn contactLine(c: Client): String {
  return c.firstName + " <" + (match (c.email) {
    None => "N/A",
    Some(e) => e
  }) + ">"
}

fn isAdmin(c: Client): Bool {
  return match (c.email) {
    None => false,
    Some(e) => e == "admin@office.example"
  }
}

fn notify(c: Client, msg: String): String {
  return match (c.email) {
    None => "Notification failed: No email address provided",
    Some(e) => sendTo(e, msg)
  }
}

fn sendTo(address: String, msg: String): String {
  return "to " + address + ": " + msg
}
