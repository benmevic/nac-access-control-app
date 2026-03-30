FROM freeradius/freeradius-server:latest-3.2

COPY mods-enabled/sql      /etc/freeradius/mods-enabled/sql
COPY mods-enabled/rest     /etc/freeradius/mods-enabled/rest
COPY sites-enabled/default /etc/freeradius/sites-enabled/default
COPY policy.d/mab          /etc/freeradius/policy.d/mab
COPY clients.conf          /etc/freeradius/clients.conf