package com.campus.evaluation.dto;

import lombok.Data;

@Data
public class ApplicationCreateRequest {
    private Long termId;
    private Long ruleId;
    private String reason;
    private String attachmentUrl;
    private String attachmentName;
    private Long attachmentSize;
    private String attachmentType;
}
