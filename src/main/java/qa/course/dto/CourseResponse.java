package qa.course.dto;

import qa.course.entity.Course;
import qa.course.enums.CourseStatus;

import java.time.Instant;
import java.util.UUID;

public record CourseResponse(

        UUID id,
        String code,
        String title,
        String description,
        Integer durationMinutes,
        CourseStatus status,
        Instant createdAt,
        Instant updatedAt,
        Long version

) {

    public static CourseResponse from(Course course) {

        return new CourseResponse(
                course.getId(),
                course.getCode(),
                course.getTitle(),
                course.getDescription(),
                course.getDurationMinutes(),
                course.getStatus(),
                course.getCreatedAt(),
                course.getUpdatedAt(),
                course.getVersion()
        );
    }
}