package qa.course.integration;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import io.restassured.specification.RequestSpecification;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;

import org.junit.jupiter.api.parallel.Execution;
import org.junit.jupiter.api.parallel.ExecutionMode;

import org.springframework.beans.factory.annotation.Autowired;

import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;

import org.springframework.jdbc.core.JdbcTemplate;

import org.springframework.test.annotation.DirtiesContext;

import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

import org.testcontainers.containers.PostgreSQLContainer;

import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

import static org.junit.jupiter.api.Assertions.*;

@Testcontainers
@SpringBootTest(
        webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT
)
@ActiveProfiles("pgcontainer")
@DirtiesContext(
        classMode = DirtiesContext.ClassMode.AFTER_CLASS
)
@Execution(ExecutionMode.SAME_THREAD)
abstract class AbstractPostgresApiIT {

    // =====================================================
    // PostgreSQL container
    // =====================================================

    @Container
    static final PostgreSQLContainer<?> pg =
            PostgresTestDatabase.create();

    // =====================================================
    // Dynamic database properties
    // =====================================================

    @DynamicPropertySource
    static void configure(
            DynamicPropertyRegistry registry
    ) {

        PostgresTestDatabase.register(
                registry,
                pg
        );
    }

    // =====================================================
    // Dynamic HTTP port
    // =====================================================

    @LocalServerPort
    int port;

    // =====================================================
    // Database dependencies
    // =====================================================

    @Autowired
    JdbcTemplate sql;

    DatabaseAssertions db;

    // =====================================================
    // Prepare each test
    // =====================================================

    @BeforeEach
    void prepare() throws Exception {

        try (
                var connection =
                        sql.getDataSource().getConnection()
        ) {

            String url =
                    connection.getMetaData().getURL();

            assertEquals(
                    pg.getJdbcUrl().split("[?]")[0],
                    url.split("[?]")[0]
            );
        }

        assertEquals(
                "trustqa_it",
                sql.queryForObject(
                        "SELECT current_database()",
                        String.class
                )
        );

        db = new DatabaseAssertions(sql);

        assertTrue(
                db.rows().isEmpty(),
                "Test database must be empty before each test"
        );
    }

    // =====================================================
    // Clean committed records
    // =====================================================

    @AfterEach
    void cleanup() {

        if (db != null) {

            sql.update(
                    "DELETE FROM trustqa.courses"
            );
        }
    }

    // =====================================================
    // REST Assured request specification
    // =====================================================

    RequestSpecification api() {

        return RestAssured.given()

                .baseUri("http://127.0.0.1")

                .port(port)

                .basePath("/api/courses")

                .accept(ContentType.JSON)

                .contentType(ContentType.JSON);
    }
}