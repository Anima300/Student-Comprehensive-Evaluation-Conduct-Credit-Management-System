package com.campus.evaluation.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.CategoryType;
import com.campus.evaluation.dto.RuleRequest;
import com.campus.evaluation.entity.BonusApplication;
import com.campus.evaluation.entity.DeductionRecord;
import com.campus.evaluation.entity.EvaluationCategory;
import com.campus.evaluation.entity.ScoringRule;
import com.campus.evaluation.mapper.BonusApplicationMapper;
import com.campus.evaluation.mapper.DeductionRecordMapper;
import com.campus.evaluation.mapper.EvaluationCategoryMapper;
import com.campus.evaluation.mapper.ScoringRuleMapper;
import com.campus.evaluation.vo.RuleVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.util.List;

@Service
@RequiredArgsConstructor
public class RuleService {

    private final ScoringRuleMapper ruleMapper;
    private final EvaluationCategoryMapper categoryMapper;
    private final BonusApplicationMapper applicationMapper;
    private final DeductionRecordMapper deductionRecordMapper;
    private final AuditService auditService;

    public List<RuleVO> listRules(Long categoryId, String type, String status) {
        String normalizedType = null;
        if (type != null && !type.isBlank()) {
            try {
                normalizedType = CategoryType.valueOf(type.trim()).name();
            } catch (IllegalArgumentException ex) {
                throw new BizException(400, "Unknown category type: " + type);
            }
        }
        return ruleMapper.selectRuleVOs(categoryId, normalizedType, status);
    }

    @Transactional
    public ScoringRule createRule(RuleRequest request) {
        if (request == null) {
            throw new BizException(400, "Request body is required");
        }
        String name = required(request.getName(), "Rule name is required");
        if (request.getCategoryId() == null) {
            throw new BizException(400, "Category is required");
        }
        EvaluationCategory category = categoryMapper.selectById(request.getCategoryId());
        if (category == null) {
            throw new BizException(400, "Category not found");
        }
        if (CategoryType.BASE.name().equals(category.getType())) {
            throw new BizException(400, "Rules can only be configured for BONUS or DEDUCTION categories; base categories are entered directly");
        }
        BigDecimal points = requireNonNegative(request.getPoints(), "Points");
        validateRange(points, request.getMinPoints(), request.getMaxPoints());
        ScoringRule rule = new ScoringRule();
        rule.setCategoryId(category.getId());
        rule.setName(name);
        rule.setPoints(points);
        rule.setMinPoints(request.getMinPoints());
        rule.setMaxPoints(request.getMaxPoints());
        rule.setDescription(request.getDescription());
        rule.setStatus(parseActiveStatus(request.getStatus()));
        ruleMapper.insert(rule);
        auditService.log("rule", "CREATE", rule.getId(), null, rule);
        return rule;
    }

    @Transactional
    public ScoringRule updateRule(Long id, RuleRequest request) {
        ScoringRule rule = ruleMapper.selectById(id);
        if (rule == null) {
            throw new BizException(404, "Rule not found");
        }
        if (request == null) {
            throw new BizException(400, "Request body is required");
        }
        String name = required(request.getName(), "Rule name is required");
        if (request.getCategoryId() == null) {
            throw new BizException(400, "Category is required");
        }
        EvaluationCategory category = categoryMapper.selectById(request.getCategoryId());
        if (category == null) {
            throw new BizException(400, "Category not found");
        }
        if (CategoryType.BASE.name().equals(category.getType())) {
            throw new BizException(400, "Rules can only be configured for BONUS or DEDUCTION categories");
        }
        if (!rule.getCategoryId().equals(category.getId()) && ruleHasData(id)) {
            throw new BizException(400, "The category cannot be changed after the rule has been used");
        }
        BigDecimal points = requireNonNegative(request.getPoints(), "Points");
        validateRange(points, request.getMinPoints(), request.getMaxPoints());
        ScoringRule before = copy(rule);
        rule.setCategoryId(category.getId());
        rule.setName(name);
        rule.setPoints(points);
        rule.setMinPoints(request.getMinPoints());
        rule.setMaxPoints(request.getMaxPoints());
        rule.setDescription(request.getDescription());
        rule.setStatus(parseActiveStatus(request.getStatus()));
        ruleMapper.updateById(rule);
        auditService.log("rule", "UPDATE", id, before, rule);
        return ruleMapper.selectById(id);
    }

    @Transactional
    public void deleteRule(Long id) {
        ScoringRule rule = ruleMapper.selectById(id);
        if (rule == null) {
            throw new BizException(404, "Rule not found");
        }
        if (ruleHasData(id)) {
            throw new BizException(400, "Cannot delete a rule that has applications or deductions");
        }
        ruleMapper.deleteById(id);
        auditService.log("rule", "DELETE", id, rule, null);
    }

    public RuleVO getRule(Long id) {
        RuleVO rule = ruleMapper.selectRuleVOById(id);
        if (rule == null) {
            throw new BizException(404, "Rule not found");
        }
        return rule;
    }

    private boolean ruleHasData(Long ruleId) {
        return applicationMapper.selectCount(new LambdaQueryWrapper<BonusApplication>()
                .eq(BonusApplication::getRuleId, ruleId)) > 0
                || deductionRecordMapper.selectCount(new LambdaQueryWrapper<DeductionRecord>()
                .eq(DeductionRecord::getRuleId, ruleId)) > 0;
    }

    private void validateRange(BigDecimal points, BigDecimal min, BigDecimal max) {
        if (min != null && min.signum() < 0 || max != null && max.signum() < 0) {
            throw new BizException(400, "Minimum and maximum points must not be negative");
        }
        if (min != null && max != null && min.compareTo(max) > 0) {
            throw new BizException(400, "Minimum points must not be greater than maximum points");
        }
        if (min != null && points.compareTo(min) < 0) {
            throw new BizException(400, "Default points must be within the minimum and maximum range");
        }
        if (max != null && points.compareTo(max) > 0) {
            throw new BizException(400, "Default points must be within the minimum and maximum range");
        }
    }

    private String parseActiveStatus(String value) {
        if (value == null || value.isBlank()) {
            return "ACTIVE";
        }
        if (!"ACTIVE".equals(value) && !"DISABLED".equals(value)) {
            throw new BizException(400, "Rule status must be ACTIVE or DISABLED");
        }
        return value;
    }

    private BigDecimal requireNonNegative(BigDecimal value, String label) {
        if (value == null) {
            throw new BizException(400, label + " is required");
        }
        if (value.signum() < 0) {
            throw new BizException(400, label + " must not be negative");
        }
        return value;
    }

    private ScoringRule copy(ScoringRule rule) {
        ScoringRule copy = new ScoringRule();
        copy.setId(rule.getId());
        copy.setCategoryId(rule.getCategoryId());
        copy.setName(rule.getName());
        copy.setPoints(rule.getPoints());
        copy.setMinPoints(rule.getMinPoints());
        copy.setMaxPoints(rule.getMaxPoints());
        copy.setDescription(rule.getDescription());
        copy.setStatus(rule.getStatus());
        copy.setCreatedAt(rule.getCreatedAt());
        copy.setUpdatedAt(rule.getUpdatedAt());
        return copy;
    }

    private String required(String value, String message) {
        if (value == null || value.isBlank()) {
            throw new BizException(400, message);
        }
        return value.trim();
    }
}
