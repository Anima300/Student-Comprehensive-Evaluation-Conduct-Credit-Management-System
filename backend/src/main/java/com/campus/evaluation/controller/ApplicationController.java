package com.campus.evaluation.controller;

import com.campus.evaluation.common.PageResult;
import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.dto.ApplicationCreateRequest;
import com.campus.evaluation.dto.ApplicationResubmitRequest;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.ApplicationService;
import com.campus.evaluation.vo.ApplicationVO;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/applications")
@RequiredArgsConstructor
public class ApplicationController {

    private final ApplicationService applicationService;

    @GetMapping("/my")
    @RequireRole(Role.STUDENT)
    public R<PageResult<ApplicationVO>> myApplications(@RequestParam(required = false) Long termId,
                                                       @RequestParam(required = false) String status,
                                                       @RequestParam(required = false) String keyword,
                                                       @RequestParam(defaultValue = "1") long page,
                                                       @RequestParam(defaultValue = "10") long size) {
        return R.ok(applicationService.listMy(termId, status, keyword, page, size));
    }

    @GetMapping("/{id}")
    public R<ApplicationVO> detail(@PathVariable Long id) {
        return R.ok(applicationService.detail(id));
    }

    @PostMapping
    @RequireRole(Role.STUDENT)
    public R<ApplicationVO> create(@RequestBody ApplicationCreateRequest request) {
        return R.ok(applicationService.create(request));
    }

    @PostMapping("/{id}/resubmit")
    @RequireRole(Role.STUDENT)
    public R<ApplicationVO> resubmit(@PathVariable Long id, @RequestBody ApplicationResubmitRequest request) {
        return R.ok(applicationService.resubmit(id, request));
    }
}
