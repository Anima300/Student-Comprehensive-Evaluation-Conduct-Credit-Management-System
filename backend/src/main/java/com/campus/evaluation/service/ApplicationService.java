package com.campus.evaluation.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.campus.evaluation.common.AppStatus;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.CategoryType;
import com.campus.evaluation.common.LoginUser;
import com.campus.evaluation.common.PageResult;
import com.campus.evaluation.common.TermStatus;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.dto.ApplicationCreateRequest;
import com.campus.evaluation.dto.ApplicationResubmitRequest;
import com.campus.evaluation.entity.BonusApplication;
import com.campus.evaluation.entity.EvaluationCategory;
import com.campus.evaluation.entity.EvaluationTerm;
import com.campus.evaluation.entity.ScoringRule;
import com.campus.evaluation.mapper.ApplicationReviewLogMapper;
import com.campus.evaluation.mapper.BonusApplicationMapper;
import com.campus.evaluation.mapper.EvaluationCategoryMapper;
import com.campus.evaluation.mapper.EvaluationTermMapper;
import com.campus.evaluation.mapper.ScoringRuleMapper;
import com.campus.evaluation.vo.ApplicationVO;
import com.campus.evaluation.vo.ReviewLogVO;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class ApplicationService {

    private final BonusApplicationMapper applicationMapper;
    private final ApplicationReviewLogMapper reviewLogMapper;
    private final EvaluationTermMapper termMapper;
    private final EvaluationCategoryMapper categoryMapper;
    private final ScoringRuleMapper ruleMapper;
    private final DataScopeService dataScopeService;
    private final FileStorageService fileStorageService;
    private final AuditService auditService;

    public PageResult<ApplicationVO> listMy(Long termId, String status, String keyword, long page, long size) {
        LoginUser user = UserContext.get();
        long current = Math.max(1, page);
        long pageSize = Math.min(100, Math.max(1, size));
        AppStatus parsedStatus = AppStatus.parse(status);
        Page<ApplicationVO> result = (Page<ApplicationVO>) applicationMapper.selectMyApplications(
                new Page<>(current, pageSize), user.getUserId(), termId,
                parsedStatus == null ? null : parsedStatus.name(), keyword == null ? null : keyword.trim());
        attachReviewData(result.getRecords());
        return PageResult.of(result);
    }

    public ApplicationVO detail(Long id) {
        ApplicationVO vo = applicationMapper.selectApplicationVOById(id);
        if (vo == null) {
            throw new BizException(404, "Application not found");
        }
        dataScopeService.assertCanAccessStudent(vo.getStudentId());
        attachReviewData(List.of(vo));
        return vo;
    }

    @Transactional
    public ApplicationVO create(ApplicationCreateRequest request) {
        LoginUser user = UserContext.get();
        if (request == null) {
            throw new BizException(400, "Request body is required");
        }
        if (request.getTermId() == null) {
            throw new BizException(400, "termId is required");
        }
        if (request.getRuleId() == null) {
            throw new BizException(400, "ruleId is required");
        }
        String reason = requireReason(request.getReason());

        EvaluationTerm term = termMapper.selectById(request.getTermId());
        if (term == null) {
            throw new BizException(404, "Term not found");
        }
        if (!TermStatus.OPEN.name().equals(term.getStatus())) {
            blocked(user.getUserId(), term, "SUBMIT", null, "Application submission blocked");
            if (TermStatus.PUBLISHED.name().equals(term.getStatus())
                    || TermStatus.ARCHIVED.name().equals(term.getStatus())) {
                throw new BizException(409, "This term is " + term.getStatus() + " and is frozen for submissions");
            }
            throw new BizException(409, "Applications are only accepted while the term is OPEN");
        }

        ScoringRule rule = requireActiveBonusRule(request.getRuleId());
        Long existing = applicationMapper.selectCount(new LambdaQueryWrapper<BonusApplication>()
                .eq(BonusApplication::getStudentId, user.getUserId())
                .eq(BonusApplication::getTermId, term.getId())
                .eq(BonusApplication::getRuleId, rule.getId()));
        if (existing > 0) {
            BonusApplication previous = applicationMapper.selectOne(new LambdaQueryWrapper<BonusApplication>()
                    .eq(BonusApplication::getStudentId, user.getUserId())
                    .eq(BonusApplication::getTermId, term.getId())
                    .eq(BonusApplication::getRuleId, rule.getId()));
            if (previous != null && AppStatus.parse(previous.getStatus()).isReturned()) {
                throw new BizException(400, "A returned application for this award item already exists; edit and resubmit it instead");
            }
            throw new BizException(400, "You have already applied for this award item in this term");
        }
        fileStorageService.validateStoredUrl(request.getAttachmentUrl(), "Attachment");

        BonusApplication application = new BonusApplication();
        application.setStudentId(user.getUserId());
        application.setTermId(term.getId());
        application.setRuleId(rule.getId());
        application.setCategoryId(rule.getCategoryId());
        application.setReason(reason);
        application.setAttachmentUrl(request.getAttachmentUrl());
        application.setAttachmentName(request.getAttachmentName());
        application.setAttachmentSize(request.getAttachmentSize());
        application.setAttachmentType(request.getAttachmentType());
        application.setAppliedPoints(rule.getPoints());
        application.setAwardedPoints(null);
        application.setStatus(AppStatus.PENDING_L1.name());
        application.setCurrentTier(1);
        application.setVersion(1);
        LocalDateTime now = LocalDateTime.now();
        application.setSubmittedAt(now);
        application.setCreatedAt(now);
        application.setUpdatedAt(now);
        try {
            applicationMapper.insert(application);
        } catch (DuplicateKeyException ex) {
            throw new BizException(400, "You have already applied for this award item in this term");
        }
        auditService.log("application", "CREATE", application.getId(), null, auditView(application));
        return detail(application.getId());
    }

    @Transactional
    public ApplicationVO resubmit(Long id, ApplicationResubmitRequest request) {
        LoginUser user = UserContext.get();
        BonusApplication application = applicationMapper.selectById(id);
        if (application == null) {
            throw new BizException(404, "Application not found");
        }
        if (!application.getStudentId().equals(user.getUserId())) {
            throw new BizException(403, "You can only resubmit your own application");
        }
        AppStatus current = AppStatus.parse(application.getStatus());
        if (!current.isReturned()) {
            throw new BizException(409, "Only a returned application can be resubmitted");
        }
        if (request == null) {
            throw new BizException(400, "Request body is required");
        }
        String reason = requireReason(request.getReason());
        EvaluationTerm term = termMapper.selectById(application.getTermId());
        boolean allowed = term != null && (TermStatus.OPEN.name().equals(term.getStatus())
                || TermStatus.REVIEW_L1.name().equals(term.getStatus())
                || TermStatus.REVIEW_L2.name().equals(term.getStatus()));
        if (!allowed) {
            blocked(user.getUserId(), term, "RESUBMIT", id, "Resubmission blocked");
            if (term != null && (TermStatus.PUBLISHED.name().equals(term.getStatus())
                    || TermStatus.ARCHIVED.name().equals(term.getStatus()))) {
                throw new BizException(409, "This term is " + term.getStatus() + " and is frozen");
            }
            throw new BizException(409, "This term is not open for resubmission");
        }
        fileStorageService.validateStoredUrl(request.getAttachmentUrl(), "Attachment");

        Map<String, Object> before = auditView(application);
        int updated = applicationMapper.updateForResubmit(id, application.getVersion(), reason,
                request.getAttachmentUrl(), request.getAttachmentName(),
                request.getAttachmentSize(), request.getAttachmentType());
        if (updated == 0) {
            throw new BizException(409, "This application was already processed by someone else");
        }
        BonusApplication after = applicationMapper.selectById(id);
        auditService.log("application", "RESUBMIT", id, before, auditView(after));
        return detail(id);
    }

    private ScoringRule requireActiveBonusRule(Long ruleId) {
        ScoringRule rule = ruleMapper.selectById(ruleId);
        if (rule == null) {
            throw new BizException(400, "Award item not found");
        }
        EvaluationCategory category = categoryMapper.selectById(rule.getCategoryId());
        if (category == null || !CategoryType.BONUS.name().equals(category.getType())) {
            throw new BizException(400, "The selected award item is not a bonus item");
        }
        if (!"ACTIVE".equals(rule.getStatus()) || !"ACTIVE".equals(category.getStatus())) {
            throw new BizException(400, "The selected award item is disabled");
        }
        return rule;
    }

    public void attachReviewData(List<ApplicationVO> applications) {
        if (applications == null || applications.isEmpty()) {
            return;
        }
        List<Long> ids = applications.stream().map(ApplicationVO::getId).toList();
        List<ReviewLogVO> logs = reviewLogMapper.selectVOsByApplicationIds(ids);
        Map<Long, List<ReviewLogVO>> byApplication = new HashMap<>();
        for (ReviewLogVO log : logs) {
            byApplication.computeIfAbsent(log.getApplicationId(), k -> new ArrayList<>()).add(log);
        }
        for (ApplicationVO application : applications) {
            List<ReviewLogVO> applicationLogs = byApplication.getOrDefault(application.getId(), new ArrayList<>());
            application.setReviewLogs(applicationLogs);
            ReviewLogVO tier1 = null;
            for (ReviewLogVO log : applicationLogs) {
                if (log.getTier() != null && log.getTier() == 1) {
                    tier1 = log;
                }
            }
            application.setTier1Review(tier1);
        }
    }

    private void blocked(Long userId, EvaluationTerm term, String action, Long applicationId, String message) {
        Map<String, Object> detail = new LinkedHashMap<>();
        detail.put("userId", userId);
        detail.put("termId", term == null ? null : term.getId());
        detail.put("termStatus", term == null ? null : term.getStatus());
        detail.put("applicationId", applicationId);
        detail.put("message", message);
        auditService.logBlocked("application", action, applicationId, detail);
    }

    private Map<String, Object> auditView(BonusApplication application) {
        Map<String, Object> view = new LinkedHashMap<>();
        view.put("id", application.getId());
        view.put("studentId", application.getStudentId());
        view.put("termId", application.getTermId());
        view.put("ruleId", application.getRuleId());
        view.put("status", application.getStatus());
        view.put("currentTier", application.getCurrentTier());
        view.put("appliedPoints", application.getAppliedPoints());
        view.put("awardedPoints", application.getAwardedPoints());
        view.put("version", application.getVersion());
        return view;
    }

    private String requireReason(String reason) {
        if (reason == null || reason.isBlank()) {
            throw new BizException(400, "Reason is required");
        }
        return reason.trim();
    }
}
