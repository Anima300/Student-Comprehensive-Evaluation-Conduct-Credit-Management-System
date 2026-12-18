package com.campus.evaluation.common;

public enum TermStatus {
    OPEN,
    REVIEW_L1,
    REVIEW_L2,
    CALCULATED,
    PUBLISHED,
    ARCHIVED;

    public static TermStatus parse(String value) {
        if (value == null || value.isBlank()) {
            return null;
        }
        try {
            return TermStatus.valueOf(value.trim());
        } catch (IllegalArgumentException ex) {
            throw new BizException(400, "Unknown term status: " + value);
        }
    }
}
