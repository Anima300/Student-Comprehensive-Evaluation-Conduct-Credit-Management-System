package com.campus.evaluation.security;

import com.campus.evaluation.common.BizException;
import com.campus.evaluation.common.LoginUser;
import com.campus.evaluation.common.R;
import com.campus.evaluation.common.UserContext;
import com.campus.evaluation.common.UserStatus;
import com.campus.evaluation.entity.SysUser;
import com.campus.evaluation.mapper.SysUserMapper;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

import java.io.IOException;
import java.nio.charset.StandardCharsets;

@Component
@RequiredArgsConstructor
public class AuthInterceptor implements HandlerInterceptor {

    private final JwtUtil jwtUtil;
    private final ObjectMapper objectMapper;
    private final SysUserMapper sysUserMapper;

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler)
            throws IOException {
        if ("OPTIONS".equalsIgnoreCase(request.getMethod())) {
            return true;
        }

        String header = request.getHeader("Authorization");
        if (header == null || !header.startsWith("Bearer ")) {
            return writeError(response, 401, "Not logged in");
        }

        try {
            LoginUser user = jwtUtil.parseToken(header.substring(7).trim());
            // Role, real name and enabled status are read from the database on
            // every request, so reassigning a role or disabling an account takes
            // effect immediately even while an old token is still valid.
            SysUser dbUser = sysUserMapper.selectById(user.getUserId());
            if (dbUser == null || !UserStatus.ACTIVE.name().equals(dbUser.getStatus())) {
                return writeError(response, 401, "Account is not available");
            }
            user.setUsername(dbUser.getUsername());
            user.setRealName(dbUser.getRealName());
            user.setRole(dbUser.getRole());
            UserContext.set(user);
        } catch (BizException ex) {
            return writeError(response, ex.getCode(), ex.getMessage());
        } catch (Exception ex) {
            return writeError(response, 401, "Invalid or expired token");
        }

        if (handler instanceof HandlerMethod handlerMethod) {
            RequireRole annotation = handlerMethod.getMethodAnnotation(RequireRole.class);
            if (annotation == null) {
                annotation = handlerMethod.getBeanType().getAnnotation(RequireRole.class);
            }
            if (annotation != null && annotation.value().length > 0) {
                LoginUser user = UserContext.get();
                if (!user.hasRole(annotation.value())) {
                    return writeError(response, 403, "You do not have permission to access this resource");
                }
            }
        }
        return true;
    }

    @Override
    public void afterCompletion(HttpServletRequest request, HttpServletResponse response, Object handler, Exception ex) {
        UserContext.clear();
    }

    private boolean writeError(HttpServletResponse response, int code, String message) throws IOException {
        UserContext.clear();
        response.setStatus(code);
        response.setCharacterEncoding(StandardCharsets.UTF_8.name());
        response.setContentType(MediaType.APPLICATION_JSON_VALUE);
        response.getWriter().write(objectMapper.writeValueAsString(R.error(code, message)));
        return false;
    }
}
