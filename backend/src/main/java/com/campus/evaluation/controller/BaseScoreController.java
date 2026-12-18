package com.campus.evaluation.controller;

import com.campus.evaluation.common.ExcelResponseUtil;
import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.dto.BaseScoreRequest;
import com.campus.evaluation.entity.EvaluationTerm;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.BaseScoreService;
import com.campus.evaluation.service.TermService;
import com.campus.evaluation.vo.BaseScoreImportResult;
import com.campus.evaluation.vo.BaseScoreVO;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.util.List;

@RestController
@RequestMapping("/api/base-scores")
@RequiredArgsConstructor
@RequireRole({Role.ADVISOR, Role.ADMIN})
public class BaseScoreController {

    private final BaseScoreService baseScoreService;
    private final TermService termService;

    @GetMapping
    public R<List<BaseScoreVO>> list(@RequestParam Long termId,
                                     @RequestParam(required = false) Long classId) {
        return R.ok(baseScoreService.list(termId, classId));
    }

    @PostMapping
    public R<BaseScoreVO> save(@RequestBody BaseScoreRequest request) {
        return R.ok(baseScoreService.save(request));
    }

    @GetMapping("/template")
    public void template(@RequestParam Long termId,
                         @RequestParam(required = false) Long classId,
                         HttpServletResponse response) throws IOException {
        EvaluationTerm term = termService.requireTerm(termId);
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        baseScoreService.writeTemplate(termId, classId, out);
        String fileName = "base_scores_template_" + ExcelResponseUtil.safeFileNamePart(term.getName()) + ".xlsx";
        ExcelResponseUtil.write(response, fileName, out.toByteArray());
    }

    @PostMapping("/import")
    public R<BaseScoreImportResult> importExcel(@RequestParam Long termId,
                                                @RequestParam("file") MultipartFile file) {
        return R.ok(baseScoreService.importExcel(termId, file));
    }
}
