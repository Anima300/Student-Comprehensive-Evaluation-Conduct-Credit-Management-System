package com.campus.evaluation.controller;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.campus.evaluation.common.PageResult;
import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.entity.AuditLog;
import com.campus.evaluation.mapper.AuditLogMapper;
import com.campus.evaluation.security.RequireRole;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/audit-logs")
@RequiredArgsConstructor
@RequireRole(Role.ADMIN)
public class AuditController {

    private final AuditLogMapper auditLogMapper;

    @GetMapping
    public R<PageResult<AuditLog>> list(@RequestParam(defaultValue = "1") long page,
                                        @RequestParam(defaultValue = "20") long size,
                                        @RequestParam(required = false) String module,
                                        @RequestParam(required = false) String action) {
        long current = Math.max(1, page);
        long pageSize = Math.min(200, Math.max(1, size));
        LambdaQueryWrapper<AuditLog> wrapper = new LambdaQueryWrapper<AuditLog>()
                .orderByDesc(AuditLog::getId);
        if (module != null && !module.isBlank()) {
            wrapper.eq(AuditLog::getModule, module.trim());
        }
        if (action != null && !action.isBlank()) {
            wrapper.eq(AuditLog::getAction, action.trim());
        }
        Page<AuditLog> result = auditLogMapper.selectPage(new Page<>(current, pageSize), wrapper);
        return R.ok(PageResult.of(result));
    }
}
