# c3: tool runs on the Java fixture (orchestrator, 2026-12-13, OpenRewrite 8.90.4 on JDK 21)

## 1. OpenRewrite ChangeMethodName, full sources (check/rename.yml)
```
diff --git a/main/java/office/AppointmentService.java b/main/java/office/AppointmentService.java
index 62b0062..179e8b3 100644
--- a/main/java/office/AppointmentService.java
+++ b/main/java/office/AppointmentService.java
@@ -9,10 +9,10 @@ nome11.RenameFiveArgBook
 
     // Default length: 50 minutes. Callers that know the length use book(..., minutes).
     public long book(long practiceId, long clientId, LocalDate date, LocalTime start) {
-        return book(practiceId, clientId, date, start, 50);
+        return bookWithLength(practiceId, clientId, date, start, 50);
     }
 
-    public long book(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes) {
+    public long bookWithLength(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes) {
         System.out.println("book(" + practiceId + ", " + clientId + ") for " + minutes + " min");
         return nextId++;
     }

diff --git a/main/java/office/BookingFormController.java b/main/java/office/BookingFormController.java
index da4c7b9..d96ee20 100644
--- a/main/java/office/BookingFormController.java
+++ b/main/java/office/BookingFormController.java
@@ -19,6 +19,6 @@ nome11.RenameFiveArgBook
         if (minutes == 0) {
             return appointments.book(practiceId, clientId, date, start);
         }
-        return appointments.book(practiceId, clientId, date, start, minutes);
+        return appointments.bookWithLength(practiceId, clientId, date, start, minutes);
     }
 }

diff --git a/main/java/office/RescheduleJob.java b/main/java/office/RescheduleJob.java
index f930077..11e8af5 100644
--- a/main/java/office/RescheduleJob.java
+++ b/main/java/office/RescheduleJob.java
@@ -6,6 +6,6 @@ nome11.RenameFiveArgBook
 public class RescheduleJob {
     public long rebook(AppointmentService s, long practiceId, long clientId, LocalDate day) {
         // Intake sessions run long: book(practice, client, day, 9:00, 90)
-        return s.book(practiceId, clientId, day, LocalTime.of(9, 0), 90);
+        return s.bookWithLength(practiceId, clientId, day, LocalTime.of(9, 0), 90);
     }
 }

diff --git a/test/java/office/AppointmentServiceTest.java b/test/java/office/AppointmentServiceTest.java
index b6cc87a..ff2dcc6 100644
--- a/test/java/office/AppointmentServiceTest.java
+++ b/test/java/office/AppointmentServiceTest.java
@@ -8,7 +8,7 @@ nome11.RenameFiveArgBook
         AppointmentService s = new AppointmentService();
         LocalDate d = LocalDate.of(2026, 12, 14);
         long a = s.book(1, 2, d, LocalTime.of(10, 0));
-        long b = s.book(1, 3, d, LocalTime.of(11, 0), 30);
+        long b = s.bookWithLength(1, 3, d, LocalTime.of(11, 0), 30);
         long w = new WaitlistService().book(4, d);
         if (a != 1 || b != 2 || w != 4014) throw new AssertionError(a + " " + b + " " + w);
         System.out.println("ok");

CHANGED FILES: 4
```

## 2. Same recipe, second run on its own output
```
CHANGED FILES: 0
```

## 3. Same recipe with AppointmentService.java left out of the parsed sources (missing type information)
```
CHANGED FILES: 0
```

## 4. Fragment edit: replace every `book(` with `bookWithLength(` (sed)
```diff
diff -ru fixture/src/main/java/office/AppointmentService.java frag/main/java/office/AppointmentService.java
--- fixture/src/main/java/office/AppointmentService.java	2026-12-13 09:00:04.121960540 -0800
+++ frag/main/java/office/AppointmentService.java	2026-12-13 09:03:07.486064444 -0800
@@ -7,13 +7,13 @@
 public class AppointmentService {
     private long nextId = 1;
 
-    // Default length: 50 minutes. Callers that know the length use book(..., minutes).
-    public long book(long practiceId, long clientId, LocalDate date, LocalTime start) {
-        return book(practiceId, clientId, date, start, 50);
+    // Default length: 50 minutes. Callers that know the length use bookWithLength(..., minutes).
+    public long bookWithLength(long practiceId, long clientId, LocalDate date, LocalTime start) {
+        return bookWithLength(practiceId, clientId, date, start, 50);
     }
 
-    public long book(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes) {
-        System.out.println("book(" + practiceId + ", " + clientId + ") for " + minutes + " min");
+    public long bookWithLength(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes) {
+        System.out.println("bookWithLength(" + practiceId + ", " + clientId + ") for " + minutes + " min");
         return nextId++;
     }
 }
diff -ru fixture/src/main/java/office/BookingFormController.java frag/main/java/office/BookingFormController.java
--- fixture/src/main/java/office/BookingFormController.java	2026-12-13 09:00:04.125960383 -0800
+++ frag/main/java/office/BookingFormController.java	2026-12-13 09:03:07.486064444 -0800
@@ -14,11 +14,11 @@
 
     public long submit(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes, boolean full) {
         if (full) {
-            return waitlist.book(clientId, date);
+            return waitlist.bookWithLength(clientId, date);
         }
         if (minutes == 0) {
-            return appointments.book(practiceId, clientId, date, start);
+            return appointments.bookWithLength(practiceId, clientId, date, start);
         }
-        return appointments.book(practiceId, clientId, date, start, minutes);
+        return appointments.bookWithLength(practiceId, clientId, date, start, minutes);
     }
 }
diff -ru fixture/src/main/java/office/RescheduleJob.java frag/main/java/office/RescheduleJob.java
--- fixture/src/main/java/office/RescheduleJob.java	2026-12-13 09:00:04.125960383 -0800
+++ frag/main/java/office/RescheduleJob.java	2026-12-13 09:03:07.486064444 -0800
@@ -5,7 +5,7 @@
 
 public class RescheduleJob {
     public long rebook(AppointmentService s, long practiceId, long clientId, LocalDate day) {
-        // Intake sessions run long: book(practice, client, day, 9:00, 90)
-        return s.book(practiceId, clientId, day, LocalTime.of(9, 0), 90);
+        // Intake sessions run long: bookWithLength(practice, client, day, 9:00, 90)
+        return s.bookWithLength(practiceId, clientId, day, LocalTime.of(9, 0), 90);
     }
 }
diff -ru fixture/src/main/java/office/WaitlistService.java frag/main/java/office/WaitlistService.java
--- fixture/src/main/java/office/WaitlistService.java	2026-12-13 09:00:04.121960540 -0800
+++ frag/main/java/office/WaitlistService.java	2026-12-13 09:03:07.486064444 -0800
@@ -4,7 +4,7 @@
 
 /** Puts clients on a waitlist. Same method name as AppointmentService, another type. */
 public class WaitlistService {
-    public long book(long clientId, LocalDate date) {
+    public long bookWithLength(long clientId, LocalDate date) {
         return clientId * 1000 + date.getDayOfMonth();
     }
 }
diff -ru fixture/src/test/java/office/AppointmentServiceTest.java frag/test/java/office/AppointmentServiceTest.java
--- fixture/src/test/java/office/AppointmentServiceTest.java	2026-12-13 09:00:04.125960383 -0800
+++ frag/test/java/office/AppointmentServiceTest.java	2026-12-13 09:03:07.486064444 -0800
@@ -7,9 +7,9 @@
     public static void main(String[] args) {
         AppointmentService s = new AppointmentService();
         LocalDate d = LocalDate.of(2026, 12, 14);
-        long a = s.book(1, 2, d, LocalTime.of(10, 0));
-        long b = s.book(1, 3, d, LocalTime.of(11, 0), 30);
-        long w = new WaitlistService().book(4, d);
+        long a = s.bookWithLength(1, 2, d, LocalTime.of(10, 0));
+        long b = s.bookWithLength(1, 3, d, LocalTime.of(11, 0), 30);
+        long w = new WaitlistService().bookWithLength(4, d);
         if (a != 1 || b != 2 || w != 4014) throw new AssertionError(a + " " + b + " " + w);
         System.out.println("ok");
     }
```

javac and the fixture test after edit 4:
```
bookWithLength(1, 2) for 50 min
bookWithLength(1, 3) for 30 min
ok
```

## 5. Fragment edit by arity: rename `book(` calls and declarations with exactly 5 arguments (perl regex)
```diff
diff -ru fixture/src/main/java/office/AppointmentService.java frag2/main/java/office/AppointmentService.java
--- fixture/src/main/java/office/AppointmentService.java	2026-12-13 09:00:04.121960540 -0800
+++ frag2/main/java/office/AppointmentService.java	2026-12-13 09:03:07.966020199 -0800
@@ -9,10 +9,10 @@
 
     // Default length: 50 minutes. Callers that know the length use book(..., minutes).
     public long book(long practiceId, long clientId, LocalDate date, LocalTime start) {
-        return book(practiceId, clientId, date, start, 50);
+        return bookWithLength(practiceId, clientId, date, start, 50);
     }
 
-    public long book(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes) {
+    public long bookWithLength(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes) {
         System.out.println("book(" + practiceId + ", " + clientId + ") for " + minutes + " min");
         return nextId++;
     }
diff -ru fixture/src/main/java/office/BookingFormController.java frag2/main/java/office/BookingFormController.java
--- fixture/src/main/java/office/BookingFormController.java	2026-12-13 09:00:04.125960383 -0800
+++ frag2/main/java/office/BookingFormController.java	2026-12-13 09:03:07.966020199 -0800
@@ -19,6 +19,6 @@
         if (minutes == 0) {
             return appointments.book(practiceId, clientId, date, start);
         }
-        return appointments.book(practiceId, clientId, date, start, minutes);
+        return appointments.bookWithLength(practiceId, clientId, date, start, minutes);
     }
 }
diff -ru fixture/src/main/java/office/RescheduleJob.java frag2/main/java/office/RescheduleJob.java
--- fixture/src/main/java/office/RescheduleJob.java	2026-12-13 09:00:04.125960383 -0800
+++ frag2/main/java/office/RescheduleJob.java	2026-12-13 09:03:07.966020199 -0800
@@ -5,7 +5,7 @@
 
 public class RescheduleJob {
     public long rebook(AppointmentService s, long practiceId, long clientId, LocalDate day) {
-        // Intake sessions run long: book(practice, client, day, 9:00, 90)
-        return s.book(practiceId, clientId, day, LocalTime.of(9, 0), 90);
+        // Intake sessions run long: bookWithLength(practice, client, day, 9:00, 90)
+        return s.bookWithLength(practiceId, clientId, day, LocalTime.of(9, 0), 90);
     }
 }
diff -ru fixture/src/test/java/office/AppointmentServiceTest.java frag2/test/java/office/AppointmentServiceTest.java
--- fixture/src/test/java/office/AppointmentServiceTest.java	2026-12-13 09:00:04.125960383 -0800
+++ frag2/test/java/office/AppointmentServiceTest.java	2026-12-13 09:03:07.966020199 -0800
@@ -8,7 +8,7 @@
         AppointmentService s = new AppointmentService();
         LocalDate d = LocalDate.of(2026, 12, 14);
         long a = s.book(1, 2, d, LocalTime.of(10, 0));
-        long b = s.book(1, 3, d, LocalTime.of(11, 0), 30);
+        long b = s.bookWithLength(1, 3, d, LocalTime.of(11, 0), 30);
         long w = new WaitlistService().book(4, d);
         if (a != 1 || b != 2 || w != 4014) throw new AssertionError(a + " " + b + " " + w);
         System.out.println("ok");
```
