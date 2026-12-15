# Cloud Infrastructure and Network Security Policy

| Field | Value |
|---|---|
| Document ID | MC-INF-006 |
| Document Title | Cloud Infrastructure and Network Security Policy |
| Version | 3.0 |
| Effective Date | 15 February 2026 |
| Document Owner | Vice President of Platform Engineering |
| Review Frequency | Annual |
| Classification | Internal |

MeridianCloud Technologies is a fictional company. This document is synthetic.

## 1. Purpose and Scope

### 1.1 Scope
This policy covers production cloud accounts, networks, compute, logging and endpoint protection.

### 1.2 Responsibilities
Platform Engineering builds and operates infrastructure. Security Engineering defines baselines. Security Operations monitors and triages alerts.

## 2. Hosting Architecture

### 2.1 Regions
United States tenants are hosted in AWS us-east-2 (Ohio) with disaster recovery in us-west-2 (Oregon). European Union tenants are hosted in eu-central-1 (Frankfurt) with disaster recovery in eu-west-1 (Ireland). Production workloads in each primary region are distributed across three availability zones.

### 2.2 Environment Separation
Production, staging and development run in separate AWS accounts. There is no network peering between production and non-production accounts.

### 2.3 Physical Security
Physical and environmental security of data centres is the responsibility of AWS. MeridianCloud reviews the AWS SOC 2 Type II report annually.

## 3. Network Security

### 3.1 Segmentation
Each virtual private cloud is divided into public, application and data subnets. Only load balancers reside in public subnets. Databases have no public IP addresses and accept connections only from the application tier.

### 3.2 Traffic Filtering
Security groups follow default-deny. All changes to network filtering rules are made through infrastructure as code and require peer review before deployment.

### 3.3 Perimeter Protection
A web application firewall with managed and custom rule sets inspects traffic to all public web and API endpoints. A managed distributed denial-of-service protection service is enabled on public entry points. API requests are rate limited per tenant.

### 3.4 Administrative Access
Engineers reach production only through an identity-aware access gateway that verifies both user identity and device posture. No SSH or remote desktop ports are exposed to the internet.

## 4. Configuration and Compute

### 4.1 Infrastructure as Code
Production resources are provisioned through version-controlled templates. Manual console changes are prohibited except during a declared incident and must be reconciled within 2 business days.

### 4.2 Hardening
Server and container images are built from baselines aligned to CIS Benchmarks. Hosts are immutable and are rebuilt from current images at least every 30 days.

### 4.3 Posture Monitoring
A cloud security posture management tool evaluates configuration continuously and raises tickets for deviations.

## 5. Logging, Monitoring and Endpoint Protection

### 5.1 Central Logging
Cloud control plane, network flow, application and authentication logs are sent to a central security information and event management (SIEM) platform in a dedicated logging account where they cannot be altered by production administrators.

### 5.2 Continuous Monitoring
A managed detection and response provider monitors security alerts 24 hours a day, 7 days a week, and escalates to the on-call Security Operations engineer.

### 5.3 Endpoint Detection
Endpoint detection and response agents are installed on all company laptops and production hosts. Personal devices are not permitted to access production systems or Customer Data.

## 6. Exceptions and Limitations
Exceptions follow MC-SEC-002. Controls operated by AWS are relied upon through its independent assurance reports and are not tested directly by MeridianCloud.
