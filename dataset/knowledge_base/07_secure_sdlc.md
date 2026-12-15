# Secure Software Development Lifecycle Policy

| Field | Value |
|---|---|
| Document ID | MC-SDL-007 |
| Document Title | Secure Software Development Lifecycle Policy |
| Version | 2.8 |
| Effective Date | 14 December 2026 |
| Document Owner | Vice President of Engineering |
| Review Frequency | Annual |
| Classification | Internal |

MeridianCloud Technologies is a fictional company. This document is synthetic.

## 1. Purpose and Scope

### 1.1 Scope
This policy applies to all code, infrastructure templates and configuration that are deployed to production.

### 1.2 Responsibilities
Engineering teams own the security of their code. Security Engineering operates scanning tools and performs design reviews. Engineering managers enforce release gates.

## 2. Design

### 2.1 Threat Modelling
Features that introduce new authentication flows, new external interfaces or new categories of personal data require a threat model using the STRIDE method and a security design review before implementation.

### 2.2 Coding Standards
Developers follow internal secure coding standards based on the OWASP Top 10 and the OWASP Application Security Verification Standard.

### 2.3 Developer Training
Software engineers complete secure coding training at hire and annually.

## 3. Build and Test

### 3.1 Code Review
Every change requires a pull request approved by at least one qualified reviewer other than the author. Branch protection prevents direct commits to the main branch.

### 3.2 Automated Security Testing
- Static application security testing runs on every pull request.
- Software composition analysis of open-source dependencies runs on every pull request and daily against the main branch.
- Secret scanning runs on every commit.
- Container images are scanned at build time.
- Dynamic application security testing runs weekly against the staging environment.

### 3.3 Release Gates
Unresolved Critical or High findings from automated testing block merge and release unless the CISO approves a time-bound exception.

### 3.4 Open-Source Use
Dependencies are pinned to specific versions. Licences on the prohibited list fail the build.

## 4. Release and Change Management

### 4.1 Deployment
Production deployments occur only through the automated CI/CD pipeline. Developers cannot deploy manually from their own devices. Releases use progressive rollout with automated rollback.

### 4.2 Change Records
Each deployment is linked to a ticket, its reviewer and its test results.

### 4.3 Emergency Changes
Emergency changes require approval from the on-call engineering lead before deployment and a retrospective review within 2 business days.

## 5. Application Security Features

### 5.1 Tenant Audit Log
Tenant administrators can view and export an audit log of sign-ins, permission changes and data exports.

### 5.2 API Security
API access uses OAuth 2.0 tokens with scoped permissions. Access tokens expire after 60 minutes.

## 6. Exceptions and Limitations
Internal prototypes that never process Customer Data and never run in production are exempt from Sections 3.3 and 4. Custom workflows and scripts authored by customers are not reviewed by MeridianCloud.
