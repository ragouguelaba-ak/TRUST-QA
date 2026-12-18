package qa.course.exception;

import org.springframework.http.ResponseEntity;

import org.springframework.http.converter
        .HttpMessageNotReadableException;

import org.springframework.web.bind
        .MethodArgumentNotValidException;

import org.springframework.web.bind.annotation.*;

import org.springframework.web.method.annotation
        .MethodArgumentTypeMismatchException;

import qa.course.controller.CourseController;

import java.util.List;

@RestControllerAdvice(
        assignableTypes = CourseController.class
)
public class GlobalExceptionHandler {

    // Handle invalid request fields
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

    // Handle invalid UUID
    @ExceptionHandler(
            MethodArgumentTypeMismatchException.class
    )
    public ResponseEntity<ApiErrorResponse> invalidId() {

        return error(400, "INVALID_ID");
    }

    // Handle malformed JSON
    @ExceptionHandler(
            HttpMessageNotReadableException.class
    )
    public ResponseEntity<ApiErrorResponse> unreadable() {

        return error(400, "INVALID_BODY");
    }

    // Handle missing courses
    @ExceptionHandler(
            CourseNotFoundException.class
    )
    public ResponseEntity<ApiErrorResponse> missing() {

        return error(404, "COURSE_NOT_FOUND");
    }

    // Handle duplicate course codes
    @ExceptionHandler(
            DuplicateCourseCodeException.class
    )
    public ResponseEntity<ApiErrorResponse> duplicate() {

        return error(409, "DUPLICATE_CODE");
    }

    // Handle invalid status transitions
    @ExceptionHandler(
            InvalidCourseStatusException.class
    )
    public ResponseEntity<ApiErrorResponse> invalidStatus() {

        return error(409, "INVALID_STATUS");
    }

    // Create a standardized error response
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