package qa.course.integration;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

final class CourseData {

    static Map<String, Object> fresh() {

        return new HashMap<>(

                Map.of(

                        "code",
                        "IT-" + UUID.randomUUID(),

                        "title",
                        "Road signs",

                        "description",
                        "Practice",

                        "durationMinutes",
                        30
                )
        );
    }
}