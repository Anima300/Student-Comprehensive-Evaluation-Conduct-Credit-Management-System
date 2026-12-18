-- =====================================================================
-- Student Comprehensive Evaluation & Conduct Credit Management System
-- 01_schema.sql : database and the 14 core tables
--
-- Target: MySQL 8.0+
-- Usage : mysql -uroot -p < sql/01_schema.sql
--         mysql -uroot -p < sql/02_seed.sql
--         mysql -uroot -p < sql/03_migration_review_workflow.sql
-- =====================================================================

CREATE DATABASE IF NOT EXISTS student_evaluation
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE student_evaluation;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS audit_log;
DROP TABLE IF EXISTS student_term_result;
DROP TABLE IF EXISTS deduction_record;
DROP TABLE IF EXISTS base_score_record;
DROP TABLE IF EXISTS application_review_log;
DROP TABLE IF EXISTS bonus_application;
DROP TABLE IF EXISTS scoring_rule;
DROP TABLE IF EXISTS evaluation_category;
DROP TABLE IF EXISTS evaluation_term;
DROP TABLE IF EXISTS student_profile;
DROP TABLE IF EXISTS advisor_class;
DROP TABLE IF EXISTS class_info;
DROP TABLE IF EXISTS sys_user;
DROP TABLE IF EXISTS major;

SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- Organization
-- ---------------------------------------------------------------------
CREATE TABLE major (
  id          BIGINT       NOT NULL AUTO_INCREMENT,
  name        VARCHAR(100) NOT NULL,
  code        VARCHAR(30)  NOT NULL,
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_major_name (name),
  UNIQUE KEY uk_major_code (code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sys_user (
  id          BIGINT       NOT NULL AUTO_INCREMENT,
  username    VARCHAR(60)  NOT NULL,
  password    VARCHAR(100) NOT NULL,
  real_name   VARCHAR(100) NOT NULL,
  role        VARCHAR(20)  NOT NULL COMMENT 'STUDENT | REP | ADVISOR | ADMIN',
  status      VARCHAR(20)  NOT NULL DEFAULT 'ACTIVE' COMMENT 'ACTIVE | DISABLED',
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_user_username (username),
  KEY idx_user_role (role),
  KEY idx_user_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE class_info (
  id          BIGINT       NOT NULL AUTO_INCREMENT,
  name        VARCHAR(100) NOT NULL,
  major_id    BIGINT       NOT NULL,
  grade       INT          NULL,
  rep_user_id BIGINT       NULL COMMENT 'the class representative (role REP) assigned to this class',
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_class_major_name (major_id, name),
  UNIQUE KEY uk_class_rep (rep_user_id),
  KEY idx_class_major (major_id),
  CONSTRAINT fk_class_major FOREIGN KEY (major_id) REFERENCES major (id),
  CONSTRAINT fk_class_rep FOREIGN KEY (rep_user_id) REFERENCES sys_user (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE advisor_class (
  id          BIGINT   NOT NULL AUTO_INCREMENT,
  advisor_id  BIGINT   NOT NULL,
  class_id    BIGINT   NOT NULL,
  created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_advisor_class (advisor_id, class_id),
  KEY idx_ac_class (class_id),
  CONSTRAINT fk_ac_advisor FOREIGN KEY (advisor_id) REFERENCES sys_user (id) ON DELETE CASCADE,
  CONSTRAINT fk_ac_class FOREIGN KEY (class_id) REFERENCES class_info (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE student_profile (
  id              BIGINT      NOT NULL AUTO_INCREMENT,
  user_id         BIGINT      NOT NULL,
  student_no      VARCHAR(30) NOT NULL,
  major_id        BIGINT      NOT NULL,
  class_id        BIGINT      NOT NULL,
  enrollment_year INT         NULL,
  created_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_profile_user (user_id),
  UNIQUE KEY uk_profile_student_no (student_no),
  KEY idx_profile_class (class_id),
  KEY idx_profile_major (major_id),
  CONSTRAINT fk_profile_user FOREIGN KEY (user_id) REFERENCES sys_user (id) ON DELETE CASCADE,
  CONSTRAINT fk_profile_major FOREIGN KEY (major_id) REFERENCES major (id),
  CONSTRAINT fk_profile_class FOREIGN KEY (class_id) REFERENCES class_info (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Evaluation configuration
-- ---------------------------------------------------------------------
CREATE TABLE evaluation_term (
  id          BIGINT       NOT NULL AUTO_INCREMENT,
  name        VARCHAR(100) NOT NULL COMMENT 'e.g. 2026-2027-1',
  start_date  DATE         NULL,
  end_date    DATE         NULL,
  status      VARCHAR(20)  NOT NULL DEFAULT 'OPEN'
              COMMENT 'OPEN | REVIEW_L1 | REVIEW_L2 | CALCULATED | PUBLISHED | ARCHIVED',
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_term_name (name),
  KEY idx_term_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE evaluation_category (
  id          BIGINT       NOT NULL AUTO_INCREMENT,
  name        VARCHAR(100) NOT NULL,
  code        VARCHAR(50)  NOT NULL,
  type        VARCHAR(20)  NOT NULL COMMENT 'BASE | BONUS | DEDUCTION',
  weight      DECIMAL(8,4) NOT NULL DEFAULT 1.0000,
  max_score   DECIMAL(8,2) NOT NULL DEFAULT 100.00,
  sort_order  INT          NOT NULL DEFAULT 0,
  status      VARCHAR(20)  NOT NULL DEFAULT 'ACTIVE' COMMENT 'ACTIVE | DISABLED',
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_category_code (code),
  KEY idx_category_type (type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE scoring_rule (
  id          BIGINT       NOT NULL AUTO_INCREMENT,
  category_id BIGINT       NOT NULL,
  name        VARCHAR(150) NOT NULL,
  points      DECIMAL(8,2) NOT NULL DEFAULT 0.00 COMMENT 'default / suggested points',
  min_points  DECIMAL(8,2) NULL,
  max_points  DECIMAL(8,2) NULL,
  description VARCHAR(500) NULL,
  status      VARCHAR(20)  NOT NULL DEFAULT 'ACTIVE' COMMENT 'ACTIVE | DISABLED',
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_rule_category (category_id),
  CONSTRAINT fk_rule_category FOREIGN KEY (category_id) REFERENCES evaluation_category (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Student applications and the two-tier review trail
-- ---------------------------------------------------------------------
CREATE TABLE bonus_application (
  id               BIGINT       NOT NULL AUTO_INCREMENT,
  student_id       BIGINT       NOT NULL,
  term_id          BIGINT       NOT NULL,
  rule_id          BIGINT       NOT NULL,
  category_id      BIGINT       NOT NULL,
  reason           TEXT         NOT NULL,
  attachment_url   VARCHAR(500) NULL,
  attachment_name  VARCHAR(255) NULL,
  attachment_size  BIGINT       NULL,
  attachment_type  VARCHAR(100) NULL,
  applied_points   DECIMAL(8,2) NOT NULL DEFAULT 0.00,
  awarded_points   DECIMAL(8,2) NULL COMMENT 'recommended at tier 1, frozen at tier 2 approval',
  status           VARCHAR(20)  NOT NULL DEFAULT 'PENDING_L1'
                   COMMENT 'PENDING_L1 | PENDING_L2 | APPROVED | REJECTED_L1 | REJECTED_L2 | RETURNED_L1 | RETURNED_L2',
  current_tier     TINYINT      NOT NULL DEFAULT 1 COMMENT '1 = tier 1, 2 = tier 2, 3 = finished',
  version          INT          NOT NULL DEFAULT 1 COMMENT 'optimistic lock version',
  submitted_at     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  reviewed_at      DATETIME     NULL,
  created_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_app_student_term_rule (student_id, term_id, rule_id),
  KEY idx_app_term_status (term_id, status),
  KEY idx_app_student (student_id),
  KEY idx_app_category (category_id),
  CONSTRAINT fk_app_student FOREIGN KEY (student_id) REFERENCES sys_user (id),
  CONSTRAINT fk_app_term FOREIGN KEY (term_id) REFERENCES evaluation_term (id),
  CONSTRAINT fk_app_rule FOREIGN KEY (rule_id) REFERENCES scoring_rule (id),
  CONSTRAINT fk_app_category FOREIGN KEY (category_id) REFERENCES evaluation_category (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE application_review_log (
  id             BIGINT        NOT NULL AUTO_INCREMENT,
  application_id BIGINT        NOT NULL,
  tier           TINYINT       NOT NULL COMMENT '1 or 2',
  action         VARCHAR(20)   NOT NULL COMMENT 'APPROVE | REJECT | RETURN',
  points_after   DECIMAL(8,2)  NULL,
  comment        VARCHAR(1000) NULL,
  reviewer_id    BIGINT        NOT NULL,
  created_at     DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_log_application (application_id),
  KEY idx_log_reviewer (reviewer_id),
  CONSTRAINT fk_log_application FOREIGN KEY (application_id) REFERENCES bonus_application (id) ON DELETE CASCADE,
  CONSTRAINT fk_log_reviewer FOREIGN KEY (reviewer_id) REFERENCES sys_user (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Base scores, deductions and calculated results
-- ---------------------------------------------------------------------
CREATE TABLE base_score_record (
  id          BIGINT       NOT NULL AUTO_INCREMENT,
  student_id  BIGINT       NOT NULL,
  term_id     BIGINT       NOT NULL,
  category_id BIGINT       NOT NULL,
  score       DECIMAL(8,2) NOT NULL,
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_base_student_term_category (student_id, term_id, category_id),
  KEY idx_base_term (term_id),
  KEY idx_base_student (student_id),
  CONSTRAINT fk_base_student FOREIGN KEY (student_id) REFERENCES sys_user (id),
  CONSTRAINT fk_base_term FOREIGN KEY (term_id) REFERENCES evaluation_term (id),
  CONSTRAINT fk_base_category FOREIGN KEY (category_id) REFERENCES evaluation_category (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE deduction_record (
  id            BIGINT        NOT NULL AUTO_INCREMENT,
  student_id    BIGINT        NOT NULL,
  term_id       BIGINT        NOT NULL,
  category_id   BIGINT        NOT NULL,
  rule_id       BIGINT        NOT NULL,
  points        DECIMAL(8,2)  NOT NULL,
  reason        VARCHAR(1000) NOT NULL,
  evidence_url  VARCHAR(500)  NULL,
  evidence_name VARCHAR(255)  NULL,
  recorded_by   BIGINT        NOT NULL,
  created_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_deduction_term (term_id),
  KEY idx_deduction_student (student_id),
  CONSTRAINT fk_deduction_student FOREIGN KEY (student_id) REFERENCES sys_user (id),
  CONSTRAINT fk_deduction_term FOREIGN KEY (term_id) REFERENCES evaluation_term (id),
  CONSTRAINT fk_deduction_category FOREIGN KEY (category_id) REFERENCES evaluation_category (id),
  CONSTRAINT fk_deduction_rule FOREIGN KEY (rule_id) REFERENCES scoring_rule (id),
  CONSTRAINT fk_deduction_recorder FOREIGN KEY (recorded_by) REFERENCES sys_user (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE student_term_result (
  id               BIGINT        NOT NULL AUTO_INCREMENT,
  student_id       BIGINT        NOT NULL,
  term_id          BIGINT        NOT NULL,
  student_no       VARCHAR(30)   NOT NULL,
  student_name     VARCHAR(100)  NOT NULL,
  class_id         BIGINT        NOT NULL,
  major_id         BIGINT        NOT NULL,
  base_total       DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  bonus_total      DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  deduction_total  DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  final_score      DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  base_json        LONGTEXT      NULL COMMENT 'itemised BASE category breakdown',
  bonus_json       LONGTEXT      NULL COMMENT 'itemised BONUS category breakdown',
  deduction_json   LONGTEXT      NULL COMMENT 'itemised DEDUCTION category breakdown',
  class_rank       INT           NULL,
  major_rank       INT           NULL,
  calculated_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_result_student_term (student_id, term_id),
  KEY idx_result_term_class (term_id, class_id),
  KEY idx_result_term_major (term_id, major_id),
  CONSTRAINT fk_result_student FOREIGN KEY (student_id) REFERENCES sys_user (id),
  CONSTRAINT fk_result_term FOREIGN KEY (term_id) REFERENCES evaluation_term (id),
  CONSTRAINT fk_result_class FOREIGN KEY (class_id) REFERENCES class_info (id),
  CONSTRAINT fk_result_major FOREIGN KEY (major_id) REFERENCES major (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- Audit trail
-- ---------------------------------------------------------------------
CREATE TABLE audit_log (
  id           BIGINT       NOT NULL AUTO_INCREMENT,
  user_id      BIGINT       NULL,
  module       VARCHAR(60)  NOT NULL,
  action       VARCHAR(60)  NOT NULL,
  target_id    BIGINT       NULL,
  before_json  LONGTEXT     NULL,
  after_json   LONGTEXT     NULL,
  created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_audit_user (user_id),
  KEY idx_audit_module_target (module, target_id),
  KEY idx_audit_created (created_at),
  CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES sys_user (id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
