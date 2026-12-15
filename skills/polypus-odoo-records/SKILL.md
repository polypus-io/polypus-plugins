---
name: polypus-odoo-records
description: Search or change Odoo records through Polypus. Use when the user wants to find, open, create, update, or delete a business record on an instance they can access.
---

Run `polypus-odoo-environment` first when this turn does not already have a `server_id` and a company id from `odoo_list_companies`.

Search and read:

1. Call `odoo_search_records` or `odoo_read_record` only when that company's `operations` include `read`.
2. Always send `server_id` and `company_id` as integers from the environment. Never omit `company_id`. Never send `0` or `false`.
3. `domain` is a list of triplets or is omitted. `fields` is a list of technical names. `limit` is an integer up to 80.
4. There is no tool that calls an arbitrary model method.

Create, update, and delete:

1. Do not call `odoo_create_record`, `odoo_write_record`, or `odoo_unlink_record` until the user confirms in this turn. Show the model, the company name, and the values or the record id. Wait for a clear yes.
2. Call the tool only when that company's `operations` include `create`, `write`, or `unlink`.
3. If the server says the model is blocked by administration, stop. Do not retry. Do not try another company.
4. If the call is rejected, do not retry it with a different `company_id`.
5. Reply with the record id and what changed. Do not paste the full tool payload.
