package com.campus.evaluation.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Data
public class ReviewLogVO {
    private Long id;
    private Long applicationId;
    private Integer tier;
    private String action;
    private BigDecimal pointsAfter;
    private String comment;
    private Long reviewerId;
    private String reviewerName;
    private LocalDateTime createdAt;
}
