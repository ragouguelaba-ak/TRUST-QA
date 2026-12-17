package qa.course.dto;

import jakarta.validation.constraints.*;

public record CourseRequest(

        @NotBlank
        @Size(max = 50)
        String code,

        @NotBlank
        @Size(max = 200)
        String title,

        @Size(max = 2000)
        String description,

        @NotNull
        @Min(1)
        Integer durationMinutes

) {

    public CourseRequest {

        if (code != null) {
            code = code.strip();
        }

        if (title != null) {
            title = title.strip();
        }
    }
}