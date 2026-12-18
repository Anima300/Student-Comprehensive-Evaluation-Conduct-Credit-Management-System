package com.campus.evaluation.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.campus.evaluation.common.AppStatus;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.LoginUser;
import com.campus.evaluation.common.PageResult;
import com.campus.evaluation.common.ReviewAction;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.common.TermStatus;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.dto.BatchApproveRequest;
import com.campus.evaluation.dto.ReviewActionRequest;
import com.campus.evaluation.dto.ReviewApproveRequest;
import com.campus.evaluation.entity.ApplicationReviewLog;
import com.campus.evaluation.entity.EvaluationTerm;
import com.campus.evaluation.mapper.ApplicationReviewLogMapper;
import com.campus.evaluation.mapper.BonusApplicationMapper;
import com.campus.evaluation.vo.ApplicationVO;
import com.campus.evaluation.vo.ReviewStatsVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class ReviewService {

    private final BonusApplicationMapper applicationMapper;
    private final ApplicationReviewLogMapper reviewLogMapper;
    private final DataScopeService dataScopeService;
    private final AuditService auditService;
    private final TermService termService;
    private final ApplicationService applicationService;

    public PageResult<ApplicationVO> queue(int tier, String status, String keyword, Long termId,
                                           long page, long size) {
        if (tier != 1 && tier != 2) {
            throw new BizException(400, "tier must be 1 or 2");
        }
        assertTierRole(tier);
        long current = Math.max(1, page);
        long pageSize = Math.min(100, Math.max(1, size));
        EvaluationTerm term = termService.resolveTerm(termId);
        AppStatus parsed = AppStatus.parse(status);
        AppStatus effectiveStatus = parsed == null
                ? (tier == 1 ? AppStatus.PENDING_L1 : AppStatus.PENDING_L2)
                : parsed;

        Role role = Role.valueOf(UserContext.get().getRole());
        List<Long> classIds = null;
        if (role != Role.ADMIN) {
            classIds = dataScopeService.visibleClassIds();
            if (classIds.isEmpty()) {
                return PageResult.empty(current, pageSize);
            }
        }
        Page<ApplicationVO> result = (Page<ApplicationVO>) applicationMapper.selectReviewQueue(
                new Page<>(current, pageSize), tier, effectiveStatus.name(),
                keyword == null ? null : keyword.trim(), term.getId(), classIds);
        applicationService.attachReviewData(result.getRecords());
        return PageResult.of(result);
    }

    public ReviewStatsVO stats(Long termId) {
        Role role = Role.valueOf(UserContext.get().getRole());
        EvaluationTerm term = termService.resolveTerm(termId);
        List<Long> classIds;
        if (role == Role.ADMIN) {
            classIds = null;
        } else if (role == Role.REP || role == Role.ADVISOR) {
            classIds = dataScopeService.visibleClassIds();
            if (classIds.isEmpty()) {
                ReviewStatsVO empty = new ReviewStatsVO();
                empty.setTermId(term.getId());
                return empty;
            }
        } else {
            throw new BizException(403, "Review statistics are only available to a class representative, an advisor or an administrator");
        }
        ReviewStatsVO stats = applicationMapper.selectReviewStats(term.getId(), classIds);
        if (stats == null) {
            stats = new ReviewStatsVO();
        }
        stats.setTermId(term.getId());
        return stats;
    }

    @Transactional
    public ApplicationVO approve(Long id, ReviewApproveRequest request) {
        return doDecide(id, ReviewAction.APPROVE,
                request == null ? null : request.getPoints(),
                request == null ? null : request.getComment());
    }

    @Transactional
    public ApplicationVO reject(Long id, ReviewActionRequest request) {
        return doDecide(id, ReviewAction.REJECT, null, request == null ? null : request.getComment());
    }

    @Transactional
    public ApplicationVO returnApplication(Long id, ReviewActionRequest request) {
        return doDecide(id, ReviewAction.RETURN, null, request == null ? null : request.getComment());
    }

    @Transactional
    public List<ApplicationVO> batchApprove(BatchApproveRequest request) {
        if (request == null || request.getIds() == null || request.getIds().isEmpty()) {
            throw new BizException(400, "At least one application id is required");
        }
        if (request.getIds().size() > 200) {
            throw new BizException(400, "A batch may contain at most 200 applications");
        }
        Set<Long> unique = new HashSet<>();
        for (Long id : request.getIds()) {
            if (id == null) {
                throw new BizException(400, "Application ids must not contain null");
            }
            if (!unique.add(id)) {
                throw new BizException(400, "Duplicate application id in batch: " + id);
            }
        }
        List<ApplicationVO> results = new ArrayList<>();
        for (Long id : request.getIds()) {
            try {
                results.add(doDecide(id, ReviewAction.APPROVE, request.getPoints(), request.getComment()));
            } catch (BizException ex) {
                throw new BizException(ex.getCode(),
                        "Batch approve failed at application " + id + ": " + ex.getMessage(),
                        Map.of("failedId", id));
            }
        }
        return results;
    }

    private ApplicationVO doDecide(Long id, ReviewAction action, BigDecimal requestedPoints, String comment) {
        LoginUser user = UserContext.get();
        ApplicationVO application = applicationMapper.selectApplicationVOById(id);
        if (application == null) {
            throw new BizException(404, "Application not found");
        }

        AppStatus currentStatus = AppStatus.parse(application.getStatus());
        if (currentStatus != AppStatus.PENDING_L1 && currentStatus != AppStatus.PENDING_L2) {
            throw new BizException(409, "This application was already processed by someone else");
        }
        int tier = currentStatus.tier();
        dataScopeService.assertCanAccessStudent(application.getStudentId());
        // If a class representative retries an approval that has just been
        // forwarded to tier 2, report the optimistic-lock conflict rather than a
        // role error: the row was already processed at tier 1.
        if (Role.REP.name().equals(UserContext.get().getRole()) && tier == 2) {
            throw new BizException(409, "This application was already processed by someone else");
        }
        assertTierRole(tier);
        assertReviewStage(application, tier, action);

        String normalizedComment = normalizeComment(comment);
        if (action != ReviewAction.APPROVE && normalizedComment == null) {
            throw new BizException(400, "Comment is required");
        }

        BigDecimal effectivePoints = null;
        String newStatus;
        int newTier;
        BigDecimal awardedPoints;
        if (action == ReviewAction.APPROVE) {
            effectivePoints = requestedPoints != null ? requestedPoints
                    : application.getAwardedPoints() != null ? application.getAwardedPoints()
                    : application.getAppliedPoints() != null ? application.getAppliedPoints()
                    : application.getRulePoints();
            if (effectivePoints == null) {
                throw new BizException(400, "Points are required");
            }
            if (effectivePoints.signum() < 0) {
                throw new BizException(400, "Points must not be negative");
            }
            validatePointsRange(effectivePoints, application.getRuleMinPoints(), application.getRuleMaxPoints());
            effectivePoints = effectivePoints.setScale(2, RoundingMode.HALF_UP);
            if (tier == 1) {
                newStatus = AppStatus.PENDING_L2.name();
                newTier = 2;
            } else {
                newStatus = AppStatus.APPROVED.name();
                newTier = 3;
            }
            awardedPoints = effectivePoints;
        } else if (action == ReviewAction.REJECT) {
            newStatus = tier == 1 ? AppStatus.REJECTED_L1.name() : AppStatus.REJECTED_L2.name();
            newTier = tier;
            awardedPoints = application.getAwardedPoints();
        } else {
            newStatus = tier == 1 ? AppStatus.RETURNED_L1.name() : AppStatus.RETURNED_L2.name();
            newTier = tier;
            awardedPoints = null;
        }

        Integer version = application.getVersion();
        int updated = applicationMapper.updateForReview(id, version, application.getStatus(),
                newStatus, newTier, awardedPoints);
        if (updated == 0) {
            throw new BizException(409, "This application was already processed by someone else");
        }

        ApplicationReviewLog log = new ApplicationReviewLog();
        log.setApplicationId(id);
        log.setTier(tier);
        log.setAction(action.name());
        log.setPointsAfter(action == ReviewAction.APPROVE ? effectivePoints : null);
        log.setComment(normalizedComment);
        log.setReviewerId(user.getUserId());
        log.setCreatedAt(LocalDateTime.now());
        reviewLogMapper.insert(log);

        Map<String, Object> before = reviewAuditView(application);
        Map<String, Object> after = new LinkedHashMap<>();
        after.put("status", newStatus);
        after.put("currentTier", newTier);
        after.put("awardedPoints", awardedPoints);
        after.put("version", version == null ? null : version + 1);
        after.put("action", action.name());
        auditService.log("review", action.name(), id, before, after);

        return applicationService.detail(id);
    }

    private void assertReviewStage(ApplicationVO application, int tier, ReviewAction action) {
        TermStatus termStatus = TermStatus.parse(application.getTermStatus());
        boolean allowed;
        if (tier == 1) {
            allowed = termStatus == TermStatus.OPEN || termStatus == TermStatus.REVIEW_L1;
        } else {
            allowed = termStatus == TermStatus.REVIEW_L1 || termStatus == TermStatus.REVIEW_L2;
        }
        if (allowed) {
            return;
        }
        Map<String, Object> detail = new LinkedHashMap<>();
        detail.put("applicationId", application.getId());
        detail.put("termId", application.getTermId());
        detail.put("termStatus", application.getTermStatus());
        detail.put("tier", tier);
        detail.put("action", action.name());
        auditService.logBlocked("review", action.name(), application.getId(), detail);

        String message;
        if (termStatus == TermStatus.PUBLISHED || termStatus == TermStatus.ARCHIVED) {
            message = "This term is " + termStatus + " and frozen for review actions";
        } else if (termStatus == TermStatus.CALCULATED) {
            message = "Results have already been calculated; reopen the term before reviewing";
        } else if (tier == 2 && termStatus == TermStatus.OPEN) {
            message = "Tier-2 review opens after the term moves to REVIEW_L1";
        } else {
            message = "This review action is not allowed while the term is " + termStatus;
        }
        throw new BizException(409, message);
    }

    private void validatePointsRange(BigDecimal points, BigDecimal min, BigDecimal max) {
        if (min != null && points.compareTo(min) < 0 || max != null && points.compareTo(max) > 0) {
            StringBuilder message = new StringBuilder("Points must be ");
            if (min != null && max != null) {
                message.append("between ").append(min.stripTrailingZeros().toPlainString())
                        .append(" and ").append(max.stripTrailingZeros().toPlainString());
            } else if (min != null) {
                message.append("at least ").append(min.stripTrailingZeros().toPlainString());
            } else {
                message.append("at most ").append(max.stripTrailingZeros().toPlainString());
            }
            throw new BizException(400, message.toString());
        }
    }

    private void assertTierRole(int tier) {
        Role role = Role.valueOf(UserContext.get().getRole());
        if (tier == 1) {
            if (role != Role.REP && role != Role.ADMIN) {
                throw new BizException(403, "Tier-1 review is restricted to the class representative and administrators");
            }
        } else if (tier == 2) {
            if (role != Role.ADVISOR && role != Role.ADMIN) {
                throw new BizException(403, "Tier-2 review is restricted to advisors and administrators");
            }
        }
    }

    private Map<String, Object> reviewAuditView(ApplicationVO application) {
        Map<String, Object> view = new LinkedHashMap<>();
        view.put("status", application.getStatus());
        view.put("currentTier", application.getCurrentTier());
        view.put("awardedPoints", application.getAwardedPoints());
        view.put("version", application.getVersion());
        view.put("studentId", application.getStudentId());
        view.put("termId", application.getTermId());
        return view;
    }

    private String normalizeComment(String comment) {
        if (comment == null || comment.isBlank()) {
            return null;
        }
        return comment.trim();
    }
}
