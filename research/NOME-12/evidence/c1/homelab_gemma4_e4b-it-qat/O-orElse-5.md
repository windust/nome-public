module Clients

record Client(id: Int, firstName: String, email: Option<String>)

fn contactLine(c: Client): String {
  return match (c.email) {
    Some(e) => c.firstName + " <" + e + ">"
    None => c.firstName
  }
}

fn isAdmin(c: Client): Bool {
  return match (c.email) {
    Some(e) => e == "admin@office.example"
    None => false
  }
}

fn notify(c: Client, msg: String): String {
  return match (c.email) {
    Some(e) => sendTo(e, msg)
    None => "cannot notify: no email address"
  }
}

fn sendTo(address: String, msg: String): String {
  return "to " + address + ": " + msg
}
