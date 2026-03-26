# Review Case Design Documentation

## Overview
A "Review Case" in the Cybercrime Dashboard is an investigator's interface to examine, investigate, and manage cybercrime complaints. Cases progress through three statuses: **Pending**, **Investigating**, and **Resolved**.

---

## Sample Review Case: "CCC-ADD77B3D"

### Case Header Information
```
Case ID: CCC-ADD77B3D
Reporter: John Doe (@johndoe)
Crime Type: 🎣 Phishing
Priority: HIGH (Red Badge)
Status: Under Investigation (Blue Status)
Reported Date: March 20, 2026 at 2:35 PM
```

### Case Details Section

#### 📋 **Core Information**
| Field | Value | Details |
|-------|-------|---------|
| **Title** | Suspicious Banking Email Phishing Attempt | Main subject of the complaint |
| **Description** | Received an email claiming to be from my bank asking me to verify my account credentials. The email directed me to a fake website that looked identical to my bank's official site. | Detailed narrative of the incident |
| **Crime Type** | Phishing | Attack method (icons: envelope-exclamation) |
| **Reporter** | John Doe | Person who filed the complaint |
| **First Name** | John | Reporter's first name |
| **Contact** | +1-415-555-0147 | Phone/email of reporter |
| **Location** | San Francisco, CA | City where incident occurred |
| **Incident Date/Time** | March 19, 2026 at 5:30 PM | When the phishing email was received |

---

## 🔍 Evidence Management Section

### Evidence Details
```
File Name: suspicious_email.txt
Evidence Type: Email Headers
File Size: 2.3 KB
MIME Type: text/plain
Uploaded Date: March 20, 2026
```

### Hash Verification (Forensic Integrity)
```
MD5 Hash:     a1b2c3d4e5f6g7h8...
SHA256 Hash:  9a8b7c6d5e4f3g2h1...
Status:       ✅ Integrity Verified (Green Badge)
Last Verified: March 20, 2026 at 3:15 PM
```

**Purpose**: Ensures evidence has not been tampered with or corrupted during storage/transmission.

---

## 📊 Investigator Actions Panel

### Assignment Status
```
Assigned To: Sarah Smith (Investigator ID: 45)
Status: 🔷 Under Investigation (Blue)
```

### Investigation Form Fields
| Field | Current Value | Options/Notes |
|-------|---------------|---------------|
| **Investigator** | Sarah Smith | Dropdown to assign/reassign investigator |
| **Priority Level** | 🔴 HIGH | Low, Medium, High, Critical |
| **Case Status** | Under Investigation | Pending → Investigating → Resolved |
| **Investigation Notes** | [Text area] | 500+ character detailed findings |

#### Sample Investigation Notes:
```
PRELIMINARY FINDINGS (Updated Mar 26, 2026):

1. Email Analysis:
   - Sender IP traced to Eastern Europe (45.234.12.89)
   - SPF/DKIM validation failed - spoofed domain
   - Phishing kit identified: "PhishLord v2.1"

2. Infrastructure:
   - Fake domain registered 3/15/2026
   - SSL certificate issued by fraudulent CA
   - Hosting provider: Privacy-protected server in Romania

3. Impact Assessment:
   - 2,847 similar reports filed in last 24 hours
   - Targeted major US banks (Chase, BofA, Wells Fargo)
   - Estimated 340,000+ victims across all campaigns

4. Recommended Actions:
   - Coordinate with FBI Cyber Division
   - ISP takedown request initiated
   - DNS sinkhole deployed

Status: HIGH PRIORITY - Active Campaign
Next Review: March 27, 2026
```

---

## 📑 Forensic Reports Section

### Report #1: Email Header Analysis
```
Title: Email Header Forensic Analysis
Uploaded By: Sarah Smith
Date: March 21, 2026
File: email_headers_analysis.pdf (2.4 MB)
Notes: Detailed analysis of email headers showing routing paths, 
       authentication failures, and spoofing indicators.
```

### Report #2: Domain Registration Intelligence
```
Title: Malicious Domain Intelligence Report
Uploaded By: Sarah Smith
Date: March 22, 2026
File: domain_intel_report.pdf (1.8 MB)
Notes: Background check on associated domain names, registrars,
       nameservers, and historical DNS records indicating coordinated
       phishing infrastructure.
```

### Report #3: Victim Impact Assessment
```
Title: Victim Impact & Statistics Report
Uploaded By: Sarah Smith
Date: March 23, 2026
File: victim_impact_assessment.pdf (3.1 MB)
Notes: Analysis of victim complaints, financial losses reported,
       demographic data, and geographic distribution patterns.
```

---

## 🔗 Case Status Timeline

### Status Change History
```
1. Created: March 20, 2026 @ 14:35:00
   Status: 🟡 PENDING
   Action: Complaint received
   Changed By: System Automator

2. Assigned: March 20, 2026 @ 15:42:30
   Status: 🔵 INVESTIGATING  
   Action: Case assigned to Sarah Smith (Investigator)
   Changed By: Sarah Smith
   Notification: Sent to reporter

3. Investigation Update: March 21, 2026 @ 09:15:00
   Status: 🔵 INVESTIGATING
   Action: Additional evidence collected
   Changed By: Sarah Smith
   Note: "Email header analysis complete - phishing kit identified"

4. Escalated: March 22, 2026 @ 11:30:00
   Status: 🔵 INVESTIGATING + PRIORITY upgraded to CRITICAL
   Action: Coordinated with FBI
   Changed By: Law Enforcement Liaison
   Note: "Active multi-state fraud campaign confirmed"

5. (Pending) Expected Resolution: March 28, 2026
   Status: 🟢 RESOLVED
   Action: Case closure upon prosecution coordination
   Changed By: (To be completed)
```

---

## 📱 Quick Actions Available

### Primary Actions
| Action | Description | Permission |
|--------|-------------|-----------|
| **Assign Case to Me** | Make yourself the investigator | Investigator only |
| **Upload Report** | Add forensic analysis documents | Investigator only |
| **Change Status** | Move between Pending→Investigating→Resolved | Investigator only |
| **Update Priority** | Adjust case urgency level | Investigator only |
| **Add Notes** | Document investigation findings | Investigator only |
| **Verify Integrity** | Check evidence hash verification | All logged-in |
| **Download Evidence** | Extract original uploaded file | Investigator only |
| **View Public Status** | See case from reporter's perspective | All logged-in |
| **Print Case** | Generate PDF report of full case | All logged-in |

---

## 🎯 Case Statistics & Metrics

### For This Case (CCC-ADD77B3D)
```
Days Under Investigation:        6 days
Evidence Files:                  1 file (2.3 KB)
Forensic Reports:                3 reports (7.3 MB total)
Investigation Notes:             2,847 characters
Status Changes:                  4 transitions
Assigned Investigator:           Sarah Smith (45 cases assigned)
```

### Dashboard Statistics (Real-Time)
```
Total Complaints:                847
├─ Pending:                      156 (18%)
├─ Investigating:                524 (62%)
└─ Resolved:                     167 (20%)

Unassigned Cases:                87 (10%)
High/Critical Priority:          203 (24%)
With Evidence:                   621 (73%)
Hash Verified:                   598 (71%)
```

---

## 🔐 Access Control & Permissions

### Who Can Review Cases?
- **Superusers** (Admin/Senior Investigators)
- **Investigators** (Users with role='investigator')

### What Can Each Role Do?
| Action | Superuser | Investigator | Reporter | Public |
|--------|-----------|--------------|----------|--------|
| View My Cases | ✅ | ✅ | ✅ | ❌ |
| View All Cases | ✅ | ✅ | ❌ | ❌ |
| Assign Case | ✅ | ✅ | ❌ | ❌ |
| Update Status | ✅ | ✅ | ❌ | ❌ |
| Add Notes | ✅ | ✅ | ❌ | ❌ |
| Upload Reports | ✅ | ✅ | ❌ | ❌ |
| Delete Case | ✅ | ❌ | ❌ | ❌ |
| View Evidence | ✅ | ✅ | ✅ | ❌ |

---

## 🔔 Notifications & Alerts

### Automatic Notifications Sent
1. **Reporter**: When case is assigned to investigator
2. **Assignee**: When case is reassigned to them
3. **Admins**: When new high-priority cases arrive
4. **System**: Daily digest of unresolved cases due for review

### Notification Example
```
Type: Case Assigned
From: Sarah Smith (Investigator)
To: John Doe (Reporter)
Subject: Your case CCC-ADD77B3D has been assigned

Message:
Your cyber crime complaint has been assigned to investigator 
Sarah Smith. Investigation is now in progress. You will receive 
updates as the investigation develops.

Case ID: CCC-ADD77B3D
Investigator: Sarah Smith
Phone: (415) 555-0199
```

---

## 🛠️ Technical Architecture

### Database Structure
```
Complaint Model:
├── case_id (Unique, Auto-generated: CCC-ADD77B3D)
├── crime_type (Choice field)
├── title, description
├── reporter (FK to User)
├── investigator (FK to User, nullable)
├── evidence (FileField with hash storage)
├── status (Choice: pending/investigating/resolved)
├── priority (Choice: low/medium/high/critical)
├── investigation_notes (TextField)
├── created_at (DateTimeField)
└── Updated timestamps auto-tracked

StatusChange Model:
├── complaint (FK to Complaint)
├── status (What it changed to)
├── changed_at (When)
├── changed_by (Who changed it)
└── notes (Why)

ForensicReport Model:
├── complaint (FK)
├── title
├── notes
├── report_file (FileField)
└── uploaded_by, uploaded_at
```

### File Storage
```
Evidence Files:     /media/evidence/
Forensic Reports:   /media/forensic_reports/
Hash Algorithms:    MD5 + SHA256 (Forensic Standards)
```

---

## 📋 Workflow Example: Phishing Case Resolution

```
Day 1 - INTAKE:
  → John Doe files complaint with suspicious email header
  → System auto-generates Case ID: CCC-ADD77B3D
  → Admin notified immediately
  → Case status: PENDING

Day 2 - ASSIGNMENT:
  → Sarah Smith reviews case
  → Clicks "Assign Case to Me"
  → Status changes to INVESTIGATING
  → John Doe receives notification

Days 3-5 - INVESTIGATION:
  → Sarah uploads forensic reports (3 PDFs)
  → Adds investigation notes (findings, evidence links)
  → Cross-references similar complaints (850+ victims found)
  → Escalates priority to CRITICAL
  → Contacts FBI Cyber Division
  → Updates case multiple times

Day 6 - RESOLUTION:
  → Coordinates with law enforcement takedown
  → Documents prosecution handoff
  → Marks case as RESOLVED
  → Generates final report
  → John Doe receives closure notification
```

---

## 📊 Key Metrics Tracked

1. **Response Time**: Time from complaint to first investigator assignment
2. **Investigation Duration**: Days to resolution
3. **Evidence Quality**: Percentage with complete forensic reports
4. **Accuracy**: False positive rate vs. confirmed fraud
5. **Case Clearance Rate**: Percentage reaching resolution
6. **Investigator Workload**: Cases per investigator per month
7. **Priority Distribution**: High urgency cases vs. total volume

---

## 🎨 UI Components

### Case Status Badges
- 🟡 **PENDING** - Gray background, awaiting assignment
- 🔵 **INVESTIGATING** - Blue background, active work
- 🟢 **RESOLVED** - Green background, case closed

### Priority Indicators
- 🟢 **LOW** - Green badge
- 🟡 **MEDIUM** - Yellow badge  
- 🟠 **HIGH** - Orange badge
- 🔴 **CRITICAL** - Red badge, pulsing animation

### Crime Type Icons
- 🎣 **PHISHING** - Envelope with exclamation mark
- 💰 **FRAUD** - Cash/currency symbol
- 🔑 **HACKING** - Key symbol
- 😠 **HARASSMENT** - Warning triangle
- 🦠 **MALWARE** - Shield with X mark

---

## 🔄 Integration Points

1. **FBI Integration**: Case escalation protocols
2. **Email System**: SMTP notifications to reporters & investigators
3. **File Storage**: Secure evidence vault with version control
4. **Audit Logging**: All case changes logged for compliance
5. **Analytics Dashboard**: Real-time case statistics
6. **Public Portal**: Reporters can track their own cases anonymously

---

## ✅ Quality Assurance Checklist

- [ ] Evidence hash verified and stored
- [ ] At least one forensic report uploaded
- [ ] Investigation notes completed (min 500 chars recommended)
- [ ] Priority level appropriate for case type
- [ ] Status progression logical
- [ ] All notifications sent to relevant parties
- [ ] Case ready for presentation to law enforcement
- [ ] Recommended actions documented
- [ ] Potential follow-up cases identified
- [ ] Reporter satisfaction survey sent upon resolution

---

*This design document is current as of March 26, 2026 and reflects the Django application structure and current active cases.*
