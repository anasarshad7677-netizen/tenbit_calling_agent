# Tenbitflow Activity & Approvals Architecture

## Approvals Centre
* **Actions & Controls:** Change Company
* **Query Filters:** Select field, operator, and value; add or remove filter rows, then run query
* **Dynamic Table:** Updates on the same page with columns:
  * Employee
  * Approval Type
  * Reason / Notes
  * Submitted
  * Status
  * Actions
* **Row / Action Decision Flow:**
  * **Cross:** Rejected
  * **Go to Page Arrow:** Navigates to the respective page according to the table row
* **Category Cards (Click to filter/view; only the 3rd column changes, others remain consistent):**
  * **Total Pending:** Request Details
  * **Tasks:** Tasks & Project Details
  * **Attendance:** Punch Adjustment
  * **Leaves:** Leave & Duration
  * **Idle Time:** Idle Session & Duration
  * **Requests:** Request Details
  * **Transfers:** Project Relocation
  * **Clearances:** Clearance Details

## Task Approval Page
* **Navigation & Views:** Task List, Go to Manage Task
* **Overview Tiles:** Pending Requests, Requesting Staff, Initiatives Involves, Selected for Bulk
* **Search & Filter:** Search Bar (Project & all staff drop-down)

## Attendance Approvals
* **Approval Workflow Configuration Button (Opens Modal -> Sections in Modal):**
  * Leave Approval Chain Review
  * Sections Displaying Levels -> Final Approver Level (Select Approver)
  * Add Approval Level Button
  * Save Approval Level Button
* **Clickable Tiles (In-Page):** Pending Review, Approve Requests, Rejected Requests, All Requests
* **Search:** Search Bar
* **Request Button (Opens Modal):**
  * **Fields:** Employee, Attendance Date, Request Status, Check-In Date and Time, Reason / Justification
  * **Actions:** Submit for Approval Button, Cancel Button

## Attendance Approval Table
* **Table Attributes:** Date, Employee, Requested Punch, Status, Reason/Justification, Requested By, Approval State, Action

## Leave Approvals
* **Filter Cards:** Pending Approvals, Approve Leaves, Rejected Requests, All Applications
* **Search:** Search Filters
* **Leave Approval Table Attributes:**
  * Employee, Department, Leave Type, Duration & Date, Reason, Status
  * **Actions:**
    * **View (Opens Modal):** Approval level, duration, date, purpose/reason, print button
    * **Approve**
    * **Rejected**

## Idle Approvals
* **Header Actions:** Export CSV, Refresh (header refresh button)
* **Filter Cards (In-Page):** Pending Review, Approve Sessions, Rejected Sessions, Total Sessions
* **Search:** Search Filters
* **Table:** Idle Approval Table

## Clearance Approvals
* **Filter Tiles (In-Page):** Pending Sign-off, Completed Clearances, Rejected Clearances, Total Clearances
* **Search:** Search Bar
* **Clearances Approval Table Attributes:** Employee, Department, Project / Location, Reason for Leaving, Exit Date, Status, Actions

## Request Approvals
* **Header Actions:** Refresh button on header
* **Clickable Tiles (In-Page):** Pending Review, Approved Requests, Rejected Requests, Total Requests
* **Search:** Search Bar
* **Request Approval Table Attributes:** Employee, Request Type, Subject, Description/Reason, Date Submitted, Status, Admin Comment
* **Row Action:** View (opens modal with history)