---
name: polypus-odoo-environment
description: Set up an Odoo working environment in Polypus. Use when the user asks which instances or companies they can use, wants to pick a company, or asks what operations that company allows.
---

Build the environment from the connector. Do not type a host, a database name, or a company id from memory.

1. Call `odoo_list_instances`. Keep `server_id`, `name`, and `url` for each row.
2. If the user did not name an instance and more than one row came back, ask which one. Use the `name` from the list.
3. Call `odoo_list_companies` with that `server_id`. The integers in that response are the only company ids for later calls.
4. For each company, keep `id`, `name`, and `operations`.
5. Reply with a short session card: instance name, company names, and the operations each company allows (`read`, `create`, `write`, `unlink`). Do not paste the raw JSON.
6. If the company the user named is not in the list, say it is not in this access. Do not call another tool with a guessed id.
7. A record whose `company_id` is false on the remote system is shared across the granted companies. That is not the integer 0. Tool calls still send one integer from step 3.
