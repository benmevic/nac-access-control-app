CREATE TABLE IF NOT EXISTS radcheck (
    id          SERIAL PRIMARY KEY,
    username    VARCHAR(64) NOT NULL,
    attribute   VARCHAR(64) NOT NULL DEFAULT 'Cleartext-Password',
    op          VARCHAR(2)  NOT NULL DEFAULT ':=',
    value       VARCHAR(253) NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_radcheck_username ON radcheck(username);

CREATE TABLE IF NOT EXISTS radreply (
    id          SERIAL PRIMARY KEY,
    username    VARCHAR(64) NOT NULL,
    attribute   VARCHAR(64) NOT NULL,
    op          VARCHAR(2)  NOT NULL DEFAULT '=',
    value       VARCHAR(253) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_radreply_username ON radreply(username);

CREATE TABLE IF NOT EXISTS radusergroup (
    id          SERIAL PRIMARY KEY,
    username    VARCHAR(64) NOT NULL,
    groupname   VARCHAR(64) NOT NULL,
    priority    INTEGER     NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_radusergroup_username ON radusergroup(username);

CREATE TABLE IF NOT EXISTS radgroupreply (
    id          SERIAL PRIMARY KEY,
    groupname   VARCHAR(64) NOT NULL,
    attribute   VARCHAR(64) NOT NULL,
    op          VARCHAR(2)  NOT NULL DEFAULT '=',
    value       VARCHAR(253) NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_radgroupreply_groupname ON radgroupreply(groupname);

CREATE TABLE IF NOT EXISTS radacct (
    radacctid           BIGSERIAL PRIMARY KEY,
    acctsessionid       VARCHAR(64)  NOT NULL,
    acctuniqueid        VARCHAR(32)  NOT NULL UNIQUE,
    username            VARCHAR(64)  NOT NULL,
    nasipaddress        INET         NOT NULL,
    nasportid           VARCHAR(15),
    nasporttype         VARCHAR(32),
    acctstarttime       TIMESTAMPTZ,
    acctstoptime        TIMESTAMPTZ,
    acctsessiontime     INTEGER,
    acctauthentic       VARCHAR(32),
    acctinputoctets     BIGINT       DEFAULT 0,
    acctoutputoctets    BIGINT       DEFAULT 0,
    calledstationid     VARCHAR(50),
    callingstationid    VARCHAR(50),
    acctterminatecause  VARCHAR(32),
    servicetype         VARCHAR(32),
    framedipaddress     INET,
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_radacct_username ON radacct(username);
CREATE INDEX IF NOT EXISTS idx_radacct_acctsessionid ON radacct(acctsessionid);

CREATE TABLE IF NOT EXISTS nas (
    id          SERIAL PRIMARY KEY,
    nasname     VARCHAR(128) NOT NULL,
    shortname   VARCHAR(32),
    type        VARCHAR(30)  DEFAULT 'other',
    ports       INTEGER,
    secret      VARCHAR(60)  NOT NULL,
    description VARCHAR(200)
);

INSERT INTO radgroupreply (groupname, attribute, op, value) VALUES
  ('admin',    'Tunnel-Type',             ':=', '13'),
  ('admin',    'Tunnel-Medium-Type',      ':=', '6'),
  ('admin',    'Tunnel-Private-Group-Id', ':=', '10'),
  ('employee', 'Tunnel-Type',             ':=', '13'),
  ('employee', 'Tunnel-Medium-Type',      ':=', '6'),
  ('employee', 'Tunnel-Private-Group-Id', ':=', '20'),
  ('guest',    'Tunnel-Type',             ':=', '13'),
  ('guest',    'Tunnel-Medium-Type',      ':=', '6'),
  ('guest',    'Tunnel-Private-Group-Id', ':=', '30'),
  ('guest',    'Session-Timeout',         ':=', '3600');

INSERT INTO radcheck (username, attribute, op, value) VALUES
  ('admin1',              'Cleartext-Password', ':=', 'Admin@1234'),
  ('employee1',           'Cleartext-Password', ':=', 'Emp@1234'),
  ('guest1',              'Cleartext-Password', ':=', 'Guest@1234'),
  ('aa:bb:cc:dd:ee:ff',   'Cleartext-Password', ':=', 'aa:bb:cc:dd:ee:ff');

INSERT INTO radusergroup (username, groupname, priority) VALUES
  ('admin1',            'admin',    1),
  ('employee1',         'employee', 1),
  ('guest1',            'guest',    1),
  ('aa:bb:cc:dd:ee:ff', 'employee', 1);

INSERT INTO nas (nasname, shortname, type, secret, description) VALUES
  ('127.0.0.1', 'localhost', 'other', 'testing123', 'Local test NAS');
