package com.campus.evaluation.vo;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;

@Data
public class ApplicationVO {
    private Long id;
    private Long studentId;
    private String studentName;
    private String studentNo;
    private Long classId;
    private String className;
    private Long majorId;
    private String majorName;
    private Long termId;
    private String termName;
    private String termStatus;
    private Long categoryId;
    private String categoryName;
    private String categoryType;
    private Long ruleId;
    private String ruleName;
    private BigDecimal rulePoints;
    private BigDecimal ruleMinPoints;
    private BigDecimal ruleMaxPoints;
    private String reason;
    private String attachmentUrl;
    private String attachmentName;
    private Long attachmentSize;
    private String attachmentType;
    private BigDecimal appliedPoints;
    private BigDecimal awardedPoints;
    private String status;
    private Integer currentTier;
    private Integer version;
    private LocalDateTime submittedAt;
    private LocalDateTime reviewedAt;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
    private List<ReviewLogVO> reviewLogs;
    /** Last tier-1 decision; shown to the advisor in the tier-2 drawer. */
    private ReviewLogVO tier1Review;
}
