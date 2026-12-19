package qa.course.integration;

import java.util.Arrays;
import java.util.List;

import org.flywaydb.core.Flyway;

import org.junit.jupiter.api.Test;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

import org.springframework.beans.factory.annotation.Autowired;

import org.springframework.boot.test.context.SpringBootTest;

import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.dao.DuplicateKeyException;

import org.springframework.jdbc.core.JdbcTemplate;

import org.springframework.test.annotation.DirtiesContext;

import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

import org.springframework.transaction.annotation.Transactional;

import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

import static org.junit.jupiter.api.Assertions.*;

@Testcontainers
@SpringBootTest(
        webEnvironment = SpringBootTest.WebEnvironment.NONE
)
@ActiveProfiles("pgcontainer")
@DirtiesContext(
        classMode = DirtiesContext.ClassMode.AFTER_CLASS
)
@Transactional
class PostgresContainerIT {

    // =====================================================
    // Container configuration
    // =====================================================

    @Container
    static final PostgreSQLContainer<?> db =
            PostgresTestDatabase.create();

    @DynamicPropertySource
    static void properties(
            DynamicPropertyRegistry registry
    ) {

        PostgresTestDatabase.register(
                registry,
                db
        );
    }

    // =====================================================
    // Dependencies
    // =====================================================

    @Autowired
    JdbcTemplate sql;

    @Autowired
    Flyway flyway;

    // =====================================================
    // Test helper methods
    // =====================================================

    String value(String query) {

        return sql.queryForObject(
                query,
                String.class
        );
    }

    void insert(
            String code,
            String title,
            int minutes,
            String status
    ) {

        sql.update("""
                INSERT INTO trustqa.courses(
                    id,
                    code,
                    title,
                    duration_minutes,
                    status
                )
                VALUES (
                    gen_random_uuid(),
                    ?,
                    ?,
                    ?,
                    ?
                )
                """,
                code,
                title,
                minutes,
                status
        );
    }

    // =====================================================
    // TC-PG-001
    // Verify database isolation
    // =====================================================

    @Test
    void isolatedDatabase() {

        assertEquals(
                "trustqa_it",
                value("SELECT current_database()")
        );

        assertEquals(
                "trustqa",
                value("SELECT current_schema()")
        );
    }

    // =====================================================
    // TC-PG-002
    // Verify PostgreSQL major version
    // =====================================================

    @Test
    void postgres17() {

        assertEquals(
                "17",
                value("""
                        SELECT
                            current_setting(
                                'server_version_num'
                            )::int / 10000
                        """)
        );
    }

    // =====================================================
    // TC-PG-003
    // Verify application database account
    // =====================================================

    @Test
    void restrictedUser() {

        assertEquals(
                "trustqa_app",
                value("SELECT current_user")
        );

        assertEquals(
                Boolean.FALSE,
                sql.queryForObject("""
                        SELECT
                            rolsuper
                            OR rolcreatedb
                            OR rolcreaterole
                        FROM pg_roles
                        WHERE rolname = current_user
                        """,
                        Boolean.class
                )
        );
    }

    // =====================================================
    // TC-PG-004
    // Application cannot create tables
    // =====================================================

    @Test
    void cannotCreateTables() {

        assertEquals(
                Boolean.FALSE,
                sql.queryForObject("""
                        SELECT has_schema_privilege(
                            'trustqa',
                            'CREATE'
                        )
                        """,
                        Boolean.class
                )
        );
    }

    // =====================================================
    // TC-PG-005
    // Protect Flyway migration history
    // =====================================================

    @Test
    void protectedHistory() {

        for (String privilege : List.of(
                "INSERT",
                "UPDATE",
                "DELETE",
                "TRUNCATE"
        )) {

            assertEquals(
                    Boolean.FALSE,
                    sql.queryForObject("""
                            SELECT has_table_privilege(
                                'trustqa.flyway_schema_history',
                                ?
                            )
                            """,
                            Boolean.class,
                            privilege
                    )
            );
        }
    }

    // =====================================================
    // TC-PG-006
    // Verify Flyway migration history
    // =====================================================

    @Test
    void migrationHistory() {

        flyway.validate();

        var versions = Arrays.stream(
                        flyway.info().applied()
                )
                .filter(
                        migration ->
                                migration.getVersion() != null
                )
                .map(
                        migration ->
                                migration.getVersion()
                                        .getVersion()
                )
                .toList();

        assertTrue(
                versions.containsAll(
                        List.of("1", "2", "3")
                )
        );

        assertEquals(
                0,
                flyway.info().pending().length
        );
    }

    // =====================================================
    // TC-PG-007
    // Verify table ownership
    // =====================================================

    @Test
    void migrationOwner() {

        assertEquals(
                "trustqa_migrator",
                value("""
                        SELECT tableowner
                        FROM pg_tables
                        WHERE schemaname = 'trustqa'
                          AND tablename = 'courses'
                        """)
        );
    }

    // =====================================================
    // TC-PG-008
    // Verify database index
    // =====================================================

    @Test
    void statusIndex() {

        assertNotNull(
                value("""
                        SELECT to_regclass(
                            'trustqa.idx_courses_status'
                        )::text
                        """)
        );
    }

    // =====================================================
    // TC-PG-009
    // Verify database default values
    // =====================================================

    @Test
    void databaseDefaults() {

        sql.update("""
                INSERT INTO trustqa.courses(
                    id,
                    code,
                    title,
                    duration_minutes
                )
                VALUES (
                    gen_random_uuid(),
                    'DEF',
                    'Signs',
                    1
                )
                """
        );

        assertEquals(
                "DRAFT",
                value("""
                        SELECT status
                        FROM trustqa.courses
                        WHERE code = 'DEF'
                        """)
        );

        assertEquals(
                "0",
                value("""
                        SELECT version
                        FROM trustqa.courses
                        WHERE code = 'DEF'
                        """)
        );
    }

    // =====================================================
    // TC-PG-010
    // Verify application CRUD permissions
    // =====================================================

    @Test
    void applicationCrud() {

        // CREATE

        insert(
                "CRUD",
                "Signs",
                30,
                "DRAFT"
        );

        // UPDATE

        assertEquals(
                1,
                sql.update("""
                        UPDATE trustqa.courses
                        SET title = 'Rules'
                        WHERE code = 'CRUD'
                        """)
        );

        // READ

        assertEquals(
                "Rules",
                value("""
                        SELECT title
                        FROM trustqa.courses
                        WHERE code = 'CRUD'
                        """)
        );

        // DELETE

        assertEquals(
                1,
                sql.update("""
                        DELETE FROM trustqa.courses
                        WHERE code = 'CRUD'
                        """)
        );
    }

    // =====================================================
    // TC-PG-011
    // Verify unique course code constraint
    // =====================================================

    @Test
    void duplicateCode() {

        insert(
                "DUP",
                "Signs",
                30,
                "DRAFT"
        );

        assertThrows(
                DuplicateKeyException.class,
                () -> insert(
                        "DUP",
                        "Rules",
                        20,
                        "DRAFT"
                )
        );
    }

    // =====================================================
    // TC-PG-012 to TC-PG-015
    // Verify database CHECK constraints
    // =====================================================

    @ParameterizedTest
    @CsvSource({
            "A,Signs,0,DRAFT",
            "B,Signs,30,INVALID",
            "'   ',Signs,30,DRAFT",
            "C,'   ',30,DRAFT"
    })
    void checkConstraints(
            String code,
            String title,
            int minutes,
            String status
    ) {

        var exception = assertThrows(
                DataIntegrityViolationException.class,
                () -> insert(
                        code,
                        title,
                        minutes,
                        status
                )
        );

        var cause = assertInstanceOf(
                java.sql.SQLException.class,
                exception.getMostSpecificCause()
        );

        assertEquals(
                "23514",
                cause.getSQLState()
        );
    }
}