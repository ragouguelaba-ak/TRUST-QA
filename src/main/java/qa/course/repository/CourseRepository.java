package qa.course.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import qa.course.entity.Course;
import qa.course.enums.CourseStatus;

import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Repository
public interface CourseRepository
        extends JpaRepository<Course, UUID> {

    Optional<Course> findByCode(String code);

    boolean existsByCode(String code);

    List<Course> findByStatus(CourseStatus status);

    List<Course> findByTitleContainingIgnoreCase(
            String keyword
    );

    Optional<Course> findByIdAndStatus(
            UUID id,
            CourseStatus status
    );

    long countByStatus(CourseStatus status);

}