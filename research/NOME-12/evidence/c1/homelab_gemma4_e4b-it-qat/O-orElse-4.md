module Clients

record Client(id: Int, firstName: String, email: Option<String>)

fn contactLine(c: Client): String {
  return match (c.email) {
    None => c.firstName,
    Some(e) => c.firstName + " <" + e + ">"
  }
}

fn isAdmin(c: Client): Bool {
  return match (c.email) {
    None => false,
    Some(e) => e == "admin@office.example"
  }
}

fn notify(c: Client, msg: String): String {
  return match (c.email) {
    None => "Error: Client cannot be notified because no email address is available.",
    Some(e) => sendTo(e, msg)
  }
}

fn sendTo(address: String, msg: String): String {
  return "to " + address + ": " + msg
}
```
