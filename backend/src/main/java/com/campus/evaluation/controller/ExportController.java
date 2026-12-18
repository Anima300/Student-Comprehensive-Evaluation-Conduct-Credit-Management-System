package com.campus.evaluation.controller;

import com.campus.evaluation.common.ExcelResponseUtil;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.ExportService;
import com.campus.evaluation.vo.ExportFileVO;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.io.IOException;

@RestController
@RequestMapping("/api/export")
@RequiredArgsConstructor
public class ExportController {

    private final ExportService exportService;

    @GetMapping("/ranking")
    @RequireRole({Role.ADMIN, Role.ADVISOR, Role.REP})
    public void ranking(@RequestParam Long termId,
                        @RequestParam Long classId,
                        HttpServletResponse response) throws IOException {
        ExportFileVO file = exportService.exportRanking(termId, classId);
        ExcelResponseUtil.write(response, file.getFileName(), file.getContent());
    }

    @GetMapping("/student/{studentId}")
    public void student(@PathVariable Long studentId,
                        @RequestParam(required = false) Long termId,
                        HttpServletResponse response) throws IOException {
        ExportFileVO file = exportService.exportStudent(studentId, termId);
        ExcelResponseUtil.write(response, file.getFileName(), file.getContent());
    }
}
