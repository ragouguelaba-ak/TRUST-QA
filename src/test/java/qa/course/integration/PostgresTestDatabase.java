package qa.course.integration;

import java.util.UUID;

import org.springframework.test.context.DynamicPropertyRegistry;

import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.utility.MountableFile;

final class PostgresTestDatabase {

    private static final String APP =
            UUID.randomUUID().toString();

    private static final String MIG =
            UUID.randomUUID().toString();

    static PostgreSQLContainer<?> create() {

        return new PostgreSQLContainer<>("postgres:17")

                .withDatabaseName("trustqa_it")

                .withUsername("tc_admin")

                .withPassword(
                        UUID.randomUUID().toString()
                )

                .withEnv(
                        "TC_APP_PASSWORD",
                        APP
                )

                .withEnv(
                        "TC_MIGRATION_PASSWORD",
                        MIG
                )

                .withCopyFileToContainer(
                        MountableFile.forClasspathResource(
                                "db/bootstrap/01-roles.sql"
                        ),
                        "/docker-entrypoint-initdb.d/01-roles.sql"
                );
    }

    static void register(
            DynamicPropertyRegistry registry,
            PostgreSQLContainer<?> database
    ) {

        // Application datasource

        registry.add(
                "spring.datasource.url",
                database::getJdbcUrl
        );

        registry.add(
                "spring.datasource.username",
                () -> "trustqa_app"
        );

        registry.add(
                "spring.datasource.password",
                () -> APP
        );

        // Flyway datasource

        registry.add(
                "spring.flyway.url",
                database::getJdbcUrl
        );

        registry.add(
                "spring.flyway.user",
                () -> "trustqa_migrator"
        );

        registry.add(
                "spring.flyway.password",
                () -> MIG
        );
    }
}