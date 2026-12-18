package com.campus.evaluation.common;

import lombok.Getter;

/**
 * Business exception. The code is used both as the HTTP status and the R.code.
 */
@Getter
public class BizException extends RuntimeException {

    private final int code;
    private final Object data;

    public BizException(String message) {
        this(400, message, null);
    }

    public BizException(int code, String message) {
        this(code, message, null);
    }

    public BizException(int code, String message, Object data) {
        super(message);
        this.code = code;
        this.data = data;
    }
}
