package com.campus.evaluation.vo;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class FileInfoVO {
    private String url;
    private String name;
    private Long size;
    private String type;
}
