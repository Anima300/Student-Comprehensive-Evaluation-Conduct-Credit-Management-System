package com.campus.evaluation.vo;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.ArrayList;
import java.util.List;

@Data
public class BaseScoreImportResult {
    private int success;
    private List<FailedRow> failed = new ArrayList<>();

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class FailedRow {
        private int row;
        private String studentNo;
        private String message;
    }
}
