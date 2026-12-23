package qa.course.repository;

import jakarta.persistence.EntityManager;
import jakarta.validation.ConstraintViolationException;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.test.context.ActiveProfiles;

import qa.course.entity.Course;
import qa.course.enums.CourseStatus;

import io.qameta.allure.Epic;
import io.qameta.allure.Feature;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.*;

@Epic("Course Management")
@Feature("Database Persistence")
@DataJpaTest(showSql = false)
@ActiveProfiles("test")
class CourseRepositoryTest {

    @Autowired
    private CourseRepository courseRepository;

    @Autowired
    private EntityManager entityManager;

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

    // REP-001
    @Test
    @DisplayName("Save a valid course")
    void shouldSaveCourse() {

        Course savedCourse =
                courseRepository.saveAndFlush(course);

        assertThat(savedCourse.getId())
                .isNotNull();

        assertThat(savedCourse.getCode())
                .isEqualTo("DRV-001");

        assertThat(savedCourse.getStatus())
                .isEqualTo(CourseStatus.DRAFT);

        assertThat(savedCourse.getVersion())
                .isNotNull();
    }

    // REP-002
    @Test
    @DisplayName("Find course by code")
    void shouldFindCourseByCode() {

        courseRepository.saveAndFlush(course);

        entityManager.clear();

        Optional<Course> result =
                courseRepository.findByCode("DRV-001");

        assertThat(result).isPresent();

        assertThat(result.orElseThrow().getTitle())
                .isEqualTo("Traffic Regulations");
    }

    // REP-003
    @Test
    @DisplayName("Return empty for unknown course code")
    void shouldReturnEmptyForUnknownCode() {

        Optional<Course> result =
                courseRepository.findByCode("UNKNOWN");

        assertThat(result).isEmpty();
    }

    // REP-004
    @Test
    @DisplayName("Check existing course code")
    void shouldReturnTrueForExistingCode() {

        courseRepository.saveAndFlush(course);

        boolean exists =
                courseRepository.existsByCode("DRV-001");

        assertThat(exists).isTrue();
    }

    // REP-005
    @Test
    @DisplayName("Check unknown course code")
    void shouldReturnFalseForUnknownCode() {

        boolean exists =
                courseRepository.existsByCode("UNKNOWN");

        assertThat(exists).isFalse();
    }

    // REP-006
    @Test
    @DisplayName("Reject duplicate course codes")
    void shouldRejectDuplicateCourseCode() {

        courseRepository.saveAndFlush(course);

        Course duplicate = new Course(
                "DRV-001",
                "Another Course",
                "Duplicate course code",
                90
        );

        assertThatThrownBy(() ->
                courseRepository.saveAndFlush(duplicate)
        )
        .isInstanceOf(
                DataIntegrityViolationException.class
        );
    }

    // REP-007
    @Test
    @DisplayName("Find published courses only")
    void shouldFindPublishedCourses() {

        course.setStatus(CourseStatus.PUBLISHED);

        Course draftCourse = new Course(
                "DRV-002",
                "Road Signs",
                "Introduction to road signs",
                45
        );

        courseRepository.saveAllAndFlush(
                List.of(course, draftCourse)
        );

        List<Course> results =
                courseRepository.findByStatus(
                        CourseStatus.PUBLISHED
                );

        assertThat(results)
                .hasSize(1)
                .extracting(Course::getCode)
                .containsExactly("DRV-001");
    }

    // REP-008
    @Test
    @DisplayName("Search course title ignoring case")
    void shouldSearchByTitleIgnoringCase() {

        courseRepository.saveAndFlush(course);

        List<Course> results =
                courseRepository
                        .findByTitleContainingIgnoreCase(
                                "traffic"
                        );

        assertThat(results)
                .hasSize(1);

        assertThat(results.get(0).getTitle())
                .isEqualTo("Traffic Regulations");
    }

    // REP-009
    @Test
    @DisplayName("Update an existing course")
    void shouldUpdateCourse() {

        Course savedCourse =
                courseRepository.saveAndFlush(course);

        Long initialVersion =
                savedCourse.getVersion();

        savedCourse.setTitle(
                "Advanced Traffic Regulations"
        );

        courseRepository.saveAndFlush(savedCourse);

        entityManager.clear();

        Course updatedCourse =
                courseRepository
                        .findById(savedCourse.getId())
                        .orElseThrow();

        assertThat(updatedCourse.getTitle())
                .isEqualTo("Advanced Traffic Regulations");

        assertThat(updatedCourse.getVersion())
                .isGreaterThan(initialVersion);
    }

    // REP-010
    @Test
    @DisplayName("Delete an existing course")
    void shouldDeleteCourse() {

        Course savedCourse =
                courseRepository.saveAndFlush(course);

        courseRepository.deleteById(
                savedCourse.getId()
        );

        courseRepository.flush();

        entityManager.clear();

        Optional<Course> result =
                courseRepository.findById(
                        savedCourse.getId()
                );

        assertThat(result).isEmpty();
    }

    // REP-011
    @Test
    @DisplayName("Count courses by status")
    void shouldCountCoursesByStatus() {

        courseRepository.saveAndFlush(course);

        long draftCount =
                courseRepository.countByStatus(
                        CourseStatus.DRAFT
                );

        long publishedCount =
                courseRepository.countByStatus(
                        CourseStatus.PUBLISHED
                );

        assertThat(draftCount).isEqualTo(1L);

        assertThat(publishedCount).isZero();
    }

    // REP-012
    @Test
    @DisplayName("Generate course timestamps")
    void shouldGenerateTimestamps() {

        Course savedCourse =
                courseRepository.saveAndFlush(course);

        assertThat(savedCourse.getCreatedAt())
                .isNotNull();

        assertThat(savedCourse.getUpdatedAt())
                .isNotNull();
    }

    // REP-013
    @Test
    @DisplayName("Reject zero course duration")
    void shouldRejectInvalidDuration() {

        course.setDurationMinutes(0);

        assertThatThrownBy(() ->
                courseRepository.saveAndFlush(course)
        )
        .isInstanceOf(
                ConstraintViolationException.class
        );
    }

    // REP-014
    @Test
    @DisplayName("Reject blank course title")
    void shouldRejectBlankTitle() {

        course.setTitle("   ");

        assertThatThrownBy(() ->
                courseRepository.saveAndFlush(course)
        )
        .isInstanceOf(
                ConstraintViolationException.class
        );
    }

    // REP-015
    @Test
    @DisplayName("Find course by ID and status")
    void shouldFindCourseByIdAndStatus() {

        Course savedCourse =
                courseRepository.saveAndFlush(course);

        Optional<Course> draftResult =
                courseRepository.findByIdAndStatus(
                        savedCourse.getId(),
                        CourseStatus.DRAFT
                );

        Optional<Course> publishedResult =
                courseRepository.findByIdAndStatus(
                        savedCourse.getId(),
                        CourseStatus.PUBLISHED
                );

        assertThat(draftResult).isPresent();

        assertThat(publishedResult).isEmpty();
    }
}