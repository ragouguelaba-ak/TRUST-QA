package qa.course.integration;

import jakarta.persistence.EntityManager;

import java.sql.SQLException;

import java.util.List;
import java.util.UUID;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.params.provider.ValueSource;

import org.springframework.beans.factory.annotation.Autowired;

import org.springframework.dao.DataIntegrityViolationException;

import org.springframework.data.domain.Example;
import org.springframework.data.domain.ExampleMatcher;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;

import org.springframework.jdbc.core.JdbcTemplate;

import org.springframework.test.context.transaction.TestTransaction;

import qa.course.entity.Course;
import qa.course.enums.CourseStatus;
import qa.course.fixture.CourseTestDataFactory;
import qa.course.repository.CourseRepository;

import static org.junit.jupiter.api.Assertions.*;

@DisplayName("PostgreSQL Course Repository Integration Tests")
class CourseRepositoryPostgresIT
        extends AbstractPostgresIT {

    // =====================================================
    // Dependencies
    // =====================================================

    @Autowired
    private CourseRepository repository;

    @Autowired
    private EntityManager entityManager;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    // =====================================================
    // Helper methods
    // =====================================================

    private Course persist(Course course) {

        return repository.saveAndFlush(course);
    }

    private void flushAndClear() {

        entityManager.flush();

        entityManager.clear();
    }

    private Course reload(UUID id) {

        flushAndClear();

        return repository.findById(id)
                .orElseThrow();
    }

    private void insertFiveCourses() {

        repository.saveAllAndFlush(
                CourseTestDataFactory.fiveCourses()
        );

        entityManager.clear();
    }

    // =====================================================
    // PG-REP-001
    // =====================================================

    @Test
    @DisplayName("PG-REP-001 - Verify PostgreSQL connection")
    void shouldConnectToPostgreSQL() {

        String databaseVersion =
                jdbcTemplate.queryForObject(
                        "SELECT version()",
                        String.class
                );

        assertNotNull(databaseVersion);

        assertTrue(
                databaseVersion.contains("PostgreSQL")
        );

        String databaseName =
                jdbcTemplate.queryForObject(
                        "SELECT current_database()",
                        String.class
                );

        assertEquals(
                "trustqa_it",
                databaseName
        );
    }

    // =====================================================
    // PG-REP-002
    // =====================================================

    @Test
    @DisplayName("PG-REP-002 - Generate UUID when saving course")
    void shouldGenerateUuid() {

        Course course =
                CourseTestDataFactory.course();

        Course saved = persist(course);

        assertNotNull(saved.getId());

        assertTrue(
                repository.existsById(saved.getId())
        );

        UUID databaseId =
                jdbcTemplate.queryForObject(
                        """
                        SELECT id
                        FROM trustqa.courses
                        WHERE code = ?
                        """,
                        UUID.class,
                        saved.getCode()
                );

        assertEquals(
                saved.getId(),
                databaseId
        );
    }

    // =====================================================
    // PG-REP-003
    // =====================================================

    @Test
    @DisplayName("PG-REP-003 - Reload persisted course")
    void shouldReloadPersistedCourse() {

        Course saved = persist(
                CourseTestDataFactory.course(
                        "DRV-101",
                        "Road Signs",
                        "Introduction to traffic signs",
                        45
                )
        );

        Course reloaded = reload(saved.getId());

        assertNotSame(saved, reloaded);

        assertAll(
                () -> assertEquals(
                        saved.getId(),
                        reloaded.getId()
                ),

                () -> assertEquals(
                        "DRV-101",
                        reloaded.getCode()
                ),

                () -> assertEquals(
                        "Road Signs",
                        reloaded.getTitle()
                ),

                () -> assertEquals(
                        "Introduction to traffic signs",
                        reloaded.getDescription()
                ),

                () -> assertEquals(
                        45,
                        reloaded.getDurationMinutes()
                ),

                () -> assertEquals(
                        CourseStatus.DRAFT,
                        reloaded.getStatus()
                )
        );
    }

    // =====================================================
    // PG-REP-004
    // =====================================================

    @Test
    @DisplayName("PG-REP-004 - Return empty for missing UUID")
    void shouldReturnEmptyForMissingUuid() {

        UUID missingId = UUID.randomUUID();

        assertTrue(
                repository.findById(missingId)
                        .isEmpty()
        );
    }

    // =====================================================
    // PG-REP-005
    // =====================================================

    @Test
    @DisplayName("PG-REP-005 - Detect existing course code")
    void shouldDetectExistingCode() {

        persist(
                CourseTestDataFactory.course("DRV-201")
        );

        entityManager.clear();

        assertTrue(
                repository.existsByCode("DRV-201")
        );
    }

    // =====================================================
    // PG-REP-006
    // =====================================================

    @Test
    @DisplayName("PG-REP-006 - Return false for missing code")
    void shouldRejectMissingCode() {

        assertFalse(
                repository.existsByCode("MISSING-999")
        );
    }

    // =====================================================
    // PG-REP-007 to PG-REP-009
    // =====================================================

    @ParameterizedTest(name = "Find courses with status {0}")
    @EnumSource(
            value = CourseStatus.class,
            names = {
                    "DRAFT",
                    "PUBLISHED",
                    "ARCHIVED"
            }
    )
    void shouldFindCoursesByStatus(
            CourseStatus expectedStatus
    ) {

        Course draft =
                CourseTestDataFactory.withStatus(
                        "STATUS-001",
                        CourseStatus.DRAFT
                );

        Course published =
                CourseTestDataFactory.withStatus(
                        "STATUS-002",
                        CourseStatus.PUBLISHED
                );

        Course archived =
                CourseTestDataFactory.withStatus(
                        "STATUS-003",
                        CourseStatus.ARCHIVED
                );

        repository.saveAllAndFlush(
                List.of(draft, published, archived)
        );

        entityManager.clear();

        List<Course> result =
                repository.findByStatus(expectedStatus);

        assertEquals(1, result.size());

        assertEquals(
                expectedStatus,
                result.get(0).getStatus()
        );

        String expectedCode = switch (expectedStatus) {

            case DRAFT -> "STATUS-001";

            case PUBLISHED -> "STATUS-002";

            case ARCHIVED -> "STATUS-003";

            default -> throw new IllegalArgumentException(
                    "Unexpected status: " + expectedStatus
            );
        };

        assertEquals(
                expectedCode,
                result.get(0).getCode()
        );
    }

    // =====================================================
    // PG-REP-010 to PG-REP-012
    // =====================================================

    @ParameterizedTest(name = "Case-insensitive search for {0}")
    @ValueSource(strings = {
            "ROAD SIGNS",
            "road signs",
            "RoAd SiGnS"
    })
    void shouldFindTitleIgnoringCase(
            String searchTitle
    ) {

        persist(
                CourseTestDataFactory.course(
                        "SEARCH-001",
                        "Road Signs"
                )
        );

        persist(
                CourseTestDataFactory.course(
                        "SEARCH-002",
                        "Highway Driving"
                )
        );

        entityManager.clear();

        Course probe =
                CourseTestDataFactory.course(
                        "PROBE",
                        searchTitle
                );

        ExampleMatcher matcher =
                ExampleMatcher.matching()
                        .withIgnorePaths(
                                "id",
                                "code",
                                "description",
                                "durationMinutes",
                                "status",
                                "createdAt",
                                "updatedAt",
                                "version"
                        )
                        .withMatcher(
                                "title",
                                ExampleMatcher
                                        .GenericPropertyMatchers
                                        .exact()
                                        .ignoreCase()
                        );

        Example<Course> example =
                Example.of(probe, matcher);

        List<Course> result =
                repository.findAll(example);

        assertEquals(1, result.size());

        assertEquals(
                "SEARCH-001",
                result.get(0).getCode()
        );

        assertEquals(
                "Road Signs",
                result.get(0).getTitle()
        );
    }

    // =====================================================
    // PG-REP-013 to PG-REP-015
    // =====================================================

    @ParameterizedTest(
            name = "Page {0} should contain {1} courses"
    )
    @CsvSource({
            "0,2,DRV-001",
            "1,2,DRV-003",
            "2,1,DRV-005"
    })
    void shouldPaginateCourses(
            int pageNumber,
            int expectedSize,
            String expectedFirstCode
    ) {

        insertFiveCourses();

        PageRequest request = PageRequest.of(
                pageNumber,
                2,
                Sort.by("code").ascending()
        );

        Page<Course> result =
                repository.findAll(request);

        assertAll(
                () -> assertEquals(
                        pageNumber,
                        result.getNumber()
                ),

                () -> assertEquals(
                        expectedSize,
                        result.getNumberOfElements()
                ),

                () -> assertEquals(
                        5L,
                        result.getTotalElements()
                ),

                () -> assertEquals(
                        3,
                        result.getTotalPages()
                ),

                () -> assertEquals(
                        expectedFirstCode,
                        result.getContent()
                                .get(0)
                                .getCode()
                ),

                () -> assertEquals(
                        pageNumber == 2,
                        result.isLast()
                )
        );
    }

    // =====================================================
    // PG-REP-016
    // =====================================================

    @Test
    @DisplayName("PG-REP-016 - Sort course codes ascending")
    void shouldSortByCodeAscending() {

        insertFiveCourses();

        List<Course> result =
                repository.findAll(
                        Sort.by("code").ascending()
                );

        List<String> actualCodes = result.stream()
                .map(Course::getCode)
                .toList();

        assertEquals(
                List.of(
                        "DRV-001",
                        "DRV-002",
                        "DRV-003",
                        "DRV-004",
                        "DRV-005"
                ),
                actualCodes
        );
    }

    // =====================================================
    // PG-REP-017
    // =====================================================

    @Test
    @DisplayName("PG-REP-017 - Sort duration descending")
    void shouldSortByDurationDescending() {

        insertFiveCourses();

        List<Course> result =
                repository.findAll(
                        Sort.by("durationMinutes")
                                .descending()
                );

        List<Integer> durations = result.stream()
                .map(Course::getDurationMinutes)
                .toList();

        assertEquals(
                List.of(90, 75, 60, 45, 30),
                durations
        );
    }

    // =====================================================
    // PG-REP-018
    // =====================================================

    @Test
    @DisplayName("PG-REP-018 - Persist managed entity changes")
    void shouldUpdateCourse() {

        Course saved = persist(
                CourseTestDataFactory.course(
                        "UPDATE-001",
                        "Original Title"
                )
        );

        saved.setTitle("Updated Title");

        saved.setDescription(
                "Updated database description"
        );

        saved.setDurationMinutes(120);

        Course updated = reload(saved.getId());

        assertAll(
                () -> assertEquals(
                        "Updated Title",
                        updated.getTitle()
                ),

                () -> assertEquals(
                        "Updated database description",
                        updated.getDescription()
                ),

                () -> assertEquals(
                        120,
                        updated.getDurationMinutes()
                )
        );
    }

    // =====================================================
    // PG-REP-019
    // =====================================================

    @Test
    @DisplayName("PG-REP-019 - Increment optimistic version")
    void shouldIncrementVersion() {

        Course saved = persist(
                CourseTestDataFactory.course()
        );

        Long initialVersion = saved.getVersion();

        assertNotNull(initialVersion);

        saved.setTitle("Updated Version Test");

        Course updated = reload(saved.getId());

        assertEquals(
                initialVersion + 1L,
                updated.getVersion().longValue()
        );
    }

    // =====================================================
    // PG-REP-020
    // =====================================================

    @Test
    @DisplayName("PG-REP-020 - Generate creation timestamps")
    void shouldGenerateTimestamps() {

        Course saved = persist(
                CourseTestDataFactory.course()
        );

        Course reloaded = reload(saved.getId());

        assertAll(
                () -> assertNotNull(
                        reloaded.getCreatedAt()
                ),

                () -> assertNotNull(
                        reloaded.getUpdatedAt()
                ),

                () -> assertFalse(
                        reloaded.getUpdatedAt()
                                .isBefore(
                                        reloaded.getCreatedAt()
                                )
                )
        );
    }

    // =====================================================
    // PG-REP-021
    // =====================================================

    @Test
    @DisplayName("PG-REP-021 - Maintain timestamps after update")
    void shouldMaintainUpdateTimestamp() {

        Course saved = persist(
                CourseTestDataFactory.course()
        );

        Course original = reload(saved.getId());

        var createdAt = original.getCreatedAt();

        var updatedAt = original.getUpdatedAt();

        original.setTitle("Timestamp Update");

        Course updated = reload(original.getId());

        assertAll(
                () -> assertEquals(
                        createdAt,
                        updated.getCreatedAt()
                ),

                () -> assertFalse(
                        updated.getUpdatedAt()
                                .isBefore(updatedAt)
                ),

                () -> assertEquals(
                        "Timestamp Update",
                        updated.getTitle()
                )
        );
    }

    // =====================================================
    // PG-REP-022
    // =====================================================

    @Test
    @DisplayName("PG-REP-022 - Delete persisted course")
    void shouldDeleteCourse() {

        Course saved = persist(
                CourseTestDataFactory.course()
        );

        UUID id = saved.getId();

        repository.deleteById(id);

        flushAndClear();

        assertFalse(
                repository.existsById(id)
        );

        assertTrue(
                repository.findById(id).isEmpty()
        );

        Long count = jdbcTemplate.queryForObject(
                """
                SELECT COUNT(*)
                FROM trustqa.courses
                WHERE id = ?
                """,
                Long.class,
                id
        );

        assertEquals(0L, count.longValue());
    }

    // =====================================================
    // PG-REP-023
    // =====================================================

    @Test
    @DisplayName("PG-REP-023 - Reject duplicate course codes")
    void shouldRejectDuplicateCode() {

        persist(
                CourseTestDataFactory.course(
                        "DUP-001",
                        "First Course"
                )
        );

        Course duplicate =
                CourseTestDataFactory.course(
                        "DUP-001",
                        "Second Course"
                );

        DataIntegrityViolationException exception =
                assertThrows(
                        DataIntegrityViolationException.class,
                        () -> repository.saveAndFlush(
                                duplicate
                        )
                );

        SQLException cause = assertInstanceOf(
                SQLException.class,
                exception.getMostSpecificCause()
        );

        assertEquals(
                "23505",
                cause.getSQLState()
        );
    }

    // =====================================================
    // PG-REP-024
    // =====================================================

    @Test
    @DisplayName("PG-REP-024 - Persist multiple courses")
    void shouldPersistMultipleCourses() {

        List<Course> courses =
                CourseTestDataFactory.fiveCourses();

        List<Course> saved =
                repository.saveAllAndFlush(courses);

        entityManager.clear();

        assertEquals(5, saved.size());

        assertEquals(5L, repository.count());

        assertTrue(
                saved.stream()
                        .allMatch(
                                course -> course.getId() != null
                        )
        );

        long uniqueIds = saved.stream()
                .map(Course::getId)
                .distinct()
                .count();

        assertEquals(5L, uniqueIds);

        Long databaseCount =
                jdbcTemplate.queryForObject(
                        """
                        SELECT COUNT(*)
                        FROM trustqa.courses
                        """,
                        Long.class
                );

        assertEquals(
                5L,
                databaseCount.longValue()
        );
    }

    // =====================================================
    // PG-REP-025
    // =====================================================

    @Test
    @DisplayName("PG-REP-025 - Roll back database transaction")
    void shouldRollBackTransaction() {

        assertTrue(
                TestTransaction.isActive()
        );

        Course saved = persist(
                CourseTestDataFactory.course(
                        "ROLLBACK-001",
                        "Transaction Rollback Test"
                )
        );

        UUID id = saved.getId();

        assertTrue(
                repository.existsById(id)
        );

        TestTransaction.flagForRollback();

        TestTransaction.end();

        assertFalse(
                TestTransaction.isActive()
        );

        TestTransaction.start();

        assertTrue(
                TestTransaction.isActive()
        );

        assertFalse(
                repository.existsById(id)
        );

        Long count = jdbcTemplate.queryForObject(
                """
                SELECT COUNT(*)
                FROM trustqa.courses
                WHERE id = ?
                """,
                Long.class,
                id
        );

        assertEquals(
                0L,
                count.longValue()
        );
    }
}