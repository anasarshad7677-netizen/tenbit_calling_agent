# Productive Timer — Tenbitflow SaaS Module

## Overview
Productive Timer is a workforce activity, screen monitoring, idle time, and meeting management module within the Tenbitflow platform. It helps organizations monitor employee screen activity, handle distractions, review idle time, log past meetings, and schedule or track meetings.

## Core Modules & Workflows

### 1. Screen Recording
- **Cloud Storage & Controls:** Includes a "Connect to Google Drive" button, Date Selection, and a Refresh button.
- **Distraction Alerts & Settings Modal:** Opens a modal containing Distraction Alerts & Non-Work App Incidents (with filters for All, Unjustified, Justified, and Settings), Distraction Monitoring Status, Incident Grace Period (seconds), Modal Warning Threshold (seconds), and Blacklisted Non-Work Apps & Websites.
- **Recording Targets Modal:** Opens a modal to Select Screen Recording Targets with counts for Total, Recording, and Exempt/Disabled; bulk actions (Enable All Filtered, Disable All Filtered); filters/search by Name, ID, or Title, Company, Branch, Department, and Enabled/Disabled status; and Save/Cancel controls.
- **Organization Filters & Search:** Supports filtering by Company, Branch, and Department, along with a Search Bar.
- **In-Page Tabs & Summary Metrics:** Features "All Recordings" and "Live Working" tabs, displaying summary metrics for Recorded Today, Total Chunks, Total Screen Time, and Google Drive Storage.

### 2. Idle Tracking
- **Overview Tiles:** Displays summary tiles for Total Idle, Approve Idle, Dose off, and Pending.
- **Search:** Provides a Search bar to find specific idle records.
- **Idle Session Log Table Attributes:** Tracks Employee, Start Time, End time, Duration, Explanation/Reason, Status, Approval, and Review Action.

### 3. Meeting Tracking
- **Top Actions:** Includes "Log Past Meeting" (opens a modal), "Export CSV", and "Refresh".
- **Log Past Meeting Modal:** Captures Employee, Meeting Name / Subject, Date, Start Time, End Time, and Notes / Agenda Summary, with Save/Cancel buttons.
- **Overview Tiles:** Shows Total Meetings, Total Time Logged, Today's Meetings, and Active Meetings.
- **Search:** Includes a Search Bar.
- **Meeting Tracking Table Attributes:** Displays Employee, Meeting Subject, Date, When to When, Duration, Status, Departments/Notes, and Actions.

### 4. Manage Meetings
- **Schedule Meeting Action:** Clicking the "Schedule meeting" button opens a modal with Meeting Title, Description / Agenda, Date & Time, Duration (min), Invite Attendees, and a schedule meeting button.
- **Overview Tiles:** Displays Total meetings, Upcoming, Live, and Completed.
- **In-Page Tabs:** Provides tabs for "All Meetings", "Upcoming & Live", and "Past".

## Sample Subscription Plans (Placeholder Data)
- **Starter Plan:** Suitable for small teams getting started with basic meeting tracking and idle session logs.
- **Growth / Pro Plan:** Adds screen recording targets, distraction alerts, CSV exports, and Google Drive integration.
- **Enterprise Plan:** Full multi-branch/department controls, custom policies, and advanced governance across teams.
*(Note: Official pricing and final plan tiers to be confirmed with Tenbitflow.)*