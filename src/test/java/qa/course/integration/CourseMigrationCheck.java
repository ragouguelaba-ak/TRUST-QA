package qa.course.integration;

import org.junit.jupiter.api.Test;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

class CourseMigrationCheck {

    private final String url =

            "jdbc:postgresql://127.0.0.1:"

            + System.getenv().getOrDefault(
                    "POSTGRES_PORT",
                    "5436"
            )

            + "/trustqa";


    // ==========================================
    // Application database connection
    // ==========================================

    Connection app() throws SQLException {

        return DriverManager.getConnection(

                url,

                "trustqa_app",

                System.getenv("APP_DB_PASSWORD")
        );
    }


    // ==========================================
    // MIG-001
    // Verify Flyway migration history
    // ==========================================

    @Test
    void history() throws SQLException {

        String sql = """
                SELECT version
                FROM trustqa.flyway_schema_history
                WHERE success
                AND version IN ('1', '2', '3')
                ORDER BY installed_rank
                """;

        try (

                var connection =
                        DriverManager.getConnection(

                                url,

                                "trustqa_migrator",

                                System.getenv(
                                        "MIGRATION_DB_PASSWORD"
                                )
                        );

                var statement =
                        connection.createStatement();

                var result =
                        statement.executeQuery(sql)

        ) {

            for (String version :
                    new String[]{"1", "2", "3"}) {

                assertTrue(result.next());

                assertEquals(
                        version,
                        result.getString(1)
                );
            }

            assertFalse(result.next());
        }
    }


    // ==========================================
    // MIG-002
    // Verify database permissions and index
    // ==========================================

    @Test
    void permissions() throws SQLException {

        String sql = """
                SELECT
                    has_schema_privilege(
                        'trustqa',
                        'CREATE'
                    ),

                    has_table_privilege(
                        'trustqa.flyway_schema_history',
                        'UPDATE'
                    ),

                    to_regclass(
                        'trustqa.idx_courses_status'
                    )
                """;

        try (

                var connection = app();

                var statement =
                        connection.createStatement();

                var result =
                        statement.executeQuery(sql)

        ) {

            assertTrue(result.next());

            // Application cannot create tables
            assertFalse(result.getBoolean(1));

            // Application cannot update Flyway history
            assertFalse(result.getBoolean(2));

            // Status index exists
            assertNotNull(result.getString(3));
        }
    }


    // ==========================================
    // Reusable database constraint verification
    // ==========================================

    void reject(

            int minutes,

            String status,

            String expectedState

    ) throws SQLException {

        try (var connection = app()) {

            connection.setAutoCommit(false);

            String sql = """
                    INSERT INTO trustqa.courses(
                        id,
                        code,
                        title,
                        duration_minutes,
                        status
                    )
                    VALUES(
                        gen_random_uuid(),
                        ?,
                        ?,
                        ?,
                        ?
                    )
                    """;

            try (

                    var statement =
                            connection.prepareStatement(sql)

            ) {

                // Insert a valid record

                statement.setString(
                        1,
                        UUID.randomUUID().toString()
                );

                statement.setString(
                        2,
                        "Signs"
                );

                statement.setInt(3, 30);

                statement.setString(4, "DRAFT");

                assertEquals(
                        1,
                        statement.executeUpdate()
                );

                // For non-duplicate tests,
                // generate a different course code

                if (!expectedState.equals("23505")) {

                    statement.setString(
                            1,
                            UUID.randomUUID().toString()
                    );
                }

                statement.setInt(3, minutes);

                statement.setString(4, status);

                SQLException exception = assertThrows(

                        SQLException.class,

                        statement::executeUpdate
                );

                assertEquals(

                        expectedState,

                        exception.getSQLState()
                );

            } finally {

                // Remove all test changes

                connection.rollback();
            }
        }
    }


    // ==========================================
    // MIG-003
    // Duplicate course code
    // ==========================================

    @Test
    void duplicateCode() throws SQLException {

        reject(

                30,

                "DRAFT",

                "23505"
        );
    }


    // ==========================================
    // MIG-004
    // Invalid course duration
    // ==========================================

    @Test
    void badDuration() throws SQLException {

        reject(

                0,

                "DRAFT",

                "23514"
        );
    }


    // ==========================================
    // MIG-005
    // Invalid course status
    // ==========================================

    @Test
    void badStatus() throws SQLException {

        reject(

                30,

                "INVALID",

                "23514"
        );
    }
}