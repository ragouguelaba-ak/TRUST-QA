package qa.course.fixture;

import java.util.List;
import java.util.UUID;

import qa.course.entity.Course;
import qa.course.enums.CourseStatus;

public final class CourseTestDataFactory {

    private CourseTestDataFactory() {
        throw new IllegalStateException(
                "Utility class cannot be instantiated"
        );
    }

    // =====================================================
    // Generate unique course codes
    // =====================================================

    public static String uniqueCode() {

        return "QA-" + UUID.randomUUID()
                .toString()
                .substring(0, 8)
                .toUpperCase(java.util.Locale.ROOT);
    }

    // =====================================================
    // Default course
    // =====================================================

    public static Course course() {

        return course(
                uniqueCode(),
                "Road Safety Fundamentals"
        );
    }

    // =====================================================
    // Course with custom code
    // =====================================================

    public static Course course(String code) {

        return course(
                code,
                "Road Safety Fundamentals"
        );
    }

    // =====================================================
    // Course with custom code and title
    // =====================================================

    public static Course course(
            String code,
            String title
    ) {

        return new Course(
                code,
                title,
                "Automated integration test course",
                60
        );
    }

    // =====================================================
    // Fully configurable course
    // =====================================================

    public static Course course(
            String code,
            String title,
            String description,
            int durationMinutes
    ) {

        return new Course(
                code,
                title,
                description,
                durationMinutes
        );
    }

    // =====================================================
    // Course with a specific status
    // =====================================================

    public static Course withStatus(
            String code,
            CourseStatus status
    ) {

        Course course = course(code);

        course.setStatus(status);

        return course;
    }

    // =====================================================
    // Draft course
    // =====================================================

    public static Course draftCourse() {

        return withStatus(
                uniqueCode(),
                CourseStatus.DRAFT
        );
    }

    // =====================================================
    // Published course
    // =====================================================

    public static Course publishedCourse() {

        return withStatus(
                uniqueCode(),
                CourseStatus.PUBLISHED
        );
    }

    // =====================================================
    // Archived course
    // =====================================================

    public static Course archivedCourse() {

        return withStatus(
                uniqueCode(),
                CourseStatus.ARCHIVED
        );
    }

    // =====================================================
    // Deterministic dataset for pagination and sorting
    // =====================================================

    public static List<Course> fiveCourses() {

        return List.of(
                course(
                        "DRV-001",
                        "Road Signs",
                        "Introduction to road signs",
                        30
                ),

                course(
                        "DRV-002",
                        "Parking",
                        "Parking techniques",
                        45
                ),

                course(
                        "DRV-003",
                        "Highway Driving",
                        "Highway safety",
                        60
                ),

                course(
                        "DRV-004",
                        "Night Driving",
                        "Driving at night",
                        75
                ),

                course(
                        "DRV-005",
                        "Emergency Braking",
                        "Emergency braking techniques",
                        90
                )
        );
    }
}