package com.campus.evaluation.dto;

import lombok.Data;

import java.time.LocalDate;

@Data
public class TermRequest {
    private String name;
    private LocalDate startDate;
    private LocalDate endDate;
}
