package qa.course.dto;

import com.fasterxml.jackson.databind.annotation.JsonDeserialize;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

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
        @JsonDeserialize(using = StrictMinutes.class)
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