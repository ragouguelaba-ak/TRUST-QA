package qa.course.controller;

import com.fasterxml.jackson.databind.ObjectMapper;

import org.junit.jupiter.api.Test;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import org.springframework.beans.factory.annotation.Autowired;

import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;

import org.springframework.test.context.bean.override.mockito.MockitoBean;

import org.springframework.test.web.servlet.MockMvc;

import qa.course.dto.*;
import qa.course.enums.CourseStatus;
import qa.course.exception.*;
import qa.course.service.CourseService;

import io.qameta.allure.Epic;
import io.qameta.allure.Feature;

import java.util.*;

import static org.mockito.Mockito.*;

import static org.springframework.http.MediaType.APPLICATION_JSON;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;

import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@Epic("Course Management")
@Feature("REST API Controller")
@WebMvcTest(CourseController.class)
class CourseControllerTest {

    @Autowired
    MockMvc mvc;

    @Autowired
    ObjectMapper mapper;

    @MockitoBean
    CourseService service;

    final String api = "/api/courses";

    final UUID id = UUID.randomUUID();

    final CourseRequest input = new CourseRequest(
            "A",
            "Signs",
            null,
            30
    );

    CourseResponse course(String status) {

        return new CourseResponse(
                id,
                "A",
                "Signs",
                null,
                30,
                CourseStatus.valueOf(status),
                null,
                null,
                0L
        );
    }

    // MVC-001: Create a valid course
@Test
void createsDraft() throws Exception {

    when(service.create(input))
            .thenReturn(course("DRAFT"));

    mvc.perform(
            post(api)
                    .contentType(APPLICATION_JSON)
                    .content(mapper.writeValueAsBytes(input))
    )
    .andExpect(status().isCreated())
    .andExpect(header().string(
            "Location", api + "/" + id
    ))
    .andExpect(content().contentTypeCompatibleWith(
            APPLICATION_JSON
    ))
    .andExpect(jsonPath("$.status").value("DRAFT"));
}

// MVC-002: Retrieve all courses
@Test
void listsCourses() throws Exception {

    when(service.findAll())
            .thenReturn(List.of(course("DRAFT")));

    mvc.perform(get(api))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$[0].code").value("A"));
}

// MVC-003: Retrieve published courses
@Test
void publishedOnly() throws Exception {

    when(service.findPublished())
            .thenReturn(List.of(course("PUBLISHED")));

    mvc.perform(get(api + "/published"))
            .andExpect(status().isOk())
            .andExpect(
                    jsonPath("$[0].status")
                            .value("PUBLISHED")
            );

    verify(service, never()).findAll();
}

// MVC-004: Retrieve a course by ID
@Test
void readsById() throws Exception {

    when(service.findById(id))
            .thenReturn(course("DRAFT"));

    mvc.perform(get(api + "/" + id))
            .andExpect(status().isOk())
            .andExpect(
                    jsonPath("$.id").value(id.toString())
            );
}

// MVC-005: Update an existing course
@Test
void updatesCourse() throws Exception {

    when(service.update(id, input))
            .thenReturn(course("DRAFT"));

    mvc.perform(
            put(api + "/" + id)
                    .contentType(APPLICATION_JSON)
                    .content(mapper.writeValueAsBytes(input))
    )
    .andExpect(status().isOk())
    .andExpect(jsonPath("$.title").value("Signs"));
}

// MVC-006 and MVC-007: Publish and archive
@ParameterizedTest
@CsvSource({
        "publish,PUBLISHED",
        "archive,ARCHIVED"
})
void changesStatus(
        String action,
        String expected
) throws Exception {

    if (action.equals("publish")) {

        when(service.publish(id))
                .thenReturn(course(expected));

    } else {

        when(service.archive(id))
                .thenReturn(course(expected));
    }

    mvc.perform(
            patch(api + "/" + id + "/" + action)
    )
    .andExpect(status().isOk())
    .andExpect(jsonPath("$.status").value(expected));
}

// MVC-008 to MVC-014: Invalid request fields
@ParameterizedTest
@CsvSource({
        "code,0",
        "code,51",
        "title,0",
        "title,201",
        "description,2001",
        "durationMinutes,0",
        "durationMinutes,-1"
})
void rejectsInvalidFields(
        String field,
        int n
) throws Exception {

    Map<String, Object> body = new HashMap<>(
            Map.of(
                    "code", "A",
                    "title", "Signs",
                    "durationMinutes", 30
            )
    );

    body.put(
            field,
            field.equals("durationMinutes")
                    ? n
                    : "x".repeat(n)
    );

    mvc.perform(
            post(api)
                    .contentType(APPLICATION_JSON)
                    .content(mapper.writeValueAsBytes(body))
    )
    .andExpect(status().isBadRequest())
    .andExpect(
            jsonPath("$.fields[0]").value(field)
    );

    verifyNoInteractions(service);
}

// MVC-015: Malformed JSON
@Test
void malformedBody() throws Exception {

    mvc.perform(
            post(api)
                    .contentType(APPLICATION_JSON)
                    .content("{")
    )
    .andExpect(status().isBadRequest())
    .andExpect(
            jsonPath("$.code").value("INVALID_BODY")
    );

    verifyNoInteractions(service);
}

// MVC-016: Invalid UUID
@Test
void badId() throws Exception {

    mvc.perform(get(api + "/bad"))
            .andExpect(status().isBadRequest())
            .andExpect(
                    jsonPath("$.code").value("INVALID_ID")
            );

    verifyNoInteractions(service);
}

// MVC-017: Course not found
@Test
void missing() throws Exception {

    when(service.findById(id))
            .thenThrow(
                    new CourseNotFoundException(id)
            );

    mvc.perform(get(api + "/" + id))
            .andExpect(status().isNotFound())
            .andExpect(
                    jsonPath("$.code")
                            .value("COURSE_NOT_FOUND")
            );
}

// MVC-018: Duplicate course code
@Test
void duplicate() throws Exception {

    when(service.create(input))
            .thenThrow(
                    new DuplicateCourseCodeException("A")
            );

    mvc.perform(
            post(api)
                    .contentType(APPLICATION_JSON)
                    .content(mapper.writeValueAsBytes(input))
    )
    .andExpect(status().isConflict())
    .andExpect(
            jsonPath("$.code").value("DUPLICATE_CODE")
    );
}

// MVC-019: Invalid status transition
@Test
void invalidTransition() throws Exception {

    when(service.publish(id))
            .thenThrow(
                    new InvalidCourseStatusException(
                            "Archived"
                    )
            );

    mvc.perform(
            patch(api + "/" + id + "/publish")
    )
    .andExpect(status().isConflict())
    .andExpect(
            jsonPath("$.code").value("INVALID_STATUS")
    );
}

// MVC-020: Unsupported content type
@Test
void rejectsText() throws Exception {

    mvc.perform(
            post(api)
                    .contentType("text/plain")
                    .content("test")
    )
    .andExpect(
            status().isUnsupportedMediaType()
    );

    verifyNoInteractions(service);
}

// MVC-021: Unsupported response format
@Test
void rejectsXml() throws Exception {

    mvc.perform(
            get(api).accept("application/xml")
    )
    .andExpect(
            status().isNotAcceptable()
    );

    verifyNoInteractions(service);
}

}