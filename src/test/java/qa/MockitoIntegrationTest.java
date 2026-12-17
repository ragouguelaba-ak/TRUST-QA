package qa;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class MockitoIntegrationTest {

    interface CourseRepository {
        long count();
    }

    @Mock
    private CourseRepository courseRepository;

    @Test 
    void shouldReturnMockedCourseCount() {

        //Arrange
        when(courseRepository.count()).thenReturn(10L);

        //Act
        long result = courseRepository.count();

        //Assert
        assertThat(result).isEqualTo(10L);

        //Verify
        verify(courseRepository, times(1)).count();
    }
}