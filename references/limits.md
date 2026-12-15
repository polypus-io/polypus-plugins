# Limits

These rules apply to every user. The companies and agents change per grant; the refusals below do not.

## Token

- Scopes in this version: `odoo.read`, `odoo.write`, `agents.execute`.
- Access token: 600 seconds. Refresh token: 30 days, rotated on each use. A reused refresh token revokes that authorization.
- Installing the plugin does not create a grant.

## Odoo tools

Allowed tools: `odoo_list_instances`, `odoo_list_companies`, `odoo_search_records`, `odoo_read_record`, `odoo_create_record`, `odoo_write_record`, `odoo_unlink_record`.

- `company_id` is an integer returned by `odoo_list_companies` for that `server_id`. Never `0`, never `false`, never omitted.
- Create, write, and unlink run only when that company's `operations` include them, and only after the user confirms in the same turn.
- A rejected call is not retried with another company.
- There is no arbitrary method call.

The server blocks writes to these models. Read stays allowed:

`ir.config_parameter`, `ir.default`, `ir.property`, `ir.mail_server`, `ir.sequence`, `ir.sequence.date_range`, `ir.cron`, `ir.module.module`, `ir.module.category`, `ir.rule`, `ir.model.access`, `ir.filters`, `res.company`, `res.company.ldap`, `res.users`, `res.users.settings`, `res.config`, `res.config.settings`, `ir.model`, `ir.model.fields`, `ir.model.data`, `ir.model.constraint`, `ir.model.relation`, `ir.model.inherit`, `res.groups`, `ir.actions.server`, `base.automation`, `ir.cron.trigger`, `ir.module.module.dependency`, `decimal.precision`, `res.currency`, `fetchmail.server`, `ir.ui.view`, `auth.oauth.provider`.

A grant may block more models. Those extra names come from the server error, not from this file.

## Agents

Allowed tools: `agents_list`, `agents_submit`, `agents_get`.

- The tool is absent when this user has no executable agent.
- `agents_get` reads only tasks this user sent.
- The bridge host is chosen by the server. Ports 8069, 8765, and 8766 are rejected. A waited call stops at 600 seconds. The connection attempt stops at 10 seconds.

## Not in this version

Mailbox tools and site-login tools are not part of this plugin version. Do not ask the user for a mailbox password or a site password.
