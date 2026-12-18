package qa.course.service;

import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.params.provider.ValueSource;
import org.mockito.*;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.dao.DataAccessResourceFailureException;
import qa.course.dto.*;
import qa.course.entity.Course;
import qa.course.enums.CourseStatus;
import qa.course.exception.*;
import qa.course.repository.CourseRepository;

import io.qameta.allure.Epic;
import io.qameta.allure.Feature;
import io.qameta.allure.Story;
import io.qameta.allure.Severity;
import io.qameta.allure.SeverityLevel;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;
import static qa.course.enums.CourseStatus.*;

@Epic("Course Management")
@Feature("Service Layer")
@ExtendWith(MockitoExtension.class)
class CourseServiceTest {
    @Mock CourseRepository repository;
    @InjectMocks CourseService service;
    @Captor ArgumentCaptor<Course> captured;

    private final UUID id = UUID.randomUUID();
    private final CourseRequest request = new CourseRequest("DRV-001", "Signs", "Road signs", 30);

    private Course existing(CourseStatus status) {
        Course course = new Course("DRV-001", "Old", null, 10);
        course.setStatus(status);
        when(repository.findById(id)).thenReturn(Optional.of(course));
        return course;
    }

    private void allowWrite() {
        when(repository.saveAndFlush(any(Course.class))).thenAnswer(call -> call.getArgument(0));
    }

    @Test
    @Story("Create a driving course")
    @Severity(SeverityLevel.CRITICAL)
    void checksCodeBeforeSavingDraft() {
        when(repository.existsByCode("DRV-001")).thenReturn(false);
        allowWrite();
        CourseResponse result = service.create(request);

        InOrder order = inOrder(repository);
        order.verify(repository).existsByCode("DRV-001");
        order.verify(repository).saveAndFlush(captured.capture());
        Course saved = captured.getValue();
        assertEquals(DRAFT, saved.getStatus());
        assertEquals("DRV-001", saved.getCode());
        assertEquals("Signs", saved.getTitle());
        assertEquals("Road signs", saved.getDescription());
        assertEquals(30, saved.getDurationMinutes());
        assertEquals(DRAFT, result.status());
        verifyNoMoreInteractions(repository);
    }

    @Test
    @Story("Create a driving course")
    @Severity(SeverityLevel.CRITICAL)
    void stripsSpacesBeforeCheckingDuplicate() {
        when(repository.existsByCode("DRV-001")).thenReturn(true);
        var input = new CourseRequest(" DRV-001 ", "Signs", null, 30);
        assertThrows(DuplicateCourseCodeException.class, () -> service.create(input));
        verify(repository, never()).saveAndFlush(any());
    }

    @Test
    @Story("Create a driving course")
    @Severity(SeverityLevel.CRITICAL)
    void usesResultReturnedByPersistence() {
        Course persisted = mock(Course.class);
        when(persisted.getId()).thenReturn(id);
        when(persisted.getVersion()).thenReturn(3L);
        when(repository.saveAndFlush(any())).thenReturn(persisted);
        var result = service.create(request);
        assertEquals(id, result.id());
        assertEquals(3L, result.version());
    }

    @Test
    @Story("Create a driving course")
    @Severity(SeverityLevel.CRITICAL)
    void propagatesWriteFailure() {
        var failure = new DataAccessResourceFailureException("offline");
        when(repository.saveAndFlush(any())).thenThrow(failure);
        assertSame(failure, assertThrows(DataAccessResourceFailureException.class,
                () -> service.create(request)));
        verify(repository, times(1)).saveAndFlush(any());
    }

    @Test
    @Story("Create a driving course")
    @Severity(SeverityLevel.CRITICAL)
    void failedLookupPreventsInsert() {
        when(repository.existsByCode("DRV-001"))
                .thenThrow(new DataAccessResourceFailureException("offline"));
        assertThrows(DataAccessResourceFailureException.class, () -> service.create(request));
        verify(repository, never()).saveAndFlush(any());
    }

    @ParameterizedTest
    @EnumSource(CourseStatus.class)
    void readsEachStatusWithoutWriting(CourseStatus status) {
        existing(status);
        var result = service.findById(id);
        assertEquals(status, result.status());
        assertEquals("Old", result.title());
        verify(repository).findById(id);
        verifyNoMoreInteractions(repository);
    }

    @ParameterizedTest
    @ValueSource(strings = {"read", "update", "publish", "archive"})
    void missingCourseStopsOperation(String operation) {
        when(repository.findById(id)).thenReturn(Optional.empty());
        var error = assertThrows(CourseNotFoundException.class, () -> {
            switch (operation) {
                case "read" -> service.findById(id);
                case "update" -> service.update(id, request);
                case "publish" -> service.publish(id);
                case "archive" -> service.archive(id);
                default -> fail(operation);
            }
        });
        assertTrue(error.getMessage().contains(id.toString()));
        verify(repository).findById(id);
        verifyNoMoreInteractions(repository);
    }

    @Test
    @Story("Create a driving course")
    @Severity(SeverityLevel.CRITICAL)
    void emptyCatalogReturnsEmptyList() {
        when(repository.findAll()).thenReturn(List.of());
        assertTrue(service.findAll().isEmpty());
    }

    @Test
    @Story("Map All Courses")
    @Severity(SeverityLevel.CRITICAL)
    void mapsAllCourses() {
        when(repository.findAll()).thenReturn(List.of(
                new Course("A", "Signs", null, 10), new Course("B", "Rules", null, 20)));
        assertEquals(List.of("A", "B"), service.findAll().stream().map(CourseResponse::code).toList());
    }

    @Test
    @Story("Requests Published Only")
    @Severity(SeverityLevel.CRITICAL)
    void requestsPublishedOnly() {
        Course course = new Course("A", "Rules", null, 10);
        course.setStatus(PUBLISHED);
        when(repository.findByStatus(PUBLISHED)).thenReturn(List.of(course));
        assertEquals(List.of(CourseResponse.from(course)), service.findPublished());
        verify(repository, never()).findAll();
    }

    @ParameterizedTest
    @EnumSource(value = CourseStatus.class, names = {"DRAFT", "PUBLISHED"})
    void editsWithoutTreatingOwnCodeAsDuplicate(CourseStatus status) {
        Course course = existing(status);
        allowWrite();
        var result = service.update(id, request);
        assertEquals("Signs", result.title());
        assertEquals("Road signs", result.description());
        assertEquals(30, result.durationMinutes());
        assertEquals(status, result.status());
        verify(repository, never()).existsByCode(anyString());
        verify(repository).saveAndFlush(same(course));
    }

    @Test
    @Story("Check New Code Before Changing it.")
    @Severity(SeverityLevel.CRITICAL)
    void checksNewCodeBeforeChangingIt() {
        existing(DRAFT);
        allowWrite();
        var result = service.update(id, new CourseRequest("B", "Rules", null, 5));
        assertEquals("B", result.code());
        verify(repository).existsByCode("B");
    }

    @Test
    @Story("Create a driving course")
    @Severity(SeverityLevel.CRITICAL)
    void duplicateUpdateLeavesEntityUntouched() {
        Course course = existing(DRAFT);
        when(repository.existsByCode("B")).thenReturn(true);
        var input = new CourseRequest("B", "Rules", null, 5);
        assertThrows(DuplicateCourseCodeException.class, () -> service.update(id, input));
        assertEquals("DRV-001", course.getCode());
        assertEquals("Old", course.getTitle());
        verify(repository, never()).saveAndFlush(any());
    }

    @Test
    @Story("Create a driving course")
    @Severity(SeverityLevel.CRITICAL)
    void cannotEditArchive() {
        Course course = existing(ARCHIVED);
        assertThrows(InvalidCourseStatusException.class, () -> service.update(id, request));
        assertEquals("Old", course.getTitle());
        verify(repository, never()).saveAndFlush(any());
    }

    @Test
    @Story("Create a driving course")
    @Severity(SeverityLevel.CRITICAL)
    void publishesDraft() {
        Course course = existing(DRAFT);
        allowWrite();
        assertEquals(PUBLISHED, service.publish(id).status());
        verify(repository).saveAndFlush(same(course));
    }

    @ParameterizedTest
    @EnumSource(value = CourseStatus.class, names = {"PUBLISHED", "ARCHIVED"})
    void refusesNonDraftPublication(CourseStatus status) {
        Course course = existing(status);
        assertThrows(InvalidCourseStatusException.class, () -> service.publish(id));
        assertEquals(status, course.getStatus());
        verify(repository, never()).saveAndFlush(any());
    }

    @ParameterizedTest
    @EnumSource(value = CourseStatus.class, names = {"DRAFT", "PUBLISHED"})
    void archivesActiveCourse(CourseStatus status) {
        Course course = existing(status);
        allowWrite();
        assertEquals(ARCHIVED, service.archive(id).status());
        verify(repository).saveAndFlush(same(course));
    }

    @Test
    @Story("Create a driving course")
    @Severity(SeverityLevel.CRITICAL)
    void rejectsRepeatedArchive() {
        existing(ARCHIVED);
        assertThrows(InvalidCourseStatusException.class, () -> service.archive(id));
        verify(repository, never()).saveAndFlush(any());
    }
}