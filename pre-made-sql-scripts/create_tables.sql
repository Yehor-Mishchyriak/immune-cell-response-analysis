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

CREATE VIEW cell_frequencies AS
WITH totals AS (
    SELECT *, b_cell + cd8_t_cell + cd4_t_cell + nk_cell + monocyte AS total_count
    FROM samples
), counts AS (
    SELECT sample, total_count, 'b_cell' AS population, b_cell AS count FROM totals
    UNION ALL SELECT sample, total_count, 'cd8_t_cell', cd8_t_cell FROM totals
    UNION ALL SELECT sample, total_count, 'cd4_t_cell', cd4_t_cell FROM totals
    UNION ALL SELECT sample, total_count, 'nk_cell', nk_cell FROM totals
    UNION ALL SELECT sample, total_count, 'monocyte', monocyte FROM totals
)
SELECT sample, total_count, population, count,
       100.0 * count / NULLIF(total_count, 0) AS percentage
FROM counts;
