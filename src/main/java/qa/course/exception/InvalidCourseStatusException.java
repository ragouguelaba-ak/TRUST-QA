package qa.course.exception;

public class InvalidCourseStatusException
        extends RuntimeException {

    public InvalidCourseStatusException(String message) {

        super(message);
    }
}