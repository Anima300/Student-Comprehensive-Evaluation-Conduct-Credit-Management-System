package com.campus.evaluation.dto;

import lombok.Data;

@Data
public class ClassRequest {
    private String name;
    private Long majorId;
    private Integer grade;
    private Long repUserId;
}
