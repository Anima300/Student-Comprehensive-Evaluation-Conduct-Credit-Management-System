package com.campus.evaluation.vo;

import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

@Data
public class TermVO {
    private Long id;
    private String name;
    private LocalDate startDate;
    private LocalDate endDate;
    private String status;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
    private Long resultCount;
    /** Statuses the current caller may set through POST /api/terms/{id}/status (database-driven, CALCULATED excluded). */
    private List<String> allowedNextStatuses;
}
