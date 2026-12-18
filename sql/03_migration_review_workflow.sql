-- =====================================================================
-- 03_migration_review_workflow.sql
-- Adds the database-driven term status transition matrix used by the
-- two-tier review workflow and the scoring/publishing lifecycle.
--
-- Run AFTER 01_schema.sql and 02_seed.sql.
-- Idempotent: safe to run more than once.
-- =====================================================================

USE student_evaluation;

CREATE TABLE IF NOT EXISTS term_status_transition (
  id         BIGINT      NOT NULL AUTO_INCREMENT,
  from_status VARCHAR(20) NOT NULL,
  to_status   VARCHAR(20) NOT NULL,
  note       VARCHAR(200) NULL,
  created_at DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_term_transition (from_status, to_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- OPEN -> REVIEW_L1 : submissions close, tier-1 review starts.
-- REVIEW_L2 -> CALCULATED is used by POST /api/results/calculate, not by the
-- manual status endpoint.
-- PUBLISHED / CALCULATED -> REVIEW_L* : "move the term back" for audited
-- corrections and recalculation.
INSERT IGNORE INTO term_status_transition (from_status, to_status, note) VALUES
('OPEN',        'REVIEW_L1',  'Close submissions and open tier-1 review'),
('REVIEW_L1',   'OPEN',       'Reopen submissions during tier-1 review'),
('REVIEW_L1',   'REVIEW_L2',  'Hand approved applications to the advisor'),
('REVIEW_L2',   'REVIEW_L1',  'Send applications back to the class representative'),
('REVIEW_L2',   'CALCULATED', 'Calculate and rank results (results endpoint only)'),
('CALCULATED',  'PUBLISHED',  'Publish the frozen ranking'),
('CALCULATED',  'REVIEW_L2',  'Move back for further review before recalculation'),
('CALCULATED',  'REVIEW_L1',  'Move back to tier 1'),
('CALCULATED',  'ARCHIVED',   'Archive without publishing'),
('PUBLISHED',   'REVIEW_L2',  'Reopen a published term at tier 2'),
('PUBLISHED',   'REVIEW_L1',  'Reopen a published term at tier 1'),
('PUBLISHED',   'ARCHIVED',   'Archive a published term');
