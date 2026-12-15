# Business Continuity and Disaster Recovery Plan

| Field | Value |
|---|---|
| Document ID | MC-BCP-009 |
| Document Title | Business Continuity and Disaster Recovery Plan |
| Version | 3.1 |
| Effective Date | 1 September 2026 |
| Document Owner | Vice President of Platform Engineering |
| Review Frequency | Annual |
| Classification | Internal |

MeridianCloud Technologies is a fictional company. This document is synthetic.

## 1. Purpose and Scope

### 1.1 Scope
This plan covers continuity of business operations and recovery of the production platform.

### 1.2 Responsibilities
The Vice President of Platform Engineering owns technical recovery. Department heads maintain continuity procedures for their functions. The Chief Technology Officer or the CISO may declare a disaster.

## 2. Business Impact Analysis

### 2.1 Frequency
A business impact analysis is performed annually and determines service tiers and recovery priorities.

### 2.2 Recovery Objectives
| Service | Tier | Recovery Time Objective | Recovery Point Objective |
|---|---|---|---|
| MeridianFlow | Tier 1 | 4 hours | 15 minutes |
| MeridianVault | Tier 1 | 4 hours | 15 minutes |
| Integration Hub | Tier 2 | 8 hours | 1 hour |

### 2.3 Availability Commitment
The standard service level agreement commits to 99.9% monthly availability, excluding scheduled maintenance.

## 3. Resilience

### 3.1 High Availability
Production databases use synchronous replication across availability zones with automatic failover.

### 3.2 Regional Recovery
Each primary region has a designated recovery region, listed in MC-INF-006. Regional failover is a manual decision following a disaster declaration.

## 4. Backups

### 4.1 Schedule and Retention
Databases use continuous point-in-time recovery, supplemented by daily snapshots. All backups are retained for 35 days and then deleted automatically.

### 4.2 Protection
Backups are copied to the recovery region in the same jurisdiction, held in a separate backup account and protected by object lock so that they cannot be altered or deleted during the retention period. Encryption follows MC-DAT-004.

### 4.3 Restore Testing
A restore from backup is tested quarterly and the results, including elapsed time, are recorded.

## 5. Testing and Maintenance

### 5.1 Disaster Recovery Exercise
A regional failover exercise is conducted at least once per year and its results are compared with the recovery objectives. Gaps are tracked as corrective actions.

### 5.2 Continuity Tabletop
A business continuity tabletop exercise is held annually and covers loss of an office, loss of a key supplier and widespread staff unavailability.

## 6. Workforce Continuity

### 6.1 Remote Working
All critical roles can be performed remotely. The Denver and Pune offices host no production infrastructure, so loss of an office does not interrupt the platform.

## 7. Exceptions and Limitations
Recovery objectives are targets for a regional disaster and are not contractual guarantees unless stated in the customer agreement. Customer-side integrations and third-party systems connected through Integration Hub are excluded.
