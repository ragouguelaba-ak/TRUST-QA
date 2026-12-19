package qa.course.integration;

import io.restassured.response.Response;

import java.util.List;
import java.util.Map;
import java.util.UUID;

import org.springframework.jdbc.core.JdbcTemplate;

import static org.junit.jupiter.api.Assertions.*;

record DatabaseAssertions(
        JdbcTemplate sql
) {

    // =====================================================
    // Capture all persisted course records
    // =====================================================

    List<Map<String, Object>> rows() {

        return sql.queryForList("""
                SELECT *
                FROM trustqa.courses
                ORDER BY id
                """
        );
    }

    // =====================================================
    // Compare API response with PostgreSQL
    // =====================================================

    UUID matches(
            Response response,
            Map<String, Object> body,
            String status,
            long version
    ) {

        var json = response.jsonPath();

        UUID id = UUID.fromString(
                json.getString("id")
        );

        var row = sql.queryForMap("""
                SELECT *
                FROM trustqa.courses
                WHERE id = ?
                """,
                id
        );

        // Verify request fields

        for (String key : List.of(
                "code",
                "title",
                "description",
                "durationMinutes"
        )) {

            String column =
                    key.equals("durationMinutes")
                            ? "duration_minutes"
                            : key;

            assertEquals(
                    body.get(key),
                    row.get(column),
                    column
            );

            assertEquals(
                    body.get(key),
                    (Object) json.get(key),
                    key
            );
        }

        // Verify course status

        assertEquals(
                status,
                row.get("status")
        );

        assertEquals(
                status,
                json.getString("status")
        );

        // Verify optimistic version

        assertEquals(
                version,
                json.getLong("version")
        );

        assertEquals(
                version,
                ((Number) row.get("version")).longValue()
        );

        // Verify database timestamps

        assertNotNull(
                row.get("created_at")
        );

        assertNotNull(
                row.get("updated_at")
        );

        // Verify API timestamps

        assertNotNull(
                json.getString("createdAt")
        );

        assertNotNull(
                json.getString("updatedAt")
        );

        return id;
    }
}