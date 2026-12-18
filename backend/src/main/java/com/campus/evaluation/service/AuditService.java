package com.campus.evaluation.service;

import com.campus.evaluation.common.LoginUser;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.entity.AuditLog;
import com.campus.evaluation.mapper.AuditLogMapper;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Service
@RequiredArgsConstructor
public class AuditService {

    private final AuditLogMapper auditLogMapper;
    private final ObjectMapper objectMapper;

    /**
     * Write an audit row inside the caller's transaction. Every state change in
     * the system calls this method.
     */
    public void log(String module, String action, Long targetId, Object before, Object after) {
        LoginUser user = UserContext.getOrNull();
        AuditLog log = new AuditLog();
        log.setUserId(user == null ? null : user.getUserId());
        log.setModule(module);
        log.setAction(action);
        log.setTargetId(targetId);
        log.setBeforeJson(toJson(before));
        log.setAfterJson(toJson(after));
        auditLogMapper.insert(log);
    }

    /**
     * Record a rejected attempt (for example reviewing a published term). This
     * runs in its own transaction so it survives the rollback caused by the
     * business exception that follows.
     */
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void logBlocked(String module, String action, Long targetId, Object detail) {
        LoginUser user = UserContext.getOrNull();
        AuditLog entry = new AuditLog();
        entry.setUserId(user == null ? null : user.getUserId());
        entry.setModule(module);
        entry.setAction(action + "_BLOCKED");
        entry.setTargetId(targetId);
        entry.setBeforeJson(null);
        entry.setAfterJson(toJson(detail));
        auditLogMapper.insert(entry);
    }

    private String toJson(Object value) {
        if (value == null) {
            return null;
        }
        try {
            return objectMapper.writeValueAsString(value);
        } catch (Exception ex) {
            log.warn("Could not serialise audit payload: {}", ex.getMessage());
            return String.valueOf(value);
        }
    }
}
