package com.campus.evaluation.controller;

import com.campus.evaluation.common.R;
import com.campus.evaluation.service.FileStorageService;
import com.campus.evaluation.vo.FileInfoVO;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/files")
@RequiredArgsConstructor
public class FileController {

    private final FileStorageService fileStorageService;

    @PostMapping("/upload")
    public R<FileInfoVO> upload(@RequestParam("file") MultipartFile file) {
        return R.ok(fileStorageService.store(file));
    }
}
