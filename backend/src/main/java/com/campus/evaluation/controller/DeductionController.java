package com.campus.evaluation.controller;

import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.dto.DeductionRequest;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.DeductionService;
import com.campus.evaluation.vo.DeductionVO;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/deductions")
@RequiredArgsConstructor
@RequireRole({Role.ADVISOR, Role.ADMIN})
public class DeductionController {

    private final DeductionService deductionService;

    @GetMapping
    public R<List<DeductionVO>> list(@RequestParam(required = false) Long termId,
                                     @RequestParam(required = false) Long classId,
                                     @RequestParam(required = false) Long studentId) {
        return R.ok(deductionService.list(termId, classId, studentId));
    }

    @PostMapping
    public R<DeductionVO> create(@RequestBody DeductionRequest request) {
        return R.ok(deductionService.create(request));
    }

    @DeleteMapping("/{id}")
    public R<Void> delete(@PathVariable Long id) {
        deductionService.delete(id);
        return R.ok();
    }
}
