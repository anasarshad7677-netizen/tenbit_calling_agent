# Management System — Tenbitflow SaaS Modules

## Overview
The Management System in Tenbitflow provides administrative controls for workforce oversight, employee biodata management, compensation/allowance settings, new employee registration, announcements, and employee exit clearance.

---

## Module 1: Management Page (Super Admin)
An administrative control view for Super Admins to monitor daily attendance trends, track workforce headcount and leave/work-from-home metrics, manage employee statuses, and publish announcements.

### Attendance Overview Graph
- Displays a visual overview graph of attendance data for quick trend analysis by the Super Admin.

### Overview Tiles (Workforce, Leave, WFH & Organization Metrics)
- **Employees:** Tracks total employee count.
- **Present Today:** Shows employees present today.
- **Assigned WFH:** Shows employees assigned Work From Home (WFH).
- **Requested WFH:** Shows pending or requested Work From Home items.
- **On Leave:** Shows employees currently on leave.
- **Holidays:** Displays holiday information/counts.
- **Departments:** Displays department breakdown/counts.

### Sections
- **Employee Status:** View and manage employees across six statuses: `active`, `in active`, `on leave`, `terminated`, `resigned`, and `other`.
- **Announcements:** Dedicated section for managing and sharing organizational announcements.

---

## Module 2: Employee Biodata
Manages employee records, bulk data import/export, salary and grade-based allowance configurations, status filtering, biodata table attributes, and employee action history.

### Bulk Data & Salary Settings
- **Import / Export Data:** Supports importing and exporting employee biodata.
- **Salay Settings (Salary Settings):** Opens a modal with:
  - **Salary Settings:** House Rent (%), Utilities (%), and Petrol Price (per Liter).
  - **Grade-Specific Allowances:** Grade, Fuel Claim Ceiling (Liters), Car Allowance (PKR), and Action.
  - **Modal Controls:** Save changes button and Cancel button.

### Filter Tiles
- Summary/filter tiles for **Active**, **All**, **Inactive**, **On Leave**, and **Others**.

### Employee Biodata Table Attributes
- Columns/fields include: **Emp ID**, **Emp Name**, **Designation**, **Department**, **Company**, **Branch**, **Type**, **Status**, and **Action**.

### Row Actions
- **View:** View employee biodata details.
- **Edit:** Edit employee biodata details.
- **View History:** Opens a modal displaying full employee history.

---

## Module 3: New Registration
Captures complete onboarding details for new employees across personal, company, salary, academic, and document sections.

### Personal Data
- Employee Type, Employee ID, Machine ID, Employee Name, Father's Name, CNIC, Designation, Grade, NTN, Passport Number, EOBI Number, Nationality, Gender, Marital Status, Date of Birth, Contact Number, Email Address, Password, Address, City, Blood Group, Assigned Shift.

### Company Data
- Employment Status, Company, Branch, Department, Location, Division, Unit, Hired for Company / Branch, Date of Joining, Confirmation Status, Date of Confirmation, Date of Leaving, Report To, Rate Per KM (For Drivers), Bank Name, Account Number.

### Salary Information
- Gross Salary, Basic Pay, House Rent (45%), Utilities (10%), Food Allowance, Tax Rate (%), Income Tax (PKR), Total Package, Currency.
- **Add New Allowance:** Allowance Name, Amount.

### Academic Qualification
- Qualification, Discipline, Institute, Year.

### Documents
- Employee Picture, Scanned Document, CV / Resume, Additional Documents.

### Actions
- Save / Reset.

---

## Module 4: Manage Announcement
Allows creating, filtering, and viewing/editing organizational announcements and holidays.

### Filter
- All News, Holiday.

### Create New (Modal Opens)
- Fields: Announcement Title, Category, Priority, Author / From, Broadcast Scope, Short Summary, Detailed Message.
- Actions: Cancel & Save button.

### Announcement Card (Modal Opens)
- Displays/edits: Announcement Title, Category, Priority, Author / From, Broadcast Scope, Short Summary, Detailed Message.
- Actions: Cancel & Save button.

---

## Module 5: Employee Clearance
Handles employee exit clearance workflows, search and status tables, and multi-department clearance checklists.

### Search & Table
- **Search bar** to filter records.
- **Employee Clearance Table Columns:** Employee, Department, Project, Reason, Date of Leaving, Status, Actions.

### Initiate Clearance (Modal Opens)
- **Clearance Certificate:** Employee, Reason for Leaving, Date of Leaving.
- **1. Concerned Department Clearance:** All physical records have been taken back, Data maintained in computer have been identified and located, All outstanding matters cleared/handed over to nominee, Project Performance Appraisal attached, Email forwarding required, Department Manager Approval.
- **2. Clearance of Other Departments:**
  - **DSS / ETS (IT):** Computer (Desktop / Laptop / External HD / Flash Drive etc.), Deactivation of Login ID / Passwords, Others, Remarks (If Anything Outstanding), Approval Status.
  - **Administration:** Stationery & Allied Items (Calculator / Employee Card etc.), Communication Items (Mobile Set / SIM etc.), Transport (Entitled / Functional Car), Others, Remarks (If Anything Outstanding), Approval Status.
  - **HRM (Please Attach Letter):** Approval Status, Remarks.
  - **Store:** Approval Status, Remarks.
  - **Library:** Approval Status, Remarks.
  - **Site Camp (Mess Etc.):** Approval Status, Remarks.
  - **Finance / Accounts:** Approval Status, Remarks.
- **3. Leaves & Attendance Status (Finance/HR):**
  - **Amount to be Recovered For:** Advance ACL, Advance C/L, Notice Pay.
  - **Amount to be Paid For:** Encashable ACL, Encashable C/L, Working Days.