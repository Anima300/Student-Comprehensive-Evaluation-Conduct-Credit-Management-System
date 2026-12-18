package com.campus.evaluation.controller;

import com.campus.evaluation.common.R;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.dto.RuleRequest;
import com.campus.evaluation.entity.ScoringRule;
import com.campus.evaluation.security.RequireRole;
import com.campus.evaluation.service.RuleService;
import com.campus.evaluation.vo.RuleVO;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/rules")
@RequiredArgsConstructor
public class RuleController {

    private final RuleService ruleService;

    @GetMapping
    public R<List<RuleVO>> list(@RequestParam(required = false) Long categoryId,
                                @RequestParam(required = false) String type,
                                @RequestParam(required = false) String status) {
        return R.ok(ruleService.listRules(categoryId, type, status));
    }

    @GetMapping("/{id}")
    public R<RuleVO> get(@PathVariable Long id) {
        return R.ok(ruleService.getRule(id));
    }

    @PostMapping
    @RequireRole(Role.ADMIN)
    public R<ScoringRule> create(@RequestBody RuleRequest request) {
        return R.ok(ruleService.createRule(request));
    }

    @PutMapping("/{id}")
    @RequireRole(Role.ADMIN)
    public R<ScoringRule> update(@PathVariable Long id, @RequestBody RuleRequest request) {
        return R.ok(ruleService.updateRule(id, request));
    }

    @DeleteMapping("/{id}")
    @RequireRole(Role.ADMIN)
    public R<Void> delete(@PathVariable Long id) {
        ruleService.deleteRule(id);
        return R.ok();
    }
}
