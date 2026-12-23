# Attendance & Workforce Management — Tenbitflow SaaS Modules

## Overview
The Attendance & Workforce Management product in Tenbitflow provides end-to-end capabilities for attendance capture, shift rostering, bulk attendance updates, overtime tracking, holiday templates, geofencing, biometric/terminal device management, work-from-home policies, leave administration, 5-stage payroll processing, analytical reporting, organizational setup, business rules, and admin email scheduling.

---

## Module 1: Attendance Page
- **Import CSV:** Bulk import attendance logs via CSV.
- **Payroll Integration:** Connects directly to **Stage 1 (Attendance Capture) of PAYROLL**.
- **Overview Tiles (Clickable):** All Employees, Active Employees, Present Employees, Late Arrivals, Absent Today, On Leave.
- **Manual Attendance (In-Page Section Opens):**
  - **Fields:** Attendance Day, Select Employee, Name, Department, Status, Check In (Date & Time), Check Out (Date & Time), Distance / KM.
- **Attendance Log Table Attributes:** Employee ID, Name, Department, Status, Check-In, Working Hours, Productive Time, Break, Awaiting, Dose Off, Check out, KM.

---

## Module 2: Shift Management, Bulk Attendance & Over Time Register

### Shift Management
- **Shift Roster Button (Modal Opens):** Select Employees, Select Shift, Date Range, Weekly Offs, Assign Roster Now Button.
- **Clickable Tabs In-Page:**
  - **Create Shift:** Generates Shifts Cards with Actions (`Edit`, `Delete`).
  - **Deploy Roster:**
    - **Bulk Deployment:** Individuals, Departments, Projects.
    - **Select Project Site:** Audit -> Navigate to Profile.
  - **Roster Tracking:** Track active and deployed shift rosters.

### Bulk Attendance
- **Bulk Attendance Button (Modal Opens -> Tabs In-Page):**
  - **Multi Employee Date Range:** Select Employees, Date Range, Attendance Details.
  - **Single Employee:** Select Employee, Date, In-Time, Out-Time, Reason, Add another Day.
- **Bulk Attendance Table**
- **Month Selection**
- **Save Changes**

### Over Time Register
- Tracks employee overtime records and connects directly to **Stage 2 (Site Verification) of PAYROLL**.

---

## Module 3: Holiday & Geofencing

### Holiday
- **Create Template (Modal Opens):** Template Name, Description, Holiday Date, From Date, To Date, Add Button.
- **Search Bar:** Search holiday templates.
- **Holiday Table Attributes:** Template Name, Description, Holidays, Applied Employees.
- **Actions:** Apply, Edit, Delete.

### Geofencing
- **Overview Cards:** Total Locations, Companies, Branches, 4 corner set, Pending Setup.
- **Sections:**
  - Search Location, Fly To, My GPS Location.
  - Target Location Selection.
  - 4 Coordinate Settings, Save, Discard Changes and Reload.
  - Search Bar.
- **Corporate Geofencing Directory Table Attributes:**
  - Columns: Entity Type, Name & Code, City and Address, 4 Corner Coordinates, Status.
  - **Action:** Configure Editing.

---

## Module 4: Device Management & Work From Home (WFH)

### Device Management
- **Ping All Active:** Check connectivity across all active terminals.
- **Add a Device Button (Modal Opens):** Device Name, Type, Network, Location, Status, Notes, Add Device.
- **Overview Tiles:** Configure Terminal, Active In Production, Online and Reachable, In active / standby.
- **Search Bar:** Search across Companies, Branches, Statuses, All connections.
- **Data Display Type:** Cards or Table Form displaying Status, Device Name, Company & Space, IP & Port, Connectivity, Last Synced.
- **Actions:** Ping, Sync, Edit, Delete.

### Work From Home
- **Top Controls:** Reset Button, Save Setting Button, WFH Enabled (Toggle Button).
- **Overview Cards:** Standard Allowances, Remote Today, Company Overrides.
- **In-Page Tabs:**
  - **Policy Rules and Controls -> Sections:**
    - Remote Work Quotas and Calendar Rules
    - Attendance Verification & Clock-In
    - Productivity, Task Timer & Activity Rules
    - Block Days and Eligibility Restrictions
    - Managerial Approval Workflow
  - **Space and Company Overrides:**
    - Multi Space Custom Overrides -> Add / Create Company Override (Modal Opens) -> Select Company, Select Branch.

---

## Module 5: Leaves Administration

### Leaves Management Page
- **Sections:** Add Employee Leave Section, Pending Leaves Requests, Search Bar.
- **Table Attributes:** Emp ID, Emp Name, Department, From Date, To Date, Duration, Action By Name, Status (Approved / Rejected).
- **Leave Settings Button (Modal Opens -> Cards):**
  - **Short Leave (Modal Opens):** Enable / Disable (Toggle Button), Quota leave threshold.
  - **Long Leave (Modal Opens):** Personnel Selection Hub, Assignment Configuration, Live monitoring console.
  - **Adjust Quotas (Modal Opens):** Select Target Leave Type, Search and Select Employees.
  - **Employees Quotas (Modal Opens):**
    - **Clickable Tabs:** All Active Staff, With Quota / Policy.
    - **Table Attributes:** Emp ID, Emp Name, Department & Designation, Policy Status, Quota Summary.
  - **CPL Balances (Modal Opens):**
    - **Controls:** Export CSV, Refresh Button, Search Bar.
    - **Overview Cards:** Staff with Active CPL, Opening / Carried Over, Earned Duty Credits, Total Active Balance.
    - **Table Attributes:** Emp ID, Emp Name, Designation, Opening/Carried over, Earned Duties, Utilized/ Taken, Active Balance, Action (Ledger Shown in page Section).
- **Leave Policies Button:** Navigates to the Leave Policies Page.

### Leave Policies Page
- **Leave Types -> Create Type:** Leave Name, Description.
- **Blue Prints:**
  - Blueprint Name, Description.
  - **Blueprint Matrix -> Add Entitlement:** Leave Type, Annual Quota, Pay Status, Proof Trigger, Management, Expiry Grace Period.

### Dedicated Leave Sub-Pages
- **Short Leave Page:** Enable / Disable (Toggle Button), Quarter Leave, Half Leave, Full Leave, Quota leave threshold.
- **Long Leave Page:** Personnel Selection Hub, Assignment Configuration, Live monitoring console.
- **Adjust Quotas Page:** Select Target Leave Type, Search and Select Employees.
- **Employees Quotas Page:** Clickable Tabs (`All Active Staff`, `With Quota / Policy`), Table Attributes (`Emp ID`, `Emp Name`, `Department & Designation`, `Policy Status`, `Quota Summary`).
- **CPL Balances Page:** Controls (`Export CSV`, `Refresh Button`, `Search Bar`), Overview Cards (`Staff with Active CPL`, `Opening / Carried Over`, `Earned Duty Credits`, `Total Active Balance`), Table Attributes (`Emp ID`, `Emp Name`, `Designation`, `Opening/Carried over`, `Earned Duties`, `Utilized/ Taken`, `Active Balance`).

---

## Module 6: Payroll (Integrated in Attendance)

### Payroll Workflow (5-Stage Approval & Sign-Off Path)
1. **Attendance Capture** (Attendance Page)
2. **Site Verification** (Over Time Register)
3. **HR Review**
4. **Accounts Verification** (Payroll Page & Daily Wage Sheet)
5. **Management Approval & Lock** (Payroll Reports Page & Payroll Workflow)

### Payroll Page
- **Stage 4 (Accounts Verification) of PAYROLL:** Period, Attendance (Month days, Working, Sundays, Holidays), All Staff, Search, Export Excel, Generate Payroll.
- **Section:** Request Button -> Navigate to Payroll Requests Page.
- **Table Attributes:** Employee, Category, Present, Absent, Leave, Late, Net Per Day, Daily/Wages, Pay/Day, OT Hours, Approved OT, OT Amount, Deduction, Income Tax, EOBI, LoanDED, Advanced DED, NET.

### Payroll Reports Page
- **Step 5 (Management Approval & Lock)**
- **Controls & Filters:** Export CSV, Print Report, Pay Period.
- **Available Reports:**
  - **Company Register:** Employee ID, Emp name, Designation, Category, Net Days, Gross Pay, OT Pay, Absent, Loan, Advance, TAX, Total DED, NET pay.
  - **Daily Wage Sheet**
  - **CPL Ledger**
  - **Labour Costing**
  - **Project-wise Report**
  - **Department Summary**
  - **Individual Pay Slip**

### Payroll Comparison
- **Tabs (In-Page):** Summary & Components, Employee Comparison.
- **Summary & Components:**
  - **Summary Cards:** Net Disbursed, Gross Package, Overtime Payout, Deductions, Active Staff.
  - **Components / Sections:** Component-Wise Payroll Variance Breakdown, Department Net Payroll Variance, Project Labour Cost Comparison, Top 10 Net Salary Increases, Top 10 Net Salary Decreases.

### Payroll Requests
- **Overview Tiles:** Total Requests, Pending Approval, Approved & Active, Rejected.
- **Filter Request Types:** All, Pending, Approved, Rejected.

### Daily Wage Sheet
- **Stage 4 (Accounts Verification)**
- **Overview Tiles:** Daily Wagers, Payable Days, Approved OT, Net Payable.
- **Table Attributes:** Emp ID, Employee Name, Site/Project, Daily Rate, Payable Days, Sunday Duty, OT Hours, OT Pay, Gross Wages, Deductions, Net Payable.

### Individual Slips
- Select Employee & Month, Payroll Parameters, Attendance Summary, Slip In-Page View.

### Payroll Rules Page
- **Sections:**
  - Employee Categories and Entitlement Matrix
  - Overtime Engine and Divisor Rule
  - CPL Policy Rules
  - Sandwich Rule and Sunday Paid Weekly Off Policy

### Adjustments
- **Overview Cards:** Active Advances, Advance Outstanding, Active Loans, Loan Balance Due.

---

## Module 7: Reports
- **Reports Page:**
  - Search Reports
  - **Tabs (In-Page):** All Reports, Attendance & Time, Payroll & Finance, HR and Leaves, Activity & Remote, Organization.
- **Attendance Reports:**
  - **Views:** Daily, Weekly, Monthly.
  - **Filters & Summary:** Date, Project, Search Bar, Project Summary.
- **Payroll Reports:** Navigates to the Payroll Reports Page in the Payroll module.

---

## Module 8: Organization & Business Rules

### Organization
- **Organization Page:** Search Bar; Overview Cards (`Entities & Workforce`, `Today Attendance`, `Active Tasks`, `Payroll: Current Period`).
- **Company Setup:** Search Bar; Overview Cards (`Total Companies`, `Total Branches`, `Departments`, `Total Personnel`); Status Tabs (`All`, `Active`, `Inactive`).
- **Department:**
  - **Add Department Button (Modal Opens):** Department Name, Description, Assign Manager, Status, Select Employee.
  - **Overview Cards:** Total Departments, Total Employees, Managers.
- **Company Transfer:**
  - **Create Request Button (Modal Opens):** Select Personnel, Destination Details.
  - **Tabs (In-Page):**
    - **Transfer Request -> Overview Cards:** Total Requests, Pending, Approved, Rejected.
    - **Employee History -> Table Attributes:** Employee ID, Employee Name, Current Company & Branch, Department, Action (View History).
- **Organogram:** Total Personnel; Builder Mode -> Add Top Level Manager Button (Modal Opens -> Search And Select Personnel, Assign Member Button).

### Business Rules
- **Tabs (In-Page):**
  - **Policy Editor & Docx Parser:**
    - **Overview Tiles:** Overtime Rate, Annual Leaves, Late Penalties, Salary Basis.
    - **Tabs (In-Page):** Overtimes, Leaves, Deductions, Payroll.
  - **Company & Branch Assignment Matrix**
  - **Version History and Audit Log**

---

## Module 9: Admin Settings (Email Scheduling)
- **New Schedule Button (Modal Opens):** Basic Details, Frequency & Timings, Target Audience & Scope, Email Subject & Body.
- **Refresh Button -> Overview Cards:** Total Scheduled, Active Job Running, Email Dispatched, Delivery Health.
- **Tabs (In-Page):**
  - **Scheduled Jobs -> Schedule Cards:** Edit Card (Modal Opens -> Basic Details, Frequency & Timings, Target Audience & Scope, Email Subject & Body), Run Now Button, Delete Button.
  - **Delivery and Audit Log:** Status, Schedule, Title, Subject, Recipient, Executed At.
  - **Email Templates**