PRAGMA foreign_keys = ON;

CREATE TABLE reps (
    rep_id TEXT PRIMARY KEY, name TEXT NOT NULL,
    territory TEXT NOT NULL UNIQUE, ramp_pct INTEGER NOT NULL CHECK (ramp_pct BETWEEN 1 AND 100)
);
CREATE TABLE accounts (
    account_id TEXT PRIMARY KEY, name TEXT NOT NULL, domain TEXT NOT NULL UNIQUE,
    region TEXT NOT NULL, employees INTEGER NOT NULL CHECK (employees > 0),
    potential_cents INTEGER NOT NULL CHECK (potential_cents > 0)
);
CREATE TABLE opportunities (
    opportunity_id TEXT PRIMARY KEY, account_id TEXT NOT NULL REFERENCES accounts,
    rep_id TEXT NOT NULL REFERENCES reps, created_date TEXT NOT NULL,
    motion TEXT NOT NULL CHECK (motion IN ('New', 'Expansion')),
    next_step TEXT NOT NULL
);
CREATE TABLE quotes (
    opportunity_id TEXT PRIMARY KEY REFERENCES opportunities,
    seats INTEGER NOT NULL, unit_cents INTEGER NOT NULL, discount_bps INTEGER NOT NULL,
    term_months INTEGER NOT NULL, services_cents INTEGER NOT NULL,
    payment_days INTEGER NOT NULL, custom_terms INTEGER NOT NULL,
    approved_routes TEXT NOT NULL
);
CREATE TABLE snapshots (
    snapshot_date TEXT NOT NULL,
    opportunity_id TEXT NOT NULL REFERENCES opportunities,
    stage TEXT NOT NULL CHECK (stage IN ('Discovery','Evaluation','Proposal','Negotiation','Closed Won','Closed Lost')),
    close_date TEXT NOT NULL, amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    PRIMARY KEY (snapshot_date, opportunity_id)
);
CREATE TABLE crm_intake (
    source_id TEXT PRIMARY KEY, domain TEXT NOT NULL, account_id TEXT NOT NULL,
    stage TEXT NOT NULL, close_date TEXT NOT NULL, amount TEXT NOT NULL, next_step TEXT NOT NULL
);
