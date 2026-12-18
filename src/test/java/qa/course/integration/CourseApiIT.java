package qa.course.integration;

import io.restassured.builder.RequestSpecBuilder;
import io.restassured.builder.ResponseSpecBuilder;

import io.restassured.specification.RequestSpecification;
import io.restassured.specification.ResponseSpecification;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import org.junit.jupiter.params.ParameterizedTest;

import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;

import org.springframework.dao.OptimisticLockingFailureException;

import org.springframework.test.context.ActiveProfiles;

import qa.course.entity.Course;
import qa.course.repository.CourseRepository;

import io.qameta.allure.Epic;
import io.qameta.allure.Feature;
import io.qameta.allure.Story;
import io.qameta.allure.Severity;
import io.qameta.allure.SeverityLevel;

import javax.sql.DataSource;

import java.util.List;
import java.util.Map;
import java.util.UUID;

import java.util.concurrent.Callable;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

import java.util.stream.Stream;

import static io.restassured.RestAssured.given;
import static io.restassured.http.ContentType.JSON;

import static org.hamcrest.Matchers.*;
import static org.junit.jupiter.api.Assertions.*;

@Epic("Course Management")
@Feature("End-to-End Integration")

@SpringBootTest(

        webEnvironment =
                SpringBootTest.WebEnvironment.RANDOM_PORT,

        properties = {

                "server.address=127.0.0.1",

                "spring.datasource.url=jdbc:h2:mem:course_it_${random.uuid}",

                "spring.jpa.hibernate.ddl-auto=create-drop"
        }
)
@ActiveProfiles("test")
class CourseApiIT {

    // ==================================================
    // Application dependencies
    // ==================================================

    @LocalServerPort
    int port;

    @Autowired
    CourseRepository repo;

    @Autowired
    DataSource db;

    boolean isolated;

    // ==================================================
    // Verify database isolation before each test
    // ==================================================

    @BeforeEach
    void checkDatabase() throws Exception {

        try (var connection = db.getConnection()) {

            String url = connection
                    .getMetaData()
                    .getURL();

            assertTrue(
                    url.startsWith(
                            "jdbc:h2:mem:course_it_"
                    )
            );

            isolated = true;
        }
    }

    // ==================================================
    // Reusable REST Assured request specification
    // ==================================================

    RequestSpecification api() {

        return given().spec(

                new RequestSpecBuilder()

                        .setBaseUri("http://127.0.0.1")

                        .setPort(port)

                        .setBasePath("/api/courses")

                        .setAccept(JSON)

                        .setContentType(JSON)

                        .build()

        ).log().ifValidationFails();
    }

    // ==================================================
    // Reusable REST Assured response specification
    // ==================================================

    ResponseSpecification json(int status) {

        return new ResponseSpecBuilder()

                .expectStatusCode(status)

                .expectContentType(JSON)

                .build();
    }

    // ==================================================
    // Clean the dedicated test database
    // ==================================================

    @AfterEach
    void clean() {

        if (isolated) {

            repo.deleteAllInBatch();
        }
    }

    // ==================================================
    // Retrieve a persisted course
    // ==================================================

    Course row(UUID id) {

        return repo.findById(id)
                .orElseThrow();
    }

    // ==================================================
    // Create a course using a real HTTP request
    // ==================================================

    UUID create(Map<String, Object> data) {

        var response = api()

                .body(data)

                .post()

                .then()

                .spec(json(201))

                .body(
                        "status",
                        equalTo("DRAFT")
                )

                .body(
                        "code",
                        equalTo(data.get("code"))
                )

                .extract()

                .response();

        UUID id = UUID.fromString(
                response.path("id")
        );

        assertEquals(
                "/api/courses/" + id,
                response.header("Location")
        );

        assertEquals(
                data.get("code"),
                row(id).getCode()
        );

        return id;
    }

    // ==================================================
    // E2E-001
    // Complete course lifecycle
    // ==================================================

    @Test
    @Story("Complete driving course lifecycle")
    @Severity(SeverityLevel.CRITICAL)
    void lifecycle() {

        var data = CourseData.fresh();

        // Create
        UUID id = create(data);

        String path = "/" + id;

        Course original = row(id);

        assertNotNull(
                original.getCreatedAt()
        );

        // Retrieve
        api().get(path)

                .then()

                .spec(json(200))

                .body(
                        "id",
                        equalTo(id.toString())
                );

        // Update
        data.put("title", "Advanced");

        data.put("durationMinutes", 60);

        api().body(data)

                .put(path)

                .then()

                .spec(json(200))

                .body(
                        "title",
                        equalTo("Advanced")
                );

        Course edited = row(id);

        assertEquals(
                60,
                edited.getDurationMinutes()
        );

        assertTrue(
                edited.getVersion()
                        > original.getVersion()
        );

        // Publish
        api().patch(path + "/publish")

                .then()

                .spec(json(200))

                .body(
                        "status",
                        equalTo("PUBLISHED")
                );

        assertEquals(
                "PUBLISHED",
                row(id).getStatus().name()
        );

        // Archive
        api().patch(path + "/archive")

                .then()

                .spec(json(200))

                .body(
                        "status",
                        equalTo("ARCHIVED")
                );

        assertEquals(
                "ARCHIVED",
                row(id).getStatus().name()
        );

        // Archived course must disappear
        // from the published course list
        api().get("/published")

                .then()

                .spec(json(200))

                .body("$", hasSize(0));
    }

    // ==================================================
    // E2E-002
    // Filter published courses
    // ==================================================

    @Test
    void filtersPublished() {

        UUID draft = create(
                CourseData.fresh()
        );

        UUID live = create(
                CourseData.fresh()
        );

        api().patch("/" + live + "/publish")

                .then()

                .spec(json(200));

        // Both courses exist
        api().get()

                .then()

                .spec(json(200))

                .body(
                        "id",
                        containsInAnyOrder(
                                draft.toString(),
                                live.toString()
                        )
                );

        // Only the published course is returned
        api().get("/published")

                .then()

                .spec(json(200))

                .body(
                        "id",
                        contains(live.toString())
                );
    }

    // ==================================================
    // E2E-003
    // Reject duplicate course creation
    // ==================================================

    @Test
    void duplicateCreate() {

        var data = CourseData.fresh();

        create(data);

        api().body(data)

                .post()

                .then()

                .spec(json(409))

                .body(
                        "code",
                        equalTo("DUPLICATE_CODE")
                );

        assertEquals(
                1,
                repo.count()
        );
    }

    // ==================================================
    // E2E-004
    // Reject duplicate course update
    // ==================================================

    @Test
    void duplicateUpdate() {

        var taken = CourseData.fresh();

        create(taken);

        var other = CourseData.fresh();

        UUID id = create(other);

        api().body(taken)

                .put("/" + id)

                .then()

                .spec(json(409))

                .body(
                        "code",
                        equalTo("DUPLICATE_CODE")
                );

        // Original course code must remain unchanged
        assertEquals(
                other.get("code"),
                row(id).getCode()
        );
    }

    // ==================================================
    // E2E-005
    // Optimistic locking with a stale entity
    // ==================================================

    @Test
    @Story("Protect against stale database updates")
    @Severity(SeverityLevel.BLOCKER)
    void staleWrite() {

        var data = CourseData.fresh();

        UUID id = create(data);

        // Read the original entity version
        Course old = row(id);

        // Update through the HTTP API
        data.put("title", "Winner");

        api().body(data)

                .put("/" + id)

                .then()

                .spec(json(200));

        // Attempt to persist the outdated entity
        old.setTitle("Stale");

        assertThrows(
                OptimisticLockingFailureException.class,

                () -> repo.saveAndFlush(old)
        );

        // Verify the successful update was preserved
        assertEquals(
                "Winner",
                row(id).getTitle()
        );
    }

    // ==================================================
    // E2E-006 to E2E-009
    // Unknown course identifiers
    // ==================================================

    @ParameterizedTest
    @ValueSource(strings = {
            "GET",
            "PUT",
            "publish",
            "archive"
    })
    void missing(String action) {

        String path = "/" + UUID.randomUUID();

        var response = switch (action) {

            case "GET" ->
                    api().get(path);

            case "PUT" ->
                    api().body(
                            CourseData.fresh()
                    ).put(path);

            default ->
                    api().patch(
                            path + "/" + action
                    );
        };

        response.then()

                .spec(json(404))

                .body(
                        "code",
                        equalTo("COURSE_NOT_FOUND")
                );

        assertEquals(
                0,
                repo.count()
        );
    }

    // ==================================================
    // E2E-010 to E2E-013
    // Invalid status transitions
    // ==================================================

    @ParameterizedTest
    @CsvSource({
            "publish,publish",
            "archive,publish",
            "archive,archive",
            "archive,edit"
    })
    void forbidden(
            String first,
            String next
    ) {

        UUID id = create(
                CourseData.fresh()
        );

        String path = "/" + id;

        // Perform a valid operation
        api().patch(path + "/" + first)

                .then()

                .spec(json(200));

        Course before = row(id);

        // Attempt a prohibited operation
        var response = next.equals("edit")

                ? api().body(
                        CourseData.fresh()
                ).put(path)

                : api().patch(
                        path + "/" + next
                );

        response.then()

                .spec(json(409))

                .body(
                        "code",
                        equalTo("INVALID_STATUS")
                );

        // Verify the rejected operation
        // did not modify the database
        assertEquals(
                before.getVersion(),
                row(id).getVersion()
        );

        assertEquals(
                before.getStatus(),
                row(id).getStatus()
        );
    }

    // ==================================================
    // Data provider for invalid requests
    // ==================================================

    static Stream<Arguments> invalidInputs() {

        return Stream.of(
                "POST",
                "PUT"
        )
        .flatMap(method ->

                Stream.of(
                        "code",
                        "title",
                        "description",
                        "zero",
                        "null",
                        "decimal",
                        "text"
                )

                .map(field ->
                        Arguments.of(
                                method,
                                field
                        )
                )
        );
    }

    // ==================================================
    // E2E-014 to E2E-027
    // Invalid POST and PUT request bodies
    // ==================================================

    @ParameterizedTest
    @MethodSource("invalidInputs")
    void rejectsBadData(
            String method,
            String field
    ) {

        boolean update = method.equals("PUT");

        UUID id = update

                ? create(CourseData.fresh())

                : null;

        Course before = update

                ? row(id)

                : null;

        var data = CourseData.fresh();

        switch (field) {

            case "code" ->
                    data.remove("code");

            case "title" ->
                    data.put("title", "  ");

            case "description" ->
                    data.put(
                            "description",
                            "x".repeat(2001)
                    );

            case "zero" ->
                    data.put("durationMinutes", 0);

            case "null" ->
                    data.put("durationMinutes", null);

            case "decimal" ->
                    data.put("durationMinutes", 1.5);

            case "text" ->
                    data.put("durationMinutes", "30");
        }

        var response = update

                ? api().body(data)
                       .put("/" + id)

                : api().body(data)
                       .post();

        boolean badType =
                field.equals("decimal")
                        || field.equals("text");

        response.then()

                .spec(json(400))

                .body(
                        "code",

                        equalTo(
                                badType

                                ? "INVALID_BODY"

                                : "VALIDATION_FAILED"
                        )
                );

        // Invalid POST must not create a record
        // Invalid PUT must preserve the existing record
        assertEquals(
                update ? 1 : 0,
                repo.count()
        );

        if (update) {

            assertEquals(
                    before.getVersion(),
                    row(id).getVersion()
            );
        }
    }

    // ==================================================
    // E2E-028
    // Concurrent duplicate course creation
    // ==================================================

    @Test
    @Story("Prevent concurrent duplicate creation")
    @Severity(SeverityLevel.BLOCKER)
    void competingCreates() throws Exception {

        var data = Map.copyOf(
                CourseData.fresh()
        );

        var gate = new CyclicBarrier(2);

        try (
                var pool =
                        Executors.newFixedThreadPool(2)
        ) {

            Callable<Integer> send = () -> {

                gate.await(
                        10,
                        TimeUnit.SECONDS
                );

                return api()

                        .body(data)

                        .post()

                        .statusCode();
            };

            var first = pool.submit(send);

            var second = pool.submit(send);

            List<Integer> statuses = List.of(

                    first.get(),

                    second.get()

            ).stream()

                    .sorted()

                    .toList();

            assertEquals(

                    List.of(201, 409),

                    statuses
            );
        }

        // Only one course must exist
        assertEquals(
                1,
                repo.count()
        );

        assertTrue(
                repo.existsByCode(
                        (String) data.get("code")
                )
        );
    }
}