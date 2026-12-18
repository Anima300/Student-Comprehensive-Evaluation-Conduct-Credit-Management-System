package com.campus.evaluation.dto;

import lombok.Data;

import java.math.BigDecimal;
import java.util.List;

@Data
public class BatchApproveRequest {
    private List<Long> ids;
    private BigDecimal points;
    private String comment;
}
