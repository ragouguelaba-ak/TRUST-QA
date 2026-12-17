package qa;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.junit.jupiter.api.Assertions.*;

class QuizTest {
    
    @ParameterizedTest
    @CsvSource({
        "0, false",
        "79, false",
        "80, true",
        "81, true",
        "100, true"
    })
    void gradesValidScores(
        int score,
        boolean expected
    ){
        assertEquals(
            expected,
            Quiz.passed(score)
        );
    }

    @ParameterizedTest
    @ValueSource(ints = {-1, 101})
    void rejectsInvalidScores(int score){

        assertThrows(
            IllegalArgumentException.class,
            ()-> Quiz.passed(score)
        );
    }
}
