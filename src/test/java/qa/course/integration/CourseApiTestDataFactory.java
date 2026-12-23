package qa.course.integration;

import java.util.LinkedHashMap;
import java.util.Map;

final class CourseApiTestDataFactory {

    private CourseApiTestDataFactory() {
        throw new IllegalStateException(
                "Utility class cannot be instantiated"
        );
    }

    static Map<String, Object> data(
            String code
    ) {

        Map<String, Object> body =
                new LinkedHashMap<>();

        body.put(
                "code",
                code
        );

        body.put(
                "title",
                "Road signs"
        );

        body.put(
                "description",
                "École de conduite"
        );

        body.put(
                "durationMinutes",
                45
        );

        return body;
    }
}