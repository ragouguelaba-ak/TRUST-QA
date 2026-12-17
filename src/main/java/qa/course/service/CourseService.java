package qa.course.service;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.validation.annotation.Validated;

import qa.course.dto.CourseRequest;
import qa.course.dto.CourseResponse;
import qa.course.entity.Course;
import qa.course.enums.CourseStatus;
import qa.course.exception.*;
import qa.course.repository.CourseRepository;

import java.util.List;
import java.util.UUID;

@Service
@Validated
@Transactional(readOnly = true)
public class CourseService {

    private final CourseRepository repository;

    public CourseService(CourseRepository repository) {
        this.repository = repository;
    }

    // Create a course
    @Transactional
    public CourseResponse create(
            @NotNull @Valid CourseRequest request
    ) {

        checkAvailable(request.code());

        Course course = new Course(
                request.code(),
                request.title(),
                request.description(),
                request.durationMinutes()
        );

        return persist(course);
    }

    // Retrieve a course by ID
    public CourseResponse findById(UUID id) {

        return CourseResponse.from(
                requireCourse(id)
        );
    }

    // Retrieve all courses
    public List<CourseResponse> findAll() {

        return repository.findAll()
                .stream()
                .map(CourseResponse::from)
                .toList();
    }

    // Retrieve published courses
    public List<CourseResponse> findPublished() {

        return repository
                .findByStatus(CourseStatus.PUBLISHED)
                .stream()
                .map(CourseResponse::from)
                .toList();
    }

    // Update a course
    @Transactional
    public CourseResponse update(
            UUID id,
            @NotNull @Valid CourseRequest request
    ) {

        Course course = requireCourse(id);

        requireActive(course, "edit");

        if (!course.getCode().equals(request.code())) {

            checkAvailable(request.code());
        }

        course.setCode(request.code());
        course.setTitle(request.title());
        course.setDescription(request.description());
        course.setDurationMinutes(
                request.durationMinutes()
        );

        return persist(course);
    }

    // Publish a course
    @Transactional
    public CourseResponse publish(UUID id) {

        Course course = requireCourse(id);

        if (course.getStatus() != CourseStatus.DRAFT) {

            throw new InvalidCourseStatusException(
                    "Cannot publish " + course.getStatus()
            );
        }

        course.setStatus(CourseStatus.PUBLISHED);

        return persist(course);
    }

    // Archive a course
    @Transactional
    public CourseResponse archive(UUID id) {

        Course course = requireCourse(id);

        requireActive(course, "archive");

        course.setStatus(CourseStatus.ARCHIVED);

        return persist(course);
    }

    // Check whether a course can be modified
    private void requireActive(
            Course course,
            String action
    ) {

        if (course.getStatus() == CourseStatus.ARCHIVED) {

            throw new InvalidCourseStatusException(
                    "Cannot " + action + " an archived course"
            );
        }
    }

    // Retrieve an existing course
    private Course requireCourse(UUID id) {

        return repository.findById(id)
                .orElseThrow(() ->
                        new CourseNotFoundException(id)
                );
    }

    // Check course code availability
    private void checkAvailable(String code) {

        if (repository.existsByCode(code)) {

            throw new DuplicateCourseCodeException(code);
        }
    }

    // Save and convert to response DTO
    private CourseResponse persist(Course course) {

        return CourseResponse.from(
                repository.saveAndFlush(course)
        );
    }
}