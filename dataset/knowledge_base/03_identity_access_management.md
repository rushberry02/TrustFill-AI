# Identity and Access Management Policy

| Field | Value |
|---|---|
| Document ID | MC-IAM-003 |
| Document Title | Identity and Access Management Policy |
| Version | 4.1 |
| Effective Date | 1 April 2026 |
| Document Owner | Director of Security Operations |
| Review Frequency | Annual |
| Classification | Internal |

MeridianCloud Technologies is a fictional company. This document is synthetic.

## 1. Purpose and Scope

### 1.1 Scope
This policy governs workforce and service identities with access to company systems. Section 6 describes authentication features offered to customer users.

### 1.2 Responsibilities
Security Operations administers the corporate identity provider. System owners approve access to their systems and perform reviews. People Operations notifies Security Operations of joiners, movers and leavers.

## 2. Access Principles

### 2.1 Least Privilege and Role-Based Access
Access is granted through role-based access control according to least privilege and need-to-know. Access requests are raised in the ticketing system and require approval from the requester's manager and the system owner.

### 2.2 Unique Identity
Every user has a unique account. Shared or generic user accounts are prohibited. The only exception is the emergency access accounts described in Section 4.3.

## 3. Workforce Authentication

### 3.1 Single Sign-On
All business applications must be federated to the corporate identity provider using SAML 2.0 or OpenID Connect where the application supports it. Applications that cannot federate require a documented exception and a password stored in the company password manager.

### 3.2 Multi-Factor Authentication
Multi-factor authentication is mandatory for all workforce accounts, with no exceptions for executives or contractors. Access to production environments requires a phishing-resistant FIDO2 security key. SMS and voice-call one-time codes are not permitted as authentication factors for workforce accounts.

### 3.3 Passwords
Workforce passwords must be at least 14 characters and are screened against lists of known breached passwords. Periodic password rotation is not required; a password must be changed when compromise is suspected.

### 3.4 Sessions
Single sign-on sessions expire after 12 hours. Administrative console sessions to production time out after 15 minutes of inactivity.

## 4. Privileged Access

### 4.1 Just-in-Time Production Access
No engineer holds standing administrative access to production. Elevated access is requested for a specific ticket, approved by a second person, and automatically revoked after a maximum of 8 hours.

### 4.2 Session Logging
All privileged sessions are logged, including commands executed, and the logs are forwarded to the central security monitoring platform.

### 4.3 Emergency Access
Two emergency access (break-glass) accounts exist for identity provider or access tooling failure. Credentials are split and held in sealed storage. Any use raises an immediate alert and must be reviewed by the CISO or a delegate within 24 hours.

## 5. Access Lifecycle

### 5.1 Provisioning
Accounts are created only after People Operations records the hire. Production access is not available until security awareness training has been completed.

### 5.2 Role Changes
When a person changes role, access that is no longer required is removed within 5 business days.

### 5.3 Termination
For involuntary terminations, all access is disabled within 1 hour of notification. For voluntary departures, all access is disabled no later than 24 hours after the end of the last working day. Company devices must be returned within 10 business days.

### 5.4 Access Reviews
System owners review privileged and production access quarterly. All other access to in-scope business applications is reviewed semi-annually. Access not re-certified within 10 business days of the review opening is revoked.

### 5.5 Service Accounts and Secrets
Each service account has a named human owner. Secrets are stored in a managed secrets manager, never in source code, and static secrets are rotated at least every 90 days.

## 6. Customer Authentication Options

### 6.1 Federation
Customers may configure single sign-on to their tenant using SAML 2.0 or OpenID Connect.

### 6.2 Local Accounts
For customers not using federation, time-based one-time password multi-factor authentication is available, and tenant administrators can make it mandatory for all of their users. It is not enforced by default. Customer passwords are stored as salted Argon2id hashes.

### 6.3 Tenant Roles
Tenant administrators assign predefined or custom roles and are responsible for reviewing their own users' access.

## 7. Exceptions and Limitations
Exceptions follow MC-SEC-002. Exceptions to multi-factor authentication for workforce accounts are not permitted. Customer-side identity provider controls are outside the scope of this policy.
