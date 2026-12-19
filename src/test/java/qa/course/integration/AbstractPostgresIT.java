package qa.course.integration;

import org.springframework.boot.test.context.SpringBootTest;

import org.springframework.test.annotation.DirtiesContext;

import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

import org.springframework.transaction.annotation.Transactional;

import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

@Testcontainers
@SpringBootTest(
        webEnvironment = SpringBootTest.WebEnvironment.NONE
)
@ActiveProfiles("pgcontainer")
@DirtiesContext(
        classMode = DirtiesContext.ClassMode.AFTER_CLASS
)
@Transactional
public abstract class AbstractPostgresIT {

    @Container
    protected static final PostgreSQLContainer<?> postgres =
            PostgresTestDatabase.create();

    @DynamicPropertySource
    static void registerPostgresProperties(
            DynamicPropertyRegistry registry
    ) {

        PostgresTestDatabase.register(
                registry,
                postgres
        );
    }
}