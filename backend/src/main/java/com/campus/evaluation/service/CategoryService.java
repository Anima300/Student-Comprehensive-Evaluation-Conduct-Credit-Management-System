package com.campus.evaluation.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.CategoryType;
import com.campus.evaluation.dto.CategoryRequest;
import com.campus.evaluation.entity.BonusApplication;
import com.campus.evaluation.entity.EvaluationCategory;
import com.campus.evaluation.entity.BaseScoreRecord;
import com.campus.evaluation.entity.DeductionRecord;
import com.campus.evaluation.entity.ScoringRule;
import com.campus.evaluation.mapper.BaseScoreRecordMapper;
import com.campus.evaluation.mapper.BonusApplicationMapper;
import com.campus.evaluation.mapper.DeductionRecordMapper;
import com.campus.evaluation.mapper.EvaluationCategoryMapper;
import com.campus.evaluation.mapper.ScoringRuleMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.util.List;

@Service
@RequiredArgsConstructor
public class CategoryService {

    private final EvaluationCategoryMapper categoryMapper;
    private final ScoringRuleMapper ruleMapper;
    private final BonusApplicationMapper applicationMapper;
    private final BaseScoreRecordMapper baseScoreRecordMapper;
    private final DeductionRecordMapper deductionRecordMapper;
    private final AuditService auditService;

    public List<EvaluationCategory> listCategories(String type) {
        LambdaQueryWrapper<EvaluationCategory> wrapper = new LambdaQueryWrapper<>();
        if (type != null && !type.isBlank()) {
            wrapper.eq(EvaluationCategory::getType, parseType(type).name());
        }
        wrapper.orderByAsc(EvaluationCategory::getSortOrder).orderByAsc(EvaluationCategory::getId);
        return categoryMapper.selectList(wrapper);
    }

    @Transactional
    public EvaluationCategory createCategory(CategoryRequest request) {
        if (request == null) {
            throw new BizException(400, "Request body is required");
        }
        String name = required(request.getName(), "Category name is required");
        String code = required(request.getCode(), "Category code is required");
        CategoryType type = parseType(request.getType());
        if (categoryMapper.selectCount(new LambdaQueryWrapper<EvaluationCategory>()
                .eq(EvaluationCategory::getCode, code)) > 0) {
            throw new BizException(400, "Category code already exists");
        }
        BigDecimal weight = nonNegative(request.getWeight(), BigDecimal.ONE, "Weight");
        BigDecimal maxScore = nonNegative(request.getMaxScore(), new BigDecimal("100.00"), "Maximum score");
        String status = parseActiveStatus(request.getStatus());
        EvaluationCategory category = new EvaluationCategory();
        category.setName(name);
        category.setCode(code);
        category.setType(type.name());
        category.setWeight(weight);
        category.setMaxScore(maxScore);
        category.setSortOrder(request.getSortOrder() == null ? 0 : request.getSortOrder());
        category.setStatus(status);
        categoryMapper.insert(category);
        auditService.log("category", "CREATE", category.getId(), null, category);
        return category;
    }

    @Transactional
    public EvaluationCategory updateCategory(Long id, CategoryRequest request) {
        EvaluationCategory category = categoryMapper.selectById(id);
        if (category == null) {
            throw new BizException(404, "Category not found");
        }
        if (request == null) {
            throw new BizException(400, "Request body is required");
        }
        String name = required(request.getName(), "Category name is required");
        String code = required(request.getCode(), "Category code is required");
        CategoryType type = parseType(request.getType());
        if (!type.name().equals(category.getType()) && categoryHasData(id)) {
            throw new BizException(400, "The category type cannot be changed after scoring data exists");
        }
        if (categoryMapper.selectCount(new LambdaQueryWrapper<EvaluationCategory>()
                .eq(EvaluationCategory::getCode, code).ne(EvaluationCategory::getId, id)) > 0) {
            throw new BizException(400, "Category code already exists");
        }
        BigDecimal weight = nonNegative(request.getWeight(), BigDecimal.ONE, "Weight");
        BigDecimal maxScore = nonNegative(request.getMaxScore(), new BigDecimal("100.00"), "Maximum score");
        EvaluationCategory before = copy(category);
        category.setName(name);
        category.setCode(code);
        category.setType(type.name());
        category.setWeight(weight);
        category.setMaxScore(maxScore);
        category.setSortOrder(request.getSortOrder() == null ? 0 : request.getSortOrder());
        category.setStatus(parseActiveStatus(request.getStatus()));
        categoryMapper.updateById(category);
        auditService.log("category", "UPDATE", id, before, category);
        return categoryMapper.selectById(id);
    }

    @Transactional
    public void deleteCategory(Long id) {
        EvaluationCategory category = categoryMapper.selectById(id);
        if (category == null) {
            throw new BizException(404, "Category not found");
        }
        if (categoryHasData(id) || ruleMapper.selectCount(new LambdaQueryWrapper<ScoringRule>()
                .eq(ScoringRule::getCategoryId, id)) > 0) {
            throw new BizException(400, "Cannot delete a category that has rules or scoring data");
        }
        categoryMapper.deleteById(id);
        auditService.log("category", "DELETE", id, category, null);
    }

    private boolean categoryHasData(Long categoryId) {
        return applicationMapper.selectCount(new LambdaQueryWrapper<BonusApplication>()
                .eq(BonusApplication::getCategoryId, categoryId)) > 0
                || baseScoreRecordMapper.selectCount(new LambdaQueryWrapper<BaseScoreRecord>()
                .eq(BaseScoreRecord::getCategoryId, categoryId)) > 0
                || deductionRecordMapper.selectCount(new LambdaQueryWrapper<DeductionRecord>()
                .eq(DeductionRecord::getCategoryId, categoryId)) > 0;
    }

    private CategoryType parseType(String value) {
        if (value == null || value.isBlank()) {
            throw new BizException(400, "Category type is required");
        }
        try {
            return CategoryType.valueOf(value.trim());
        } catch (IllegalArgumentException ex) {
            throw new BizException(400, "Unknown category type: " + value);
        }
    }

    private String parseActiveStatus(String value) {
        if (value == null || value.isBlank()) {
            return "ACTIVE";
        }
        if (!"ACTIVE".equals(value) && !"DISABLED".equals(value)) {
            throw new BizException(400, "Category status must be ACTIVE or DISABLED");
        }
        return value;
    }

    private BigDecimal nonNegative(BigDecimal value, BigDecimal defaultValue, String label) {
        if (value == null) {
            return defaultValue;
        }
        if (value.signum() < 0) {
            throw new BizException(400, label + " must not be negative");
        }
        return value;
    }

    private EvaluationCategory copy(EvaluationCategory category) {
        EvaluationCategory copy = new EvaluationCategory();
        copy.setId(category.getId());
        copy.setName(category.getName());
        copy.setCode(category.getCode());
        copy.setType(category.getType());
        copy.setWeight(category.getWeight());
        copy.setMaxScore(category.getMaxScore());
        copy.setSortOrder(category.getSortOrder());
        copy.setStatus(category.getStatus());
        copy.setCreatedAt(category.getCreatedAt());
        copy.setUpdatedAt(category.getUpdatedAt());
        return copy;
    }

    private String required(String value, String message) {
        if (value == null || value.isBlank()) {
            throw new BizException(400, message);
        }
        return value.trim();
    }
}
