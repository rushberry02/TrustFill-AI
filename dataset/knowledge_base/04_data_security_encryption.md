# Data Classification and Encryption Policy

| Field | Value |
|---|---|
| Document ID | MC-DAT-004 |
| Document Title | Data Classification and Encryption Policy |
| Version | 3.4 |
| Effective Date | 1 May 2026 |
| Document Owner | Director of Security Engineering |
| Review Frequency | Annual |
| Classification | Internal |

MeridianCloud Technologies is a fictional company. This document is synthetic.

## 1. Purpose and Scope

### 1.1 Scope
This policy covers classification, handling, encryption, retention and disposal of information held by MeridianCloud.

### 1.2 Responsibilities
Data owners assign classifications. Security Engineering sets cryptographic standards. Platform Engineering implements storage, key and deletion controls.

## 2. Classification

### 2.1 Levels
- Public: approved for release.
- Internal: routine business information.
- Confidential: sensitive business information such as contracts, financials and employee records.
- Restricted: Customer Data, authentication secrets and cryptographic material.

### 2.2 Default Handling
All Customer Data is classified as Restricted regardless of its content. Unlabelled information is treated as Internal.

## 3. Encryption

### 3.1 Data at Rest
All Restricted and Confidential data stored in production, including databases, object storage, search indexes and backups, is encrypted using AES-256.

### 3.2 Data in Transit
Data transmitted over public networks is protected with TLS 1.2 or higher, and TLS 1.3 is preferred. SSL, TLS 1.0 and TLS 1.1 are disabled. Traffic between services inside the production network is also encrypted with TLS.

### 3.3 Endpoints
Company laptops use full-disk encryption enforced through mobile device management. Writing Restricted data to removable media is prohibited and technically blocked.

## 4. Key Management

### 4.1 Key Storage
Encryption keys are generated and stored in AWS Key Management Service. Plaintext key material is never written to disk or source code.

### 4.2 Envelope Encryption
MeridianVault uses envelope encryption with a unique data encryption key for each tenant.

### 4.3 Rotation and Destruction
Key encryption keys are rotated automatically every 12 months. A suspected key compromise triggers immediate rotation under the Incident Response Plan. Scheduled key deletion has a 30-day waiting period.

### 4.4 Separation of Duties
Key administrators cannot use keys to decrypt data, and all key usage is logged.

## 5. Data Handling

### 5.1 Non-Production Environments
Production Customer Data must not be copied to or used in development, test or staging environments. These environments use synthetic data only.

### 5.2 Tenant Separation
The multi-tenant data layer enforces separation using a tenant identifier checked by the application and by database row-level security.

### 5.3 Support Access
Support staff may view Customer Data only when the customer grants time-limited access from within the tenant. Such access expires after 72 hours at most and is recorded in the tenant audit log.

## 6. Retention and Disposal

### 6.1 Customer Data During the Subscription
Customer Data is retained for the term of the subscription, subject to retention rules that the customer configures.

### 6.2 End of Contract
After termination, customers have a 30-day export window. Customer Data is deleted from production systems within 60 days after the export window closes.

### 6.3 Backups
Deleted data persists in encrypted backups until those backups expire under the backup retention period defined in MC-BCP-009. Individual records are not selectively purged from backups.

### 6.4 Logs
Security and audit logs are retained for 12 months, of which the most recent 90 days are immediately searchable and the remainder archived.

### 6.5 Confirmation and Media
A written certificate of deletion is provided on request. Physical media sanitisation in production facilities is performed by AWS as the infrastructure provider.

## 7. Exceptions and Limitations
Exceptions follow MC-SEC-002. No exception is permitted to Section 5.1. Data that customers export or transmit to their own systems is outside MeridianCloud's control.
