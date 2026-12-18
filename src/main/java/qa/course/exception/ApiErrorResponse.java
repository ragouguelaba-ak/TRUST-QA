package qa.course.exception;

import java.util.List;

public record ApiErrorResponse(

        int status,

        String code,

        List<String> fields

) {
}