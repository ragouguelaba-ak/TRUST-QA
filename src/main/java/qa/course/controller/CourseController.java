package qa.course.controller;

import jakarta.validation.Valid;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import qa.course.dto.CourseRequest;
import qa.course.dto.CourseResponse;
import qa.course.service.CourseService;

import java.net.URI;
import java.util.List;
import java.util.UUID;

@RestController
@RequestMapping(
        value = "/api/courses",
        produces = "application/json"
)
public class CourseController {

    private final CourseService service;

    public CourseController(CourseService service) {

        this.service = service;
    }

    // API-001: Create a course
    @PostMapping(consumes = "application/json")
    public ResponseEntity<CourseResponse> create(
            @Valid @RequestBody CourseRequest request
    ) {

        CourseResponse course = service.create(request);

        URI location = URI.create(
                "/api/courses/" + course.id()
        );

        return ResponseEntity
                .created(location)
                .body(course);
    }

    // API-002: Retrieve all courses
    @GetMapping
    public List<CourseResponse> list() {

        return service.findAll();
    }

    // API-003: Retrieve a course by ID
    @GetMapping("/{id}")
    public CourseResponse get(
            @PathVariable("id") UUID id
    ) {

        return service.findById(id);
    }

    // API-004: Update a course
    @PutMapping(
            value = "/{id}",
            consumes = "application/json"
    )
    public CourseResponse update(
            @PathVariable("id") UUID id,
            @Valid @RequestBody CourseRequest request
    ) {

        return service.update(id, request);
    }

    // API-005: Publish a course
    @PatchMapping("/{id}/publish")
    public CourseResponse publish(
            @PathVariable("id") UUID id
    ) {

        return service.publish(id);
    }

    // API-006: Archive a course
    @PatchMapping("/{id}/archive")
    public CourseResponse archive(
            @PathVariable("id") UUID id
    ) {

        return service.archive(id);
    }

    // API-007: Retrieve published courses
    @GetMapping("/published")
    public List<CourseResponse> published() {

        return service.findPublished();
    }
}