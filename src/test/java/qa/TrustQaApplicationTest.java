package qa;

import org.junit.jupiter.api.Test;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.ApplicationContext;
import org.springframework.test.context.ActiveProfiles;

import static org.assertj.core.api.Assertions.assertThat;

import java.beans.Transient;

@SpringBootTest
@ActiveProfiles("test")
class TrustQaApplicationTest {

    @Autowired
    private ApplicationContext applicationContext;

    @Test 
    void shouldLoadApplicationContext() {

        assertThat(applicationContext).isNotNull();
    }
}