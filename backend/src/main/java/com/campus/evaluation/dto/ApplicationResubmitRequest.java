package com.campus.evaluation.dto;

import lombok.Data;

@Data
public class ApplicationResubmitRequest {
    private String reason;
    private String attachmentUrl;
    private String attachmentName;
    private Long attachmentSize;
    private String attachmentType;
}
