package qa.course.controller;

import com.fasterxml.jackson.databind.ObjectMapper;

import org.junit.jupiter.api.Test;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;

import org.springframework.beans.factory.annotation.Autowired;

import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;

import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.dao.OptimisticLockingFailureException;

import org.springframework.test.context.bean.override.mockito.MockitoBean;

import org.springframework.test.web.servlet.MockMvc;

import qa.course.dto.CourseRequest;
import qa.course.dto.CourseResponse;

import qa.course.enums.CourseStatus;

import qa.course.service.CourseService;

import io.qameta.allure.Epic;
import io.qameta.allure.Feature;

import java.sql.SQLException;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import java.util.stream.Stream;

import static org.hamcrest.Matchers.*;

import static org.mockito.Mockito.*;

import static org.springframework.http.MediaType.APPLICATION_JSON;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;

import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@Epic("Course Management")
@Feature("REST API Controller")
@WebMvcTest(CourseController.class)
class CourseValidationTest {

    @Autowired
    MockMvc mvc;

    @Autowired
    ObjectMapper mapper;

    @MockitoBean
    CourseService service;

    final String api = "/api/courses";

    final UUID id = UUID.randomUUID();

    final Map<String, Object> body = new HashMap<>(
            Map.of(
                    "code", "A",
                    "title", "Signs",
                    "durationMinutes", 30
            )
    );

    // ==================================================
    // Reusable validation helper
    // ==================================================

    void invalid(String... fields) throws Exception {

        mvc.perform(
                post(api)
                        .contentType(APPLICATION_JSON)
                        .content(
                                mapper.writeValueAsBytes(body)
                        )
        )
        .andExpect(status().isBadRequest())

        .andExpect(
                jsonPath("$.status").value(400)
        )

        .andExpect(
                jsonPath("$.code")
                        .value("VALIDATION_FAILED")
        )

        .andExpect(
                jsonPath("$.fields", contains(fields))
        );

        verifyNoInteractions(service);
    }

    // ==================================================
    // VAL-001 to VAL-003
    // Missing mandatory fields
    // ==================================================

    @ParameterizedTest
    @ValueSource(strings = {
            "code",
            "title",
            "durationMinutes"
    })
    void missing(String field) throws Exception {

        body.remove(field);

        invalid(field);
    }

    // ==================================================
    // VAL-004 to VAL-008
    // Null, empty and whitespace course codes
    // ==================================================

    @ParameterizedTest
    @NullAndEmptySource
    @ValueSource(strings = {
            "   ",
            "\t",
            "\n"
    })
    void blankCode(String value) throws Exception {

        body.put("code", value);

        invalid("code");
    }

    // ==================================================
    // VAL-009 to VAL-013
    // Null, empty and whitespace titles
    // ==================================================

    @ParameterizedTest
    @NullSource
    @EmptySource
    @ValueSource(strings = {
            "   ",
            "\t",
            "\n"
    })
    void blankTitle(String value) throws Exception {

        body.put("title", value);

        invalid("title");
    }

    // ==================================================
    // VAL-014
    // Null duration
    // ==================================================

    @Test
    void nullDuration() throws Exception {

        body.put("durationMinutes", null);

        invalid("durationMinutes");
    }

    // ==================================================
    // VAL-015
    // Multiple validation errors
    // ==================================================

    @Test
    void allErrorsInOrder() throws Exception {

        body.clear();

        invalid(
                "code",
                "durationMinutes",
                "title"
        );
    }

    // ==================================================
    // Boundary test data provider
    // ==================================================

    static Stream<CourseRequest> boundaries() {

        return Stream.of(

                // Minimum valid values
                new CourseRequest(
                        "A",
                        "B",
                        null,
                        1
                ),

                // Maximum code length
                new CourseRequest(
                        "A".repeat(50),
                        "Signs",
                        "",
                        30
                ),

                // Maximum title and description length
                new CourseRequest(
                        "A",
                        "T".repeat(200),
                        "D".repeat(2000),
                        30
                )
        );
    }

    // ==================================================
    // VAL-016 to VAL-018
    // Valid boundary values
    // ==================================================

    @ParameterizedTest
    @MethodSource("boundaries")
    void acceptsLimits(
            CourseRequest request
    ) throws Exception {

        CourseResponse response =
                new CourseResponse(
                        id,
                        request.code(),
                        request.title(),
                        request.description(),
                        request.durationMinutes(),
                        CourseStatus.DRAFT,
                        null,
                        null,
                        0L
                );

        when(service.create(request))
                .thenReturn(response);

        mvc.perform(
                post(api)
                        .contentType(APPLICATION_JSON)
                        .content(
                                mapper.writeValueAsBytes(request)
                        )
        )
        .andExpect(status().isCreated())

        .andExpect(
                jsonPath("$.durationMinutes")
                        .value(request.durationMinutes())
        );

        verify(service).create(request);
    }

    // ==================================================
    // VAL-019 to VAL-024
    // Invalid JSON duration types
    // ==================================================

    @ParameterizedTest
    @ValueSource(strings = {
            "30.5",
            "\"30\"",
            "true",
            "[]",
            "{}",
            "2147483648"
    })
    void wrongType(String token) throws Exception {

        String json =
                "{\"code\":\"A\","
                + "\"title\":\"Signs\","
                + "\"durationMinutes\":"
                + token
                + "}";

        mvc.perform(
                post(api)
                        .contentType(APPLICATION_JSON)
                        .content(json)
        )
        .andExpect(status().isBadRequest())

        .andExpect(
                jsonPath("$.code")
                        .value("INVALID_BODY")
        );

        verifyNoInteractions(service);
    }

    // ==================================================
    // VAL-025
    // Unsupported HTTP method
    // ==================================================

    @Test
    void rejectsDelete() throws Exception {

        mvc.perform(
                delete(api + "/" + id)
        )

        .andExpect(
                status().isMethodNotAllowed()
        )

        .andExpect(
                header().string(
                        "Allow",
                        allOf(
                                containsString("GET"),
                                containsString("PUT")
                        )
                )
        );

        verifyNoInteractions(service);
    }

    // ==================================================
    // VAL-026
    // Database uniqueness conflict
    // ==================================================

    @Test
    void duplicateAtFlush() throws Exception {

        SQLException sqlException =
                new SQLException(
                        "private detail",
                        "23505"
                );

        DataIntegrityViolationException exception =
                new DataIntegrityViolationException(
                        "private detail",
                        sqlException
                );

        when(service.create(any()))
                .thenThrow(exception);

        mvc.perform(
                post(api)
                        .contentType(APPLICATION_JSON)
                        .content(
                                mapper.writeValueAsBytes(body)
                        )
        )

        .andExpect(status().isConflict())

        .andExpect(
                jsonPath("$.code")
                        .value("UNIQUE_CONFLICT")
        )

        .andExpect(
                content().string(
                        not(
                                containsString(
                                        "private detail"
                                )
                        )
                )
        );
    }

    // ==================================================
    // VAL-027
    // Optimistic locking conflict
    // ==================================================

    @Test
    void concurrentUpdate() throws Exception {

        OptimisticLockingFailureException exception =
                new OptimisticLockingFailureException(
                        "stale"
                );

        when(service.update(eq(id), any()))
                .thenThrow(exception);

        mvc.perform(
                put(api + "/" + id)
                        .contentType(APPLICATION_JSON)
                        .content(
                                mapper.writeValueAsBytes(body)
                        )
        )

        .andExpect(status().isConflict())

        .andExpect(
                jsonPath("$.code")
                        .value("VERSION_CONFLICT")
        );
    }
}