package com.campus.evaluation.common;

/**
 * Bonus application state machine values.
 */
public enum AppStatus {
    PENDING_L1,
    PENDING_L2,
    APPROVED,
    REJECTED_L1,
    REJECTED_L2,
    RETURNED_L1,
    RETURNED_L2;

    public static AppStatus parse(String value) {
        if (value == null || value.isBlank()) {
            return null;
        }
        try {
            return AppStatus.valueOf(value.trim());
        } catch (IllegalArgumentException ex) {
            throw new BizException(400, "Unknown application status: " + value);
        }
    }

    public int tier() {
        if (this == PENDING_L1) {
            return 1;
        }
        if (this == PENDING_L2) {
            return 2;
        }
        if (this == REJECTED_L1 || this == RETURNED_L1) {
            return 1;
        }
        if (this == REJECTED_L2 || this == RETURNED_L2) {
            return 2;
        }
        return 3;
    }

    public boolean isReturned() {
        return this == RETURNED_L1 || this == RETURNED_L2;
    }

    public boolean isRejected() {
        return this == REJECTED_L1 || this == REJECTED_L2;
    }
}
