package com.campus.evaluation.vo;

import lombok.Data;

@Data
public class ReviewStatsVO {
    private Long termId;
    private long tier1Pending;
    private long tier2Pending;
    private long returned;
    private long approved;
}
