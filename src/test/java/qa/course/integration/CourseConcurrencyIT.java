package qa.course.integration;

import io.restassured.response.Response;

import java.util.List;
import java.util.Map;
import java.util.UUID;

import java.util.concurrent.BrokenBarrierException;
import java.util.concurrent.Callable;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import org.springframework.beans.factory.annotation.Autowired;

import org.springframework.dao.OptimisticLockingFailureException;

import org.springframework.transaction.support.TransactionTemplate;

import qa.course.repository.CourseRepository;

import static org.junit.jupiter.api.Assertions.*;

import static qa.course.integration
        .CourseApiTestDataFactory.data;

@DisplayName("PostgreSQL Concurrency and Transaction Tests")
class CourseConcurrencyIT extends AbstractPostgresApiIT {

    // =====================================================
    // Dependencies
    // =====================================================

    @Autowired
    CourseRepository repo;

    @Autowired
    TransactionTemplate tx;

    // =====================================================
    // Synchronization helper
    // =====================================================

    private static void meet(
            CyclicBarrier gate
    ) {

        try {

            gate.await(
                    10,
                    TimeUnit.SECONDS
            );

        } catch (InterruptedException exception) {

            Thread.currentThread().interrupt();

            throw new AssertionError(exception);

        } catch (
                BrokenBarrierException |
                TimeoutException exception
        ) {

            throw new AssertionError(exception);
        }
    }

    // =====================================================
    // Execute two operations concurrently
    // =====================================================

    private static <T> List<T> race(
            Callable<T> left,
            Callable<T> right
    ) throws Exception {

        var start = new CyclicBarrier(2);

        var pool =
                Executors.newVirtualThreadPerTaskExecutor();

        try {

            var first = pool.submit(() -> {

                meet(start);

                return left.call();
            });

            var second = pool.submit(() -> {

                meet(start);

                return right.call();
            });

            return List.of(

                    first.get(
                            25,
                            TimeUnit.SECONDS
                    ),

                    second.get(
                            25,
                            TimeUnit.SECONDS
                    )
            );

        } finally {

            pool.shutdownNow();

            assertTrue(
                    pool.awaitTermination(
                            10,
                            TimeUnit.SECONDS
                    ),
                    "Workers still running"
            );
        }
    }

    // =====================================================
    // Send a course creation request
    // =====================================================

    private Response post(
            String code
    ) {

        return api()
                .body(data(code))
                .post();
    }

    // =====================================================
    // Create initial course
    // =====================================================

    private UUID create() {

        return UUID.fromString(

                post("RACE-001")
                        .then()
                        .statusCode(201)
                        .extract()
                        .path("id")
        );
    }

    // =====================================================
    // Verify exactly one persisted record
    // =====================================================

    private Map<String, Object> onlyRow() {

        var rows = db.rows();

        assertEquals(
                1,
                rows.size()
        );

        return rows.getFirst();
    }

    // =====================================================
    // Verify one successful and one conflicting request
    // =====================================================

    private void conflict(
            List<Response> replies,
            int success,
            String... allowed
    ) {

        List<Integer> actualStatuses = replies.stream()
                .map(Response::statusCode)
                .sorted()
                .toList();

        assertEquals(
                List.of(success, 409),
                actualStatuses
        );

        var failed = replies.stream()

                .filter(
                        response ->
                                response.statusCode() == 409
                )

                .findFirst()

                .orElseThrow();

        String errorCode = failed.jsonPath()
                .getString("code");

        assertTrue(
                List.of(allowed).contains(errorCode),
                failed.asString()
        );
    }

    // =====================================================
    // CON-001
    // Concurrent creation with distinct codes
    // =====================================================

    @Test
    @DisplayName(
            "CON-001 - Concurrent independent course creation"
    )
    void independentCreates() throws Exception {

        var replies = race(

                () -> post("RACE-001"),

                () -> post("RACE-002")
        );

        for (var response : replies) {

            response.then()
                    .statusCode(201);
        }

        List<String> codes = sql.queryForList("""
                SELECT code
                FROM trustqa.courses
                ORDER BY code
                """,
                String.class
        );

        assertEquals(
                List.of(
                        "RACE-001",
                        "RACE-002"
                ),
                codes
        );
    }

    // =====================================================
    // CON-002
    // Concurrent creation with identical codes
    // =====================================================

    @Test
    @DisplayName(
            "CON-002 - Reject concurrent duplicate creation"
    )
    void competingCreates() throws Exception {

        var replies = race(

                () -> post("RACE-001"),

                () -> post("RACE-001")
        );

        conflict(
                replies,
                201,
                "DUPLICATE_CODE",
                "UNIQUE_CONFLICT"
        );

        var winner = replies.stream()

                .filter(
                        response ->
                                response.statusCode() == 201
                )

                .findFirst()

                .orElseThrow();

        var row = onlyRow();

        assertEquals(
                winner.jsonPath().getString("id"),
                row.get("id").toString()
        );

        assertEquals(
                "RACE-001",
                row.get("code")
        );
    }

    // =====================================================
    // CON-003 and CON-004
    // Concurrent publication and archival
    // =====================================================

    @ParameterizedTest(
            name = "Concurrent {0} must produce {1}"
    )
    @CsvSource({
            "publish,PUBLISHED",
            "archive,ARCHIVED"
    })
    void competingTransitions(
            String action,
            String expected
    ) throws Exception {

        UUID id = create();

        String path =
                "/" + id + "/" + action;

        var replies = race(

                () -> api().patch(path),

                () -> api().patch(path)
        );

        conflict(
                replies,
                200,
                "INVALID_STATUS",
                "VERSION_CONFLICT"
        );

        var row = onlyRow();

        assertAll(

                () -> assertEquals(
                        id,
                        row.get("id")
                ),

                () -> assertEquals(
                        expected,
                        row.get("status")
                ),

                () -> assertEquals(
                        1L,
                        row.get("version")
                )
        );
    }

    // =====================================================
    // Transaction writer helper
    // =====================================================

    private boolean write(
            UUID id,
            String title,
            CyclicBarrier loaded
    ) {

        try {

            tx.executeWithoutResult(status -> {

                var course = repo.findById(id)
                        .orElseThrow();

                assertEquals(
                        0L,
                        course.getVersion().longValue()
                );

                // Both transactions must load version 0
                // before either transaction updates.

                meet(loaded);

                course.setTitle(title);

                repo.saveAndFlush(course);
            });

            return true;

        } catch (
                OptimisticLockingFailureException expected
        ) {

            return false;
        }
    }

    // =====================================================
    // CON-005
    // Deterministic optimistic locking conflict
    // =====================================================

    @Test
    @DisplayName(
            "CON-005 - Prevent stale writer from overwriting winner"
    )
    void staleWriterCannotOverwriteWinner()
            throws Exception {

        UUID id = create();

        var loaded = new CyclicBarrier(2);

        var result = race(

                () -> write(
                        id,
                        "Parking",
                        loaded
                ),

                () -> write(
                        id,
                        "Highway",
                        loaded
                )
        );

        // Exactly one transaction must succeed.

        assertNotEquals(
                result.get(0),
                result.get(1)
        );

        var row = onlyRow();

        String expectedTitle =
                result.get(0)
                        ? "Parking"
                        : "Highway";

        assertEquals(
                expectedTitle,
                row.get("title")
        );

        assertEquals(
                1L,
                row.get("version")
        );
    }

    // =====================================================
    // CON-006
    // Transaction rollback after flush
    // =====================================================

    @Test
    @DisplayName(
            "CON-006 - Restore database state after rollback"
    )
    void rollbackAfterFlush() {

        UUID id = create();

        var before = db.rows();

        tx.executeWithoutResult(status -> {

            var course = repo.findById(id)
                    .orElseThrow();

            course.setTitle(
                    "Temporary edit"
            );

            repo.saveAndFlush(course);

            // Verify the transaction can see its own update.

            assertEquals(
                    "Temporary edit",
                    onlyRow().get("title")
            );

            // Force the transaction to roll back.

            status.setRollbackOnly();
        });

        // Verify every original column was restored.

        assertEquals(
                before,
                db.rows()
        );
    }
}