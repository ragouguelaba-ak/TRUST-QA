package qa.course.integration;

import io.restassured.response.Response;

import java.net.URI;

import java.util.List;
import java.util.Map;
import java.util.UUID;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import org.junit.jupiter.params.ParameterizedTest;

import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.*;

import static qa.course.integration.CourseApiTestDataFactory.data;

@DisplayName("PostgreSQL End-to-End Course API Tests")
class CoursePostgresApiIT
        extends AbstractPostgresApiIT {

    // =====================================================
    // Helper - Create and verify a course
    // =====================================================

    private UUID create(String code) {

        var body = data(code);

        Response response = api()
                .body(body)
                .post();

        response.then()
                .statusCode(201);

        UUID id = db.matches(
                response,
                body,
                "DRAFT",
                0
        );

        String location =
                response.header("Location");

        assertNotNull(location);

        assertEquals(
                "/api/courses/" + id,
                URI.create(location).getPath()
        );

        return id;
    }

    // =====================================================
    // Helper - Verify rejected requests
    // =====================================================

    private void rejected(
            Response response,
            int expectedStatus,
            String expectedCode,
            List<Map<String, Object>> before
    ) {

        response.then()
                .statusCode(expectedStatus);

        assertEquals(
                expectedCode,
                response.jsonPath().getString("code")
        );

        assertEquals(
                before,
                db.rows(),
                "Rejected request modified the database"
        );
    }

    // =====================================================
    // API-PG-001
    // =====================================================

    @Test
    @DisplayName("API-PG-001 - Create and persist draft")
    void createsOneDraft() {

        create("DRV-001");

        assertEquals(
                1,
                db.rows().size()
        );
    }

    // =====================================================
    // API-PG-002
    // =====================================================

    @Test
    @DisplayName("API-PG-002 - Retrieve course by UUID")
    void readsById() {

        UUID id = create("DRV-001");

        Response response = api()
                .get("/" + id);

        response.then()
                .statusCode(200);

        UUID actualId = db.matches(
                response,
                data("DRV-001"),
                "DRAFT",
                0
        );

        assertEquals(id, actualId);
    }

    // =====================================================
    // API-PG-003
    // =====================================================

    @Test
    @DisplayName("API-PG-003 - Retrieve all courses")
    void listsAll() {

        var ids = List.of(
                create("DRV-001").toString(),
                create("DRV-002").toString()
        );

        var actual = api()
                .get()
                .then()
                .statusCode(200)
                .extract()
                .jsonPath()
                .getList("id", String.class);

        assertEquals(
                2,
                actual.size()
        );

        assertTrue(
                actual.containsAll(ids)
        );

        assertEquals(
                2,
                db.rows().size()
        );
    }

    // =====================================================
    // API-PG-004
    // =====================================================

    @Test
    @DisplayName("API-PG-004 - Retrieve published courses only")
    void listsOnlyPublished() {

        UUID live = create("DRV-001");

        create("DRV-002");

        UUID archived = create("DRV-003");

        api()
                .patch("/" + live + "/publish")
                .then()
                .statusCode(200);

        api()
                .patch("/" + archived + "/archive")
                .then()
                .statusCode(200);

        var actual = api()
                .get("/published")
                .then()
                .statusCode(200)
                .extract()
                .jsonPath()
                .getList("id", String.class);

        assertEquals(
                List.of(live.toString()),
                actual
        );

        List<UUID> databaseIds =
                sql.queryForList("""
                        SELECT id
                        FROM trustqa.courses
                        WHERE status = 'PUBLISHED'
                        """,
                        UUID.class
                );

        assertEquals(
                List.of(live),
                databaseIds
        );
    }

    // =====================================================
    // API-PG-005
    // =====================================================

    @Test
    @DisplayName("API-PG-005 - Update persisted course")
    void updatesDraft() {

        UUID id = create("DRV-001");

        var body = data("DRV-002");

        body.put("title", "Parking");

        body.put("durationMinutes", 90);

        Response response = api()
                .body(body)
                .put("/" + id);

        response.then()
                .statusCode(200);

        UUID actualId = db.matches(
                response,
                body,
                "DRAFT",
                1
        );

        assertEquals(id, actualId);

        assertEquals(
                1,
                db.rows().size()
        );
    }

    // =====================================================
    // API-PG-006
    // =====================================================

    @Test
    @DisplayName("API-PG-006 - Reject duplicate creation")
    void duplicateCreate() {

        create("DRV-001");

        var before = db.rows();

        Response response = api()
                .body(data("DRV-001"))
                .post();

        // Explicit business-rule HTTP assertions
        response.then().statusCode(409);

        assertEquals(
                "DUPLICATE_CODE",
                response.jsonPath().getString("code")
        );

        rejected(
                response,
                409,
                "DUPLICATE_CODE",
                before
        );
    }

    // =====================================================
    // API-PG-007
    // =====================================================

    @Test
    @DisplayName("API-PG-007 - Reject duplicate update")
    void duplicateUpdate() {

        create("DRV-001");

        UUID id = create("DRV-002");

        var before = db.rows();

        Response response = api()
                .body(data("DRV-001"))
                .put("/" + id);

        // Explicit business-rule HTTP assertions
        response.then().statusCode(409);

        assertEquals(
                "DUPLICATE_CODE",
                response.jsonPath().getString("code")
        );

        rejected(
                response,
                409,
                "DUPLICATE_CODE",
                before
        );
    }

    // =====================================================
    // API-PG-008 to API-PG-010
    // =====================================================

    @ParameterizedTest(
            name = "{0} -> {1} -> {2}"
    )
    @CsvSource({
            "draft,publish,PUBLISHED",
            "draft,archive,ARCHIVED",
            "published,archive,ARCHIVED"
    })
    void transition(
            String start,
            String action,
            String expected
    ) {

        UUID id = create("DRV-001");

        long version = 1;

        if (start.equals("published")) {

            api()
                    .patch("/" + id + "/publish")
                    .then()
                    .statusCode(200);

            version++;
        }

        Response response = api()
                .patch("/" + id + "/" + action);

        response.then()
                .statusCode(200);

        UUID actualId = db.matches(
                response,
                data("DRV-001"),
                expected,
                version
        );

        assertEquals(id, actualId);
    }

    // =====================================================
    // API-PG-011 to API-PG-014
    // =====================================================

    @ParameterizedTest(
            name = "Missing course operation: {0}"
    )
    @ValueSource(strings = {
            "get",
            "edit",
            "publish",
            "archive"
    })
    void missing(String action) {

        create("DRV-001");

        var before = db.rows();

        String path = "/" + UUID.randomUUID();

        Response response = switch (action) {

            case "get" -> api()
                    .get(path);

            case "edit" -> api()
                    .body(data("DRV-002"))
                    .put(path);

            default -> api()
                    .patch(path + "/" + action);
        };

        rejected(
                response,
                404,
                "COURSE_NOT_FOUND",
                before
        );
    }

    // =====================================================
    // API-PG-015 to API-PG-018
    // =====================================================

    @ParameterizedTest(
            name = "Reject transition {0} followed by {1}"
    )
    @CsvSource({
            "publish,publish",
            "archive,publish",
            "archive,archive",
            "archive,edit"
    })
    void forbiddenTransition(
            String first,
            String next
    ) {

        String path = "/" + create("DRV-001");

        api()
                .patch(path + "/" + first)
                .then()
                .statusCode(200);

        var before = db.rows();

        Response response;

        if (next.equals("edit")) {

            response = api()
                    .body(data("DRV-002"))
                    .put(path);

        } else {

            response = api()
                    .patch(path + "/" + next);
        }

        // Explicit business-rule HTTP assertions
        response.then().statusCode(409);

        assertEquals(
                "INVALID_STATUS",
                response.jsonPath().getString("code")
        );

        rejected(
                response,
                409,
                "INVALID_STATUS",
                before
        );
    }

    // =====================================================
    // API-PG-019 to API-PG-030
    // =====================================================

    @ParameterizedTest(
            name = "Reject invalid {0} request for {1}"
    )
    @CsvSource({
            "POST,code",
            "PUT,code",

            "POST,title",
            "PUT,title",

            "POST,description",
            "PUT,description",

            "POST,zero",
            "PUT,zero",

            "POST,decimal",
            "PUT,decimal",

            "POST,text",
            "PUT,text"
    })
    void invalid(
            String method,
            String field
    ) {

        boolean update = method.equals("PUT");

        String path = update
                ? "/" + create("DRV-001")
                : "";

        var before = db.rows();

        var body = data("DRV-002");

        switch (field) {

            case "code", "title" ->
                    body.put(
                            field,
                            "   "
                    );

            case "description" ->
                    body.put(
                            field,
                            "x".repeat(2001)
                    );

            case "zero" ->
                    body.put(
                            "durationMinutes",
                            0
                    );

            case "decimal" ->
                    body.put(
                            "durationMinutes",
                            1.5
                    );

            case "text" ->
                    body.put(
                            "durationMinutes",
                            "45"
                    );

            default ->
                    throw new IllegalArgumentException(
                            field
                    );
        }

        Response response;

        if (update) {

            response = api()
                    .body(body)
                    .put(path);

        } else {

            response = api()
                    .body(body)
                    .post();
        }

        boolean invalidType =
                field.equals("decimal")
                        || field.equals("text");

        String expectedError = invalidType
                ? "INVALID_BODY"
                : "VALIDATION_FAILED";

        rejected(
                response,
                400,
                expectedError,
                before
        );
    }


    // API-PG-031
    // TC-035 / BUS-002
    // Update an editable course while retaining its own code.

    @Test
    @DisplayName("API-PG-031 - Update draft without changing its code")
    void updatesDraftWithoutChangingCode() {

        UUID id = create("DRV-001");

        Response original = api()
                .get("/" + id);

        original.then()
                .statusCode(200);

        assertEquals(
                "DRV-001",
                original.jsonPath().getString("code")
        );

        String originalTitle =
                original.jsonPath().getString("title");

        String updatedTitle =
                "Advanced defensive driving";

        org.junit.jupiter.api.Assertions.assertNotEquals(
                updatedTitle,
                originalTitle
        );

        var body = data("DRV-001");

        body.put("title", updatedTitle);

        Response response = api()
                .body(body)
                .put("/" + id);

        response.then()
                .statusCode(200);

        assertEquals(
                id.toString(),
                response.jsonPath().getString("id")
        );

        assertEquals(
                "DRV-001",
                response.jsonPath().getString("code")
        );

        assertEquals(
                updatedTitle,
                response.jsonPath().getString("title")
        );

        assertEquals(
                "DRAFT",
                response.jsonPath().getString("status")
        );

        UUID persistedId = db.matches(
                response,
                body,
                "DRAFT",
                1
        );

        assertEquals(id, persistedId);

        assertEquals(
                1,
                db.rows().size()
        );

        Response reloaded = api()
                .get("/" + id);

        reloaded.then()
                .statusCode(200);

        assertEquals(
                updatedTitle,
                reloaded.jsonPath().getString("title")
        );

        assertEquals(
                "DRV-001",
                reloaded.jsonPath().getString("code")
        );
    }


    // =====================================================
    // API-PG-032 / TC-003 / API-002
    // =====================================================

    @Test
    @DisplayName("API-PG-032 - Return empty course collection")
    void returnsEmptyCourseCollection() {

        assertEquals(
                0,
                db.rows().size()
        );

        Response response = api()
                .get();

        response.then()
                .statusCode(200)
                .contentType(
                        io.restassured.http.ContentType.JSON
                )
                .body(
                        "$",
                        org.hamcrest.Matchers.empty()
                );

        assertEquals(
                0,
                db.rows().size()
        );
    }


    // =====================================================
    // API-PG-033 / TC-004 / API-002
    // =====================================================

    @Test
    @DisplayName("API-PG-033 - List courses across all statuses")
    void listsCoursesAcrossAllStatuses() {

        UUID draft = create("DRV-001");

        UUID published = create("DRV-002");

        UUID archived = create("DRV-003");

        api()
                .patch("/" + published + "/publish")
                .then()
                .statusCode(200);

        api()
                .patch("/" + archived + "/archive")
                .then()
                .statusCode(200);

        var before = db.rows();

        Response response = api()
                .get();

        response.then()
                .statusCode(200)
                .contentType(
                        io.restassured.http.ContentType.JSON
                );

        List<String> identifiers = response
                .jsonPath()
                .getList("id", String.class);

        assertEquals(
                3,
                identifiers.size()
        );

        assertEquals(
                java.util.Set.of(
                        draft.toString(),
                        published.toString(),
                        archived.toString()
                ),
                new java.util.HashSet<>(identifiers)
        );

        List<String> statuses = response
                .jsonPath()
                .getList("status", String.class);

        assertEquals(
                3,
                statuses.size()
        );

        java.util.Map<String, String> actual =
                new java.util.HashMap<>();

        for (int index = 0; index < identifiers.size(); index++) {

            actual.put(
                    identifiers.get(index),
                    statuses.get(index)
            );
        }

        assertEquals(
                "DRAFT",
                actual.get(draft.toString())
        );

        assertEquals(
                "PUBLISHED",
                actual.get(published.toString())
        );

        assertEquals(
                "ARCHIVED",
                actual.get(archived.toString())
        );

        assertEquals(
                before,
                db.rows()
        );
    }


    // =====================================================
    // API-PG-034 / TC-007 / API-004
    // =====================================================

    @Test
    @DisplayName("API-PG-034 - Update a published course")
    void updatesPublishedCourse() {

        UUID id = create("DRV-001");

        api()
                .patch("/" + id + "/publish")
                .then()
                .statusCode(200)
                .body(
                        "status",
                        org.hamcrest.Matchers.equalTo("PUBLISHED")
                );

        var body = data("DRV-001");

        body.put(
                "title",
                "Advanced motorway driving"
        );

        body.put(
                "description",
                "Updated published driving course"
        );

        body.put(
                "durationMinutes",
                120
        );

        Response response = api()
                .body(body)
                .put("/" + id);

        response.then()
                .statusCode(200);

        assertEquals(
                id.toString(),
                response.jsonPath().getString("id")
        );

        assertEquals(
                "DRV-001",
                response.jsonPath().getString("code")
        );

        assertEquals(
                "Advanced motorway driving",
                response.jsonPath().getString("title")
        );

        assertEquals(
                "Updated published driving course",
                response.jsonPath().getString("description")
        );

        assertEquals(
                120,
                response.jsonPath().getInt("durationMinutes")
        );

        assertEquals(
                "PUBLISHED",
                response.jsonPath().getString("status")
        );

        UUID persistedId = db.matches(
                response,
                body,
                "PUBLISHED",
                2
        );

        assertEquals(
                id,
                persistedId
        );

        assertEquals(
                1,
                db.rows().size()
        );

        String storedTitle = sql.queryForObject(
                """
                SELECT title
                FROM trustqa.courses
                WHERE id = ?
                """,
                String.class,
                id
        );

        assertEquals(
                "Advanced motorway driving",
                storedTitle
        );

        String storedStatus = sql.queryForObject(
                """
                SELECT status
                FROM trustqa.courses
                WHERE id = ?
                """,
                String.class,
                id
        );

        assertEquals(
                "PUBLISHED",
                storedStatus
        );
    }


    // =====================================================
    // API-PG-035 / TC-012 / API-007
    // =====================================================

    @Test
    @DisplayName("API-PG-035 - Return empty published collection")
    void returnsEmptyPublishedCollection() {

        create("DRV-001");

        UUID archived = create("DRV-002");

        api()
                .patch("/" + archived + "/archive")
                .then()
                .statusCode(200);

        var before = db.rows();

        assertEquals(
                2,
                before.size()
        );

        Long publishedCount = sql.queryForObject(
                """
                SELECT COUNT(*)
                FROM trustqa.courses
                WHERE status = 'PUBLISHED'
                """,
                Long.class
        );

        assertEquals(
                0L,
                publishedCount.longValue()
        );

        Response response = api()
                .get("/published");

        response.then()
                .statusCode(200)
                .contentType(
                        io.restassured.http.ContentType.JSON
                )
                .body(
                        "$",
                        org.hamcrest.Matchers.empty()
                );

        assertEquals(
                before,
                db.rows()
        );
    }

}
