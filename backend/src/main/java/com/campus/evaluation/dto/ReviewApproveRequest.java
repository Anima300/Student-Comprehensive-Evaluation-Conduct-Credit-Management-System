package com.campus.evaluation.dto;

import lombok.Data;

import java.math.BigDecimal;

@Data
public class ReviewApproveRequest {
    private BigDecimal points;
    private String comment;
}
