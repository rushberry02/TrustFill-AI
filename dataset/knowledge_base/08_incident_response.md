# Incident Response Plan

| Field | Value |
|---|---|
| Document ID | MC-IRP-008 |
| Document Title | Incident Response Plan |
| Version | 4.3 |
| Effective Date | 1 August 2026 |
| Document Owner | Director of Security Operations |
| Review Frequency | Annual, and after any SEV1 incident |
| Classification | Internal |

MeridianCloud Technologies is a fictional company. This document is synthetic.

## 1. Purpose and Scope

### 1.1 Definitions
A security event is any observable occurrence with potential security relevance. A Security Incident is a confirmed event that compromises the confidentiality, integrity or availability of systems or data, including any unauthorised access to Customer Data.

### 1.2 Reporting
All personnel must report a suspected incident within 1 hour of becoming aware of it, through the security hotline or the incident channel. Good-faith reports are never penalised.

## 2. Roles

### 2.1 Incident Response Team
The Incident Commander directs the response. The Security Lead runs technical investigation. The Communications Lead manages customer and internal messaging. Legal and the DPO assess notification obligations. The CISO is the executive escalation point. An on-call rotation provides 24x7 coverage.

## 3. Severity Classification

### 3.1 Levels and Response Targets
| Severity | Description | Acknowledgement target |
|---|---|---|
| SEV1 | Confirmed Customer Data exposure or full platform outage | 15 minutes |
| SEV2 | Significant degradation or likely compromise of a production system | 30 minutes |
| SEV3 | Contained security issue with limited impact | 4 business hours |
| SEV4 | Minor policy violation or informational event | 2 business days |

## 4. Response Lifecycle

### 4.1 Phases
The response follows preparation, detection and analysis, containment, eradication, recovery and post-incident activity.

### 4.2 Evidence Handling
Logs, disk snapshots and other artefacts are preserved with a documented chain of custody and retained for at least 12 months after incident closure.

### 4.3 External Assistance
A third-party digital forensics firm is held on retainer and engaged at the discretion of the CISO.

## 5. Communication and Notification

### 5.1 Customer Notification
MeridianCloud notifies affected customers without undue delay and no later than 48 hours after confirming a Security Incident that affects their Customer Data.

### 5.2 Notification Content
The notice describes the nature of the incident, data categories affected, containment actions and a point of contact. Updates follow as facts are established.

### 5.3 Regulatory Notification
Where MeridianCloud is the controller, it notifies the competent supervisory authority of a notifiable personal data breach within 72 hours of becoming aware of it. Where it is the processor, regulatory notification is the customer's responsibility and MeridianCloud assists.

### 5.4 Status Updates
During a SEV1 incident the public status page is updated at least every 60 minutes.

## 6. Readiness and Improvement

### 6.1 Exercises
The incident response plan is tested through tabletop exercises twice per year, at least one of which includes a technical simulation.

### 6.2 Post-Incident Review
A blameless post-incident review is completed within 5 business days of closure for all SEV1 and SEV2 incidents. Corrective actions are assigned owners and due dates and are tracked by the Security Steering Committee until closed. A customer-facing root cause summary is available to affected customers on request.

## 7. Exceptions and Limitations
Notification may be delayed only where a law enforcement authority lawfully requires it. Incidents occurring solely within customer-controlled systems are outside this plan.
