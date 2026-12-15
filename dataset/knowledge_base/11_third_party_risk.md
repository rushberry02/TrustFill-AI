# Third-Party Risk Management Policy

| Field | Value |
|---|---|
| Document ID | MC-TPR-011 |
| Document Title | Third-Party Risk Management Policy |
| Version | 2.2 |
| Effective Date | 15 March 2026 |
| Document Owner | Director of Governance, Risk and Compliance |
| Review Frequency | Annual |
| Classification | Internal |

MeridianCloud Technologies is a fictional company. This document is synthetic.

## 1. Purpose and Scope

### 1.1 Scope
This policy applies to suppliers, service providers and subprocessors that access company systems or data, or that support delivery of the services.

### 1.2 Responsibilities
The business owner sponsors each vendor. GRC performs risk assessment. Legal negotiates contract terms. Procurement may not issue a purchase order before approval.

## 2. Risk Tiering

### 2.1 Tiers
| Tier | Criteria | Reassessment |
|---|---|---|
| Critical | Hosts Customer Data or is essential to service delivery | Annually |
| High | Processes Customer Data or personal data, or has network access | Annually |
| Moderate | Processes Confidential company information | Every 24 months |
| Low | No access to sensitive information | At contract renewal |

## 3. Due Diligence

### 3.1 Before Onboarding
Critical and High vendors complete a security questionnaire and provide an independent assurance report, such as SOC 2 Type II or an ISO/IEC 27001 certificate, before any data is shared.

### 3.2 Assurance Report Review
GRC reviews the report's scope, period, exceptions and complementary user entity controls, and records remediation or risk acceptance for gaps.

## 4. Contract Requirements

### 4.1 Mandatory Terms
Contracts with Critical and High vendors include confidentiality obligations, a security addendum, a data processing agreement where personal data is involved, a right to audit or obtain assurance evidence, and data return or deletion at termination.

### 4.2 Vendor Incident Notification
Vendors must notify MeridianCloud of a security incident affecting MeridianCloud data within 24 hours of discovery.

## 5. Ongoing Oversight and Exit

### 5.1 Monitoring
Business owners report material changes or incidents to GRC. GRC maintains the vendor inventory, including tier and next assessment date.

### 5.2 Offboarding
On termination, vendor access is revoked within 24 hours and the vendor confirms in writing that data has been returned or destroyed.

## 6. Principal Subprocessors
Current Critical vendors are Amazon Web Services (infrastructure hosting), a managed detection and response provider, a transactional email provider and a customer support ticketing provider. Payment processing for subscription invoices is handled by a separate third-party payment processor.

## 7. Exceptions and Limitations
A vendor without an independent assurance report may be approved only through an exception under MC-SEC-002 with compensating controls. MeridianCloud relies on vendor attestations and reports and cannot independently verify every vendor control.
