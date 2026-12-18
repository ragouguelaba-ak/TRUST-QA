package qa.course.exception;

import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.dao.OptimisticLockingFailureException;

import org.springframework.http.ResponseEntity;

import org.springframework.http.converter
        .HttpMessageNotReadableException;

import org.springframework.web.bind
        .MethodArgumentNotValidException;

import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import org.springframework.web.method.annotation
        .MethodArgumentTypeMismatchException;

import qa.course.controller.CourseController;

import java.sql.SQLException;

import java.util.List;

@RestControllerAdvice(
        assignableTypes = CourseController.class
)
public class GlobalExceptionHandler {

    // Invalid request fields
    @ExceptionHandler(
            MethodArgumentNotValidException.class
    )
    public ResponseEntity<ApiErrorResponse> invalid(
            MethodArgumentNotValidException ex
    ) {

        List<String> fields = ex
                .getBindingResult()
                .getFieldErrors()
                .stream()
                .map(error -> error.getField())
                .distinct()
                .sorted()
                .toList();

        ApiErrorResponse response =
                new ApiErrorResponse(
                        400,
                        "VALIDATION_FAILED",
                        fields
                );

        return ResponseEntity
                .badRequest()
                .body(response);
    }

    // Invalid UUID
    @ExceptionHandler(
            MethodArgumentTypeMismatchException.class
    )
    public ResponseEntity<ApiErrorResponse> invalidId() {

        return error(400, "INVALID_ID");
    }

    // Malformed JSON or invalid JSON types
    @ExceptionHandler(
            HttpMessageNotReadableException.class
    )
    public ResponseEntity<ApiErrorResponse> unreadable() {

        return error(400, "INVALID_BODY");
    }

    // Course not found
    @ExceptionHandler(
            CourseNotFoundException.class
    )
    public ResponseEntity<ApiErrorResponse> missing() {

        return error(404, "COURSE_NOT_FOUND");
    }

    // Duplicate course detected by service
    @ExceptionHandler(
            DuplicateCourseCodeException.class
    )
    public ResponseEntity<ApiErrorResponse> duplicate() {

        return error(409, "DUPLICATE_CODE");
    }

    // Invalid course status transition
    @ExceptionHandler(
            InvalidCourseStatusException.class
    )
    public ResponseEntity<ApiErrorResponse> invalidStatus() {

        return error(409, "INVALID_STATUS");
    }

    // Optimistic locking conflict
    @ExceptionHandler(
            OptimisticLockingFailureException.class
    )
    public ResponseEntity<ApiErrorResponse> stale() {

        return error(409, "VERSION_CONFLICT");
    }

    // Database uniqueness conflict
    @ExceptionHandler(
            DataIntegrityViolationException.class
    )
    public ResponseEntity<ApiErrorResponse> integrity(
            DataIntegrityViolationException ex
    ) {

        if (ex instanceof DuplicateKeyException ||

                (ex.getMostSpecificCause()
                        instanceof SQLException sql

                        && "23505".equals(
                                sql.getSQLState()
                        ))) {

            return error(409, "UNIQUE_CONFLICT");
        }

        // Preserve unrelated database failures
        throw ex;
    }

    // Standardized error response
    private ResponseEntity<ApiErrorResponse> error(
            int status,
            String code
    ) {

        ApiErrorResponse response =
                new ApiErrorResponse(
                        status,
                        code,
                        List.of()
                );

        return ResponseEntity
                .status(status)
                .body(response);
    }
}