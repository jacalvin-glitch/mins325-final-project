# mins325-final-project
mins 325 final project repository

# Customer Data Validation Tool

A tool that checks customer records for
formatting errors before they enter a business system.

## Business Problem

Customer records get into business systems through sign-up forms, imported
spreadsheets, and manual entry, and a large share arrive malformed — mistyped
email addresses, phone numbers missing digits, ZIP codes with four characters,
customer IDs that don't match the company's format. Bad records cause failed
shipments, undeliverable email, and reports that silently undercount. The errors
are cheap to catch at intake and expensive to find later, but most small
businesses have no check between the form and the database.

## Intended User

Office staff and student workers at a small business who import or key in
customer records and need to know which rows are wrong before uploading them.
A secondary user is the analyst who receives a spreadsheet from an outside
source and wants a quick quality check on it.

## Proposed Features

1. **Batch validation with an error report** — The user points the tool at a
   file of customer records and gets back a summary of how many passed, plus a
   per-record list of exactly which fields failed and why, so the bad rows can
   be fixed instead of the whole file being rejected.

2. **Configurable validation rules** — The customer ID pattern, minimum age, and
   required fields are defined in one place at the top of the script, so a
   business with a different ID format can adapt the tool without rewriting the
   validation logic.

## Data Note

All customer data in this repository is **synthetic** and generated for
coursework. No real customer records, credentials, API tokens, or service
account files are stored here.
