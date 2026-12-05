# Carbon Platform - Day 16 Checkpoint

## Module
Add Data Module - Local Development Prototype

## Date
27 November 2026

## 1. Implemented Features

### Manual Data Entry
- Tree registration form
- Tree measurement form
- Pydantic input validation
- JSON validation preview

### CSV Upload
- Tree and measurement CSV parsing
- Required-column validation
- Missing-value validation
- Duplicate detection within uploaded files
- File-size and row-count limits

### PostgreSQL Validation
- Foreign-key existence checks
- Existing tree-tag duplicate checks
- Existing measurement duplicate checks
- Date and numerical validation
- Provisional warnings for unusual values
- Read-only validation transactions

### Approval Workflow
- Draft creation
- Draft editing
- Submission for review
- Officer/admin approval and rejection
- Rejection reasons
- Self-review prevention
- Audit event recording
- PostgreSQL transaction handling
- Temporary server-side development tokens

### User Interface
- Add Data forms
- CSV upload page
- Workflow submission and review page

## 2. Database Tables Added

- carbon.add_data_submissions
- carbon.add_data_audit_events

These tables store submission workflow data separately
from the main tree and measurement registries.

## 3. Test Results

Unit tests:
- 55 passed
- 0 failures

Live workflow integration:
- 11 checks passed
- Temporary integration records cleaned up

Manual browser verification:
- Submission 3: approved
- Submission 5: rejected
- Both have 3 audit events

Final registry verification:
- No matching demo tree tags found in carbon.trees

## 4. Verified Workflow

Draft -> Submitted -> Approved

Draft -> Submitted -> Rejected

Submission status changes and audit events were
verified through both the application and PostgreSQL.

## 5. Known Limitations

- Development tokens are not production authentication.
- Approved records are not published to the main registry.
- CSV upload is validation-only; bulk submission is pending.
- Excel import is not yet implemented.
- External API/IoT ingestion is not integrated into this workflow.
- Data-quality badges are not yet implemented.
- Production authorization and deployment hardening remain pending.
- Further integration and security testing is required.

## 6. Test Data

Submission 3 and submission 5 remain in the staging
workflow tables as local demonstration records.

Do not treat these as genuine field observations.

## 7. Next Development Priorities

1. Decide whether to complete remaining Add Data scope.
2. Implement production-compatible authentication.
3. Implement approved-record publishing with safeguards.
4. Complete Excel/bulk integration and quality indicators.
5. Continue Day 17 Trees Module work.

## 8. Overall Assessment

The Day 16 local prototype is functional and verified
for manual entry, CSV validation and staged approval.

The broader Add Data module is not production-ready.
