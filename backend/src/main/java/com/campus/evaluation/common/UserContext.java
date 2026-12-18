package com.campus.evaluation.common;

/**
 * Per-request authenticated user, populated by AuthInterceptor.
 */
public final class UserContext {

    private static final ThreadLocal<LoginUser> HOLDER = new ThreadLocal<>();

    private UserContext() {
    }

    public static void set(LoginUser user) {
        HOLDER.set(user);
    }

    public static LoginUser getOrNull() {
        return HOLDER.get();
    }

    public static LoginUser get() {
        LoginUser user = HOLDER.get();
        if (user == null) {
            throw new BizException(401, "Not logged in");
        }
        return user;
    }

    public static void clear() {
        HOLDER.remove();
    }
}
