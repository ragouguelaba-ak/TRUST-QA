package qa;

import org.junit.jupiter.api.Test;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;

import javax.sql.DataSource;

import java.sql.Connection;
import java.sql.SQLException;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest
@ActiveProfiles("test")
class DatabaseIntegrationTest {

    @Autowired
    private DataSource dataSource;

    @Test
    void shouldConnectToH2Database()
            throws SQLException {

        try (Connection connection =
                     dataSource.getConnection()) {

            assertThat(connection.isValid(2))
                    .isTrue();

            assertThat(
                    connection.getMetaData()
                            .getDatabaseProductName()
            )
            .isEqualTo("H2");

            assertThat(
                    connection.getMetaData()
                            .getURL()
            )
            .contains("trustqa_test");

        }
    }
}