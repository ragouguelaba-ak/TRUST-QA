package qa.course.entity;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import qa.course.enums.CourseStatus;

import static org.assertj.core.api.Assertions.assertThat;

class CourseTest {

    private Course course;

    @BeforeEach
    void setUp() {

        course = new Course(
                "DRV-001",
                "Traffic Regulations",
                "Introduction to traffic regulations",
                60
        );
    }

    @Test
    @DisplayName("ENT-001: Create a valid course")
    void shouldCreateValidCourse() {

        assertThat(course.getCode())
                .isEqualTo("DRV-001");

        assertThat(course.getTitle())
                .isEqualTo("Traffic Regulations");

        assertThat(course.getDescription())
                .isEqualTo(
                        "Introduction to traffic regulations"
                );

        assertThat(course.getDurationMinutes())
                .isEqualTo(60);
    }

    @Test
    @DisplayName("ENT-002: New course should be DRAFT")
    void shouldHaveDraftStatusByDefault() {

        assertThat(course.getStatus())
                .isEqualTo(CourseStatus.DRAFT);
    }

    @Test
    @DisplayName("ENT-003: ID should be null before persistence")
    void shouldHaveNullIdBeforePersistence() {

        assertThat(course.getId())
                .isNull();
    }

    @Test
    @DisplayName("ENT-004: Update course title")
    void shouldUpdateCourseTitle() {

        course.setTitle("Advanced Traffic Regulations");

        assertThat(course.getTitle())
                .isEqualTo("Advanced Traffic Regulations");
    }

    @Test
    @DisplayName("ENT-005: Update course status")
    void shouldUpdateCourseStatus() {

        course.setStatus(CourseStatus.PUBLISHED);

        assertThat(course.getStatus())
                .isEqualTo(CourseStatus.PUBLISHED);
    }
}