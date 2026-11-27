# AshkanERP — Enterprise Resource Planning Platform

> **A production-oriented, modular ERP platform combining enterprise business processes with AI-assisted operations, workflow automation, observability, disaster recovery, and secure self-healing capabilities.**

![Status](https://img.shields.io/badge/status-active%20development-blue)
![Architecture](https://img.shields.io/badge/architecture-modular%20enterprise-green)
![Backend](https://img.shields.io/badge/backend-Python%20%7C%20FastAPI-blue)
![Frontend](https://img.shields.io/badge/frontend-Angular-red)
![Database](https://img.shields.io/badge/database-PostgreSQL-blue)
![Security](https://img.shields.io/badge/security-RBAC%20%7C%20JWT-orange)
![Testing](https://img.shields.io/badge/testing-automated-success)

## Overview

**AshkanERP** is a large-scale enterprise resource planning platform designed with a modular architecture and a strong focus on maintainability, security, automation, resilience, and operational excellence.

The platform brings together traditional ERP capabilities with modern engineering practices and AI-assisted operational tooling.

The project is developed incrementally through well-defined engineering phases, with each phase extending the existing platform while preserving architectural consistency.

---

## Engineering Highlights

- Modular enterprise architecture
- Angular-based frontend
- Python / FastAPI backend
- PostgreSQL-oriented data architecture
- RESTful API design
- JWT-based authentication
- Role-Based Access Control (RBAC)
- Permission-driven authorization
- Audit logging
- Workflow and approval management
- Business process automation
- AI-assisted operational intelligence
- Observability and monitoring
- Disaster Recovery capabilities
- Incident intelligence
- Self-healing architecture
- Safe remediation orchestration
- Staging execution adapters
- Idempotent operations
- Preflight validation
- Post-action health checks
- Human approval gates for sensitive operations
- Bilingual Persian / English experience
- RTL / LTR support
- Responsive enterprise UI/UX

---

# Architecture

The platform follows a modular architecture designed to separate business domains, infrastructure concerns, security boundaries, and operational capabilities.

```text
                    ┌─────────────────────────┐
                    │       Angular UI        │
                    │   RTL / LTR • i18n      │
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │       API Layer          │
                    │        FastAPI            │
                    └────────────┬────────────┘
                                 │
              ┌──────────────────┼──────────────────┐
              │                  │                  │
              ▼                  ▼                  ▼
       ┌─────────────┐    ┌─────────────┐   ┌─────────────┐
       │ ERP Domains │    │ AI / Workflow│   │ Security    │
       │             │    │ Automation   │   │ & Audit     │
       └─────────────┘    └─────────────┘   └─────────────┘
              │                  │                  │
              └──────────────────┼──────────────────┘
                                 ▼
                    ┌─────────────────────────┐
                    │      Data Layer         │
                    │ PostgreSQL / SQLAlchemy │
                    └─────────────────────────┘

                    Operational Control Plane

       ┌────────────────────────────────────────────┐
       │ Observability → DR → Incident Intelligence │
       │ → Self-Healing → Remediation Orchestration │
       └────────────────────────────────────────────┘
```

---

# Core ERP Domains

The platform is designed around major enterprise business domains including:

### CRM
- Customers
- Contacts
- Leads
- Opportunities
- Customer lifecycle management

### Sales
- Quotations
- Orders
- Sales workflows
- Revenue tracking

### Procurement
- Suppliers
- Purchase requests
- Purchase orders
- Procurement workflows

### Inventory
- Warehouses
- Stock management
- Inventory movements
- Operational tracking

### Accounting & Finance
- Accounts
- Journal entries
- Financial transactions
- Reporting
- Closing workflows
- Financial statements

### Human Resources
- Employees
- Payroll
- Organizational structures
- HR processes

### Projects & Assets
- Project management
- Tasks
- Resources
- Asset management

### Reporting & BI
- Operational dashboards
- KPIs
- Business intelligence
- Analytical reporting

---

# AI & Intelligent Operations

One of the major goals of AshkanERP is to move beyond traditional ERP functionality.

The platform includes an operational intelligence layer designed to assist with:

- Incident detection
- Incident classification
- Operational recommendations
- Process intelligence
- Workflow optimization
- Autonomous operational proposals
- Self-healing policies
- Remediation planning
- Risk-aware execution
- Post-action verification

AI-driven operations are intentionally designed around **guardrails and human oversight** rather than unrestricted autonomous access.

---

# Resilience & Disaster Recovery

AshkanERP includes a dedicated resilience architecture covering:

- Disaster recovery planning
- Backup strategies
- Recovery validation
- Incident intelligence
- DR command-center concepts
- Recovery orchestration
- Health validation
- Operational readiness checks
- Incident lifecycle management

The architecture separates **planning**, **approval**, **execution**, and **verification** to reduce operational risk.

---

# Self-Healing Architecture

The self-healing subsystem allows operational signals to be transformed into controlled remediation proposals.

The lifecycle is conceptually:

```text
Signal
   ↓
Detection
   ↓
Classification
   ↓
Policy Evaluation
   ↓
Remediation Proposal
   ↓
Preflight Validation
   ↓
Human Approval
   ↓
Controlled Execution
   ↓
Health Check
   ↓
Audit / Result
```

Sensitive operations are deliberately protected by policy and approval boundaries.

---

# Safe Remediation

The remediation orchestration layer introduces controlled execution adapters.

Current architecture includes foundations for:

- Docker staging operations
- Kubernetes staging operations
- Target allowlists
- Execution policies
- Dry-run mode
- Idempotency
- Timeouts
- Retry limits
- Preflight validation
- Post-action health checks
- Execution audit logs
- Human approval gates

Production-impacting actions are not enabled by default.

This design follows the principle:

> **Automation should increase operational reliability without removing operational control.**

---

# Security

Security is treated as a first-class architectural concern.

Key capabilities include:

- JWT authentication
- Role-Based Access Control
- Fine-grained permissions
- Protected API routes
- Administrative approval boundaries
- Audit logging
- Secure integration tokens
- Environment-based secrets
- Restricted operational actions
- Allowlist-based execution
- Idempotency controls
- Separation of planning and execution

The platform avoids unrestricted execution of arbitrary user-provided shell commands.

---

# Internationalization

AshkanERP is designed as a bilingual enterprise application.

### Persian

- Default language
- RTL interface
- Persian UI terminology
- Persian date/currency presentation where applicable

### English

- LTR interface
- English UI
- International enterprise terminology

The architecture is designed so additional languages can be introduced without rewriting business logic.

---

# Frontend

The frontend is built with **Angular** and focuses on enterprise usability.

Key UI principles:

- Responsive layouts
- Modular feature architecture
- Reusable components
- Consistent design system
- Accessibility-aware interaction patterns
- RTL/LTR support
- Localization
- Enterprise dashboards
- Data tables
- Forms and validation
- Role-aware navigation

The visual language aims to balance professional enterprise software with a modern and engaging user experience.

---

# Backend

The backend is built with **Python and FastAPI**.

Core principles include:

- Modular API design
- Separation of concerns
- Service-layer architecture
- ORM-based persistence
- Validation
- Authentication middleware
- Authorization
- Structured error handling
- Database migrations
- Automated testing

---

# Database

The application is designed around PostgreSQL for production environments.

The data layer uses:

- SQLAlchemy
- Alembic migrations
- Relational data modeling
- Transaction boundaries
- Referential integrity
- Migration-based schema evolution

---

# Development Methodology

AshkanERP is developed incrementally through controlled engineering phases.

Each phase follows a repeatable workflow:

```text
Requirements
     ↓
Architecture
     ↓
Implementation
     ↓
Integration
     ↓
Testing
     ↓
Validation
     ↓
Documentation
     ↓
Release Package
```

This approach makes it possible to evolve a large system while maintaining architectural continuity.

---

# Quality & Engineering Practices

The project emphasizes:

- Clean Code
- SOLID principles
- Separation of concerns
- Reusable components
- Explicit domain boundaries
- Defensive programming
- Secure defaults
- Automated validation
- Migration discipline
- API consistency
- Documentation
- Testable services

---

# Project Structure

A simplified structure:

```text
ashkan-erp-enterprise-platform/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── services/
│   │   ├── schemas/
│   │   └── main.py
│   │
│   ├── alembic/
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   └── src/
│       └── app/
│           ├── core/
│           ├── features/
│           ├── shared/
│           └── app.routes.ts
│
├── monitoring/
├── docs/
├── scripts/
├── docker-compose.yml
├── .env.example
└── README.md
```

---

# Running Locally

## Backend

```bash
cd backend

python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt

alembic upgrade head

uvicorn app.main:app --reload
```

## Frontend

```bash
cd frontend

npm install

ng serve
```

The frontend can then be accessed through the Angular development server.

---

# Configuration

Copy the example environment configuration:

```bash
copy .env.example .env
```

For production environments, secrets should be provided through a secure secret-management mechanism rather than committed to source control.

---

# Testing

Backend validation can be performed with:

```bash
python -m compileall -q backend
```

and the project's automated test suite.

Database migrations can be checked with:

```bash
cd backend
alembic heads
alembic history
```

---

# Current Development Status

AshkanERP is an **active development project**.

The platform has progressed through multiple architectural phases, continuously expanding from core ERP functionality toward:

```text
ERP
 ↓
Workflow Automation
 ↓
Business Process Intelligence
 ↓
AI Operations
 ↓
Observability
 ↓
Disaster Recovery
 ↓
Incident Intelligence
 ↓
Self-Healing
 ↓
Safe Remediation Orchestration
```

---

# Engineering Philosophy

AshkanERP is built around several principles:

### 1. Security by Design

Security should be part of the architecture rather than an afterthought.

### 2. Automation with Guardrails

Automation should reduce repetitive operational work while preserving control over sensitive actions.

### 3. Observability First

A system should be observable before it attempts to become autonomous.

### 4. Human-in-the-Loop

High-risk operational decisions should remain subject to explicit authorization.

### 5. Incremental Architecture

Large enterprise systems should evolve through controlled, testable increments.

### 6. Maintainability

Readable and modular code is preferred over unnecessary complexity.

---

# Why This Project Matters

AshkanERP is not intended to be only a CRUD-based ERP application.

The project explores how modern enterprise software can combine:

**Business Applications + AI + Automation + Security + Observability + Resilience**

into a single coherent platform.

It demonstrates practical engineering concepts relevant to modern enterprise environments, including:

- Enterprise architecture
- Backend engineering
- Frontend engineering
- Distributed-system concepts
- Security engineering
- DevOps
- Observability
- Reliability engineering
- AI-assisted operations
- Workflow automation

---

# Roadmap

Planned areas of continued development include:

- Advanced remediation adapters
- Expanded Kubernetes integration
- Advanced policy engines
- Operational analytics
- AI-assisted root-cause analysis
- Advanced workflow orchestration
- Enterprise integrations
- Performance optimization
- Production deployment hardening
- Advanced testing and CI/CD
- Additional localization

---

# Author

**Ashkan Motaei**

Software Engineer focused on:

- Enterprise Applications
- Backend Engineering
- Frontend Engineering
- Python
- FastAPI
- Angular
- Database Systems
- AI-assisted Software Engineering
- Automation
- Cloud & DevOps
- Reliability Engineering

---

# License

License information will be defined according to the intended distribution and deployment model of the project.
