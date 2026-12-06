PRAGMA foreign_keys = ON;

CREATE TABLE subjects (
    subject   TEXT PRIMARY KEY NOT NULL,
    project   TEXT NOT NULL,
    condition TEXT NOT NULL,
    age       INTEGER NOT NULL,
    sex       TEXT NOT NULL,
    treatment TEXT NOT NULL,
    response  TEXT CHECK (response IN ('yes', 'no'))
);

CREATE TABLE samples (
    sample                    TEXT PRIMARY KEY NOT NULL,
    subject                   TEXT NOT NULL REFERENCES subjects(subject),
    sample_type               TEXT NOT NULL,
    time_from_treatment_start INTEGER NOT NULL,
    b_cell                    INTEGER NOT NULL CHECK (b_cell >= 0),
    cd8_t_cell                INTEGER NOT NULL CHECK (cd8_t_cell >= 0),
    cd4_t_cell                INTEGER NOT NULL CHECK (cd4_t_cell >= 0),
    nk_cell                   INTEGER NOT NULL CHECK (nk_cell >= 0),
    monocyte                  INTEGER NOT NULL CHECK (monocyte >= 0)
);