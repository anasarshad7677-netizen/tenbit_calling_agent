# Project Management — Tenbitflow SaaS Modules

## Overview

The Project Management product in Tenbitflow provides end-to-end capabilities for creating and tracking projects, managing project lifecycles, deliverables, and milestones, assigning and reviewing tasks (including bulk deployment and CSV/manual entry), and administering client profiles and linked projects.

---

## Module 1: Manage Projects

* **Create New Project Button (Opens Modal):**
  * **Fields:** Project Name, Client, Reference, Team Lead (Project Lead), Project Status, Start Date, Deadline, Project Description, Define Deliverables & Departments, Select Departments for This Deliverable.
  * **Action:** Create Project Button.
* **Overview Tiles:** Active Projects, Total Tasks, Clients, Pending Milestones.
* **Status & Search Controls:**
  * **Clickable Tiles:** Total, In Progress, Under Review, Completed, Overview.
  * **Search Bar:** Search across projects.
* **Project Cards:**
  * **Displayed Info:** Project Name, Description, Lead, Duration, Deliverable, Milestone, Total Employees.
  * **Actions:**
    * **Export PDF:** Download project summary as PDF.
    * **Edit (Opens Modal — Update Project Details):**
      * **Fields:** Project Name, Client Reference, Project Description, Team Lead, Project Status, Start Date, Deadline, Project Deliverables, Milestones.
      * **Action:** Save Button.
  * **Clicking Card (Project Details Page):**
    * **Project Overview Tiles:** Integrity, Capacity, Deadline, Total, Artifacts, Departments.
    * **Project LifeCycle Timeline:** Add Phase Button.
    * **Project Deliverables:** Add Deliverable Button.
      * **Clicking Deliverable (In-Page -> Deliverable Section -> Actions):**
        * **Edit Deliverable:** Edit Deliverable Modal opens.
        * **Delete Deliverable**
        * **Assign Team Button:** Opens Modal -> Assign Employees, Save Button.
        * **Add Milestone Button:** Opens Modal -> Add Milestone Fields (`Title`, `Description`, `Weightage`, `Assign Employees`, `Save Button`).
        * **Back To Sprints Button:** Navigate to Project Deliverables Section.

---

## Module 2: Manage Tasks & Import and Manual Entry

### Manage Tasks
* **Clickable Tiles:** Total, In Progress, Under Review, Completed, Overview.
* **Search Bar:** Search across tasks.
* **Task Table Attributes:** Task, Assignee, Project / Client, Status, Time, Weightage, Deadline, Assigned By.
* **Actions:** Review, Edit, Delete Deliverable, Comment.
* **Bulk Deploy:** Select Personnel, Client Assignments, Temporal Deadline, Strategic Weightage, Operational Description (Common).
* **Assign Task Button (Opens Modal):**
  * **Fields:** Assign Team Members, Task Title, Weightage (%), Client, Deadline, Project Overview, Task Checklist (Required For Employee).
  * **Action:** Assign Task Button.

### Import and Manual Entry
* **Download Sample Template Button:** Download sample CSV template for task imports.
* **Overview Tiles:** Team Members, Active Projects, Client Partners, Active Entry Mode.
* **Tabs (In-Page):**
  * **Import CSV Tasks:** Bulk upload tasks via CSV file.
  * **Manual Task Entry:**
    * **Fields:** Assign Employees, Task Specifications, Assigned By, Assign Date & Time, Client Partner, Task, Deadline, Project, Task Title, Impact (%), Time Spent (Hours & Minutes), Description.
    * **Action:** Save & record completed task.

---

## Module 3: Clients

* **Clickable Tabs:** Total, Active, Inactive, Linked Projects.
* **Client Cards -> Card Info:**
  * **Displayed Info:** Client Name, Email, Phone, Number, Location, Associated Project Count.
  * **Actions:**
    * **View (Modal Opens):** Displays Client Name, Email, Phone, Number, Location, Associated Project Count (with navigation arrow button to move directly to the project page).
    * **Edit (Modal Opens):** Same fields as creating a new client.
    * **Delete:** Remove client record.
* **Add New Client Button (Modal Opens):**
  * **Fields:** Company / Organization Name, Contact Person Name, Email Address, Contact Number / Phone, Account Status, Business Address / Site, Location, Client Intelligence & Requirement.
  * **Actions:** Register client btn / Cancel btn.
