package com.campus.evaluation.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.Role;
import com.campus.evaluation.common.TermStatus;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.dto.TermRequest;
import com.campus.evaluation.entity.BonusApplication;
import com.campus.evaluation.entity.DeductionRecord;
import com.campus.evaluation.entity.EvaluationTerm;
import com.campus.evaluation.entity.TermStatusTransition;
import com.campus.evaluation.mapper.BaseScoreRecordMapper;
import com.campus.evaluation.mapper.BonusApplicationMapper;
import com.campus.evaluation.mapper.DeductionRecordMapper;
import com.campus.evaluation.mapper.EvaluationTermMapper;
import com.campus.evaluation.mapper.StudentTermResultMapper;
import com.campus.evaluation.mapper.TermStatusTransitionMapper;
import com.campus.evaluation.vo.TermVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.ArrayList;
import java.util.List;

@Service
@RequiredArgsConstructor
public class TermService {

    private final EvaluationTermMapper termMapper;
    private final TermStatusTransitionMapper transitionMapper;
    private final StudentTermResultMapper resultMapper;
    private final BonusApplicationMapper applicationMapper;
    private final BaseScoreRecordMapper baseScoreRecordMapper;
    private final DeductionRecordMapper deductionRecordMapper;
    private final AuditService auditService;

    public List<TermVO> listTerms() {
        boolean admin = Role.ADMIN.name().equals(UserContext.get().getRole());
        List<EvaluationTerm> terms = termMapper.selectList(new LambdaQueryWrapper<EvaluationTerm>()
                .orderByDesc(EvaluationTerm::getId));
        List<TermVO> result = new ArrayList<>();
        for (EvaluationTerm term : terms) {
            result.add(toVO(term, admin));
        }
        return result;
    }

    public TermVO getTerm(Long id) {
        EvaluationTerm term = requireTerm(id);
        boolean admin = Role.ADMIN.name().equals(UserContext.get().getRole());
        return toVO(term, admin);
    }

    @Transactional
    public TermVO createTerm(TermRequest request) {
        String name = required(request == null ? null : request.getName(), "Term name is required");
        if (termMapper.selectCount(new LambdaQueryWrapper<EvaluationTerm>()
                .eq(EvaluationTerm::getName, name)) > 0) {
            throw new BizException(400, "A term with this name already exists");
        }
        validateDates(request);
        EvaluationTerm term = new EvaluationTerm();
        term.setName(name);
        term.setStartDate(request.getStartDate());
        term.setEndDate(request.getEndDate());
        term.setStatus(TermStatus.OPEN.name());
        termMapper.insert(term);
        auditService.log("term", "CREATE", term.getId(), null, term);
        return toVO(termMapper.selectById(term.getId()), true);
    }

    @Transactional
    public TermVO updateTerm(Long id, TermRequest request) {
        EvaluationTerm term = requireTerm(id);
        String name = required(request == null ? null : request.getName(), "Term name is required");
        if (termMapper.selectCount(new LambdaQueryWrapper<EvaluationTerm>()
                .eq(EvaluationTerm::getName, name).ne(EvaluationTerm::getId, id)) > 0) {
            throw new BizException(400, "A term with this name already exists");
        }
        validateDates(request);
        EvaluationTerm before = copy(term);
        term.setName(name);
        term.setStartDate(request.getStartDate());
        term.setEndDate(request.getEndDate());
        termMapper.updateById(term);
        auditService.log("term", "UPDATE", id, before, term);
        return toVO(termMapper.selectById(id), true);
    }

    @Transactional
    public void deleteTerm(Long id) {
        EvaluationTerm term = requireTerm(id);
        if (applicationMapper.selectCount(new LambdaQueryWrapper<BonusApplication>()
                .eq(BonusApplication::getTermId, id)) > 0
                || baseScoreRecordMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.BaseScoreRecord>()
                .eq(com.campus.evaluation.entity.BaseScoreRecord::getTermId, id)) > 0
                || deductionRecordMapper.selectCount(new LambdaQueryWrapper<DeductionRecord>()
                .eq(DeductionRecord::getTermId, id)) > 0
                || resultMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.StudentTermResult>()
                .eq(com.campus.evaluation.entity.StudentTermResult::getTermId, id)) > 0) {
            throw new BizException(400, "Cannot delete a term that has evaluation data");
        }
        termMapper.deleteById(id);
        auditService.log("term", "DELETE", id, term, null);
    }

    /**
     * Manual status change endpoint. Moving a term to CALCULATED is deliberately
     * rejected: that transition is performed by POST /api/results/calculate.
     */
    @Transactional
    public TermVO changeStatus(Long id, String targetStatus) {
        EvaluationTerm term = requireTerm(id);
        TermStatus target = TermStatus.parse(targetStatus);
        if (target == null) {
            throw new BizException(400, "Target status is required");
        }
        if (target == TermStatus.CALCULATED) {
            throw new BizException(400, "Use POST /api/results/calculate to move a term to CALCULATED");
        }
        assertTransition(term.getStatus(), target.name());
        if (target == TermStatus.PUBLISHED) {
            long resultCount = resultMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.StudentTermResult>()
                    .eq(com.campus.evaluation.entity.StudentTermResult::getTermId, id));
            if (resultCount == 0) {
                throw new BizException(400, "Calculate the results before publishing the term");
            }
        }
        EvaluationTerm before = copy(term);
        term.setStatus(target.name());
        termMapper.updateById(term);
        auditService.log("term", "STATUS_CHANGE", id, statusView(before.getStatus()), statusView(term.getStatus()));
        return toVO(termMapper.selectById(id), true);
    }

    public EvaluationTerm requireTerm(Long id) {
        if (id == null) {
            throw new BizException(400, "termId is required");
        }
        EvaluationTerm term = termMapper.selectById(id);
        if (term == null) {
            throw new BizException(404, "Term not found");
        }
        return term;
    }

    /**
     * Resolve an explicitly requested term or, when absent, the newest term in
     * an active review phase (OPEN / REVIEW_L1 / REVIEW_L2). Falls back to the
     * newest term of any status so read-only screens still work.
     */
    public EvaluationTerm resolveTerm(Long termId) {
        if (termId != null) {
            return requireTerm(termId);
        }
        List<EvaluationTerm> active = termMapper.selectList(new LambdaQueryWrapper<EvaluationTerm>()
                .in(EvaluationTerm::getStatus, TermStatus.OPEN.name(), TermStatus.REVIEW_L1.name(),
                        TermStatus.REVIEW_L2.name())
                .orderByDesc(EvaluationTerm::getId));
        if (!active.isEmpty()) {
            return active.get(0);
        }
        EvaluationTerm latest = termMapper.selectOne(new LambdaQueryWrapper<EvaluationTerm>()
                .orderByDesc(EvaluationTerm::getId).last("LIMIT 1"));
        if (latest == null) {
            throw new BizException(404, "No evaluation term exists yet");
        }
        return latest;
    }

    public boolean canTransition(String from, String to) {
        return transitionMapper.selectCount(new LambdaQueryWrapper<TermStatusTransition>()
                .eq(TermStatusTransition::getFromStatus, from)
                .eq(TermStatusTransition::getToStatus, to)) > 0;
    }

    public void assertTransition(String from, String to) {
        if (!canTransition(from, to)) {
            throw new BizException(409, "The term cannot move from " + from + " to " + to);
        }
    }

    /** Update the status after the caller has already validated the transition. */
    public void setStatusOnly(EvaluationTerm term, TermStatus target) {
        term.setStatus(target.name());
        termMapper.updateById(term);
    }

    private void validateDates(TermRequest request) {
        if (request.getStartDate() != null && request.getEndDate() != null
                && request.getEndDate().isBefore(request.getStartDate())) {
            throw new BizException(400, "End date must not be before start date");
        }
    }

    private TermVO toVO(EvaluationTerm term, boolean includeTransitions) {
        TermVO vo = new TermVO();
        vo.setId(term.getId());
        vo.setName(term.getName());
        vo.setStartDate(term.getStartDate());
        vo.setEndDate(term.getEndDate());
        vo.setStatus(term.getStatus());
        vo.setCreatedAt(term.getCreatedAt());
        vo.setUpdatedAt(term.getUpdatedAt());
        vo.setResultCount(resultMapper.selectCount(new LambdaQueryWrapper<com.campus.evaluation.entity.StudentTermResult>()
                .eq(com.campus.evaluation.entity.StudentTermResult::getTermId, term.getId())));
        if (includeTransitions) {
            List<String> allowed = new ArrayList<>();
            for (TermStatusTransition transition : transitionMapper.selectList(
                    new LambdaQueryWrapper<TermStatusTransition>()
                            .eq(TermStatusTransition::getFromStatus, term.getStatus()))) {
                if (!TermStatus.CALCULATED.name().equals(transition.getToStatus())) {
                    allowed.add(transition.getToStatus());
                }
            }
            vo.setAllowedNextStatuses(allowed);
        } else {
            vo.setAllowedNextStatuses(List.of());
        }
        return vo;
    }

    private EvaluationTerm copy(EvaluationTerm term) {
        EvaluationTerm copy = new EvaluationTerm();
        copy.setId(term.getId());
        copy.setName(term.getName());
        copy.setStartDate(term.getStartDate());
        copy.setEndDate(term.getEndDate());
        copy.setStatus(term.getStatus());
        copy.setCreatedAt(term.getCreatedAt());
        copy.setUpdatedAt(term.getUpdatedAt());
        return copy;
    }

    private Object statusView(String status) {
        return java.util.Map.of("status", status);
    }

    private String required(String value, String message) {
        if (value == null || value.isBlank()) {
            throw new BizException(400, message);
        }
        return value.trim();
    }
}
